"""Procedural tortoise → www/tortoise.bin + tortoise.json (parts with pivots). x forward, y up, z side; shell ≈ 2 units long."""
import numpy as np, json
from skimage import measure
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
rng=np.random.RandomState(4); parts=[]; blob=b''
def smooth(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
_g=rng.rand(48,48,48)
def noise(p,s):
    q=(p*s)%48; i=np.floor(q).astype(int)%48; f=q-np.floor(q); f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
                o=o+w*_g[(i[...,0]+a)%48,(i[...,1]+b)%48,(i[...,2]+c)%48]
    return o
def fbm(p,s,o=4): return sum(noise(p+7.3*k,s*2**k)*.5**(k+1) for k in range(o))
def add(name,V,F,C,pivot=(0,0,0)):
    global blob
    V=np.asarray(V,np.float32); F=np.asarray(F,np.uint32); C=np.asarray(C,np.float32)
    n=np.zeros_like(V); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,F[:,k],fn)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    p=np.array(pivot,np.float32); off=[]
    for arr in (V-p,n.astype(np.float32),C,F): off.append([len(blob),arr.size]); blob+=arr.tobytes()
    parts.append(dict(name=name,pivot=list(map(float,pivot)),off=off)); print(name,len(V),len(F))
# ---------- carapace ----------
A,H,B=1.02,0.86,0.80
ce=[(x,0.0,.21) for x in (-.80,-.42,0,.42,.80)]
for s in(-1,1): ce+=[(x,s*.60,.24) for x in(-.62,-.21,.21,.62)]
ce=np.array(ce)
nm=24; ma=np.array([(np.cos(t),np.sin(t)) for t in (np.arange(nm)+.5)/nm*2*np.pi])
nu,nv=760,260
u=np.linspace(0,2*np.pi,nu,endpoint=False); v=np.linspace(0,1,nv)      # v:0 rim → 1 top
U,Vv=np.meshgrid(u,v,indexing='ij'); el=Vv*np.pi/2
cr=np.cos(el)**.86; X=np.cos(U)*cr; Z=np.sin(U)*cr; Y=np.sin(el)**.92
P=np.stack([X*A,Y*H,Z*B*(1-.05*np.cos(U)*cr)],-1)
# flat plate space: x, side arc
sx=X; sz=np.arctan2(Z,np.maximum(Y,1e-3)+.02)/(np.pi/2)*np.clip(1-.0*X,0,1)
Q=np.stack([sx,sz],-1).reshape(-1,2)
D=np.sqrt(((Q[:,None,0]-ce[None,:,0])*1.12)**2+((Q[:,None,1]-ce[None,:,1])*1.0)**2)-ce[None,:,2]*.25
o=np.sort(D,1); idx=np.argmin(D,1); edge=(o[:,1]-o[:,0]).reshape(nu,nv)
rim=(1-smooth(.17,.20,Vv))                                             # marginal plates
dm=np.abs((U/(2*np.pi)*nm)%1-.5)*2; edgem=(1-dm)*.28
eT=np.where(Vv<.185,np.minimum(edgem,np.abs(.185-Vv)*1.6),np.minimum(edge,np.abs(Vv-.185)*1.6))
ns=fbm(P*1.0,3.0); n9=fbm(P+5,11)
bul=smooth(0,.30,eT); groove=np.exp(-(eT/.017)**2)
rings=np.sin((eT+.030*ns+.010*n9)*185)*smooth(.02,.05,eT)*(1-smooth(.20,.30,eT))
disp=.085*bul*np.where(Vv<.185,.45,1)-.030*groove+.0020*rings+.010*(fbm(P,9)-.47)
N=np.stack([X/A,Y/H*.9+1e-3,Z/B],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
P2=P+N*disp[...,None]
flare=np.exp(-(Vv/.10)**2); P2[...,0]+=np.cos(U)*flare*.07; P2[...,2]+=np.sin(U)*flare*.06; P2[...,1]-=0
P2[...,1]+=.010*flare*np.cos(nm*U)
horn=np.array([.60,.42,.15]); dark=np.array([.030,.020,.013]); amber=np.array([.36,.19,.055])
n2=fbm(P,5.5)
k=np.clip(1-smooth(.045,.125,eT+(n2-.47)*.24),0,1)                      # dark seams
ar=smooth(.20,.27,eT+(n2-.47)*.20)                                     # dark areola
k=np.clip(np.maximum(k,ar*.85)+.35*smooth(.52,.66,fbm(P+3,7.5)),0,1)[...,None]
col=(horn*(1-.55*ns[...,None])+amber*.55*ns[...,None])*(1-k)+dark*k
col*=(1-.45*groove[...,None])*(.92+.10*(rings[...,None]*.5+.5))
idg=np.arange(nu*nv).reshape(nu,nv); F=[]
a=idg; b=np.roll(idg,-1,0)
F=np.concatenate([np.stack([a[:,:-1],a[:,1:],b[:,:-1]],-1).reshape(-1,3),np.stack([b[:,:-1],a[:,1:],b[:,1:]],-1).reshape(-1,3)])
Vtx=P2.reshape(-1,3); Cc=col.reshape(-1,3)
# underside (plastron): rim → bowl
m=14; r=np.linspace(1,0,m)[1:]; ring=P2[:,0]; vv=[Vtx]; cc=[Cc]; base=len(Vtx); prev=idg[:,0]; ff=[F]
for j,q in enumerate(r):
    w=ring*np.array([q,1,q]); w[:,1]=-.17*(1-q**5)-.0
    vv.append(w); c=np.array([.42,.29,.11])*(.75+.3*fbm(w,6)[:,None]); c=np.where((np.abs(w[:,2:3])<.012)|(np.abs((w[:,0:1]*3)%1-.5)>.485),dark,c); cc.append(c)
    cur=np.arange(nu)+base; base+=nu; p1=np.roll(prev,-1); c1=np.roll(cur,-1)
    ff+= [np.stack([prev,p1,cur],-1),np.stack([p1,c1,cur],-1)]; prev=cur
Vtx=np.concatenate(vv); F=np.concatenate(ff); Cc=np.concatenate(cc)
# orientation check
ctr=np.array([0,.2,0]); f=F[:200]; nn=np.cross(Vtx[f[:,1]]-Vtx[f[:,0]],Vtx[f[:,2]]-Vtx[f[:,0]]); 
if (nn*(Vtx[f[:,0]]-ctr)).sum()<0: F=F[:,::-1]
add('shell',Vtx,F,Cc)
# ---------- skin by SDF ----------
def cells(p,dens,seed):
    lo,hi=p.reshape(-1,3).min(0),p.reshape(-1,3).max(0); r=np.random.RandomState(seed); n=int(np.prod((hi-lo))*dens**3); c=lo+r.rand(n,3)*(hi-lo)
    d,_=cKDTree(c).query(p.reshape(-1,3),k=2); return (d[:,1]-d[:,0]).reshape(p.shape[:-1])*dens
def cap(p,a,b,r1,r2):
    a,b=np.array(a),np.array(b); pa=p-a; ba=b-a; h=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(r1+(r2-r1)*h)
def ell(p,c,r): q=(p-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); return (k-1)*min(r)
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)                                       # a minus b
def grid(lo,hi,n):
    ax=[np.arange(l,h,n) for l,h in zip(lo,hi)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1); return g,np.array(lo)
def mesh(f,lo,n):
    v,F,_,_=measure.marching_cubes(f,0,spacing=(n,)*3); return v+lo,F
skin=np.array([.25,.19,.105]); skd=np.array([.10,.08,.05]); lite=np.array([.52,.39,.18])
def skincol(v,cell,fine=1):
    n=fbm(v,7)[:,None]; c=skin*(.7+.6*n); c=c*(.45+.55*smooth(.02,.38,cell))[:,None]; c=c+(lite-c)*(.45*smooth(.45,.9,cell))[:,None]; return np.clip(c,0,1)
def fix(v,F):
    c=v.mean(0); nn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); return F[:,::-1] if (nn*(v[F[:,0]]-c)).sum()<0 else F
# head
n=.0085; g,lo=grid((.40,-.02,-.30),(1.62,.82,.30),n)
d=cap(g,(.5,.30,0),(1.12,.52,0),.215,.135)
skull=ell(g,(1.26,.565,0),(.225,.150,.160)); snout=ell(g,(1.415,.535,0),(.125,.105,.105)); jaw=ell(g,(1.31,.475,0),(.185,.080,.125))
h=su(su(skull,snout,.05),jaw,.03); d=su(d,h,.07)
for s in(-1,1):
    d=su(d,ell(g,(1.335,.640,s*.105),(.075,.032,.040)),.03)              # brow
    d=ss(d,ell(g,(1.345,.592,s*.158),(.056,.046,.045)),.012)             # eye socket
    d=ss(d,ell(g,(1.532,.560,s*.030),(.014,.011,.012)),.008)             # nostril
    d=su(d,ell(g,(1.15,.55,s*.128),(.05,.055,.02)),.02)                  # ear shield
mz=.505-.030*smooth(1.50,1.54,g[...,0])+.018*np.sin((g[...,0]-1.2)*9)     # mouth line
mm=np.abs(g[...,1]-mz)*smooth(1.17,1.20,g[...,0])+9*(g[...,0]<1.185); d=d+.012*np.exp(-(mm/.0085)**2)
near=np.abs(d)<.04; cs=np.zeros_like(d); cs[near]=cells(g[near],17,2)
face=smooth(1.40,1.5,g[...,0]); neck=1-smooth(.95,1.15,g[...,0]); 
wr=np.sin((g[...,0]*1.0+.25*g[...,1])*95+3*noise(g,6))*neck
d=d-.0075*(smooth(0,.5,cs)-.5)*(1-.9*face)*(near)-.0055*wr
v,F=mesh(d,lo,n); F=fix(v,F); cv=cells(v,17,2) if False else cKDTree
import scipy.ndimage as nd
smp=lambda f,v:nd.map_coordinates(f,((v-lo)/n).T,order=1)
cc=skincol(v,smp(cs,v)); fc=smp(face,v)[:,None]; beak=np.array([.30,.22,.12]); cc=cc*(1-fc)+beak*(.8+.5*fbm(v,14)[:,None])*fc
mc=np.exp(-(np.abs(v[:,1]-(.505-.030*smooth(1.50,1.54,v[:,0])+.018*np.sin((v[:,0]-1.2)*9)))/.010)**2)*smooth(1.17,1.20,v[:,0]); cc*=(1-.75*mc)[:,None]
add('head',v,F,cc,(.62,.32,0))
# legs
def leg(name,s,front):
    n=.0095
    if front:
        lo_,hi_=((.28,-.50,.18),(1.02,.42,1.02)); g,lo=grid(lo_,hi_,n)
        d=cap(g,(.50,.04,.34),(.68,-.06,.64),.16,.145); d=su(d,cap(g,(.68,-.06,.64),(.80,-.32,.72),.140,.125),.07); d=su(d,ell(g,(.815,-.375,.745),(.150,.075,.135)),.05); dens=11; foot=(.80,.745); m=5; pv=(.52,.02,.40)
    else:
        lo_,hi_=((-1.02,-.50,.14),(-.30,.42,.94)); g,lo=grid(lo_,hi_,n)
        d=cap(g,(-.56,.03,.36),(-.68,-.10,.54),.17,.155); d=su(d,cap(g,(-.68,-.10,.54),(-.68,-.34,.60),.150,.140),.07); d=su(d,ell(g,(-.665,-.39,.60),(.155,.065,.145)),.05); dens=15; foot=(-.665,.60); m=4; pv=(-.56,.02,.40)
    near=np.abs(d)<.05; cs=np.zeros_like(d); cs[near]=cells(g[near],dens,5+front)
    d=d-(.020 if front else .011)*(smooth(0,.6,cs)-.35)*near
    d=np.maximum(d,-(g[...,1]+.445))
    # claws
    cl=np.full_like(d,9.)
    for i in range(m):
        t=(i-(m-1)/2)*.052; a=(foot[0]+.10,-.395,foot[1]+t); cl=np.minimum(cl,cap(g,a,(foot[0]+.205,-.432,foot[1]+t*1.15),.026,.007))
    d2=np.minimum(d,cl); v,F=mesh(d2,lo,n); F=fix(v,F); sm=lambda f:nd.map_coordinates(f,((v-lo)/n).T,order=1)
    c=skincol(v,sm(cs)); isc=smooth(.006,-.004,sm(cl))[:,None]; c=c*(1-isc)+np.array([.10,.075,.05])*isc
    if s<0: v=v*np.array([1,1,-1]); F=F[:,::-1]; pv=(pv[0],pv[1],-pv[2])
    add(name,v,F,c,pv)
for s,t in((1,'L'),(-1,'R')): leg('F'+t,s,True); leg('B'+t,s,False)
g,lo=grid((-1.32,-.12,-.16),(-.72,.22,.16),.012); d=cap(g,(-.80,.10,0),(-1.18,-.02,0),.095,.022); near=np.abs(d)<.05; cs=np.zeros_like(d); cs[near]=cells(g[near],20,9); d-=.007*smooth(0,.5,cs)*near
v,F=mesh(d,lo,.012); F=fix(v,F); add('tail',v,F,skincol(v,nd.map_coordinates(cs,((v-lo)/.012).T,order=1)),(-.80,.10,0))
open('www/tortoise.bin','wb').write(blob); json.dump(parts,open('www/tortoise.json','w')); print(len(blob)/1e6,'MB')
