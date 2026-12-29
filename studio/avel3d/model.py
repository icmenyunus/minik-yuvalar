"""Avel 3D: SDF + marching cubes → www/avel.bin + avel.json. x sağ, y yukarı, z öne; boy ≈ 4.6"""
import numpy as np, json, os
from skimage import measure
os.chdir(os.path.dirname(os.path.abspath(__file__)))
parts=[]; blob=b''
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r): q=(p-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/np.array(r),axis=-1)+1e-9; return k*(k-1)/g
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def rbox(p,c,h,r): q=np.abs(p-np.array(c))-np.array(h)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def torus(p,c,R,r,sy=1.): q=p-np.array(c); d=np.hypot(q[...,0],q[...,2]*sy)-R; return np.hypot(d,q[...,1])-r
def add(name,f,lo,hi,step,pivot=(0,0,0),col=None):
    global blob
    ax=[np.arange(l,h+step,step) for l,h in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    V,F,_,_=measure.marching_cubes(f(G).astype(np.float32),0,spacing=(step,)*3); V=V+np.array(lo); F=F[:,::-1]
    e=step*.5; n=np.stack([f(V+np.eye(3)[k]*e)-f(V-np.eye(3)[k]*e) for k in range(3)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if np.mean(np.einsum('ij,ij->i',np.cross(b-a,c-a),n[F[:,0]]))<0: F=F[:,::-1]
    C=np.ones_like(V) if col is None else col(V,n); off=[]
    for arr in((V-np.array(pivot)).astype(np.float32),n.astype(np.float32),C.astype(np.float32),F.astype(np.uint32)): off.append([len(blob),arr.size]); blob+=arr.tobytes()
    parts.append(dict(name=name,pivot=list(map(float,pivot)),off=off)); print(name,len(V))
S=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
# ---- baş (merkez y=3.62) ----
HP=(0,2.98,0)
def head(p):
    d=ell(p,(0,3.70,0),(.66,.66,.60)); d=smin(d,ell(p,(0,3.33,.05),(.56,.40,.52)),.18)            # kafa + dolgun çene
    d=smin(d,ell(p,(0,3.10,.20),(.30,.16,.28)),.12)
    d=smin(d,cap(p,(0,3.1,-.02),(0,2.7,-.04),.30,.33),.10)
    for s in(-1,1):
        e=ell(p,(s*.68,3.52,-.02),(.10,.20,.14)); e=smax(e,-ell(p,(s*.755,3.52,.05),(.06,.12,.08)),.03); d=smin(d,e,.05)
        d=smax(d,-ell(p,(s*.235,3.70,.66),(.21,.20,.16)),.05)                                                                # göz çukuru
    d=smin(d,ell(p,(0,3.50,.62),(.095,.085,.10)),.06); d=smin(d,ell(p,(0,3.60,.58),(.055,.12,.06)),.05)      # burun
    return d
skin=np.array([.80,.47,.27])
def cskin(V,n):
    c=np.tile(skin,(len(V),1)); r=np.exp(-(((np.abs(V[:,0])-.40)/.16)**2+((V[:,1]-3.40)/.13)**2+((V[:,2]-.42)/.25)**2))+.9*np.exp(-((V-np.array([0,3.48,.70]))**2).sum(1)/.014)+.7*S(.66,.74,np.abs(V[:,0]))
    return c*(1-.45*np.clip(r,0,1)[:,None]*np.array([.15,.75,.85]))
add('head',head,(-.95,2.5,-.8),(.95,4.5,.9),.022,HP,cskin)
# ---- saç: iri tutamlar ----
rs=np.random.RandomState(3); TF=[]
for x,y,z,dx,dy,dz,r in [(-.42,4.20,.38,-.12,-.15,.16,.17),(-.20,4.26,.44,-.13,-.17,.17,.17),(.02,4.28,.46,-.09,-.13,.17,.17),(.24,4.26,.44,.07,-.18,.16,.17),(.44,4.18,.38,.13,-.16,.14,.16),
  (-.62,3.92,.18,-.16,-.22,.10,.17),(.62,3.92,.18,.17,-.20,.10,.17),(-.66,3.86,-.15,-.17,-.26,-.02,.18),(.66,3.86,-.15,.17,-.26,-.02,.18),
  (-.40,4.30,.10,-.22,.14,.10,.18),(-.05,4.38,.12,-.06,.22,.12,.18),(.30,4.32,.08,.20,.18,.08,.18),(-.55,4.14,-.12,-.26,.06,-.02,.18),(.55,4.14,-.12,.27,.07,-.02,.18),
  (-.25,4.30,-.28,-.14,.17,-.12,.2),(.22,4.32,-.28,.15,.17,-.12,.2),(0,4.12,-.52,0,.02,-.24,.22),(-.42,3.95,-.42,-.18,-.06,-.18,.22),(.42,3.95,-.42,.18,-.06,-.18,.22),(-.3,3.6,-.52,-.08,-.24,-.08,.2),(.3,3.6,-.52,.08,-.24,-.08,.2),(0,3.6,-.56,0,-.26,-.08,.2)]:
    TF.append(((x,y,z),(x+dx,y+dy,z+dz),r))
def hair(p):
    d=ell(p,(0,3.80,-.06),(.73,.68,.66)); cut=p[...,1]-(4.14-.78*S(.30,-.30,p[...,2])-.10*S(.5,.7,np.abs(p[...,0]))*S(.35,.1,p[...,2])); d=smax(d,-cut,.05)
    for a,b,r in TF: d=smin(d,cap(p,a,b,r,.025),.055)
    q=p[...,0]*24+6*np.sin(p[...,1]*5+p[...,2]*4)+p[...,2]*9; return d+.010*np.sin(q)
add('hair',hair,(-1.15,2.9,-1.05),(1.15,4.85,.95),.024,HP,lambda V,n:np.tile([.012,.012,.016],(len(V),1))*(1+.5*S(3.6,4.5,V[:,1]))[:,None])
# ---- kapüşonlu gövde ----
def fold(p,k=1.): return .022*k*np.sin(p[...,1]*13+3*np.sin(p[...,0]*4+1)+2*p[...,2])*np.sin(p[...,0]*5+p[...,1]*2.3+.7)
GREEN=np.array([.022,.078,.046])
def torso(p):
    d=ell(p,(0,2.02,0),(.86,.98,.62)); d=smin(d,rbox(p,(0,1.72,0),(.80,.62,.56),.34),.25); d=smin(d,cap(p,(-.55,2.52,-.02),(.55,2.52,-.02),.30),.2)
    d=d+fold(p)*S(1.2,1.6,p[...,1])
    d=smin(d,rbox(p,(0,1.13,0),(.78,.105,.55),.10)-.012*np.sin(np.arctan2(p[...,2],p[...,0])*70),.035)             # lastik
    pk=rbox(p,(0,1.62,.60),(.44-.18*0,.27,.12),.07); pk=smax(pk,-(np.abs(p[...,0])*.75+(p[...,1]-1.62)-.36)*-.8,.02); d=smin(d,smax(pk,p[...,1]*0+d-.045,.02),.015)    # cep
    h=torus(p*np.array([1,1,1]),(0,2.86,-.02),.50,.155,1.08); h=smin(h,ell(p,(0,2.80,-.52),(.52,.34,.26)),.16)     # kapüşon
    h=smax(h,-(cap(p,(0,2.7,.62),(0,3.2,.80),.13)),.10); d=smin(d,h+.6*fold(p),.07)
    return smax(d,-cap(p,(0,2.75,0),(0,3.4,0),.36),.03)
add('torso',torso,(-1.15,.9,-1.0),(1.15,3.2,.95),.024,(0,1.1,0),lambda V,n:np.tile(GREEN,(len(V),1)))
for s,nm in((1,'L'),(-1,'R')):
    A=(s*.80,2.50,0); B=(s*.98,1.86,0); Cc=(s*1.04,1.26,.04)
    add('up'+nm,lambda p:cap(p,A,B,.30,.255)+fold(p,.8),(min(A[0],B[0])-.45,1.45,-.5),(max(A[0],B[0])+.45,2.95,.5),.024,A,lambda V,n:np.tile(GREEN,(len(V),1)))
    def fore(p):
        d=cap(p,B,Cc,.255,.235)+fold(p,1.1); d=smin(d,cap(p,(Cc[0],1.22,.04),(Cc[0]+s*.005,1.12,.045),.205),.05)-.006*np.sin(p[...,0]*60)*S(1.25,1.15,p[...,1]); return d
    add('fo'+nm,fore,(Cc[0]-.5,.80,-.45),(Cc[0]+.5,2.2,.5),.022,B,lambda V,n:np.tile(GREEN,(len(V),1)))
    def hand(p):
        x=Cc[0]; d=ell(p,(x,.86,.05),(.115,.16,.15)); d=smin(d,cap(p,(x,1.02,.045),(x,.92,.05),.10),.05)
        for i in range(4): z=-.055+i*.072; d=smin(d,cap(p,(x,.80,z),(x-s*.045,.60-.015*abs(i-1.5),z*1.05),.043,.037),.022)
        return smin(d,cap(p,(x-s*.02,.90,.16),(x-s*.09,.75,.245),.046,.040),.03)
    add('ha'+nm,hand,(Cc[0]-.3,.48,-.25),(Cc[0]+.3,1.15,.4),.013,(Cc[0],1.08,.045),lambda V,n:np.tile(skin,(len(V),1)))
    def grip(p):   # kavrayan el: eksen z
        x=Cc[0]; d=ell(p,(x,.86,.05),(.11,.17,.16)); d=smin(d,cap(p,(x,1.02,.045),(x,.92,.05),.10),.05)
        for i in range(4):
            z=-.07+i*.078; q=[(x,.78,z),(x-s*.02,.625,z),(x-s*.15,.60,z),(x-s*.225,.70,z)]
            for a_,b_ in zip(q,q[1:]): d=smin(d,cap(p,a_,b_,.044),.012)
        return smin(d,smin(cap(p,(x-s*.03,.92,.15),(x-s*.15,.90,.17),.05),cap(p,(x-s*.15,.90,.17),(x-s*.245,.82,.13),.045),.02),.03)
    add('gr'+nm,grip,(Cc[0]-.35,.48,-.25),(Cc[0]+.35,1.15,.4),.013,(Cc[0],1.08,.045),lambda V,n:np.tile(skin,(len(V),1)))
    def leg(p):
        d=cap(p,(s*.36,1.15,0),(s*.38,.42,0),.36,.30); d=d+fold(p,1.3); return smin(d,cap(p,(s*.38,.40,0),(s*.38,.32,0),.27),.08)
    add('le'+nm,leg,(s*.37-.55,.0,-.55),(s*.37+.55,1.6,.55),.026,(s*.36,1.1,0),lambda V,n:np.tile([.016,.017,.022],(len(V),1)))
    def shoe(p):
        x=s*.40; d=ell(p,(x,.16,.16),(.25,.20,.44)); d=smin(d,ell(p,(x,.24,-.08),(.215,.24,.26)),.10); return smax(d,.06-p[...,1],.02)
    RED=np.array([.46,.030,.035])
    add('sh'+nm,shoe,(s*.40-.35,-.05,-.45),(s*.40+.35,.55,.72),.018,(s*.40,.1,0),lambda V,n:np.where(((V[:,1]>.17)&(V[:,2]<.30)&(V[:,2]>.0)&(np.abs(V[:,0]-s*.40)<.07))[:,None],np.array([.03,.03,.035]),RED))
    add('so'+nm,lambda p:smax(np.hypot((p[...,0]-s*.40)/.27,(p[...,2]-.10-.0)/.52)*.27-.27,np.abs(p[...,1]-.05)-.05,.03),(s*.40-.4,-.1,-.6),(s*.40+.4,.2,.8),.02,(s*.40,.1,0),lambda V,n:np.tile([.72,.70,.66],(len(V),1)))
os.makedirs('www',exist_ok=True); open('www/avel.bin','wb').write(blob); json.dump(parts,open('www/avel.json','w')); print(len(blob)/1e6,'MB')
