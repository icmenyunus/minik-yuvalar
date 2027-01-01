// Kiraz karides (Neocaridina davidi): süpürme gövde, halkalı karın, boynuz (rostrum), saplı gözler, uzun antenler, 5 çift bacak, yüzme ayakları, kuyruk yelpazesi. Yüzü +x, ayaklar y=0, boy ≈ 2
import {THREE,clamp,lerp,ease,sm,rng,noise,fbm,tex,ntex,V,C,M,Ph,mesh,noao} from './kit.js';
const PROF=[[0,.085],[.07,.17],[.18,.245],[.30,.262],[.42,.235],[.52,.232],[.64,.195],[.76,.142],[.88,.100],[1,.068]];
const rad=s=>{let i=0;while(i<PROF.length-2&&s>PROF[i+1][0])i++;const a=PROF[i],b=PROF[i+1];return lerp(a[1],b[1],clamp((s-a[0])/(b[0]-a[0])))};
const CUR=new THREE.CatmullRomCurve3([[.70,.60],[.46,.65],[.18,.665],[-.10,.73],[-.38,.765],[-.63,.68],[-.81,.52],[-.93,.39]].map(p=>V(p[0],p[1],0)));
const KAR=.40;   // karın başlangıcı
const halka=s=>{if(s<KAR)return 1+.075*sm(.30,.40,s);const f=((s-KAR)/(1-KAR)*5.999)%1;return .90+.17*sm(0,.22,f)-.07*sm(.3,1,f)};
const halkaF=s=>s<KAR?-1:((s-KAR)/(1-KAR)*5.999)%1;
function govde(s0,s1,N,K,kal=1){const p=[],uv=[],ix=[];
  for(let i=0;i<=N;i++){const s=lerp(s0,s1,i/N),c=CUR.getPointAt(s),T=CUR.getTangentAt(s),nx=T.y,ny=-T.x;let r=rad(s)*halka(s)*kal;if(i===0&&s0===0)r*=.35;if(i===N&&s1===1)r*=.4;
    for(let j=0;j<=K;j++){const a=j/K*Math.PI*2,sa=Math.sin(a),ry=r*(sa<0?.84:1);p.push(c.x+nx*sa*ry,c.y+ny*sa*ry,Math.cos(a)*r*.76);uv.push(s,j/K)}}
  for(let i=0;i<N;i++)for(let j=0;j<K;j++){const a=i*(K+1)+j,b=a+K+1;ix.push(a,a+1,b,b,a+1,b+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g}
// ---- dokular (bir kez) ----
let DK=null;
function dokular(){if(DK)return DK;
  const renk=(s,v)=>{const y=Math.sin(v*6.2832),n=fbm(s*26,v*22,4),q=noise(s*120,v*90),f=halkaF(s);let c=[.80,.045,.022];const mx=(a,k)=>{c=c.map((x,i)=>lerp(x,a[i],clamp(k)))};
    mx([.50,.010,.012],sm(.46,.70,n));mx([1.0,.24,.09],sm(.52,.30,n)*.7);mx([.96,.42,.30],sm(-.35,-.95,y)*.75);mx([1,.62,.45],sm(.80,.90,q)*.55);mx([.35,.0,.01],sm(.74,.88,noise(s*70+9,v*55))*.8);
    mx([1,.50,.34],sm(.80,1,y)*sm(.45,.62,fbm(s*9,3,3))*.6);if(f>=0){mx([1,.56,.42],sm(.90,.99,f)*.75);mx([.42,.0,.01],sm(.14,.02,f)*.7)}return c};
  const map=tex(768,384,renk,{srgb:1}),nm=ntex(512,256,(u,v)=>.6*noise(u*150,v*90)+fbm(u*30,v*18,3),1.3);
  const bant=tex(128,32,(u,v)=>{const k=sm(.55,.75,Math.sin(u*19)*.5+.5),n=noise(u*60,v*14);return[lerp(.80,1,k)*(.9+.2*n),lerp(.045,.40,k),lerp(.025,.27,k)]},{srgb:1});
  const yel=tex(64,128,(u,v)=>{const d=Math.abs(u-.5)*2,n=noise(u*30,v*40);return[.86+.14*n,lerp(.06,.38,sm(.6,1,v))+.15*sm(.7,.9,n),.05+.2*sm(.6,1,v),lerp(.94,.72,sm(.5,1,d))]},{srgb:1});
  return DK={map,nm,bant,yel}}
// boş kabuk: kenarlarda parlayan, ortası neredeyse saydam
function camsi(){const m=Ph({color:C(.86,.88,.84),roughness:.12,clearcoat:1,transparent:true,opacity:1,depthWrite:false,side:2,emissive:C(.10,.13,.14),envMapIntensity:1.5});
  m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>\nfloat fr=1.-abs(dot(normalize(normal),normalize(vViewPosition)));gl_FragColor.a=opacity*(.06+.66*pow(fr,1.8));')};m.customProgramCacheKey=()=>'camsi';return m}
const ince=(pts,r0,r1,mat,n=28,q=7)=>{const c=new THREE.CatmullRomCurve3(pts.map(a=>V(...a))),g=new THREE.TubeGeometry(c,n,1,q),a=g.attributes.position,o=V(0,0,0);for(let i=0;i<a.count;i++){const u=Math.floor(i/(q+1))/n,r=lerp(r0,r1,u);c.getPointAt(u,o);a.setXYZ(i,o.x+(a.getX(i)-o.x)*r,o.y+(a.getY(i)-o.y)*r,o.z+(a.getZ(i)-o.z)*r)}return mesh(g,mat)};
const bogum=(a,b,r0,r1,mat)=>{const A=V(...a),B=V(...b),m=mesh(new THREE.CylinderGeometry(r1,r0,A.distanceTo(B),9,3),mat);m.position.copy(A).lerp(B,.5);m.quaternion.setFromUnitVectors(V(0,1,0),B.clone().sub(A).normalize());return m};
const yaprak=(L,W)=>{const g=new THREE.PlaneGeometry(1,1,6,12),a=g.attributes.position;for(let i=0;i<a.count;i++){const u=a.getX(i),v=a.getY(i)+.5,w=W*Math.pow(Math.sin(Math.PI*clamp(.06+v*.90)),.6)*(.55+.45*v);a.setXYZ(i,-v*L,.03*Math.sin(v*3)-Math.abs(u)*.03,u*w)}g.computeVertexNormals();return g};
export function karides(o={}){
  const D=dokular(),bos=!!o.kabuk;
  const gm=bos?camsi():Ph({map:D.map,normalMap:D.nm,normalScale:new THREE.Vector2(.5,.5),roughness:.27,clearcoat:1,clearcoatRoughness:.12,emissive:C(1,1,1),emissiveMap:D.map,emissiveIntensity:.17,sheen:.5,sheenColor:C(1,.45,.3)}),
   bm=bos?gm:Ph({map:D.bant,roughness:.3,clearcoat:.8,emissive:C(1,1,1),emissiveMap:D.bant,emissiveIntensity:.2}),
   am=bos?gm:Ph({color:C(.92,.16,.08),roughness:.4,emissive:C(.28,.025,.01)}),
   fm=bos?gm:Ph({map:D.yel,transparent:true,side:2,roughness:.3,clearcoat:.7,emissive:C(1,1,1),emissiveMap:D.yel,emissiveIntensity:.2});
  const g=new THREE.Group(),ic=new THREE.Group();g.add(ic);
  const bas=new THREE.Group(),kar=new THREE.Group(),PV=V(.02,.70,0);   // baş-göğüs ve karın ayrı: kabukta arası açılır
  kar.position.copy(PV);const ki=new THREE.Group();ki.position.copy(PV).negate();kar.add(ki);const ust=new THREE.Group();ust.position.y=-.10;ust.add(bas,kar);ic.add(ust);
  bas.add(mesh(govde(0,KAR+.025,40,30,1.015),gm));ki.add(mesh(govde(KAR-.02,1,80,28),gm));
  // boynuz: testere dişli ince levha
  {const s=new THREE.Shape();s.moveTo(.50,.74);const ust=[[.62,.815],[.70,.80],[.72,.835],[.79,.815],[.81,.85],[.88,.825],[.90,.86],[.97,.835],[1.17,.875]];for(const p of ust)s.lineTo(...p);s.quadraticCurveTo(.90,.74,.66,.66);s.lineTo(.5,.66);const e=new THREE.ExtrudeGeometry(s,{depth:.016,bevelSize:.008,bevelThickness:.008,bevelSegments:2});e.translate(0,0,-.008);bas.add(mesh(e,am))}
  // sırtta ince açık şerit, yanakta kıvrım
  for(const z of[-1,1]){bas.add(ince([[.52,.62,z*.17],[.36,.54,z*.196],[.16,.52,z*.196],[.02,.62,z*.198]],.010,.008,am,20,6))}
  // gözler
  const goz=[];for(const z of[-1,1]){bas.add(bogum([.55,.64,z*.08],[.70,.72,z*.175],.055,.062,gm));const e=new THREE.Group();e.position.set(.735,.745,z*.205);const yon=new THREE.Group();yon.rotation.y=Math.PI/2-z*0;yon.rotation.y=z>0?.75:Math.PI-.75;e.add(yon);const R=.118;
    yon.add(mesh(new THREE.SphereGeometry(R,22,16),bos?gm:Ph({color:C(.90,.82,.76),roughness:.15,clearcoat:1})));
    if(!bos){const b=mesh(new THREE.SphereGeometry(R*.84,22,16),Ph({color:C(.006,.004,.006),roughness:.04,clearcoat:1,envMapIntensity:1.3}),[0,0,R*.36]);b.scale.z=.86;yon.add(b);
      for(const[x,y,r]of[[.34,.36,.19],[-.25,-.22,.08]]){const h=new THREE.Mesh(new THREE.SphereGeometry(R*r,10,8),new THREE.MeshBasicMaterial({color:C(3,3,3)}));h.position.set(x*R*(z>0?1:-1),y*R,R*1.08);yon.add(h)}
      const lid=new THREE.Group(),l=mesh(new THREE.SphereGeometry(R*1.22,28,12,0,6.3,0,Math.PI*.5),Ph({color:C(.62,.03,.02),roughness:.35,clearcoat:.8,side:2,emissive:C(.10,.004,.002)}));lid.add(l);yon.add(lid);lid.rotation.x=-.85;goz.push(lid)}
    bas.add(e)}
  // antenler
  const anten=[];for(const z of[-1,1]){const u=new THREE.Group();u.position.set(.72,.66,z*.07);u.add(ince([[0,0,0],[.40,.10,z*.18],[.52,.48,z*.36],[.14,.80,z*.52],[-.55,.86,z*.70],[-1.25,.66,z*.82]],.017,.004,am,60,6));
      u.add(ince([[.02,.05,0],[.28,.22,z*.05],[.62,.30,z*.10]],.014,.004,am,24,6),ince([[.02,.04,0],[.30,.10,z*.08],[.58,.06,z*.17]],.012,.004,am,24,6));bas.add(u);anten.push([u,z]);
      const p=mesh(yaprak(.34,.09),fm,[.66,.60,z*.12]);p.rotation.set(0,Math.PI+z*-.35,.10);noao(p);bas.add(p)}
  // ağız parçaları
  for(const z of[-1,1]){bas.add(ince([[.52,.52,z*.07],[.68,.44,z*.10],[.74,.32,z*.06]],.026,.010,bm,14,7))}
  // bacaklar: önde iki çift minik kıskaçlı (otlanır), arkada üç çift yürüme
  const bacak=[];const BX=[.40,.28,.15,.02,-.10],FX=[.70,.55,.24,-.14,-.46];
  BX.forEach((x,i)=>{for(const z of[-1,1]){const u=new THREE.Group();u.position.set(x,.39,z*.10);const dx=FX[i]-x,on=i<2,
      k=[dx*.34,-.07,z*(on?.12:.20)],a=[dx*.74,-.24,z*(on?.14:.26)],f=[dx,-.375,z*(on?.14:.29)];
      u.add(bogum([0,0,0],k,.036,.030,bm),bogum(k,a,.028,.020,bm),bogum(a,f,.019,.009,bm),mesh(new THREE.SphereGeometry(.033,9,7),bm,k),mesh(new THREE.SphereGeometry(.023,9,7),bm,a));
      if(on)for(const q of[-1,1])u.add(bogum(f,[f[0]+.06,f[1]+q*.018-.005,f[2]+q*.012],.012,.003,am));ic.add(u);bacak.push({u,i,z})}});
  // yüzme ayakları
  const yuz=[];[.47,.55,.63,.71,.79].forEach((s,i)=>{const c=CUR.getPointAt(s),T=CUR.getTangentAt(s),r=rad(s);for(const z of[-1,1]){const u=new THREE.Group();u.position.set(c.x-T.y*r*.65,c.y+T.x*r*.65,z*r*.42);const p=mesh(yaprak(.22-.012*i,.075),fm);p.rotation.z=1.25;noao(p);u.add(p,ince([[0,0,0],[-.05,-.10,z*.01],[-.08,-.19,z*.02]],.018,.005,am,10,6));ki.add(u);yuz.push({u,i,z})}});
  // kuyruk yelpazesi
  const fan=new THREE.Group();{const c=CUR.getPointAt(.985),T=CUR.getTangentAt(.985);fan.position.copy(c);fan.rotation.z=Math.atan2(T.y,T.x)-Math.PI;
    for(const[a,L,W,y]of[[0,.36,.11,.012],[.30,.42,.17,0],[-.30,.42,.17,0],[.62,.36,.15,-.012],[-.62,.36,.15,-.012]]){const p=mesh(yaprak(L,W),fm,[0,y,0]);p.rotation.y=a;if(!bos)noao(p);fan.add(p);const uc=[-L*.92*Math.cos(a),y,L*.92*Math.sin(a)];fan.add(ince([[0,y,0],[uc[0]*.55,y+.012,uc[2]*.55],uc],.014,.004,am,10,5))}ki.add(fan)}
  if(bos)g.traverse(q=>{q.userData.noao=1;q.castShadow=false});
  // poz: p konum(ayak), yaw, pitch, roll, s boy, t zaman, yuru 0..1, ye 0..1 (kıskaçlarla ağza), yuz 0..1 yüzme, kivir karın
  g.userData.set=q=>{g.visible=true;if(q.p)g.position.set(...q.p);g.rotation.set(q.roll||0,q.yaw||0,q.pitch||0,'YZX');g.scale.setScalar(q.s??1);const t=q.t||0,f=q.f||0,yr=q.yuru||0,ye=q.ye||0,sw=q.yuz||0;
    for(const{u,i,z}of bacak){const ph=t*11+i*1.9+(z>0?Math.PI:0),on=i<2;u.rotation.set(0,0,0);
      if(yr){u.rotation.z=.22*yr*Math.sin(ph);u.rotation.x=-z*.10*yr*Math.max(0,Math.cos(ph))}
      if(on&&ye){const k=Math.max(0,Math.sin(t*13+i*2.2+(z>0?Math.PI:0)+f));u.rotation.z=ye*(-.10+.42*k);u.rotation.x=z*.18*ye*k}
      if(sw){u.rotation.z=lerp(u.rotation.z,-.5+.10*Math.sin(ph),sw)}}
    for(const{u,i,z}of yuz)u.rotation.z=(.18+.30*sw)*Math.sin(t*(9+9*sw)-i*.9+f)+.5*sw;
    anten.forEach(([u,z])=>{u.rotation.set(z*.07*Math.sin(t*1.9+f+z),z*.10*Math.sin(t*1.3+f*2+z*2),.08*Math.sin(t*2.4+f+z))});
    bas.position.y=.006*Math.sin(t*3+f);kar.rotation.z=(q.kivir||0)+.025*Math.sin(t*2.2+f);fan.rotation.x=.08*Math.sin(t*3.1+f);
    const bl=((t+f*.7+.6)%3.1)<.13?1:0;for(const l of goz)l.rotation.x=bl?.9:-.85;
    if(bos){kar.rotation.z=-.16;bas.rotation.z=.20;bas.position.set(.05,-.06,0)}};
  g.userData.set({});return g}
