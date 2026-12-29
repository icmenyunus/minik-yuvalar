// Avel karakteri: parçalı iskelet, göz/kaş/ağız mimikleri, sakal telleri
import {THREE,clamp,lerp,ease,sm,rng,noise,fbm,tex,ntex} from './stage.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),C=(r,g,b)=>new THREE.Color(r,g,b);
const NZ=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return n3(p)*.5+n3(p*2.1)*.3+n3(p*4.3)*.2;}
vec3 bumpN(vec3 n,vec3 vp,float h){vec3 dx=dFdx(vp),dy=dFdy(vp);vec3 r1=cross(dy,n),r2=cross(n,dx);float d=dot(dx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}`;
export function bump(m,expr,rough=''){m.onBeforeCompile=s=>{if(m.userData.u)Object.assign(s.uniforms,m.userData.u);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOP=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vOP;'+(m.userData.dec||'')+NZ).replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>\nnormal=bumpN(normal,-vViewPosition,${expr});`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+rough)};m.customProgramCacheKey=()=>expr+rough;return m}   // [FIX] aynı shader önbelleği paylaşılmasın
export async function loadAvel(){
  const [info,buf]=await Promise.all([fetch('avel.json').then(r=>r.json()),fetch('avel.bin').then(r=>r.arrayBuffer())]);
  const Ph=o=>new THREE.MeshPhysicalMaterial(o);
  const oil={value:0};
  const skinM=Ph({vertexColors:true,roughness:.52,sheen:.35,sheenRoughness:.5,sheenColor:C(.9,.42,.25)});skinM.userData={u:{uOil:oil},dec:'uniform float uOil;'};
  bump(skinM,'fb(vOP*70.)*.0016','float ol=uOil*smoothstep(-.02,.10,-vOP.y+.62)*smoothstep(.12,.30,vOP.z);roughnessFactor=mix(roughnessFactor,.10,ol);');
  const cloth=bump(Ph({vertexColors:true,roughness:.92,sheen:.7,sheenRoughness:.55,sheenColor:C(.10,.26,.15)}),'(sin(vOP.x*260.)*sin(vOP.y*260.))*.0010+fb(vOP*26.)*.006');
  const jean=bump(Ph({vertexColors:true,roughness:.9,sheen:.5,sheenColor:C(.10,.10,.13)}),'sin((vOP.x+vOP.y)*300.)*.0008+fb(vOP*22.)*.006');
  const hairM=bump(Ph({vertexColors:true,roughness:.48,clearcoat:.18,clearcoatRoughness:.45,sheen:.4,sheenColor:C(.12,.13,.18)}),'n3(vec3(vOP.x*55.,vOP.y*7.,vOP.z*55.))*.010');
  const shoeM=bump(Ph({vertexColors:true,roughness:.5,clearcoat:.25,clearcoatRoughness:.4}),'fb(vOP*50.)*.0022'),soleM=Ph({vertexColors:true,roughness:.6});
  const g=new THREE.Group(),P={};
  const mat=n=>n==='head'||n.startsWith('gr')||n.startsWith('ha')&&n!=='hair'?skinM:n==='hair'?hairM:n.startsWith('le')?jean:n.startsWith('sh')?shoeM:n.startsWith('so')?soleM:cloth;
  const pv={};for(const p of info){const [o,n,c,f]=p.off,geo=new THREE.BufferGeometry(),A=(a,k)=>new THREE.BufferAttribute(new Float32Array(buf,a[0],a[1]),k);
    geo.setAttribute('position',A(o,3));geo.setAttribute('normal',A(n,3));geo.setAttribute('color',A(c,3));geo.setIndex(new THREE.BufferAttribute(new Uint32Array(buf,f[0],f[1]),1));
    const m=new THREE.Mesh(geo,mat(p.name));m.castShadow=m.receiveShadow=true;const h=new THREE.Group();h.add(m);P[p.name]=h;pv[p.name]=V(...p.pivot)}
  const at=(c,p)=>{P[c].position.copy(pv[c]).sub(p?pv[p]:V(0,0,0));(p?P[p]:g).add(P[c])};
  at('torso');at('head','torso');P.hair.position.set(0,0,0);P.head.add(P.hair);
  for(const s of'LR'){at('up'+s,'torso');at('fo'+s,'up'+s);at('ha'+s,'fo'+s);at('gr'+s,'fo'+s);P['gr'+s].visible=false;at('le'+s);at('sh'+s);at('so'+s)}
  const H=(x,y,z)=>V(x,y,z).sub(pv.head),hd=P.head,put=(m,x,y,z,sh=1)=>{m.position.copy(H(x,y,z));m.castShadow=!!sh;m.receiveShadow=true;hd.add(m);return m};
  // gözler
  const white=Ph({color:C(.86,.86,.84),roughness:.12,clearcoat:1,clearcoatRoughness:.04}),blk=Ph({color:C(.004,.004,.005),roughness:.06,clearcoat:1}),lidM=Ph({color:C(.70,.38,.21),roughness:.55,side:2});
  const eyes=[];for(const s of[-1,1]){const e=new THREE.Group();e.position.copy(H(s*.235,3.70,.47));hd.add(e);const b=new THREE.Mesh(new THREE.SphereGeometry(.205,48,32),white);b.receiveShadow=true;e.add(b);
    const pg=new THREE.Group();const pu=new THREE.Mesh(new THREE.SphereGeometry(.045,28,18),blk);pu.scale.z=.35;pu.position.z=.200;pg.add(pu);const gl=new THREE.Mesh(new THREE.SphereGeometry(.013,12,8),new THREE.MeshBasicMaterial({color:C(3,3,3)}));gl.position.set(.018,.018,.217);pg.add(gl);e.add(pg);
    const lid=up=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.217,40,20,0,Math.PI*2,0,Math.PI/2),lidM);const q=new THREE.Group();if(!up)m.rotation.x=Math.PI;q.add(m);m.castShadow=true;e.add(q);return q};e.userData={pg,pu,up:lid(1),dn:lid(0),s};eyes.push(e)}
  // kaşlar
  const brows=[-1,1].map(s=>{const c=new THREE.CatmullRomCurve3([V(-s*.17,-.02,.0),V(-s*.04,.045,.035),V(s*.10,.03,.01),V(s*.20,-.045,-.085)]);const m=new THREE.Mesh(new THREE.TubeGeometry(c,24,.048,12),hairM.clone());m.material.vertexColors=false;m.material.color=C(.012,.012,.016);const G=new THREE.Group();m.scale.set(1,1,.8);G.add(m);for(const q of[c.getPoint(0),c.getPoint(1)]){const k=new THREE.Mesh(new THREE.SphereGeometry(.048,14,10),m.material);k.position.copy(q);k.position.z*=.8;G.add(k)}G.position.copy(H(s*.25,3.99,.60));hd.add(G);G.userData={s,y:G.position.y};return G});
  // ağız: koyu iç + dil + üst diş, dudak halkası
  const mo=new THREE.Group();mo.position.copy(H(0,3.27,.535));mo.rotation.x=.10;hd.add(mo);
  const inM=new THREE.MeshStandardMaterial({color:C(.055,.008,.008),roughness:.7}),toM=Ph({color:C(.62,.12,.12),roughness:.35,clearcoat:.5}),teM=Ph({color:C(.85,.83,.78),roughness:.25,clearcoat:.6}),liM=Ph({color:C(.52,.20,.14),roughness:.45});
  let mGeo=null;const mIn=new THREE.Mesh(new THREE.BufferGeometry(),inM),mTo=new THREE.Mesh(new THREE.BufferGeometry(),toM),mTe=new THREE.Mesh(new THREE.BufferGeometry(),teM),mLi=new THREE.Mesh(new THREE.BufferGeometry(),liM);mo.add(mIn,mTo,mTe,mLi);
  const zf=(x,y)=>.055-.62*x*x-.16*y*y;                             // yüz eğriliği
  function mouth(w,op,smile,o=0){ // w yarı genişlik, op açıklık, smile -1..1, o yuvarlaklık
    w*=1-.35*o;const N=36,up=x=>smile*.10*(x*x-.35)+op*.32*(1-x*x)*(.55+.45*o),lo=x=>smile*.10*(x*x-.35)-op*.68*Math.pow(1-x*x,.75)-.004;
    const area=(fu,fl,dz)=>{const p=[],ix=[];for(let i=0;i<=N;i++){const x=i/N*2-1,a=fu(x),b=fl(x);for(let j=0;j<=6;j++){const y=lerp(b,a,j/6);p.push(x*w,y,zf(x*w,y)+dz)}}for(let i=0;i<N;i++)for(let j=0;j<6;j++){const a=i*7+j,b=a+7;ix.push(a,b,a+1,b,b+1,a+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g};
    for(const m of[mIn,mTo,mTe,mLi])m.geometry.dispose();
    mIn.geometry=area(up,lo,.004);mTe.visible=op>.07;mTe.geometry=area(up,x=>Math.max(lo(x),up(x)-Math.min(.055,op*.35)),.010);
    mTo.visible=op>.10;mTo.geometry=area(x=>Math.min(up(x),lo(x)+op*.34*Math.max(0,1-Math.pow(x*1.35,2))),lo,.012);
    const pts=[];for(let i=0;i<=20;i++){const x=i/20*2-1;pts.push(V(x*w,up(x),zf(x*w,up(x))+.004))}for(let i=1;i<20;i++){const x=1-i/20*2;pts.push(V(x*w,lo(x),zf(x*w,lo(x))+.004))}
    mLi.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,true),90,.013,8,true)}
  mouth(.21,.10,1);
  // ip + bağcık
  const strM=Ph({color:C(.035,.14,.075),roughness:.8}),T=P.torso;for(const s of[-1,1]){const c=new THREE.CatmullRomCurve3([V(s*.20,1.60,.56),V(s*.215,1.35,.665),V(s*.21,.98,.70)]);const m=new THREE.Mesh(new THREE.TubeGeometry(c,24,.027,10),strM);m.castShadow=true;T.add(m);const k=new THREE.Mesh(new THREE.CylinderGeometry(.034,.034,.13,14),Ph({color:C(.02,.07,.04),roughness:.35}));k.position.set(s*.21,.93,.70);k.castShadow=true;T.add(k)}
  const lac=Ph({color:C(.02,.02,.024),roughness:.8});for(const s of'LR')for(let i=0;i<4;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.021,.19,4,8),lac);m.rotation.set(0,i%2?.35:-.35,Math.PI/2);m.position.set(0,.335-i*.052,-.02+i*.085+.10);P['sh'+s].add(m)}
  // sakal: instancing kıl, "gür" 0..1
  const R=rng(9),hg=P.head.children[0].geometry,pa=hg.attributes.position,na=hg.attributes.normal,cand=[];for(let i=0;i<pa.count;i++){const x=pa.getX(i),y=pa.getY(i)+2.98,z=pa.getZ(i);const jaw=y<3.42+.25*sm(.42,.62,Math.abs(x))&&y>2.99&&z>-.02&&z>.02+.0*y;const lip=Math.abs(x)<.27&&y>3.19&&y<3.43;const mus=Math.abs(x)<.24&&y>3.375&&y<3.45&&z>.4;if((jaw&&!lip)||mus)cand.push(i)}
  const NB=7000,bg=new THREE.ConeGeometry(.0036,.062,4,1);bg.translate(0,.026,0);const bm=Ph({color:C(.016,.013,.013),roughness:.5});const be=new THREE.InstancedMesh(bg,bm,NB);be.castShadow=false;const o=new THREE.Object3D(),up=V(0,1,0);const BD=[];
  for(let i=0;i<NB;i++){const k=cand[Math.floor(R()*cand.length)],p=V(pa.getX(k)+(R()-.5)*.02,pa.getY(k)+(R()-.5)*.02,pa.getZ(k)+(R()-.5)*.012),n=V(na.getX(k),na.getY(k),na.getZ(k));const patch=noise(p.x*7+30,p.y*7+p.z*5+9);BD.push({p,n,r:R(),patch,a:R()*6.28,l:.6+R()*.7})}
  hd.add(be);let lastB=-1;const beard=(k,mess=1,len=1)=>{const key=k+mess*10+len*100;if(key===lastB)return;lastB=key;let c=0;for(const b of BD){const need=.55*b.r+.75*clamp((b.patch-.30)*1.9);if(need>k*1.45)continue;const d=b.n.clone().multiplyScalar(.35+.4*mess).add(V((Math.cos(b.a))*.55*mess,-1.0,Math.sin(b.a)*.4*mess)).normalize();o.position.copy(b.p);o.quaternion.setFromUnitVectors(up,d);o.scale.set(1,b.l*len,1);o.updateMatrix();be.setMatrixAt(c++,o.matrix)}be.count=c;be.instanceMatrix.needsUpdate=true};beard(.25);
  // mimik ve poz
  const F={smug:{b:[.03,-.22],l:.36,m:[.20,.05,1.1]},happy:{b:[.07,.05],l:.10,m:[.23,.20,1]},shock:{b:[.15,.12],l:-.02,m:[.13,.26,-.2,1]},angry:{b:[-.07,-.42],l:.30,m:[.19,.10,-1]},sad:{b:[.05,.38],l:.32,m:[.17,.02,-1]},neutral:{b:[0,0],l:.16,m:[.17,.015,.5]},think:{b:[.05,.18],l:.22,m:[.11,.01,-.3]}};
  const mix=(a,b,k)=>a.map((v,i)=>lerp(v,b[i]??0,k));
  function face(a,b='neutral',k=0,t=0,talk=0,look=[0,0],bl=1){const A=F[a],B=F[b],br=mix(A.b,B.b,k),m=mix([...A.m,0].slice(0,4),[...B.m,0].slice(0,4),k);const blink=bl&&((t+.7)%3.1)<.13?1:0,l=Math.max(blink,lerp(A.l,B.l,k));
    for(const e of eyes){e.userData.up.rotation.x=lerp(-.95,.62,l)-.1;e.userData.dn.rotation.x=lerp(.80,.10,blink)-.30*sm(.15,.4,l)*(1-blink);e.userData.pg.rotation.set(-look[1]*.45,look[0]*.55,0)}
    for(const w of brows){w.position.y=w.userData.y+br[0];w.rotation.z=w.userData.s*-br[1]}
    mouth(m[0],Math.max(m[1],talk*.30)*(talk>0?.55+.45*talk:1),m[2]*(1-.4*talk),m[3])}
  function pose(q={}){const r=(n,x=0,y=0,z=0)=>P[n].rotation.set(x,y,z);g.position.set(q.x||0,q.y||0,q.z||0);g.rotation.y=q.yaw||0;r('torso',q.lean||0,q.tw||0,q.ti||0);P.torso.position.y=1.1+(q.bob||0);r('head',q.hp||0,q.hy||0,q.hr||0);
    // kol: [öne/arkaya, yana aç, döndür, dirsek, bilek]
    for(const s of'LR'){const k=s==='L'?1:-1,a=q[s]||[0,0,0,0,0];P['up'+s].rotation.set(-a[0],k*(a[2]||0),k*a[1],'ZXY');P['fo'+s].rotation.set(-a[3],0,k*(a[5]||0),'XYZ');P['ha'+s].rotation.set(a[4]||0,0,0);P['ha'+s].visible=true;P['gr'+s].visible=false;}
    P.torso.children[0].scale.z=1+.012*Math.sin((q.t||0)*2.2)}
  // ters kinematik: bileği hedefe götür (karakter uzayı); up: avuçtaki nesnenin yukarı yönü
  const qI=new THREE.Quaternion();
  function ik(s,tg,o={}){const k=s==='L'?1:-1;g.updateMatrixWorld(true);const inv=g.matrixWorld.clone().invert(),tm=inv.clone().multiply(P.torso.matrixWorld),tq=new THREE.Quaternion().setFromRotationMatrix(tm);
    const S=P['up'+s].position.clone().applyMatrix4(tm),u0=P['fo'+s].position,f0=P['ha'+s].position,a=u0.length(),b=f0.length();let D=V(...tg).sub(S);const dl=Math.min(D.length(),(a+b)*.995);D.normalize();
    const h=V(...(o.hint||[k*.8,-1,-.2]));h.sub(D.clone().multiplyScalar(h.dot(D))).normalize();const ca=clamp((a*a+dl*dl-b*b)/(2*a*dl),-1,1),sa=Math.sqrt(1-ca*ca);const E=D.clone().multiplyScalar(ca*a).add(h.multiplyScalar(sa*a));const Fd=D.clone().multiplyScalar(dl).sub(E).normalize();
    const uq=new THREE.Quaternion().setFromUnitVectors(u0.clone().normalize(),E.clone().normalize().applyQuaternion(tq.clone().invert()));P['up'+s].quaternion.copy(uq);const w1=tq.clone().multiply(uq);const fq=new THREE.Quaternion().setFromUnitVectors(f0.clone().normalize(),Fd.clone().applyQuaternion(w1.clone().invert()));P['fo'+s].quaternion.copy(fq);
    const w2=w1.multiply(fq);const hs=[P['ha'+s],P['gr'+s]];hs[0].visible=!o.grip;hs[1].visible=!!o.grip;
    if(o.up){const Z=V(...o.up).normalize();let Y=(o.dir?V(...o.dir).normalize():Fd.clone()).multiplyScalar(-1);Y.sub(Z.clone().multiplyScalar(Y.dot(Z))).normalize();const X=Y.clone().cross(Z);const mq=new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X,Y,Z));for(const q of hs)q.quaternion.copy(w2.clone().invert().multiply(mq))}else for(const q of hs)q.quaternion.copy(qI)}
  face('happy');pose({L:[0,.05,0,.12],R:[0,.05,0,.12]});
  g.userData={P,face,pose,ik,eyes,beard,oil,skinM};return g}
