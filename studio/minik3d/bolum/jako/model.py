"""Jako papağanı: SDF + marching cubes → www/jako.bin/json. Yüzü +x, tünek y=0, boy ≈ 2.3"""
import numpy as np, json, os
from skimage import measure
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','www'); parts=[]; blob=b''
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r): q=(p-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/np.array(r),axis=-1)+1e-9; return k*(k-1)/g
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
S=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
def add(name,f,lo,hi,step,pivot,col):
    global blob
    ax=[np.arange(l,h+step,step) for l,h in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    V,F,_,_=measure.marching_cubes(f(G).astype(np.float32),0,spacing=(step,)*3); V=V+np.array(lo); F=F[:,::-1]; e=step*.5
    n=np.stack([f(V+np.eye(3)[k]*e)-f(V-np.eye(3)[k]*e) for k in range(3)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if np.mean(np.einsum('ij,ij->i',np.cross(b-a,c-a),n[F[:,0]]))<0: F=F[:,::-1]
    C=col(V,n); off=[]
    for arr in((V-np.array(pivot)).astype(np.float32),n.astype(np.float32),C.astype(np.float32),F.astype(np.uint32)): off.append([len(blob),arr.size]); blob+=arr.tobytes()
    parts.append(dict(name=name,pivot=list(map(float,pivot)),off=off)); print(name,len(V))
# tüy pulu: satır satır binen, alt kenarı açık renkli yarım daireler → (kabartma 0..1, kenar 0..1)
def tuy(u,v):
    best=np.full(u.shape,-1.); ed=np.zeros(u.shape)
    for k in(2,1,0):   # üst satır alttakinin üstüne biner
        r=np.floor(v)+k; fu=(u+.5*(r%2))%1-.5; d=r+1-v   # d: satırın tepesinden aşağı uzaklık (0..3)
        m0=np.hypot(fu*1.92,np.maximum(0,d-.95)*.95); inside=(m0<1)&(d>0); m=(best<0)&inside; best=np.where(m,np.clip(.35+.33*d,0,1),best); ed=np.where(m,S(.74,.98,m0),ed)
    return np.where(best<0,.2,best),ed
SY=np.array([.29,.305,.33]); PALE=np.array([.62,.64,.67])
def hed(p): return np.stack([p[...,0]-.24,p[...,1]-1.92,p[...,2]],-1)
def fbody(p,n=3.6,m=6.0): a=np.arctan2(p[...,2],p[...,0]+.10); return tuy(a*n,p[...,1]*m)
def body(p):
    d=cap(p,(-.24,.52,0),(.08,1.18,0),.42,.44); d=smin(d,cap(p,(.06,1.30,0),(.18,1.72,0),.33,.27),.16); d=smin(d,cap(p,(-.30,.45,0),(-.52,.14,0),.27,.14),.16)
    for s in(-1,1): d=smin(d,ell(p,(-.02,.36,s*.21),(.20,.27,.17)),.09)
    h,e=fbody(p); return d-.030*h*S(.1,.4,p[...,1])
def cbody(V,n):
    h,e=fbody(V); base=SY[None]*(1.05-.35*S(.3,-.4,V[:,0]))[:,None]*(1.0+.35*S(.6,1.6,V[:,1])*S(-.1,.3,V[:,0]))[:,None]; c=base*(.72+.42*h[:,None]); c=c*(1-.62*e[:,None])+PALE*.62*e[:,None]*(.75+.35*S(.0,.4,V[:,0]))[:,None]; k=S(.35,.12,V[:,1])*S(-.25,-.45,V[:,0]); return c*(1-k[:,None])+np.array([.62,.62,.62])*k[:,None]
add('body',body,(-1.0,-.15,-.75),(.75,2.05,.75),.0155,(0,.05,0),cbody)
HP=(.14,1.68,0)
def fh(p): q=hed(p); a=np.arctan2(q[...,2],q[...,1]+.25); return tuy(a*6,-q[...,0]*11+2)
def head(p):
    d=ell(p,(.22,1.95,0),(.37,.335,.315)); d=smin(d,cap(p,(.14,1.62,0),(.18,1.80,0),.27,.28),.12); d=smin(d,ell(p,(.44,1.86,0),(.17,.20,.22)),.10)
    for s in(-1,1): d=smax(d,-ell(p,(.37,2.00,s*.325),(.095,.09,.06)),.03)
    h,e=fh(p); return d-.010*h*S(.40,.25,p[...,0])
def chead(V,n):
    h,e=fh(V); c=SY*1.25*(.78+.35*h[:,None]); c=c*(1-.6*e[:,None])+PALE*.6*e[:,None]
    f=np.minimum.reduce([ell(V,(.40,1.97,s*.25),(.19,.175,.17)) for s in(-1,1)]); k=S(.015,-.02,f); w=np.array([.86,.85,.82])*(.92+.10*np.sin(V[:,1]*120+V[:,0]*60))[:,None]; return c*(1-k[:,None])+w*k[:,None]
add('head',head,(-.30,1.32,-.45),(.75,2.40,.45),.0125,HP,chead)
bk=lambda V,n:np.array([.018,.018,.021])*(1+1.2*S(.1,.9,n[:,1]))[:,None]
def gaga(p):
    q=p*np.array([1,1,1.0]); d=cap(q,(.50,1.97,0),(.66,1.94,0),.150,.128); d=smin(d,cap(q,(.66,1.94,0),(.765,1.82,0),.125,.085),.05); d=smin(d,cap(q,(.765,1.82,0),(.765,1.62,0),.082,.016),.045); return d
add('gaga',gaga,(.30,1.55,-.22),(.95,2.18,.22),.0105,HP,bk)
add('cene',lambda p:smin(cap(p,(.48,1.79,0),(.60,1.70,0),.105,.082),cap(p,(.60,1.70,0),(.665,1.745,0),.075,.045),.04),(.30,1.55,-.2),(.80,1.95,.2),.0105,(.44,1.80,0),bk)
# kanat: örtü tüyleri + uzun uçuş tüyleri
for s,nm in((1,'L'),(-1,'R')):
    PV=(.06,1.36,s*.36)
    def fw(p): return tuy(p[...,0]*5.2+p[...,1]*1.6,p[...,1]*6.0-p[...,0]*1.8)
    def wing(p):
        d=smax(ell(p,(-.10,1.04,s*.40),(.33,.50,.115)),-1*(p[...,1]-.62),.05); d=smin(d,ell(p,(.03,1.30,s*.375),(.20,.22,.11)),.08); h,e=fw(p); d=d-.030*h
        for i in range(7):
            x0=.10-.075*i; q0=(x0-.02,.88-.02*i,s*(.405-.010*i)); q1=(-.22-.085*i,.36-.075*i,s*(.335-.022*i)); ax=(np.array(q1)-np.array(q0)); c=cap(p*np.array([1,1,1]),q0,q1,.062,.040); d=np.minimum(d,smax(c,np.abs(p[...,2]-s*(.40-.012*i-.055*S(.88,.0,p[...,1])))-.022,.012))
        return d
    def cw(V,n):
        h,e=fw(V); up=S(.62,.78,V[:,1]); c=SY*.92*(.70+.45*h[:,None]); c=c*(1-.55*e[:,None])+PALE*.55*e[:,None]*.8; g=np.array([.105,.108,.118])*(1+.5*np.sin(V[:,1]*95+V[:,0]*70))[:,None]**.3; return c*up[:,None]+g*(1-up[:,None])
    add('wing'+nm,wing,(-1.0,-.25,min(0,s*.75)),(.42,1.65,max(0,s*.75)),.0135,PV,cw)
    def foot(p):
        z=s*.17; d=cap(p,(-.0,.22,z),(.0,.06,z),.070,.060)
        for dx,dz in((1,.055),(1,-.05),(-1,.05),(-1,-.055)):
            q=[(0,.075,z+dz*.4),(dx*.085,.055,z+dz),(dx*.125,-.045,z+dz*1.15),(dx*.085,-.125,z+dz*1.15)]
            for a_,b_,r in zip(q,q[1:],(.036,.033,.026)): d=smin(d,cap(p,a_,b_,r,r*.8),.014)
        return d-.004*np.sin(p[...,1]*150)*np.sin(p[...,0]*90)
    add('foot'+nm,foot,(-.25,-.22,s*.17-.17),(.25,.35,s*.17+.17),.0085,(0,0,0),lambda V,n:np.array([.20,.195,.19])*(1+.35*np.sin(V[:,1]*150))[:,None])
def tail(p):
    d=np.full(p.shape[:-1],9.)
    for i,(dz,l) in enumerate([(0,1.0),(.075,.97),(-.075,.97),(.145,.90),(-.145,.90),(.205,.80),(-.205,.80)]):
        a=np.array((-.44,.26,dz*.45)); b=np.array((-.44-.50*l,.26-.80*l,dz*1.25)); c=cap(p,a,b,.052,.075); nx=np.array([.848,.0,0])+np.array([0,-.53,0]); pl=(p-a)@np.array([.848,-.53,0]); d=np.minimum(d,smax(c,np.abs(pl+.012*abs(i-0)*.6)-.016,.012))
    return d
add('tail',tail,(-1.15,-.75,-.40),(-.30,.40,.40),.0125,(-.42,.30,0),lambda V,n:np.array([.62,.018,.020])*(.75+.35*np.sin((V[:,1]-V[:,0]*.4)*90+np.abs(V[:,2])*60)**2)[:,None])
open(D+'/jako.bin','wb').write(blob); json.dump(parts,open(D+'/jako.json','w')); print(len(blob)/1e6,'MB')
