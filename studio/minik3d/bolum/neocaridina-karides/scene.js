// Minik Yuvalar · Neocaridina (kiraz) karides
import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,V,C,M,Ph,mesh,box,inst,lathe,canvas,txt,points,setP,noao,woodMat,kit} from './kit.js';
import {tank} from './akvaryum.js';
import {karides} from './hayvan.js';
const tup=(p,r,m,n=40,q=10)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(a=>V(...a))),n,r,q),m);
const cap=(a,b,r,m)=>{const A=V(...a),B=V(...b),x=mesh(new THREE.CapsuleGeometry(r,A.distanceTo(B),8,16),m);x.position.copy(A).lerp(B,.5);x.quaternion.setFromUnitVectors(V(0,1,0),B.clone().sub(A).normalize());return x};
export async function build(W,H,EV){
  const k=await kit(W,H,EV),{w,at,look,mx,grade,use,show,pop}=k,O=k.oda({gunes:[-5,8,7]}),S=O.S;
  // ---------- kış penceresi + kar ----------
  O.win.material.map=tex(256,320,(u,v)=>{const h=.20+.10*fbm(u*5,1,3),n=fbm(u*14,v*14,4);if(v<h){const q=.86+.2*n;return[.80*q,.84*q,.92*q]}const s=(v-h)/(1-h),agac=v<h+.22*fbm(u*11+4,2,3)&&n>.47;if(agac)return[.34+.3*n,.40+.3*n,.48+.3*n];const c=sm(.4,.75,fbm(u*4,v*5+3,5));return[lerp(lerp(.80,.52,s),.9,c),lerp(lerp(.85,.65,s),.92,c),lerp(lerp(.92,.84,s),.96,c)]},{srgb:1});
  const kar=points(170,.085,C(1.6,1.65,1.75),.95);noao(kar);S.add(kar);
  // ---------- ahşap kitaplık ----------
  const wd=woodMat([.34,.20,.11],[.55,.36,.20],[2,.6],.48),wd2=woodMat([.28,.16,.09],[.45,.29,.16],[1,1],.55);
  S.add(box(7.6,.2,4.1,wd,[0,1.39,0]),box(7.6,.16,3.9,wd,[0,.02,0]));for(const x of[-3.72,3.72])for(const z of[-1.75,1.75])S.add(box(.18,1.5,.18,wd2,[x,.70,z]));S.add(box(7.4,1.3,.08,wd2,[0,.72,-1.9]));
  {const r=rng(12),kit_=(x0,y,z,n,h0)=>{let x=x0;S.add(inst(new THREE.BoxGeometry(1,1,1),M({roughness:.72,normalMap:ntex(64,64,(u,v)=>noise(u*30,v*30),1.2)}),n,(o,i,c)=>{const gen=.13+.12*r(),h=h0*(.72+.28*r());o.position.set(x+gen/2,y+h/2,z);o.scale.set(gen*.92,h,.7+.2*r());x+=gen;c.setHSL([.02,.08,.55,.33,.12,.60][Math.floor(r()*6)],.42,.20+.22*r());return 1}))};
    kit_(-3.5,.10,.9,15,1.05);kit_(.4,.10,.8,14,1.05);
    S.add(box(3.0,8.2,.12,wd2,[3.5,3.9,-6.7]));for(const x of[2.0,5.0])S.add(box(.14,8.2,.9,wd,[x,3.9,-6.3]));for(let y=0;y<6;y++){S.add(box(3.0,.12,.9,wd,[3.5,y*1.45-.05,-6.3]));if(y<5)kit_(2.15,y*1.45,-6.25,13,1.15)}}
  // ---------- KAVANOZ (yanlış) ----------
  const J=new THREE.Group();J.position.set(0,1.49,.5);S.add(J);let bulM,onM,yuzM;{
    // su yüzeyi + cama yapışık kabarcıklar: su seviyesi okunsun
    yuzM=new THREE.MeshBasicMaterial({color:C(.35,.75,.85),transparent:true,opacity:.22,side:2,depthWrite:false});J.add(noao(mesh(new THREE.CircleGeometry(1.18,64).rotateX(-Math.PI/2),yuzM,[0,2.12,0])));
    {const rb=rng(44);J.add(noao(inst(new THREE.SphereGeometry(.035,12,8),new THREE.MeshBasicMaterial({color:C(1.5,1.8,1.9),transparent:true,opacity:.7,depthWrite:false}),26,(o,i)=>{const a=(rb()-.5)*2.6,y=i<14?2.12:.5+rb()*1.5;o.position.set(Math.sin(a)*1.19,y,Math.cos(a)*1.19);o.scale.setScalar(.5+rb()*(i<14?1.1:.6))},0)))}
    const pr=[[0,.02],[.9,.02],[1.18,.14],[1.27,.42],[1.27,1.95],[1.18,2.25],[.80,2.52],[.60,2.66],[.58,2.98],[.68,3.04],[.68,3.12],[.55,3.14]];
    const cam=noao(mesh(lathe(pr,72),Ph({color:C(.82,.95,1),roughness:.03,transparent:true,opacity:.13,side:2,envMapIntensity:2.6,depthWrite:false,clearcoat:1})));
    const su=[[0,.06],[.9,.06],[1.14,.17],[1.22,.42],[1.22,1.95],[1.17,2.12],[0,2.12]];
    bulM=new THREE.MeshBasicMaterial({color:C(.22,.42,.30),transparent:true,opacity:.3,side:1,depthWrite:false});onM=new THREE.MeshBasicMaterial({color:C(.40,.46,.22),transparent:true,opacity:.06,depthWrite:false});
    J.add(noao(mesh(lathe(su,64),bulM)),noao(mesh(lathe(su,64),onM)));
    const yz=noao(mesh(new THREE.TorusGeometry(1.20,.040,10,96).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({color:C(1.25,1.7,1.8),transparent:true,opacity:.95}),[0,2.12,0]));J.add(yz);
    for(const[r,y]of[[.66,3.10],[1.24,.20]])J.add(noao(mesh(new THREE.TorusGeometry(r,.035,12,72).rotateX(Math.PI/2),Ph({color:C(.85,.97,1),roughness:.05,transparent:true,opacity:.6,envMapIntensity:2}),[0,y,0])));
    for(const[x,s,h]of[[-.93,.16,1.7],[.98,.06,1.5]]){const p=new THREE.Mesh(new THREE.PlaneGeometry(s,h),new THREE.MeshBasicMaterial({map:tex(32,64,(u,v)=>[1,1,1,Math.pow(Math.sin(u*3.14),2)*Math.sin(v*3.14)]),transparent:true,opacity:.6,depthWrite:false}));p.position.set(x,1.2,Math.sqrt(1.6-x*x)+.04);p.rotation.y=Math.asin(x/1.28);J.add(noao(p))}
    J.add(cam);
    const R=[[-.70,.35,.20,[.10,.35,.70]],[-.35,-.55,.16,[.85,.62,.10]],[.75,-.25,.22,[.80,.80,.76]],[.55,.60,.13,[.20,.55,.30]],[-.85,-.20,.12,[.65,.20,.50]],[.15,-.80,.15,[.15,.55,.65]]];
    for(const[x,z,r,c]of R){const m=mesh(new THREE.IcosahedronGeometry(r,3),Ph({color:C(...c),roughness:.35,clearcoat:.6,normalMap:ntex(64,64,(u,v)=>fbm(u*9,v*9,3),1.5)}),[x,.06+r*.6,z]);m.scale.y=.65;J.add(m)}
    J.add(mesh(new THREE.CircleGeometry(1.15,48).rotateX(-Math.PI/2),M({color:C(.34,.36,.28),roughness:.6}),[0,.065,0]));}
  const pis=points(220,.08,C(.30,.28,.10),.85);noao(pis);J.add(pis);
  // ---------- AKVARYUM (doğru) ----------
  const T=tank(5.6,3.8,3.0,{kum:[.075,.062,.052]}),U=T.userData,Y0=1.55;T.position.y=Y0;S.add(T);const yer=(x,z)=>U.kumH(x,z)+.02;
  // çakıllar küçük ve koyu, kostik hafif: kırmızı karides öne çıksın
  let kumM=null;T.traverse(o=>{if(o.isInstancedMesh&&o.count===260){o.count=110;const m=new THREE.Matrix4(),p=V(0,0,0),r=new THREE.Quaternion(),s=V(0,0,0),c=new THREE.Color();for(let j=0;j<110;j++){o.getMatrixAt(j,m);m.decompose(p,r,s);s.multiplyScalar(.6);m.compose(p,r,s);o.setMatrixAt(j,m);o.getColorAt(j,c);c.multiplyScalar(.5);o.setColorAt(j,c)}o.instanceMatrix.needsUpdate=true;o.instanceColor.needsUpdate=true}else if(o.isMesh&&o.material.emissiveMap)kumM=o.material});
  const lamba=new THREE.Group();lamba.add(box(5.9,.2,3.2,Ph({color:C(.03,.03,.035),roughness:.35,clearcoat:.6}),[0,3.98,0]));T.add(lamba);const tl=new THREE.SpotLight(C(.92,.97,1),16,10,1.05,.8,1.2);tl.position.set(0,Y0+4.4,1.2);tl.target.position.set(0,Y0,.2);S.add(tl,tl.target);
  // olgunluk: camda ince biyofilm + kart
  const kart=new THREE.Group();{const t=canvas(640,400,(x,a,b)=>{x.fillStyle='#FFF7E6';x.fillRect(0,0,a,b);x.fillStyle='#2F9E6A';x.fillRect(0,0,a,96);txt(x,'OLGUN AKVARYUM',52,a/2,50,'#fff',a-40);txt(x,'6. HAFTA',118,a/2,210,'#22303A',a-60);txt(x,'✓ su testi temiz',52,a/2,326,'#2F9E6A',a-60)});kart.add(box(1.9,1.2,.07,Ph({color:C(.35,.2,.1),roughness:.5}),[0,.62,-.05]),mesh(new THREE.PlaneGeometry(1.78,1.1),M({map:t,roughness:.6}),[0,.62,0]))}kart.position.set(1.15,1.50,1.80);kart.scale.setScalar(.9);kart.rotation.x=-.08;S.add(kart);
  // sünger filtre
  const fil=new THREE.Group();{const g=new THREE.CylinderGeometry(.40,.40,1.05,72,48),a=g.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i),n=1+.12*(noise(x*16+y*7,z*16-y*11)-.5);a.setXYZ(i,x*n,y,z*n)}g.computeVertexNormals();
    const sm_=M({map:tex(256,256,(u,v)=>{const q=noise(u*70,v*50),n=fbm(u*20,v*14,3),h=q>.66?.35:1;return[.10*h*(.7+n),.30*h*(.7+n),.40*h*(.7+n)]},{srgb:1,repeat:[2,1]}),normalMap:ntex(256,256,(u,v)=>noise(u*70,v*50),4,{repeat:[2,1]}),roughness:.95}),pl=Ph({color:C(.025,.028,.032),roughness:.35,clearcoat:.6});
    fil.add(mesh(g,sm_,[0,.72,0]),mesh(new THREE.CylinderGeometry(.43,.46,.12,40),pl,[0,.12,0]),mesh(new THREE.CylinderGeometry(.43,.43,.10,40),pl,[0,1.30,0]),mesh(new THREE.CylinderGeometry(.11,.11,1.55,24),pl,[0,2.05,0]),tup([[0,2.75,0],[.05,2.95,0],[.28,3.0,.05],[.45,2.95,.08]],.11,pl),tup([[-.08,1.35,-.06],[-.22,2.4,-.1],[-.25,3.9,-.2]],.022,M({color:C(.55,.75,.75),roughness:.3})))}
  fil.position.set(-1.85,.22,-.55);T.add(fil);
  const kab=inst(new THREE.SphereGeometry(.045,12,8),Ph({color:C(.9,1,1),roughness:.03,transparent:true,opacity:.5,envMapIntensity:2.4,depthWrite:false}),30,o=>o.scale.setScalar(.001),0);noao(kab);kab.frustumCulled=false;T.add(kab);
  // yosun topakları + java yosunu
  const yosunM=M({color:C(1,1,1),roughness:.75,side:2,emissive:C(.012,.045,.004)}),lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,.022,.06,0,0,.13,.01,-.022,.06,0],3));lg.setIndex([0,1,2,0,2,3]);lg.computeVertexNormals();
  const topak=(R,s)=>{const g=new THREE.Group(),r=rng(s);g.add(mesh(new THREE.SphereGeometry(R*.9,24,18),M({color:C(.05,.13,.025),roughness:.9}),[0,R*.85,0]),inst(lg,yosunM,1500,(o,i,c)=>{const y=1-2*(i+.5)/1500,a=i*2.39996,q=Math.sqrt(1-y*y),d=V(Math.cos(a)*q,y,Math.sin(a)*q);o.position.copy(d).multiplyScalar(R*(.88+.08*r())).add(V(0,R*.85,0));o.quaternion.setFromUnitVectors(V(0,1,0),d.add(V(r()-.5,r()-.5,r()-.5).multiplyScalar(.8)).normalize());o.scale.setScalar(.6+.6*r());c.setHSL(.27+.05*r(),.75,.16+.18*r());return 1}));return g};
  const java=(n,rx,ry,rz,s)=>{const r=rng(s);return inst(lg,yosunM,n,(o,i,c)=>{const a=r()*6.3,b=Math.acos(2*r()-1),d=Math.pow(r(),.35);o.position.set(Math.sin(b)*Math.cos(a)*rx*d,Math.abs(Math.cos(b))*ry*d,Math.sin(b)*Math.sin(a)*rz*d);o.rotation.set((r()-.5)*2.4,r()*6.3,(r()-.5)*2.4);o.scale.set(1.5,1.3+r(),1);c.setHSL(.24+.07*r(),.7,.17+.2*r());return 1})};
  const yosun=[[topak(.34,3),-1.0,.15],[topak(.23,7),-1.55,.75],[topak(.20,9),2.05,.70],[java(900,.65,.75,.35,4),1.75,-.55],[java(700,.55,.6,.3,8),-.75,-.9],[java(500,.4,.4,.3,15),2.3,.1],[java(1600,1.25,.30,.40,40),-.15,-.02]].map(([g,x,z])=>{g.position.set(x,yer(x,z)-.04,z);T.add(g);return g});
  // dal
  const dal=new THREE.Group();{const m=M({color:C(.30,.17,.085),roughness:.88,normalMap:ntex(512,256,(u,v)=>fbm(u*30,v*12,4)+.5*Math.pow(Math.abs(Math.sin(u*40+3*fbm(u*6,v*3,2))),14),3)});
    for(const[p,r]of[[[[2.35,.28,-.35],[1.65,.85,-.6],[.75,1.05,-.65],[-.05,1.65,-.7],[-.5,2.35,-.75]],.14],[[[1.2,.92,-.62],[1.25,1.6,-.5],[1.75,2.15,-.55]],.085],[[[.4,1.25,-.66],[-.05,1.15,-.35],[-.4,.85,-.25]],.07]]){const c=new THREE.CatmullRomCurve3(p.map(a=>V(...a))),g=new THREE.TubeGeometry(c,60,r,14),a=g.attributes.position,q=V(0,0,0);for(let i=0;i<a.count;i++){const u=Math.floor(i/15)/60;c.getPointAt(u,q);const f=(1.2-.6*u)*(.85+.35*fbm(a.getX(i)*4,a.getY(i)*4+a.getZ(i)*5,3));a.setXYZ(i,q.x+(a.getX(i)-q.x)*f,q.y+(a.getY(i)-q.y)*f,q.z+(a.getZ(i)-q.z)*f)}g.computeVertexNormals();dal.add(mesh(g,m))}
    const y=java(350,.3,.24,.22,21);y.position.set(.75,1.12,-.65);dal.add(y)}T.add(dal);
  // yem kabı + kabak dilimi
  const kap=new THREE.Group();{kap.add(noao(mesh(lathe([[0,0],[.34,0],[.44,.12],[.40,.12],[.32,.04],[0,.04]],40),Ph({color:C(.8,.95,1),roughness:.05,transparent:true,opacity:.4,envMapIntensity:2,depthWrite:false}))),mesh(new THREE.TorusGeometry(.42,.022,10,48).rotateX(Math.PI/2),Ph({color:C(.85,.95,1),roughness:.1,clearcoat:1}),[0,.12,0]));const r=rng(31);kap.add(inst(new THREE.CylinderGeometry(.035,.035,.11,10),M({roughness:.8}),26,(o,i,c)=>{const a=r()*6.3,d=Math.sqrt(r())*.28;o.position.set(Math.cos(a)*d,.075+r()*.04,Math.sin(a)*d);o.rotation.set(1.57,0,r()*6);c.setHSL([.08,.22,.05][i%3],.55,.22+.15*r());return 1}))}
  const KX=.85,KZ=.95;kap.position.set(KX,yer(KX,KZ),KZ);T.add(kap);
  const kabak=new THREE.Group();{const yz=tex(256,256,(u,v)=>{const x=u-.5,y=v-.5,d=Math.hypot(x,y)*2,a=Math.atan2(y,x),n=fbm(u*30,v*30,3);if(d>.88)return[.14+.1*n,.34+.15*n,.06];let c=[.86+.1*n,.88+.08*n,.55+.1*n];if(d<.62){c=[.80+.1*n,.80+.1*n,.42];const s=Math.hypot((((a/6.283*9)%1+1)%1-.5)*d*1.6,(d-.38)*1.2);if(s<.085)c=[.97,.93,.72]}return c},{srgb:1});const yan=M({color:C(.04,.16,.02),roughness:.7}),ust=M({map:yz,color:C(.42,.42,.40),roughness:.85,envMapIntensity:.4});kabak.add(mesh(new THREE.CylinderGeometry(.40,.40,.13,48),[yan,ust,ust],[0,.07,0]))}
  const BX=-.35,BZ=1.0;kabak.position.set(BX,yer(BX,BZ),BZ);kabak.rotation.y=.5;T.add(kabak);
  // ---------- karidesler ----------
  const H_=karides(),G=Array.from({length:9},()=>karides()),KB=karides({kabuk:1}),HJ=karides();T.add(H_,...G,KB);J.add(HJ);let kbM=null;KB.traverse(o=>{if(o.isMesh)kbM=o.material});
  // ---------- eller: şişe + ağ ----------
  const ten=Ph({color:C(.82,.52,.36),roughness:.5,sheen:.4,sheenColor:C(1,.5,.35)}),kazak=Ph({color:C(.14,.34,.40),roughness:.95,sheen:.7,normalMap:ntex(256,256,(u,v)=>.5+.5*Math.sin(u*150)*Math.sin(v*90),1.4)});
  const sise=new THREE.Group();let isaret;{const cam=Ph({color:C(.22,.09,.02),roughness:.08,clearcoat:1,envMapIntensity:1.5});sise.add(mesh(lathe([[0,0],[.46,0],[.50,.08],[.50,1.15],[.40,1.35],[.22,1.45],[.22,1.58]],48),cam),mesh(new THREE.CylinderGeometry(.25,.25,.22,32),Ph({color:C(.9,.9,.88),roughness:.4}),[0,1.66,0]));
    const lab=(kir)=>canvas(640,600,(x,a,b)=>{x.fillStyle='#FFFDF4';x.fillRect(0,0,a,b);x.fillStyle='#3B7F4A';x.fillRect(0,0,a,120);txt(x,'İLAÇ / GÜBRE',72,a/2,64,'#fff',a-40);txt(x,'İÇİNDEKİLER',54,a/2,180,'#22303A');txt(x,'Potasyum',56,a/2,268,'#555');txt(x,'Demir',56,a/2,346,'#555');if(kir){x.fillStyle='#E0342A';x.fillRect(40,400,a-80,140)}txt(x,'BAKIR (Cu)',86,a/2,472,kir?'#fff':'#22303A',a-110)});
    const m0=lab(0),m1=lab(1),mat=M({map:m0,roughness:.55});sise.add(mesh(new THREE.CylinderGeometry(.507,.507,1.02,48,1,true,-1.15,2.3),mat,[0,.62,0]));isaret=q=>{mat.map=q?m1:m0}}
  const el1=new THREE.Group();{const av=mesh(new THREE.SphereGeometry(.36,28,20),ten,[.25,-.14,-.12]);av.scale.set(1.35,.62,1.1);el1.add(av);for(let i=0;i<3;i++){const y=.12+i*.24;el1.add(cap([.46,y-.12,-.40],[.69,y,-.02],.105,ten),cap([.69,y,-.02],[.56,y+.02,.34],.095,ten))}el1.add(cap([.10,-.14,.12],[-.34,-.06,.45],.13,ten),cap([-.34,-.06,.45],[-.57,.28,.30],.105,ten),cap([.40,-.22,-.10],[.72,-.72,0],.23,ten),cap([.78,-.82,0],[1.75,-2.7,0],.33,kazak))}sise.add(el1);S.add(sise);
  const ag=new THREE.Group();{const me=Ph({color:C(.04,.35,.20),roughness:.4,clearcoat:.5});ag.add(mesh(new THREE.TorusGeometry(.62,.035,10,48).rotateX(Math.PI/2),me));
    const file=tex(256,128,(u,v)=>{const a=((u*46+v*14)%1+1)%1,b=((u*46-v*14)%1+1)%1;return[.05,.28,.18,(a<.14||b<.14)?.9:.05]});const bag=noao(mesh(new THREE.SphereGeometry(.61,40,18,0,6.283,Math.PI/2,Math.PI/2),new THREE.MeshBasicMaterial({map:file,transparent:true,side:2,depthWrite:false})));bag.scale.y=.6;ag.add(bag);
    ag.add(tup([[.60,0,0],[.80,.28,0],[.90,.80,0],[.98,1.35,0]],.045,me));ag.scale.setScalar(1.18);
    const el=new THREE.Group();el.position.set(.98,1.35,0);const av=mesh(new THREE.SphereGeometry(.30,28,20),ten,[.22,.18,0]);av.scale.set(1,1.1,.8);el.add(av,cap([.1,.05,.22],[-.10,-.10,.12],.09,ten),cap([.22,.02,-.20],[-.04,-.16,-.12],.09,ten));for(let i=0;i<2;i++)el.add(cap([.30,.16-.17*i,.2],[.06,-.20-.12*i,.17],.085,ten));el.add(cap([.30,.30,0],[.75,1.0,0],.22,ten),cap([.80,1.08,0],[1.9,2.7,0],.33,kazak));ag.add(el)}T.add(ag);
  // ---------- yerleşim ----------
  // grup: [x,z,genlik,hız,evre,boy]
  const DI=[[-1.6,.25,.35,.55,0,.40],[1.35,.15,.45,.5,2.1,.44],[.15,-.35,.6,.4,4.0,.40],[-.7,.95,.3,.6,1.0,.38],[1.75,1.0,.22,.7,3.1,.36],[-1.9,1.05,.22,.5,5.0,.34],[.65,.15,.4,.45,.6,.35],[-.55,-.1,.35,.65,2.8,.37],[2.0,-.15,.25,.5,1.7,.33]];
  const koy=(a,x,z,yaw,s,t,o={})=>a.userData.set({p:[x,o.y??yer(x,z),z],yaw,s,t,...o});
  const gez=(a,j,t,o={})=>{const[x0,z,A,h,f,s]=DI[j],ph=t*h+f,d=Math.cos(ph),yaw=Math.PI*(1-sm(-.45,.45,d))-.35*d,mov=Math.abs(d);koy(a,clamp(x0+A*Math.sin(ph),-2.4,2.4),z,yaw,s*(o.k??1),t,{yuru:mov,ye:1-mov,f:j*1.7,...o})};
  const pv=(x,z,y=0)=>V(x,Y0+yer(x,z)+y,z);
  // konu altyazının üstünde kalsın: kadraj yukarı kaydırılır
  const cam=(p,l,f=31,off=.04)=>look(p,l,f,off+.09);
  function draw(t){
    let[i,u,q]=at(t);const bos=1,ts=t;   // kapanış mutlu akvaryumda kalır
    use(S);O.night(0);O.day.intensity=1.9;O.day.color.setRGB(1,.90,.78);O.win.material.color.setRGB(1.05,1.12,1.25);
    setP(kar,j=>{const c=(t*(.07+.03*((j*.37)%1))+j*.6180)%1;return[-5.95+((j*1.37)%4.7)+.15*Math.sin(t+j),9.0-c*6.0,-6.72]});
    const kav=i<2;J.visible=kav;T.visible=!kav;tl.intensity=kav?0:15;U.tick(t);kumM.emissiveIntensity=.07;
    kart.visible=i===3;sise.visible=i===8;ag.visible=i===11||i===13;KB.visible=false;H_.visible=false;for(const g of G)g.visible=false;kap.visible=kabak.visible=false;isaret(0);kbM.opacity=i===11?1.9:1.25;kbM.emissive.setRGB(...(i===11?[.28,.36,.40]:[.10,.13,.14]));
    const tF=w(4,'sünger')-.08,tY=w(5,'yosun')-.08,tD=w(5,'dal')-.08,tG=w(6,'grup')-.25,tK=w(7,'karides')-.08,tZ=w(7,'kabak')-.25;
    const kF=i<4?0:i===4?pop(ts,tF):1,kY=j=>i<5?0:i===5?pop(ts,tY+j*.07,.4):1,kD=i<5?0:i===5?pop(ts,tD,.4):1;
    show(fil,kF*bos);yosun.forEach((g,j)=>show(g,kY(j)*bos));show(dal,kD*bos);lamba.visible=true;
    kab.visible=kF*bos>.9;if(kab.visible){const o=new THREE.Object3D();for(let j=0;j<30;j++){const c=(t*.75+j*.6180)%1;o.position.set(-1.38+.10*Math.sin(j*2.4+t*3)*c+.35*c*((j*.37)%1),3.1+.22*c,-.47+.1*Math.sin(j));if(j%2)o.position.set(-1.85+.07*Math.sin(j+t*4),3.35*c+.2>3.3?3.3:.4+2.9*c,-.40);o.scale.setScalar(.5+.9*((j*.53)%1));if(j%2===0)o.position.y=2.9+.4*c;o.updateMatrix();kab.setMatrixAt(j,o.matrix)}kab.instanceMatrix.needsUpdate=true}
    if(i>=7&&bos>0){show(kap,(i===7?pop(ts,tK):1)*bos);show(kabak,(i===7?pop(ts,tZ):1)*bos);if(i>=10)kap.visible=kabak.visible=false}
    let bas=null;const iyi=()=>grade([.0,.004,.008],[1.02,1,.99],1.13,1.07,.30,1.12);
    if(i===0){bas=HJ;grade([.002,.006,.008],[1.0,1.01,.99],1.10,1.07,.32,1.10);const e=ease((ts-.55)/1.5);
      koy(HJ,-.08,.25,-.62+.10*Math.sin(ts*1.9),.72,ts,{y:.07,ye:.25});
      cam(mx([1.25,2.75,4.9],[1.3,5.6,12.6],e),mx([.14,1.96,.75],[0,3.05,.45],e),lerp(29,31,e),lerp(.0,.04,e))}
    else if(i===1){bas=HJ;const b=sm(w(1,'denge')-.6,w(1,'bozulur')-.15,t);grade([.006,.008,.0],[1.0,1.0,.90],lerp(1.05,.80,b),1.06,.40,lerp(1.08,.95,b));bulM.opacity=lerp(.4,.92,b);onM.opacity=lerp(.10,.62,b);bulM.color.setRGB(lerp(.10,.22,b),lerp(.42,.13,b),lerp(.55,.015,b));onM.color.setRGB(lerp(.25,.30,b),lerp(.60,.18,b),lerp(.72,.015,b));yuzM.color.setRGB(lerp(.35,.34,b),lerp(.75,.21,b),lerp(.85,.02,b));yuzM.opacity=lerp(.22,.48,b);
      const s=Math.sin(u*2.9);koy(HJ,.34*s,.2,Math.PI*(1-sm(-.5,.5,Math.cos(u*2.9)))-.3,.62,t,{y:.07,yuru:1});
      cam(mx([-2.9,7.4,8.8],[-1.6,5.5,7.4],ease(q)),mx([0,2.5,.5],[0,2.35,.5],ease(q)),31,.05)}
    if(i!==1){bulM.opacity=.45;onM.opacity=.12;bulM.color.setRGB(.10,.42,.55);onM.color.setRGB(.25,.60,.72);yuzM.color.setRGB(.35,.75,.85);yuzM.opacity=.22}
    setP(pis,j=>{const m=i===1?sm(w(1,'denge')-.6,w(1,'bozulur')-.15,t):.25,a=j*2.4+t*.07,r=1.12*Math.sqrt((j*.6180)%1);return j<70+150*m?[Math.cos(a)*r,.15+((j*.377+t*.02)%1)*1.9,Math.sin(a)*r]:[0,-9,0]});
    if(i===3){bas=H_;iyi();const s=Math.max(.01,pop(t,6.84,.5));T.scale.setScalar(s);show(kart,pop(t,w(3,'olgunlaşmış')-.1));
      koy(H_,lerp(-1.05,-.6,ease(q)),.85,-.4,.62,t,{yuru:.8});cam(mx([1.6,4.4,10.0],[.5,5.0,15.2],ease(u/2.4)),mx([-.3,2.6,.5],[0,2.9,.3],ease(u/2.4)),31,.04)}
    else T.scale.setScalar(1);
    if(i===4){bas=H_;iyi();const e=ease((t-tF-.1)/.9);
      // yavrular: kumdan süngere tırmanır
      [[-1.30,.30,0],[-1.72,.05,1],[-1.05,.55,2],[-1.55,.70,3]].forEach(([x,z,j])=>{const g=G[j],m=sm(tF+.45,tF+1.5,t);if(j<2){const a=j?-.5:.55,px=-1.85+Math.sin(a)*.50,pz=-.55+Math.cos(a)*.50;koy(g,lerp(x,px,m),lerp(z,pz,m),j?-.3:-2.2,.19,t,{y:lerp(yer(x,z),.85+.28*j,m),ye:1,pitch:.9*m,yuru:m<1?.5:0,f:j*2})}else koy(g,x+.18*Math.sin(t*1.2+j),z,j===2?-.4:-2.6,.18,t,{ye:1,f:j*2})});
      koy(H_,-.55,.55,-2.75,.50,t,{ye:1});
      cam(mx([-.2,3.9,6.2],[-.7,4.4,8.4],e),mx([-1.35,2.15,.3],[-1.35,2.75,-.2],e),31,.05)}
    else if(i===5){bas=H_;iyi();const e=ease((t-tD+.15)/.6);
      koy(H_,-1.0,.15,-.45,.52,t,{y:yer(-1.0,.15)+.49,ye:1,pitch:-.05});if(t<tY+.15)koy(H_,-1.0,.6,-.45,.52,t,{ye:1});
      [0,1,2].forEach(j=>gez(G[j],j,t,{k:j===0?.6:1}));if(kD>.9)koy(G[7],.72,-.6,-.2,.34,t,{y:1.30,ye:1,pitch:.1,f:2});
      cam(mx([-1.9,4.5,8.2],[-.6,5.0,12.6],e),mx([-.8,2.35,.2],[.25,2.85,-.2],e),31,.05)}
    else if(i===6){bas=H_;iyi();koy(H_,-.15,.85,-.55,.55,t,{ye:.6});G.forEach((g,j)=>{const p=t<tG+j*.13?0:pop(t,tG+j*.13,.4);if(j<3||p>.01)gez(g,j,t,{k:j<3?1:Math.max(.01,p)})});
      koy(G[7],.72,-.6,-.2,.34,t,{y:1.30,ye:1,pitch:.1,f:2,s:.34*Math.max(.01,pop(t,tG+.9,.4))});G[7].visible=t>tG+.9;
      cam(mx([1.5,5.4,11.8],[-.5,5.9,14.6],ease(q)),mx([0,2.5,.2],[0,2.75,0],ease(q)),31,.05)}
    else if(i===7){bas=H_;iyi();const e=ease((t-19.15)/.7),gl=sm(tK+.25,tK+1.1,t),gz=sm(tZ-.15,tZ+.45,t);
      // önce daldaki biyofilm, sonra yem
      if(t<19.3){koy(H_,.75,-.6,-.35,.50,t,{y:1.23,ye:1,pitch:.12})}else koy(H_,lerp(1.9,KX+.38,gl),lerp(.6,KZ-.05,gl),Math.PI+.35,.45,t,{ye:gl>=1?1:0,yuru:gl<1?1:0});
      koy(G[0],lerp(-1.5,BX-.30,gz),lerp(.5,BZ-.05,gz),-.25,.36,t,{y:yer(BX,BZ)+(gz>.7?.13:0),ye:gz>=1?1:0,yuru:gz<1?1:0,f:1});
      koy(G[1],lerp(1.0,BX+.22,gz),lerp(-.3,BZ-.22,gz),-2.6,.32,t,{y:yer(BX,BZ)+(gz>.7?.13:0),ye:gz>=1?1:0,yuru:gz<1?1:0,f:3});
      koy(G[3],KX-.30,KZ-.35,-1.1,.30,t,{y:yer(KX,KZ)+.06,ye:1,f:5});[5,8].forEach(j=>gez(G[j],j,t));
      cam(mx([2.6,4.9,5.6],[.6,6.1,10.4],e),mx([.75,2.95,-.6],[.22,2.05,.9],e),31,.05)}
    else if(i===8){bas=H_;iyi();koy(H_,-.9,.8,-.35,.52,t,{ye:1});G.forEach((g,j)=>gez(g,j,t));
      const g=ease((t-21.95)/.5),cik=ease((t-w(8,'kontrol')-.55)/.35),kz=w(8,'ilaçları')+.25;isaret(t>kz);
      sise.position.set(lerp(3.6,-.30,g)+cik*.25,2.62+.03*Math.sin(t*3),3.6);sise.rotation.set(-.04,-.06,.03+.10*(1-g));sise.scale.setScalar(.92+.16*sm(kz,kz+.3,t));
      cam(mx([.5,4.4,11.2],[.1,4.2,10.3],ease(q)),[.05,3.5,1.0],31,.04)}
    else if(i===9){bas=H_;iyi();const y=.55*Math.sin(Math.PI*clamp(u/2.0));koy(H_,lerp(-.75,.35,ease(q)),.9,-.55,.62,t,{y:yer(0,.9)+y,yuz:clamp(y*3),pitch:.15*Math.cos(Math.PI*clamp(u/2.0))});G.forEach((g,j)=>gez(g,j,t));
      cam(mx([.4,4.4,8.4],[1.6,5.6,15.5],ease(u/1.8)),mx([-.3,2.4,.7],[0,2.95,0],ease(u/1.8)),31,.05)}
    const KX_=.15,KZ_=.95,kabukta=()=>{KB.visible=true;};
    if(i===10){bas=KB;grade([.0,.004,.018],[.96,1,1.06],1.05,1.09,.40,1.08);kabukta();koy(KB,KX_,KZ_,-.45,.78,0,{roll:.16});
      [0,1,5,8].forEach(j=>gez(G[j],j,t*.5,{k:.9}));koy(H_,-1.75,.2,-.2,.45,t,{ye:1});
      cam(mx([1.5,4.6,8.0],[.5,3.6,5.2],ease(q)),mx([.1,2.35,.9],[.15,2.15,.95],ease(q)),31,.05)}
    else if(i===11){bas=KB;grade([.012,.002,.004],[1.05,.99,.96],1.08,1.10,.38,1.08);kabukta();
      const in_=ease((t-29.8)/.45),al=ease((t-w(11,'atıyorsun')-.05)/.55),ky=yer(KX_,KZ_);
      koy(KB,KX_,KZ_,-.45,.78,0,{y:ky+1.15*al,roll:.16+.2*al});
      ag.position.set(KX_+lerp(1.0,0,in_),lerp(3.4,ky+.20,in_)+1.15*al,KZ_);ag.rotation.z=0;
      [0,1,5].forEach(j=>gez(G[j],j,t*.5,{k:.9}));koy(H_,-1.75,.2,-.2,.45,t,{ye:1});
      cam([.6,lerp(4.8,5.6,al),9.6],[.55,lerp(2.85,3.8,al),.9],31,.05)}
    else if(i===13){bas=H_;iyi();kabukta();const git=ease((t-32.3)/.6),gl=sm(w(13,'yiyip')-.65,w(13,'yiyip')+.15,t),ye=gl>=1?1:0,az=sm(w(13,'yiyip')+.2,35.15,t),ky=yer(KX_,KZ_);
      ag.visible=git<1;ag.position.set(KX_+1.6*git,ky+1.2+3.0*git,KZ_);
      koy(KB,KX_,KZ_,-.45,.78*(1-.5*az),0,{roll:.16+.5*sm(w(13,'yiyip'),w(13,'yiyip')+.4,t)+.03*ye*Math.sin(t*17)});
      koy(H_,lerp(-1.75,KX_-.72,gl),lerp(.3,KZ_+.12,gl),-.12,.48,t,{ye,yuru:1-ye});
      koy(G[0],lerp(1.9,KX_+.68,gl),lerp(.5,KZ_+.02,gl),Math.PI+.25,.40,t,{ye,yuru:1-ye,f:2});
      koy(G[1],lerp(.8,KX_+.05,gl),lerp(-.6,KZ_-.62,gl),-1.5,.38,t,{ye,yuru:1-ye,f:4});[2,8].forEach(j=>gez(G[j],j,t));
      cam(mx([.9,4.7,8.6],[-.4,4.2,6.8],ease(q)),mx([.2,2.6,.9],[.12,2.15,.9],ease(q)),31,.05)}
    else if(i===14){bas=H_;iyi();const x=lerp(-.85,.45,q);koy(H_,x,.10,-.28,.60,t,{y:yer(x,.10)+.23,yuru:1});[2,4,5,8].forEach(j=>gez(G[j],j,t));
      cam([x+lerp(2.0,.9,ease(q)),4.3,6.6],[x+.12,2.45,.1],31,.05)}
    else if(i===15){bas=H_;iyi();if(bos>0){koy(H_,.05,.95,-.6,.58*bos,t,{ye:.5});H_.visible=bos>.02;G.forEach((g,j)=>{gez(g,j,t,{k:Math.max(.001,bos)});g.visible=bos>.02})}
      cam(mx([2.4,5.6,14.0],[-.6,6.4,18.6],ease(u/2.6)),mx([0,2.9,.2],[0,3.0,0],ease(u/2.6)),31,.04)}
    k.render();const h=bas||H_;h.updateWorldMatrix(true,true);return{box:k.boxOf([V(1.0,.75,0),V(.5,.9,0),V(-.9,.3,0),V(.6,.1,0)].map(p=>h.localToWorld(p))),an:null}}
  return{draw,canvas:k.R.domElement}}
