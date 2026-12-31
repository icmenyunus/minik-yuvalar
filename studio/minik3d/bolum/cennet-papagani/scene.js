// Minik Yuvalar · Cennet papağanı
import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,V,C,M,Ph,mesh,box,inst,lathe,canvas,txt,setP,points,noao,woodMat,kit} from './kit.js';
import {cennet} from './hayvan.js';
const tup=(p,r,m,n=50,q=10)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(a=>V(...a))),n,r,q),m);
const PI=Math.PI,ON=-PI/2,S0=.75,YB=1.1,TY=YB+.9+.075,HY=YB+1.65+.06;
export async function build(W,H,EV){
  const k=await kit(W,H,EV),{w,at,look,mx,grade,use,show,pop}=k,O=k.oda(),S=O.S,A=await cennet(0),B=await cennet(1);S.add(A,B);
  const a=A.userData,b=B.userData,G=(p,...c)=>{const g=new THREE.Group();if(c.length)g.add(...c);p.add(g);return g};
  // ---------- malzeme ----------
  const tel=(c=[.80,.80,.82])=>M({color:C(...c),metalness:1,roughness:.3,normalMap:ntex(64,64,(u,v)=>noise(u*30,v*30),.6)}),
    pl=(c,ro=.4)=>Ph({color:C(...c),roughness:ro,clearcoat:.5,normalMap:ntex(128,128,(u,v)=>fbm(u*30,v*30,3),.7)}),
    kumas=(c,rep=3)=>Ph({color:C(...c),roughness:.95,sheen:.8,sheenColor:C(c[0]*1.4,c[1]*1.4,c[2]*1.4),side:2,normalMap:ntex(256,256,(u,v)=>noise(u*90,v*90)+.5*noise(u*30,v*30),2,{repeat:[rep,rep]})}),
    ahsap=woodMat([.30,.17,.08],[.50,.31,.16],[1,1],.5),kabuk=M({color:C(.34,.21,.11),roughness:.9,normalMap:ntex(512,256,(u,v)=>fbm(u*30,v*12,4)+.5*Math.pow(Math.abs(Math.sin(u*40+3*fbm(u*6,v*3,2))),14),3)});
  const dal=(p,r,s=1)=>{const c=new THREE.CatmullRomCurve3(p.map(q=>V(...q))),g=new THREE.TubeGeometry(c,90,r,16),at_=g.attributes.position,q=new THREE.Vector3();for(let i=0;i<at_.count;i++){c.getPointAt(Math.floor(i/17)/90,q);const f=.92+.18*fbm(at_.getX(i)*4+s,at_.getY(i)*4+at_.getZ(i)*5,3);at_.setXYZ(i,q.x+(at_.getX(i)-q.x)*f,q.y+(at_.getY(i)-q.y)*f,q.z+(at_.getZ(i)-q.z)*f)}g.computeVertexNormals();const m=mesh(g,kabuk),gr=G(new THREE.Group(),m);for(const e of[0,1]){const u=mesh(new THREE.SphereGeometry(r*.98,14,10),kabuk);u.position.copy(c.getPoint(e));gr.add(u)}return gr};
  // ---------- sehpa ----------
  const sehpa=(p,wd,dp)=>{const g=G(p,box(wd,.16,dp,ahsap,[0,YB-.42,0]),box(wd-.3,.18,dp-.3,ahsap,[0,YB-.58,0]));for(const x of[-1,1])for(const z of[-1,1])g.add(mesh(new THREE.CylinderGeometry(.09,.06,YB-.38,16),ahsap,[x*(wd/2-.2),(YB-.38)/2-.12,z*(dp/2-.2)]));return g};
  // ---------- kafes: taban y=YB, ön ortası açık ----------
  function kafes(p,w0,h,d,o={}){const g=G(p),m=tel(o.renk),n=Math.round(w0/.23),nd=Math.round(d/.25),r=.014,Bx=[],kapi=o.kapi||0;
    for(let i=0;i<=n;i++){const x=-w0/2+i*w0/n;Bx.push([x,-d/2]);if(Math.abs(x)>kapi/2)Bx.push([x,d/2])}for(let i=1;i<nd;i++){const z=-d/2+i*d/nd;Bx.push([-w0/2,z],[w0/2,z])}
    g.add(inst(new THREE.CylinderGeometry(r,r,1,8),m,Bx.length,(q,i)=>{q.position.set(Bx[i][0],h/2,Bx[i][1]);q.scale.set(1,h,1)}));
    for(let i=0;i<=n;i++){const x=-w0/2+i*w0/n;g.add(tup([[x,h,-d/2],[x,h+.22,-d*.3],[x,h+.3,0],[x,h+.22,d*.3],[x,h,d/2]],r,m,16,6))}
    for(const y of[.45,h]){g.add(box(w0,.045,.045,m,[0,y,-d/2]));for(const x of[-w0/2,w0/2])g.add(box(.045,.045,d,m,[x,y,0]))}g.add(box(w0,.05,.05,m,[0,h,d/2]),box(w0,.04,.04,m,[0,h+.3,0]));
    for(const x of[-w0/2,w0/2,...(kapi?[-kapi/2,kapi/2]:[])])g.add(box(.05,h,.05,m,[x,h/2,d/2]));
    g.add(box(w0+.14,.28,d+.14,pl(o.taban||[.10,.22,.25]),[0,-.14,0]));const kg=mesh(new THREE.PlaneGeometry(w0,d,2,2),M({color:C(.78,.72,.60),roughness:1,normalMap:ntex(256,256,(u,v)=>noise(u*60,v*60),3)}),[0,.008,0]);kg.rotation.x=-PI/2;g.add(kg);g.position.y=YB;return g}
  const tunek=(p,x0,x1,y,z=0)=>{const l=x1-x0,g=G(p,mesh(new THREE.CylinderGeometry(.06,.06,l,28).rotateZ(PI/2),pl([.10,.45,.75],.15),[(x0+x1)/2,y,z]));for(const x of[x0,x1])g.add(mesh(new THREE.CylinderGeometry(.1,.1,.06,20).rotateZ(PI/2),pl([.9,.9,.9]),[x,y,z]));return g};
  // yem kabı: ayak üstünde, ağzı y
  const kapG=(p,x,y,z,renk,R=.34)=>{const g=G(p,mesh(lathe([[0,0],[R*.7,0],[R,.22],[R*.9,.22],[R*.66,.05],[0,.05]],40),pl(renk,.2),[0,-.22,0]),mesh(new THREE.CylinderGeometry(.035,.05,y-.22,12),tel(),[0,-.22-(y-.22)/2,0]));g.position.set(x,y,z);return g};
  const yig=(g,geo,mat,n,sd,R,renk)=>{const r=rng(sd);g.add(inst(geo,mat,n,(o,i,c)=>{const an=r()*6.3,d=Math.sqrt(r())*R;o.position.set(Math.cos(an)*d,-.14+.13*(1-d/R*.7)*r()+.02,Math.sin(an)*d);o.rotation.set(r()*3,r()*3,r()*3);o.scale.setScalar(.8+.4*r());c.setRGB(...renk(i,r));return 1}))};
  const tohum=new THREE.SphereGeometry(.04,8,6).scale(1.4,.7,.9),tohR=(i,r)=>[[.75,.55,.18],[.16,.12,.08],[.85,.75,.45],[.45,.28,.10]][i%4];
  // ---------- YANLIŞ: dar kafes ----------
  const DAR=new THREE.Group();S.add(DAR);sehpa(DAR,3.0,2.2);const K0=kafes(DAR,2.1,2.75,1.6,{kapi:1.6,renk:[.55,.55,.58],taban:[.20,.20,.23]});tunek(K0,-1.05,1.05,.9);
  {const ay=G(K0,mesh(new THREE.CircleGeometry(.33,48),M({color:C(.75,.85,.92),metalness:1,roughness:.04})),mesh(new THREE.TorusGeometry(.35,.055,14,48),pl([.92,.20,.40],.2)),mesh(new THREE.CylinderGeometry(.015,.015,.85,8),tel(),[0,.75,0]));ay.position.set(.66,1.72,-.35);ay.rotation.y=-.45;
    for(const[x,y,l]of[[-.08,.06,.28],[.07,-.02,.17]]){const s=new THREE.Mesh(new THREE.PlaneGeometry(.035,l),new THREE.MeshBasicMaterial({color:C(1.4,1.5,1.6),transparent:true,opacity:.7}));s.position.set(x,y,.01);s.rotation.z=-.7;ay.add(noao(s))}
    const kp=kapG(K0,.66,.82,.55,[.75,.75,.72],.33);yig(kp,tohum,M({roughness:.7}),190,5,.29,tohR)}
  // ---------- iki ayrı kafes ----------
  const IKI=new THREE.Group();S.add(IKI);sehpa(IKI,5.2,2.2);const ik=[-1.2,1.2].map((x,i)=>{const g=G(IKI),c=kafes(g,1.95,2.75,1.6,{kapi:1.5});tunek(c,-.97,.97,.9);const kp=kapG(c,i?.55:-.55,.5,.55,[.92,.92,.90],.27);yig(kp,tohum,M({roughness:.7}),90,6+i,.22,tohR);g.position.x=x;return g});
  // ---------- geniş kafes ----------
  const GE=new THREE.Group();S.add(GE);sehpa(GE,5.8,2.7);const K=kafes(GE,5.1,3.45,2.1,{kapi:4.2});
  const PT=tunek(K,-2.55,2.55,.9);
  const DL=[dal([[-2.55,.62,-.1],[-1.6,.9,0],[-.6,.9,.02],[.6,.9,0],[1.6,.9,0],[2.55,1.15,-.2]],.08,2),dal([[-2.55,2.15,-.6],[-1.6,2.0,-.65],[-.6,2.3,-.7],[.4,2.7,-.8]],.055,7),dal([[2.55,.3,-.8],[1.9,.9,-.75],[2.1,1.8,-.8],[1.6,2.5,-.9]],.11,12),dal([[-2.5,1.3,.1],[-2.1,1.6,-.3],[-1.9,2.1,-.65]],.035,17)].map(d=>{K.add(d);return d});
  const lg=new THREE.PlaneGeometry(.2,.4,4,8),la=lg.attributes.position;for(let i=0;i<la.count;i++){const y=la.getY(i)/.4+.5,x=la.getX(i);la.setXYZ(i,x*Math.pow(Math.sin(PI*clamp(.06+y*.92)),.8),y*.4,.12*y*y-Math.abs(x)*.4)}lg.computeVertexNormals();
  const LP=[[-1.6,2.02,-.65],[-.6,2.3,-.7],[.4,2.7,-.8],[2.1,1.8,-.8],[1.6,2.5,-.9],[-1.9,2.1,-.65]],r0=rng(4),yap=inst(lg,Ph({color:C(.2,.42,.09),roughness:.5,side:2}),LP.length*6,(o,i,c)=>{const p=LP[Math.floor(i/6)],an=i*2.4;o.position.set(p[0]+.07*Math.cos(an),p[1],p[2]+.07*Math.sin(an));o.rotation.set(0,an,0);o.rotateX(.8+.8*r0());o.scale.setScalar(.7+.5*r0());c.setHSL(.27+.05*r0(),.4,.5+.35*r0());return 1});K.add(yap);
  // kemirme oyuncakları
  const oyuncak=(x,y,z,n,sd)=>{const g=G(K),L=3.55-y;g.add(tup([[0,L,0],[.015,L*.5,0],[0,0,0]],.02,M({color:C(.72,.56,.33),roughness:1,normalMap:ntex(64,256,(u,v)=>Math.sin((u*3+v*40)*6.28),2)}),16,8));const cl=[[.85,.16,.10],[.98,.68,.05],[.10,.45,.75],[.75,.52,.28],[.55,.20,.60]];for(let i=0;i<n;i++){const m=pl(cl[(i+sd)%5],.6),q=i%2?mesh(new THREE.CylinderGeometry(.13,.13,.15,26).rotateX(PI/2),m):box(.23,.17,.23,m);q.position.y=.1+i*.21;q.rotation.y=i*.6;g.add(q)}g.position.set(x,y,z);return g};
  const oy=[oyuncak(-.3,YB*0+1.6,.12,4,0),oyuncak(-2.05,1.7,.45,5,2),oyuncak(.35,2.15,-.55,3,4)];
  const pel=kapG(K,-.5,1.0,.82,[.93,.93,.90]),bib=kapG(K,.5,1.0,.82,[.93,.93,.90]);
  yig(pel,new THREE.CapsuleGeometry(.032,.045,6,10),M({roughness:.85}),110,8,.30,(i,r)=>[[.55,.30,.07],[.62,.42,.10],[.30,.36,.08],[.60,.20,.08]][i%4]);
  yig(bib,new THREE.BoxGeometry(.13,.07,.09,3,2,2),Ph({roughness:.3,clearcoat:.6}),48,9,.27,(i)=>[[.80,.02,.01],[.95,.55,.01],[.12,.48,.03],[.80,.02,.01]][i%4]);
  // sığ banyo kabı
  const BN=G(K,mesh(lathe([[0,0],[.55,0],[.70,.19],[.63,.19],[.52,.05],[0,.05]],56),pl([.10,.55,.62],.18)));BN.position.set(-1.72,0,.62);/* yıkanma sahnesinde büyür */
  const su=noao(mesh(new THREE.CircleGeometry(.59,56).rotateX(-PI/2),Ph({color:C(.14,.58,.92),roughness:.04,transparent:true,opacity:.72,clearcoat:1,normalMap:ntex(256,256,(u,v)=>fbm(u*14,v*14,3),.8)}),[0,.135,0],0));BN.add(su);
  const dalga=[0,1,2].map(()=>{const m=noao(new THREE.Mesh(new THREE.TorusGeometry(1,.018,8,72).rotateX(PI/2),new THREE.MeshBasicMaterial({color:C(1.3,1.55,1.7),transparent:true,opacity:.7,depthWrite:false})));m.position.y=.145;BN.add(m);return m});
  const DR=(()=>{const r=rng(31);return Array.from({length:70},(_,j)=>({an:(j%2?0:PI)+(r()-.5)*2.3,v:.45+.6*r(),h:.3+.85*r(),f:r(),s:.5+1.5*r()*r(),hz:1.5+.9*r()}))})();
  const dam=noao(inst(new THREE.SphereGeometry(.036,10,8),Ph({color:C(.25,.65,1),roughness:.05,transparent:true,opacity:.92,clearcoat:1,emissive:C(.10,.32,.55)}),70,o=>o.scale.setScalar(.001)));dam.frustumCulled=false;K.add(dam);
  // uyku yuvası
  const YU=G(K),NR=.74,yon=V(-.62,.02,.78).normalize();{const ku=kumas([.55,.14,.42],3),ic=kumas([.10,.04,.09],3);ic.side=THREE.BackSide;const q=new THREE.Quaternion().setFromUnitVectors(V(0,1,0),yon);
    for(const[r,m]of[[NR,ku],[NR*.93,ic]]){const s=mesh(new THREE.SphereGeometry(r,56,40,0,2*PI,.95,PI-.95),m);s.quaternion.copy(q);YU.add(s)}
    const ag=mesh(new THREE.TorusGeometry(NR*Math.sin(.95)*.98,.075,16,56).rotateX(PI/2),kumas([.95,.72,.30],1));ag.quaternion.copy(q);ag.position.copy(yon).multiplyScalar(NR*Math.cos(.95));YU.add(ag);
    for(const s of[-1,1])YU.add(tup([[s*.35,NR*.82,0],[s*.45,1.15,0]],.022,M({color:C(.9,.8,.6),roughness:1}),4,8));}
  const kg=new THREE.PlaneGeometry(.055,.8,1,14),ka=kg.attributes.position;for(let i=0;i<ka.count;i++)ka.setZ(i,.07*Math.sin(ka.getY(i)*11));kg.computeVertexNormals();
  const kagit=M({color:C(.93,.91,.84),roughness:.9,side:2,normalMap:ntex(128,128,(u,v)=>noise(u*40,v*40),1.5)});
  const KG=G(K);{const r=rng(12);for(let i=0;i<8;i++){const m=mesh(kg,kagit);m.position.set(-.7+i*.085,-.6-.08*r(),.66+r()*.1);m.rotation.set(.3*r(),0,(r()-.5)*1.3);m.scale.set(.9,.45+.2*r(),1);KG.add(m)}}
  const ag=G(b.P.head);{for(let i=0;i<3;i++){const m=mesh(kg,kagit,[.72+.02*i,-.12,(i-1)*.09]);m.rotation.set((i-1)*.5,.3*i,.15*(i-1));m.scale.set(1,.85,1);ag.add(m)}}
  // yüksek tünek
  const YT=G(K,dal([[.0,1.65,-.15],[.9,1.65,-.12],[1.8,1.65,-.15],[2.55,1.68,-.2]],.062,23));
  // ---------- salon ----------
  const SA=G(S);{const ku=kumas([.08,.28,.32],2),yu=(x,y,z,p,m=ku)=>{const g=new THREE.BoxGeometry(x,y,z,14,10,14),q=g.attributes.position;for(let i=0;i<q.count;i++){const u=q.getX(i)/(x/2),v=q.getY(i)/(y/2),s=q.getZ(i)/(z/2),f=1-.10*(u*u*v*v+v*v*s*s+u*u*s*s);q.setXYZ(i,q.getX(i)*f,q.getY(i)*f,q.getZ(i)*f)}g.computeVertexNormals();return mesh(g,m,p)};
    const kt=G(SA,yu(4.6,.9,2,[0,.65,0]),yu(4.6,1.9,.6,[0,1.45,-.85]),yu(.6,1.3,2,[-2.3,1,0]),yu(.6,1.3,2,[2.3,1,0]),yu(1.9,.45,1.6,[-1,1.25,.12]),yu(1.9,.45,1.6,[1,1.25,.12]),yu(.95,.95,.35,[-1.3,1.95,0],kumas([.85,.45,.08],1)));kt.position.set(-4.3,0,-4.0);kt.rotation.y=.42;
    const wd=woodMat([.34,.20,.11],[.52,.34,.19],[1,1],.5),kl=G(SA,box(3,6.6,.12,wd,[0,3.2,-.45]));for(const x of[-1.5,1.5])kl.add(box(.14,6.6,1,wd,[x,3.2,0]));for(let y=0;y<6;y++)kl.add(box(3,.12,1,wd,[0,y*1.28,0]));const q=rng(14);kl.add(inst(new THREE.BoxGeometry(1,1,1),M({roughness:.75,normalMap:ntex(64,64,(u,v)=>noise(u*30,v*30),1)}),75,(o,i,c)=>{const s=Math.floor(i/15),h=.72+.36*q();o.position.set(-1.32+(i%15)*.185,s*1.28+.07+h/2,.05+q()*.1);o.scale.set(.15,h,.72);o.rotation.z=q()<.12?.14:0;c.setHSL(q(),.45,.28+.25*q());return 1}));kl.position.set(3.0,0,-6.2);
    const ha=mesh(new THREE.CircleGeometry(4.2,72),M({map:tex(256,256,(u,v)=>{const d=Math.hypot(u-.5,v-.5)*2,s=(d>.80&&d<.90)||(d>.60&&d<.64),n=.85+.3*noise(u*120,v*120);return s?[.62*n,.24*n,.13*n]:[.80*n,.70*n,.54*n]},{srgb:1}),roughness:1,normalMap:ntex(256,256,(u,v)=>noise(u*150,v*150),2)}),[0,-.10,.6]);ha.rotation.x=-PI/2;SA.add(ha)}
  // ---------- el (yalnız el/kol) ----------
  const el=(ten,kol)=>{const g=G(S),te=Ph({color:C(...ten),roughness:.5,sheen:.3,normalMap:ntex(128,128,(u,v)=>fbm(u*30,v*30,3),.5)}),kz=kumas(kol,2),cp=(p,q,r)=>{const P=V(...p),Q=V(...q),m=mesh(new THREE.CapsuleGeometry(r,P.distanceTo(Q),8,18),te);m.position.copy(P).lerp(Q,.5);m.quaternion.setFromUnitVectors(V(0,1,0),Q.sub(P).normalize());return m};
    const av=mesh(new THREE.SphereGeometry(.26,32,24),te);av.scale.set(1.15,.55,1);g.add(av);for(let i=0;i<4;i++){const z=-.18+i*.12,u=.05*(1.5-Math.abs(i-1.5));g.add(cp([-.2,.02,z],[-.43-u,-.02,z],.062),cp([-.43-u,-.02,z],[-.58-u,-.09,z],.053))}g.add(cp([0,-.02,.2],[-.26,-.12,.3],.068),cp([.2,0,0],[.65,0,0],.17));const ko=mesh(new THREE.CylinderGeometry(.25,.38,3,36),kz,[1.95,0,0]);ko.rotation.z=PI/2;g.add(ko);const mn=mesh(new THREE.TorusGeometry(.245,.05,14,36).rotateY(PI/2),kz,[.55,0,0]);g.add(mn);return g};
  const EV1=el([.25,.55,.75],[.82,.85,.86]),EV2=el([.72,.45,.30],[.85,.34,.10]);
  // ---------- veteriner köşesi ----------
  const VT=G(S);{VT.add(mesh(new THREE.PlaneGeometry(14,11),M({map:tex(512,512,(u,v)=>{const g=(u*14)%1<.035||(v*11)%1<.035,n=.94+.1*noise(u*40,v*40);return g?[.86,.88,.86]:[.52*n,.74*n,.69*n]},{srgb:1}),roughness:.45}),[0,4.5,-2.6]));
    VT.add(box(7,.2,2.8,tel([.75,.78,.8]),[0,YB-.3,0]),box(6.4,1.3,2.3,pl([.80,.82,.83]),[0,.45,-.1]));
    const po=canvas(600,200,(x,p,q)=>{x.fillStyle='#fff';x.fillRect(0,0,p,q);x.fillStyle='#2FA36B';x.fillRect(62,35,46,130);x.fillRect(20,77,130,46);txt(x,'VETERİNER',70,375,104,'#22303A',400)});const pm=mesh(new THREE.PlaneGeometry(1.74,.58),M({map:po,roughness:.6}),[-.5,4.36,-2.55]);VT.add(pm);
    const r=rng(21);for(let i=0;i<7;i++){const x=.7+i*.34;VT.add(mesh(lathe([[0,0],[.12,0],[.13,.3],[.06,.38],[.06,.45],[0,.45]],24),pl([[.75,.25,.2],[.9,.9,.85],[.2,.4,.7]][i%3],.15),[x,4.0,-2.3]))}VT.add(box(2.7,.09,.5,ahsap,[1.72,3.95,-2.35]));
    // taşıma kutusu
    const t=G(VT),pm2=pl([.95,.55,.10],.35),m=tel();t.add(box(2.1,.4,1.5,pm2,[0,.2,0]),box(2.1,1.85,.12,pm2,[0,1.3,-.69]),box(2.18,.2,1.58,pm2,[0,2.32,0]));for(const s of[-1,1])for(const z of[-.68,.68])t.add(box(.12,1.85,.12,pm2,[s*.99,1.3,z]));
    for(const s of[-1,1])for(let i=1;i<6;i++)t.add(mesh(new THREE.CylinderGeometry(.018,.018,1.85,8),m,[s*1.0,1.3,-.68+i*.227]));for(const x of[-.82,.82])t.add(mesh(new THREE.CylinderGeometry(.018,.018,1.85,8),m,[x,1.3,.7]));
    t.add(tup([[-.5,2.4,0],[-.35,2.72,0],[0,2.8,0],[.35,2.72,0],[.5,2.4,0]],.07,pl([.12,.12,.14]),30,12),dal([[-1,.55,0],[0,.55,0],[1,.55,0]],.055,31));t.position.y=YB-.2}
  const ST=G(VT);ST.scale.setScalar(1.45);ST.add(mesh(new THREE.CylinderGeometry(.14,.14,.09,32).rotateX(PI/2),tel()),mesh(new THREE.CircleGeometry(.105,32),pl([.8,.8,.82]),[0,0,.05]),tup([[.05,0,0],[.5,.05,.05],[.8,-.45,.1],[1.4,-.35,.1],[2.0,.5,0],[3,.9,0]],.035,pl([.05,.07,.10],.3),60,10));
  // ---------- efektler ----------
  const kalp=new THREE.Shape();kalp.moveTo(0,-.5);kalp.bezierCurveTo(-.9,.1,-.5,.75,0,.32);kalp.bezierCurveTo(.5,.75,.9,.1,0,-.5);const hk=inst(new THREE.ExtrudeGeometry(kalp,{depth:.18,bevelSize:.08,bevelThickness:.08,bevelSegments:4}),Ph({color:C(.9,.07,.12),roughness:.25,clearcoat:1,emissive:C(.25,0,.02)}),9,o=>o.scale.setScalar(.001));hk.frustumCulled=false;noao(hk);S.add(hk);
  const hal=[0,1,2].map(()=>{const m=noao(new THREE.Mesh(new THREE.TorusGeometry(1,.03,10,60),new THREE.MeshBasicMaterial({color:C(2.2,.6,.25),transparent:true,opacity:.7,depthWrite:false})));S.add(m);return m});
  const kir=inst(new THREE.BoxGeometry(.05,.025,.035),M({roughness:.9}),30,(o,i,c)=>{c.setHSL([.09,.11,.02,.13][i%4],.65,.45);return 1});kir.frustumCulled=false;S.add(kir);const oo=new THREE.Object3D();
  const kirinti=(t,p)=>{kir.visible=true;for(let i=0;i<30;i++){const c=(t*1.4+i*.618)%1,an=i*2.4;oo.position.set(p.x+Math.cos(an)*.45*c,p.y+.3*c-1.3*c*c,p.z+Math.sin(an)*.3*c);oo.rotation.set(c*8+i,c*6,0);oo.scale.setScalar(.6+.6*((i*.37)%1));oo.updateMatrix();kir.setMatrixAt(i,oo.matrix)}kir.instanceMatrix.needsUpdate=true};
  const kalpler=(t,p,g,R=1)=>{hk.visible=g>.01;for(let i=0;i<9;i++){const c=(t*.5+i*.37)%1;oo.position.set(p.x+R*Math.sin(i*2.1+c*2),p.y+1.2*c,p.z+.2*Math.cos(i*3));oo.rotation.set(0,.4*Math.sin(t*3+i),0);oo.scale.setScalar(Math.max(.001,g*.24*Math.sin(PI*c)*(.7+.5*((i*.61)%1))));oo.updateMatrix();hk.setMatrixAt(i,oo.matrix)}hk.instanceMatrix.needsUpdate=true};
  const halka=(t,p,g,s=1)=>hal.forEach((h,j)=>{const z=(t*1.6+j/3)%1;h.visible=g>.3;h.position.set(p.x,p.y,p.z+.5*z);h.scale.setScalar(s*(.25+1.0*z));h.material.opacity=.7*(1-z)*g});
  const hop=(p,q,u,h)=>[lerp(p[0],q[0],ease(u)),lerp(p[1],q[1],ease(u))+h*Math.sin(PI*clamp(u)),lerp(p[2],q[2],ease(u))];
  const P=(o,p,x={})=>o.poz({s:S0,x:p[0],y:p[1],z:p[2],...x});
  const cam=(p0,l0,p1,l1,q,off=.05,f=30)=>look(mx(p0,p1,ease(q)),mx(l0,l1,ease(q)),f,off);
  function draw(t){
    use(S);const[i,u,q]=at(t);for(const o of[DAR,IKI,GE,VT,EV1,EV2,YU,KG,ag,YT,kir,hk,...hal,...dalga,dam])o.visible=false;A.visible=B.visible=true;O.night(0);SA.visible=true;
    const gun=()=>grade([.004,.004,.003],[1.03,1.0,.97],1.08,1.07,.28,1.14),soluk=()=>{O.night(.3);grade([.006,.006,.012],[.97,.99,1.04],.9,1.08,.40,1.16)};
    if(i<2){DAR.visible=true;B.visible=false;soluk();
      if(i===0){const g=sm(1.2,1.5,t),c=Math.sin(t*15),s=sm(.9,1.6,t)*(1-sm(1.8,2.1,t));P(a,[-.12,TY,0],{yaw:ON+.28+.75*s,hp:.05+.05*c*(1-s),hy:.08*Math.sin(t*4),gag:(1-s)*(.55+.4*c),kab:.3*(1-s),lid:.12,t,hr:-.1*s});
        halka(t,V(-.6,TY+1.45,.1),1-sm(.7,1.0,t),.22);
        cam([.35,TY+1.2,5.6],[0,TY+.82,0],[.5,TY+1.35,7.9],[.08,TY+.72,0],t/2.4)}
      else{const c=Math.sin(t*22),ci=sm(w(1,'bağır')-.5,w(1,'bağır')-.2,t),sa=Math.sin(u*3.5)*(1-ci);P(a,[.3*sa,TY,0],{yaw:ON+.3*sa+.25*ci,hy:-.6*sa,hp:.3*(1-ci)-.35*ci+.04*c*ci,gag:ci*(.8+.2*c),kan:ci*(.55+.15*Math.sin(t*9)),cir:t*24,kab:.3+.3*ci,lid:lerp(.3,.04,ci),t});
        halka(t,V(-.75,TY+1.4,.3),ci,.45);cam([-.8,TY+1.7,11.2],[0,TY+.7,0],[.2,TY+1.2,8.6],[0,TY+.8,0],q)}}
    else if(i===2||i===3){VT.visible=true;SA.visible=false;A.visible=false;grade([.006,.008,.008],[1,1.01,1.0],1.06,1.05,.24,1.02);
      const e=w(3,'veterinere')-.15,g=sm(e,e+.55,t),y=YB-.2+.605;P(b,[-.12,y,.05],{yaw:ON+.45,hy:.15*Math.sin(t*2.6)-.3*g,hp:.06+.05*Math.sin(t*5)*(1-g),lid:lerp(.32,.08,g),kab:.3*(1-g),t});
      const px=lerp(3.6,.34,g),py=y+.58;ST.position.set(px,py,.62);EV1.visible=true;EV1.position.set(px+.55,py+.02,.66);EV1.rotation.set(.1,0,-.05);
      cam([1.5,YB+2.2,9.6],[0,YB+1.35,0],[.5,YB+1.6,7.2],[.05,YB+1.25,0],q,.04)}
    else if(i===4){IKI.visible=true;gun();const e=w(4,'kafesleri')-.1,g=ease((t-e)/.8),x=lerp(3.6,1.2,g);ik[0].position.x=-1.2;ik[1].position.x=x;const on=sm(e+.7,e+1.0,t),ang=1-on;
      P(a,[-1.2+.2*on,TY,0],{yaw:lerp(ON+.3,-.45,on),gag:.5*ang*(1+Math.sin(t*14))/2+.1*on*Math.max(0,Math.sin(t*9)),hp:.1*Math.sin(t*4),hr:.18*on*Math.sin(t*2.5),kab:.35*ang,lid:.08,t});
      P(b,[x-.2*on,TY,0],{yaw:lerp(ON-.3,-PI+.45,on),hp:.12*Math.sin(t*5+1),hr:-.18*on*Math.sin(t*2.5),lid:.08,t});
      cam([-2.0,TY+1.5,10.4],[-1.0,TY+.55,0],[0,TY+1.7,16.0],[0,TY+.5,0],(t-9.7)/1.3,.04)}
    else if(i===5&&t<w(5,'geniş')-.1){IKI.visible=true;gun();ik[0].position.x=-1.2;ik[1].position.x=1.2;const c=sm(w(5,'uçmayı')-.1,w(5,'uçmayı')+.2,t);
      P(a,[-1.2,TY+.05*Math.abs(Math.sin(t*9))*c,0],{yaw:ON+.4,kan:.4*c,cir:t*22,lid:.1,t,hp:-.15});P(b,[1.2,TY+.05*Math.abs(Math.sin(t*9+1.5))*c,0],{yaw:ON-.4,kan:.4*c,cir:t*22+1.5,lid:.1,t,hp:-.15});
      cam([1.2,TY+1.4,16.4],[0,TY+.55,0],[.6,TY+1.4,15.4],[0,TY+.55,0],q,.04)}
    else{GE.visible=true;gun();
      const tD=w(6,'doğal')-.05,dk=i>6||(i===6&&t>=tD);PT.visible=!dk;DL.forEach((d,j)=>{const g=i>6?1:pop(t,tD+j*.13,.4);d.visible=g>.01;d.position.y=(1-Math.min(1,g))*-.5;d.scale.setScalar(1)});yap.visible=i>6||(i===6&&t>tD+.55);
      oy[0].position.z=i===6?.12:-.5;oy[2].position.x=i>=12?-.5:.35;
      oy.forEach((o,j)=>{const y0=[1.6,1.7,2.15][j],y=i>6?[2.4,2.15,2.65][j]:y0;o.position.y=y;o.children[0].scale.y=(3.55-y)/(3.55-y0)});
      oy.forEach((o,j)=>{const g=i>6?1:i<6?0:pop(t,tD+.35+j*.14);show(o,g);o.rotation.z=(i===6&&j===0?.09*Math.sin(t*9)*sm(tD+.8,tD+1.1,t):.025*Math.sin(t*1.7+j))});
      const zip=k0=>i===7?.22*Math.sin(PI*clamp((t-w(7,k0))/.35)):0;show(pel,i>7?1:i<7?0:pop(t,w(7,'tohum'))+zip('pelet'));show(bib,i>7?1:i<7?0:pop(t,w(7,'tohum')+.2)+zip('biber'));
      for(const[o,x,xg]of[[pel,-.5,-1.45],[bib,.5,-.65]]){o.position.x=i===13?xg:x;o.position.z=i===13?-.55:.82}show(BN,i>8?1:i<8?0:pop(t,w(8,'yıkanmayı')+.05));
      const La=[-.95,TY,0],Ra=[.95,TY,0];
      if(i===5){const e=w(5,'geniş')-.1,g=pop(t,e,.4),fl=clamp((t-e-.15)/1.0),f=Math.sin(PI*fl);GE.scale.setScalar(lerp(.85,1,g));
        const pa=hop([-1.7,TY+.55,.2],La,fl,.55),pb=hop([1.7,TY+.55,.2],Ra,fl,.75);P(a,pa,{yaw:lerp(-.3,ON+.5,sm(.7,1,fl)),kan:.95*(1-sm(.85,1,fl)),cir:t*26,lid:.06,t,hp:-.1});P(b,pb,{yaw:lerp(-PI+.3,ON-.5,sm(.7,1,fl)),kan:.95*(1-sm(.85,1,fl)),cir:t*26+2,lid:.06,t,hp:-.1});
        cam([.6,TY+1.6,18.2],[0,TY+.45,0],[-.6,TY+1.4,16.6],[0,TY+.5,0],(t-e)/1.4,.04)}
      else{GE.scale.setScalar(1);
        if(i===6){const n=sm(tD+.6,tD+1.0,t),c=Math.sin(t*16)*n;
          P(a,[-1.02,TY,0],{yaw:lerp(ON+.5,-.22,n),hp:-.08+.14*c,gag:.25*n+.25*c,eg:-.08*n,lid:.12,t});
          P(b,[1.0,TY,0],{yaw:lerp(ON-.5,-PI+1.0,n),eg:-.45*n,hp:.45*n+.12*c,gag:.2*n+.2*c,lid:.1,t});
          if(n>.5){kirinti(t,V(-.38,TY+.8,.2))}
          cam([1.6,TY+1.6,14.0],[0,TY+.6,0],[-1.2,TY+1.4,11.6],[-.05,TY+.7,0],q,.05)}
        else if(i===7){const n=sm(w(7,'pelet')+.1,w(7,'pelet')+.45,t),m=sm(w(7,'biber')+.05,w(7,'biber')+.35,t),c=Math.sin(t*13);
          P(a,[-.9,TY,0],{yaw:lerp(-.22,ON+.45,sm(18.6,19.1,t)),eg:-.6*n,hp:n*(.4+.22*c),gag:n*.25*(1+c),lid:.1,t});
          P(b,[.9,TY,0],{yaw:lerp(ON-1.0,ON-.45,sm(18.6,19.1,t)),eg:-.6*m,hp:m*(.4-.22*c),gag:m*.25*(1-c),lid:.1,t});
          cam([.9,TY+2.7,13.0],[0,TY+.45,.3],[0,TY+2.1,10.8],[0,TY+.45,.4],q,.05)}
        else if(i===8){const e=w(8,'severler')-.1,g=clamp((t-e-.15)/.65),ic=sm(.9,1,g),c=Math.sin(t*19);
          const pa=hop([-1.05,TY,0],[-1.72,YB+.14,.62],g,.6);P(a,[pa[0],pa[1]-ic*.1+ic*.025*c,pa[2]],{yaw:lerp(ON+.3,ON+.6,g),kan:g<.95&&g>0?.8:ic*(.55+.25*c),cir:t*30,hp:.28*ic*(.6+.4*Math.sin(t*7)),hr:.25*ic*Math.sin(t*11),kab:.5*ic,by:.12*ic*c,lid:lerp(.1,.55,ic*(.5+.5*Math.sin(t*5))),eg:-.12*ic,t});
          P(b,Ra,{yaw:lerp(ON-.45,-PI+.5,sm(e,e+.5,t)),hp:.22,hr:.15*Math.sin(t*3),lid:.08,t});
          dam.visible=ic>.3;BN.scale.x*=1.2;BN.scale.z*=1.2;
          DR.forEach((d,j)=>{const c2=(t*d.hz+d.f)%1,R_=.38+d.v*c2,vx=Math.cos(d.an)*d.v,vz=Math.sin(d.an)*d.v*.7,vy=d.h*4*(1-2*c2);oo.position.set(-1.72+Math.cos(d.an)*R_,.16+d.h*4*c2*(1-c2),.62+Math.sin(d.an)*R_*.7);oo.quaternion.setFromUnitVectors(V(0,1,0),V(vx,vy,vz).normalize());const z=d.s*(1-.5*c2);oo.scale.set(z*.8,z*1.8,z*.8);oo.updateMatrix();dam.setMatrixAt(j,oo.matrix)});oo.quaternion.identity();dam.instanceMatrix.needsUpdate=true;
          dalga.forEach((m,j)=>{const z=(t*1.3+j/3)%1;m.visible=ic>.3;m.scale.setScalar(.2+.42*z);m.material.opacity=.8*(1-z)});
          cam([-.4,YB+2.9,12.2],[-.8,YB+1.05,.2],[-2.3,YB+3.1,8.2],[-1.5,YB+.8,.5],q,.05)}
        else if(i===9){grade([.006,.004,.0],[1.05,1.01,.95],1.16,1.07,.24,1.18);const c=Math.sin(t*10),j=Math.abs(Math.sin(t*6.5));
          P(a,[-.75,TY+.09*j,0],{yaw:-.75,kan:.25+.15*c,cir:t*16,hp:-.12+.14*c,gag:.25+.25*c,hr:.18*Math.sin(t*5),lid:.08,t});P(b,[.75,TY+.09*(1-j),0],{yaw:-PI+.75,hp:-.1-.14*c,gag:.2-.2*c,hr:-.18*Math.sin(t*5),lid:.08,t});
          kalpler(t,V(0,TY+1.25,.4),sm(w(9,'mutlu')-.2,w(9,'mutlu')+.2,t),.9);cam([-1.4,TY+1.5,13.0],[0,TY+.45,0],[1.0,TY+1.7,15.6],[0,TY+.45,0],q,.05)}
        else if(i===10||i===11){YU.visible=true;const e=w(10,'yumuşak')-.1,g=pop(t,e,.4);show(YU,g);const NC=[1.62,2.22,-.15];YU.position.set(...NC);
          const gir=clamp((t-w(10,'uyku')+.05)/.55),sav=sm(w(10,'yumurtlamayı')+.15,w(10,'yumurtlamayı')+.45,t),c=Math.sin(t*24);
          const agz=[YB*0+NC[0]+yon.x*.52,YB+NC[1]-.6,NC[2]+yon.z*.52],pb=hop(Ra,agz,gir,.5);
          P(b,[pb[0],pb[1],pb[2]],{yaw:lerp(ON-.5,-2.3,gir),kan:gir>0&&gir<1?.9:sav*(.28+.1*c),cir:t*26,gag:sav*(.75+.25*c),hp:sav*(.02+.05*c),eg:-.2*sav,kab:.7*sav,lid:lerp(.1,.3,sav),t});
          ag.visible=t>e&&t<w(10,'yumurtlamayı')+.15;KG.visible=gir>=1;KG.position.set(NC[0],NC[1]-.02,NC[2]);
          const yak=sm(w(10,'yumurtlamayı')-.25,w(10,'yumurtlamayı')+.35,t),geri=sm(w(10,'tetik')+.15,w(10,'tetik')+.5,t),ax=lerp(-.95,.02,yak)-.28*geri;
          P(a,[ax,TY+.1*Math.sin(PI*yak)*Math.abs(Math.sin(t*14)),0],{yaw:lerp(ON+.5,.05,sm(e,e+.3,t)),hp:-.3*yak+.1*geri,hy:.25,hr:.3*geri,eg:.18*geri,lid:.08,t});
          if(sav>.3){B.updateMatrixWorld(true);const m=b.agiz();halka(t,V(m.x-.3,m.y,m.z+.1),sav,.55)}
          cam([-.2,TY+1.9,15.0],[.3,TY+.9,0],[.1,TY+1.5,11.2],[.7,TY+.9,0],(t-26.6)/1.9,.05)}
        else if(i===12){const e=w(12,'çıkar')-.15,al=ease((t-e-.55)/.55),NC=[1.62,2.22,-.15];YU.visible=al<.99;show(YU,al<.99?1:0);const nx=NC[0]+1.0*al,ny=NC[1]-.45*al,nz=NC[2]+1.7*al;YU.position.set(nx,ny,nz);
          EV2.visible=t<e+1.15;const gl=ease((t-30.55)/.45);EV2.scale.setScalar(1.25);EV2.position.set(nx+.34+2.2*(1-gl),YB+ny-.64-1.2*(1-gl),nz+.88);EV2.rotation.set(0,0,-.6);
          const eT=w(12,'tünek')-.05,g=pop(t,eT,.35);show(YT,g);YT.position.y=(1-Math.min(1,g))*-.3;const hp_=clamp((t-w(12,'yeter')-.02)/.5);
          const pa=hop([-.75,TY,0],[.6,HY,-.13],hp_,.6),pb=hop([.6,TY,0],[1.65,HY,-.13],hp_,.45);
          P(a,pa,{yaw:lerp(-.3,ON+.45,hp_),hp:-.25*(1-hp_),kan:hp_>0&&hp_<1?.85:0,cir:t*26,lid:.08,t});P(b,pb,{yaw:lerp(-.15,ON-.45,hp_),hp:-.3*(1-hp_),kan:hp_>0&&hp_<1?.85:0,cir:t*26+2,lid:.08,t});
          const m=ease((t-eT+.2)/.55);look(mx([1.7,YB+3.0,12.2],[.5,TY+1.6,13.4],m),mx([1.75,YB+1.8,0],[.6,TY+.9,0],m),30,.05)}
        else if(i===13){YT.visible=true;YT.position.y=0;YT.scale.setScalar(1);O.night(.72);grade([.004,.006,.018],[1.0,.99,1.06],.95,1.06,.40,1.30);const s=sm(0,1.0,u),br=.02*Math.sin(t*2.4);
          P(a,[lerp(.6,.66,s),HY,-.13],{yaw:ON+.25,hr:-.16*s,bo:.12*s,hp:.14*s,kab:.3+br*3,lid:lerp(.5,1,sm(.2,.9,u)),t:1});P(b,[lerp(1.65,1.59,s),HY,-.13],{yaw:ON-.25,hr:.16*s,bo:.12*s,hp:.14*s,kab:.3-br*3,lid:lerp(.4,1,sm(.5,1.3,u)),t:1});
          cam([.9,HY+1.1,10.0],[1.1,HY+.6,-.1],[1.12,HY+.9,8.2],[1.12,HY+.65,-.1],q,.05)}
        else{YT.visible=true;YT.position.y=0;YT.scale.setScalar(1);grade([.006,.004,.0],[1.05,1.01,.95],1.14,1.06,.24,1.18);const c=Math.sin(t*9);
          P(a,[-.85,TY,0],{yaw:ON+.5,hp:-.08+.08*c*(u<2?1:0),gag:u<2?.2+.2*c:0,hr:.2*Math.sin(t*2),kan:.5*Math.max(0,Math.sin(t*2.2)),cir:t*18,lid:.07,t});P(b,[1.2,HY,-.13],{yaw:ON-.4,hr:-.2*Math.sin(t*1.8),hp:.1,lid:.07,t});
          kalpler(t,V(.1,TY+1.5,.3),sm(.2,.8,u)*.8,1.2);cam([1.2,TY+1.9,17.6],[0,TY+.55,0],[0,TY+2.3,20.6],[0,TY+.4,0],q,.05)}
      }
    }
    k.render();const R=(a.P.head.parent&&A.visible)?A:B,pts=[[.7,1.55,0],[.2,2.0,0],[-.5,0,.4],[-.5,0,-.4],[.2,2,.4],[0,-.1,.4]];R.updateMatrixWorld(true);return{box:k.boxOf(pts.map(p=>R.localToWorld(V(...p)))),an:null}}
  return{draw,canvas:k.R.domElement}}
