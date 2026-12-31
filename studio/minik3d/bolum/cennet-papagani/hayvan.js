// Cennet papağanı: parçalı iskelet, göz/gaga/kanat hareketleri. tur 0 = şeftali yüzlü, 1 = Fischer
import {THREE,clamp,lerp,V,C,M,Ph,mesh} from './kit.js';
const NZ=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 bumpN(vec3 n,vec3 vp,float h){vec3 dx=dFdx(vp),dy=dFdy(vp);vec3 r1=cross(dy,n),r2=cross(n,dx);float d=dot(dx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}`;
let veri=null;
export async function cennet(tur=0){
  veri=veri||Promise.all([fetch('cennet.json').then(r=>r.json()),fetch('cennet.bin').then(r=>r.arrayBuffer())]);const[info,buf]=await veri;
  // tüy dokusu: kabartma + renkte ince tel tel benek
  const doku=(m,e,renk)=>{m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOP=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vOP;'+NZ).replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>\nnormal=bumpN(normal,-vViewPosition,${e});`).replace('#include <color_fragment>','#include <color_fragment>\n'+(renk||''))};m.customProgramCacheKey=()=>e+(renk||'');return m};
  const R='diffuseColor.rgb*=.86+.28*n3(vec3(vOP.x*46.,vOP.y*17.,vOP.z*46.));';
  const tuyM=()=>Ph({vertexColors:true,roughness:.72,sheen:.35,sheenRoughness:.5,sheenColor:C(.5,.6,.35),envMapIntensity:.85});
  const tm=doku(tuyM(),'n3(vec3(vOP.x*55.,vOP.y*19.,vOP.z*55.))*.0045',R),
   ga=Ph({vertexColors:true,roughness:.32,clearcoat:.6,clearcoatRoughness:.25}),ay=doku(Ph({vertexColors:true,roughness:.65}),'n3(vOP*70.)*.004'),ku=doku(Ph({vertexColors:true,roughness:.6,side:2}),'n3(vec3(vOP.x*30.,vOP.y*30.,vOP.z*90.))*.003',R);
  const g=new THREE.Group(),P={},pv={};
  for(const p of info){const[o,n,c,f,c2]=p.off,q=new THREE.BufferGeometry(),A=a=>new THREE.BufferAttribute(new Float32Array(buf,a[0],a[1]),3);q.setAttribute('position',A(o));q.setAttribute('normal',A(n));q.setAttribute('color',A(tur?c2:c));q.setIndex(new THREE.BufferAttribute(new Uint32Array(buf,f[0],f[1]),1));
    const m=mesh(q,p.name==='gaga'||p.name==='cene'?ga:p.name.startsWith('foot')?ay:p.name==='tail'?ku:tm),h=new THREE.Group();h.add(m);P[p.name]=h;pv[p.name]=V(...p.pivot)}
  const at=(c,p)=>{P[c].position.copy(pv[c]).sub(p?pv[p]:V(0,0,0));(p?P[p]:g).add(P[c])};at('footL');at('footR');at('body');for(const n of['head','wingL','wingR','tail'])at(n,'body');P.gaga.position.set(0,0,0);P.head.add(P.gaga);P.cene.position.copy(pv.cene).sub(pv.head);P.head.add(P.cene);
  const dil=mesh(new THREE.SphereGeometry(.045,18,12),Ph({color:C(.35,.10,.10),roughness:.4}),[.09,-.05,0]);dil.scale.set(1.5,.6,.9);P.cene.add(dil);
  for(const s of[-1,1]){const b=mesh(new THREE.SphereGeometry(.018,10,8),M({color:C(.12,.05,.03),roughness:.6}),[.665,1.645,s*.088]);b.position.sub(pv.head);P.head.add(b)}
  // göz: koyu kahve iris, iri siyah bebek, iki ışık noktası, açık renk halka, kapaklar
  const goz=[];for(const s of[1,-1]){const e=new THREE.Group();e.position.set(.475,1.635,s*.355).sub(pv.head);const R0=.098;
    const b=mesh(new THREE.SphereGeometry(R0,32,24),Ph({color:C(.085,.028,.008),roughness:.08,clearcoat:1}));
    const q=mesh(new THREE.SphereGeometry(R0*.70,28,20),Ph({color:C(.002,.002,.003),roughness:.05,clearcoat:1}));q.scale.set(1,1,.5);q.position.z=R0*.76;
    const isik=(r,x,y)=>{const h=new THREE.Mesh(new THREE.SphereGeometry(R0*r,10,8),new THREE.MeshBasicMaterial({color:C(3,3,3)}));h.position.set(R0*x,R0*y,R0*1.10);return h};
    const halka=mesh(new THREE.TorusGeometry(R0*1.04,R0*(tur?.25:.17),10,40),Ph({color:tur?C(.92,.90,.84):C(.90,.62,.50),roughness:.6}));halka.position.z=R0*.28;
    e.rotation.y=s>0?.52:Math.PI-.52;const u=s>0?1:-1;e.add(b,q,isik(.19,.26*u,.28),isik(.085,-.26*u,-.22),halka);
    const lm=Ph({color:tur?C(.80,.17,.01):C(.86,.27,.19),roughness:.65,side:2}),L=up=>{const m=mesh(new THREE.SphereGeometry(R0*1.09,30,14,0,6.3,0,Math.PI/2),lm);if(!up)m.rotation.x=Math.PI;const w=new THREE.Group();w.add(m);e.add(w);return w};
    e.userData={up:L(1),dn:L(0),ic:e.children.slice(1,4)};const kirpik=mesh(new THREE.TorusGeometry(R0*1.10,R0*.12,8,30,Math.PI),M({color:C(.04,.012,.01),roughness:.7}));kirpik.rotation.set(Math.PI/2+.38,0,0);e.add(kirpik);e.userData.kirpik=kirpik;P.head.add(e);goz.push(e)}
  // poz: hp baş eğ(+ aşağı) hy dön(+ sola) hr yan yat, gag 0..1, kan kanat aç, cir çırpma evresi, lid 0..1, kab kabarma, bo boyun göm
  function poz(o={}){g.position.set(o.x||0,o.y||0,o.z||0);g.rotation.set(o.roll||0,o.yaw??0,o.pitch||0,'YZX');g.scale.setScalar(o.s??1);const t=o.t||0,nef=.012*Math.sin(t*2.6+tur*2);
    P.body.rotation.set(o.br||0,o.by||0,(o.eg||0)+nef*.6);P.body.scale.set(1+nef*.8+(o.kab||0)*.10,1,1+nef*1.2+(o.kab||0)*.14);
    P.head.rotation.set(o.hr||0,o.hy||0,-(o.hp||0)-(o.eg||0)*.4,'YZX');P.head.position.copy(pv.head).sub(pv.body);P.head.position.y-=(o.bo||0);P.head.position.x+=(o.bo||0)*.2;
    P.cene.rotation.z=-.60*(o.gag||0);P.gaga.rotation.z=.09*(o.gag||0);
    const k=o.kan||0,c=Math.sin(o.cir||0);for(const[n,s]of[['wingL',1],['wingR',-1]])P[n].rotation.set(-s*(k*(1.35+.55*c)),s*k*.55,-k*.8,'XYZ');P.tail.rotation.set(0,o.ky||0,(o.kp||0)+.25*k);
    const bl=((t+.4+tur*1.3)%2.9)<.13?1:0,l=Math.max(o.lid??.08,bl);goz.forEach(e=>{e.userData.up.rotation.x=lerp(-1.22,.05,l);e.userData.dn.rotation.x=lerp(1.22,-.02,l);e.userData.ic.forEach(m=>m.visible=l<.85);e.userData.kirpik.visible=l>=.85})}
  poz();g.userData={P,poz,agiz:()=>P.head.localToWorld(V(.66,.02,0))};return g}
