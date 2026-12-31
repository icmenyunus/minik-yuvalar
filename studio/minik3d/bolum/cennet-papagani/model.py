"""Cennet papağanı (Agapornis): SDF + marching cubes → www/cennet.bin/json. Yüzü +x, tünek y=0, boy ≈ 2.0
İki renk seti: A = şeftali yüzlü (roseicollis), B = Fischer (turuncu yüz, kırmızı gaga)."""
import numpy as np, json, os
from skimage import measure
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','www'); parts=[]; blob=b''
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r): q=(p-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/np.array(r),axis=-1)+1e-9; return k*(k-1)/g
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
S=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
mix=lambda c,col,k:c*(1-k[:,None])+np.array(col)*k[:,None]
def add(name,f,lo,hi,step,pivot,colA,colB):
    global blob
    step*=1.18   # iki papağan birlikte ≤ 400 bin üçgen
    ax=[np.arange(l,h+step,step) for l,h in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    V,F,_,_=measure.marching_cubes(f(G).astype(np.float32),0,spacing=(step,)*3); V=V+np.array(lo); F=F[:,::-1]; e=step*.5
    n=np.stack([f(V+np.eye(3)[k]*e)-f(V-np.eye(3)[k]*e) for k in range(3)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if np.mean(np.einsum('ij,ij->i',np.cross(b-a,c-a),n[F[:,0]]))<0: F=F[:,::-1]
    off=[]
    for arr in((V-np.array(pivot)).astype(np.float32),n.astype(np.float32),colA(V,n).astype(np.float32),F.astype(np.uint32),colB(V,n).astype(np.float32)): off.append([len(blob),arr.size]); blob+=arr.tobytes()
    parts.append(dict(name=name,pivot=list(map(float,pivot)),off=off)); print(name,len(F))
def tuy(u,v):
    best=np.full(u.shape,-1.); ed=np.zeros(u.shape)
    for k in(2,1,0):
        r=np.floor(v)+k; fu=(u+.5*(r%2))%1-.5; d=r+1-v
        m0=np.hypot(fu*1.92,np.maximum(0,d-.95)*.95); inside=(m0<1)&(d>0); m=(best<0)&inside; best=np.where(m,np.clip(.35+.33*d,0,1),best); ed=np.where(m,S(.70,.98,m0),ed)
    return np.where(best<0,.2,best),ed
def wob(V): return np.sin(V[:,0]*37+V[:,2]*23)*np.sin(V[:,1]*41-V[:,2]*31)
def shade(c,h,e,a=.30,b=.16): return c*((1-a*.6)+a*h)[:,None]*(1+b*e)[:,None]
# renkler (doğrusal)
GA=(.10,.47,.025); GA2=(.30,.62,.035); PEACH=(.96,.31,.22); ROSE=(.70,.030,.055); BLUE=(.004,.22,.72)
GB=(.028,.27,.018); GB2=(.15,.42,.022); ORANGE=(.95,.20,.008); RED=(.66,.022,.006); YEL=(.86,.50,.012); BLUEB=(.02,.075,.45)
def faceK(V):   # yüz maskesi: alından göğse
    q=(V-np.array([.66,1.39,0]))/np.array([.47,.52,.52]); return S(1.07,.93,np.linalg.norm(q,axis=1)+.035*wob(V))
def foreK(V):
    q=(V-np.array([.56,1.83,0]))/np.array([.27,.21,.34]); return S(1.12,.88,np.linalg.norm(q,axis=1)+.03*wob(V))
def plum(V,h,e,var):
    g,g2=(GB,GB2) if var else (GA,GA2)
    c=np.tile(np.array(g),(len(V),1)); c=mix(c,g2,S(.0,.45,V[:,0])*S(1.35,.55,V[:,1]))
    if var: c=mix(c,YEL,S(1.45,.95,np.linalg.norm((V-np.array([.36,1.20,0]))/np.array([.45,.34,.60]),axis=1))*.9)
    c=mix(c,BLUEB if var else BLUE,S(-.22,-.40,V[:,0]+.02*wob(V))*S(.86,.62,V[:,1]))
    fk=faceK(V); c=mix(c,ORANGE if var else PEACH,fk)
    c=mix(c,RED if var else ROSE,foreK(V)*np.clip(fk*1.6,0,1))
    return shade(c,h,e,.34,.14)
def fbody(p): a=np.arctan2(p[...,2],p[...,0]+.06); return tuy(a*4.6,p[...,1]*7.5)
def body(p):
    d=cap(p,(-.17,.46,0),(.05,.86,0),.43,.45); d=smin(d,cap(p,(.08,1.02,0),(.15,1.36,0),.39,.33),.18); d=smin(d,cap(p,(-.25,.42,0),(-.47,.20,0),.29,.17),.16)
    for s in(-1,1): d=smin(d,ell(p,(-.01,.30,s*.20),(.21,.25,.18)),.10)
    h,e=fbody(p); return d-.022*h*S(.1,.4,p[...,1])
def cbody(var):
    def f(V,n): h,e=fbody(V); return plum(V,h,e,var)
    return f
add('body',body,(-.85,-.02,-.66),(.72,1.75,.66),.0165,(0,.05,0),cbody(0),cbody(1))
HP=(.12,1.30,0)
def fh(p): q=p-np.array([.17,1.55,0]); a=np.arctan2(q[...,2],q[...,1]+.3); return tuy(a*6.5,-q[...,0]*12+2)
def head(p):
    d=ell(p,(.18,1.57,0),(.46,.43,.43)); d=smin(d,cap(p,(.10,1.24,0),(.15,1.42,0),.33,.36),.14)
    for s in(-1,1): d=smin(d,ell(p,(.34,1.45,s*.17),(.23,.23,.21)),.10)   # tombul yanak
    for s in(-1,1): d=smax(d,-ell(p,(.46,1.63,s*.40),(.12,.12,.075)),.035)
    h,e=fh(p); return d-.010*h*S(.52,.32,p[...,0])
def chead(var):
    def f(V,n): h,e=fh(V); return plum(V,h*(1-.6*faceK(V))+.3*faceK(V),e*(1-.7*faceK(V)),var)
    return f
add('head',head,(-.38,.82,-.55),(.78,2.08,.55),.0125,HP,chead(0),chead(1))
# gaga: kalın, kısa, kıvrık
def gaga(p):
    q=p*np.array([1,1,1.0])
    d=cap(q,(.56,1.55,0),(.70,1.52,0),.165,.135); d=smin(d,cap(q,(.70,1.52,0),(.80,1.40,0),.135,.085),.05); d=smin(d,cap(q,(.80,1.40,0),(.775,1.22,0),.082,.014),.04)
    return smax(d,np.abs(p[...,2])-.135,.05)
def cg(var):
    def f(V,n):
        t=S(1.55,1.28,V[:,1])
        c=np.tile(np.array((.66,.030,.010) if var else (.84,.62,.36)),(len(V),1)); c=mix(c,(.42,.012,.006) if var else (.66,.36,.22),t*.7)
        c=mix(c,(.82,.62,.50),S(1.63,1.69,V[:,1]+.1*(V[:,0]-.6))*S(.70,.60,V[:,0]))
        return c*(1+.05*np.sin(V[:,1]*130))[:,None]
    return f
add('gaga',gaga,(.35,1.14,-.2),(.98,1.76,.2),.0095,HP,cg(0),cg(1))
cn=lambda p:smax(smin(cap(p,(.55,1.36,0),(.66,1.27,0),.125,.092),cap(p,(.66,1.27,0),(.715,1.31,0),.08,.040),.04),np.abs(p[...,2])-.11,.04)
cc=lambda var:(lambda V,n:np.tile(np.array((.45,.016,.006) if var else (.68,.45,.25)),(len(V),1)))
add('cene',cn,(.36,1.12,-.17),(.82,1.52,.17),.0095,(.50,1.40,0),cc(0),cc(1))
for s,nm in((1,'L'),(-1,'R')):
    PV=(.04,1.06,s*.38)
    def fw(p): return tuy(p[...,0]*6.0+p[...,1]*1.8,p[...,1]*6.6-p[...,0]*2.1)
    def wing(p):
        d=smax(ell(p,(-.09,.76,s*.43),(.31,.43,.125)),-(p[...,1]-.42),.05); d=smin(d,ell(p,(.02,.98,s*.385),(.21,.22,.12)),.08); h,e=fw(p); d=d-.024*h
        for i in range(6):
            q0=(.09-.075*i,.66-.02*i,s*(.445-.012*i)); q1=(-.27-.075*i,.30-.055*i,s*(.36-.026*i)); c=cap(p,q0,q1,.062,.036)
            d=np.minimum(d,smax(c,np.abs(p[...,2]-s*(.44-.014*i-.05*S(.7,.0,p[...,1])))-.022,.012))
        return d
    def cw(var):
        def f(V,n):
            h,e=fw(V); c=np.tile(np.array(GB if var else GA)*np.array([.85,.82,.85]),(len(V),1)); c=shade(c,h,e,.45,.45)
            low=S(.52,.36,V[:,1]+.35*(V[:,0]+.1)); fl=np.array([.012,.07,.035])*(1+.5*np.sin(V[:,1]*90+V[:,0]*75)**2)[:,None]
            c=c*(1-low[:,None])+fl*low[:,None]; return mix(c,(.008,.09,.35),S(-.38,-.48,V[:,0])*.8)
        return f
    add('wing'+nm,wing,(-.85,-.12,min(0,s*.68)),(.38,1.30,max(0,s*.68)),.0135,PV,cw(0),cw(1))
    def foot(p):
        z=s*.18; d=cap(p,(.02,.20,z),(.02,.06,z),.072,.062)
        for dx,dz in((1,.06),(1,-.052),(-1,.055),(-1,-.06)):
            q=[(.02,.070,z+dz*.4),(.02+dx*.09,.052,z+dz),(.02+dx*.13,-.042,z+dz*1.15),(.02+dx*.09,-.115,z+dz*1.15)]
            for a_,b_,r in zip(q,q[1:],(.040,.036,.028)): d=smin(d,cap(p,a_,b_,r,r*.8),.014)
        return d-.004*np.sin(p[...,1]*150)*np.sin(p[...,0]*90)
    fc=lambda V,n:np.array([.46,.27,.24])*(1+.28*np.sin(V[:,1]*160+V[:,0]*40))[:,None]
    add('foot'+nm,foot,(-.22,-.2,s*.18-.17),(.28,.32,s*.18+.17),.0085,(0,0,0),fc,fc)
# kısa, yelpaze kuyruk
TL=[(0,1.0),(.085,.97),(-.085,.97),(.165,.88),(-.165,.88)]
def tail(p):
    d=np.full(p.shape[:-1],9.)
    for i,(dz,l) in enumerate(TL):
        a=np.array((-.40,.30,dz*.55)); b=np.array((-.40-.40*l,.30-.54*l,dz*1.35)); c=cap(p,a,b,.062,.078); pl=(p-a)@np.array([.80,-.60,0]); d=np.minimum(d,smax(c,np.abs(pl+.012*(i%3))-.018,.012))
    return d
def ct(var):
    def f(V,n):
        u=((V[:,0]+.40)*-.595+(V[:,1]-.30)*-.803)/.67
        c=np.tile(np.array(GB if var else GA),(len(V),1)); c=mix(c,(.66,.035,.015),S(.30,.42,u)*S(.62,.50,u)*S(.04,.10,np.abs(V[:,2]))); c=mix(c,(.008,.012,.02),S(.60,.68,u)*S(.80,.74,u)); c=mix(c,(.02,.30,.55),S(.80,.90,u))
        return c*(.85+.25*np.sin(np.abs(V[:,2])*190)**2)[:,None]
    return f
add('tail',tail,(-.95,-.38,-.34),(-.30,.42,.34),.0115,(-.38,.32,0),ct(0),ct(1))
open(D+'/cennet.bin','wb').write(blob); json.dump(parts,open(D+'/cennet.json','w')); print(len(blob)/1e6,'MB')
