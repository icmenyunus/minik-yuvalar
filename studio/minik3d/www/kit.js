// Minik Yuvalar 3D ortak kiti: oda, ışık, gece/gündüz, akvaryum, kamera, renk. Bölümler: bolum/<ad>/scene.js
import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,makeStage,envFrom} from './stage.js';
export {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,envFrom};
export const V=(x,y,z)=>new THREE.Vector3(x,y,z),C=(r,g,b)=>new THREE.Color(r,g,b),M=o=>new THREE.MeshStandardMaterial(o),Ph=o=>new THREE.MeshPhysicalMaterial(o);
export const mesh=(g,m,p,sh=1)=>{const x=new THREE.Mesh(g,m);if(p)x.position.set(...p);x.castShadow=x.receiveShadow=!!sh;return x},box=(w,h,d,m,p,sh=1)=>mesh(new THREE.BoxGeometry(w,h,d),m,p,sh);
export function inst(geo,mat,n,fn,sh=1){const o=new THREE.Object3D(),I=new THREE.InstancedMesh(geo,mat,n),c=new THREE.Color();for(let i=0;i<n;i++){o.position.set(0,0,0);o.rotation.set(0,0,0);o.scale.set(1,1,1);const k=fn(o,i,c);o.updateMatrix();I.setMatrixAt(i,o.matrix);if(k)I.setColorAt(i,c)}I.castShadow=I.receiveShadow=!!sh;return I}
export const lathe=(p,n=48)=>new THREE.LatheGeometry(p.map(q=>new THREE.Vector2(...q)),n);
export function canvas(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
export const txt=(x,s,px,cx,cy,col,mw)=>{x.font=`bold ${px}px Poppins, sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillStyle=col;x.fillText(s,cx,cy,mw)};
export const soft=tex(64,64,(u,v)=>{const d=Math.hypot(u-.5,v-.5)*2;return[1,1,1,Math.pow(clamp(1-d),1.6)]});
export function points(n,size,color,op,add){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));const p=new THREE.Points(g,new THREE.PointsMaterial({size,map:soft,color,transparent:true,opacity:op,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending}));p.frustumCulled=false;return p}
export const setP=(p,fn)=>{const a=p.geometry.attributes.position;for(let i=0;i<a.count;i++)a.setXYZ(i,...fn(i));a.needsUpdate=true};
export const room=(sky,lights)=>q=>{const b=(x,y,z,w,h,d,k)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:C(...k),side:2}));m.position.set(x,y,z);q.add(m)};b(0,3,0,24,14,24,sky);for(const l of lights)b(...l)};
export const sun=(s,c,i,p,r=6,sh=1)=>{const L=new THREE.DirectionalLight(C(...c),i);L.position.set(...p);if(sh){L.castShadow=true;L.shadow.mapSize.set(2048,2048);Object.assign(L.shadow.camera,{left:-r,right:r,top:r,bottom:-r,far:40});L.shadow.normalBias=.02;L.shadow.bias=-.0004;L.shadow.radius=4}s.add(L,L.target);return L};
export const woodH=(u,v)=>{const y=v*6+.35*fbm(u*3,v*2,3);return .5+.5*Math.sin((y+1.6*fbm(u*1.2+9,v*5,4))*18)};
export const woodC=(a,b)=>(u,v)=>{const h=woodH(u,v),n=fbm(u*6,v*90,3),k=clamp(.25+.5*h*.6+.5*(n-.3));return[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)]};
export const woodMat=(a,b,rep=[1,1],ro=.55)=>M({map:tex(512,512,woodC(a,b),{srgb:1,repeat:rep}),normalMap:ntex(512,512,(u,v)=>.5*fbm(u*8,v*110,3)+.12*woodH(u,v),1.4,{repeat:rep}),roughness:ro});
export const noao=o=>{o.traverse(q=>{q.userData.noao=1;q.castShadow=false});return o};      // saydam parçalar: AO ve gölgeye girmez
export async function kit(W,H,EV){
  const cam=new THREE.PerspectiveCamera(30,W/H,.05,120),mk=()=>new THREE.Scene(),st=makeStage(W,H,mk(),cam),R=st.r;
  const ov=st.ao.overrideVisibility.bind(st.ao);st.ao.overrideVisibility=()=>{ov();st.ao.scene.traverse(o=>{if(o.userData.noao)o.visible=false})};
  // zamanlar: w(cümle,'kelime başı') → o kelimenin saniyesi; at(t) → [cümle no, cümle içi süre, 0..1]
  const S_=EV.spans,nz=x=>x.replace(/İ/g,'i').replace(/I/g,'ı').toLowerCase().replace(/^["'.,!?]+|["'.,!?:;]+$/g,''),w=(i,p,n=0)=>{let c=0;for(const q of EV.words[i])if(nz(q[2]).startsWith(p)){if(c===n)return q[0];c++}throw Error('kelime yok: '+i+' '+p)},at=t=>{let i=0;while(i<S_.length-1&&t>=S_[i][1])i++;return[i,t-S_[i][0],clamp((t-S_[i][0])/(S_[i][1]-S_[i][0]))]};
  const look=(p,l,f=30,off=.05)=>{cam.fov=f;cam.position.set(...p);cam.lookAt(...l);cam.setViewOffset(W,H,0,H*(off+(window.OFF||0)),W,H);cam.updateProjectionMatrix()},mx=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k)),G=st.gr.uniforms;
  const grade=(l,g,s,c,v,ex=1.1,bs=.24,bt=.92)=>{G.uLift.value.set(...l);G.uGain.value.set(...g);G.uSat.value=s;G.uCon.value=c;G.uVig.value=v;R.toneMappingExposure=ex;st.bl.strength=bs;st.bl.threshold=bt};
  let cur=null;const use=s=>{if(cur!==s){cur=s;st.c.passes[0].scene=s;st.ao.scene=s}},render=()=>{cur.updateMatrixWorld(true);cam.updateMatrixWorld();st.c.render()};
  const show=(o,k)=>{o.visible=k>.001;o.scale.setScalar(Math.max(.001,k))},pop=(t,e,d=.45)=>t<e?0:back((t-e)/d);
  // ekrandaki kutu: nesnenin noktalarından
  const boxOf=pts=>{const b=[1e9,1e9,-1e9,-1e9];for(const q of pts){const p=q.clone().project(cam),x=p.x*.5+.5,y=.5-p.y*.5;b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.max(b[2],x);b[3]=Math.max(b[3],y)}return b};
  // sıcak salon (zemin y=-.12, duvar z=-7, pencere solda arkada, bitki sağda). night(0 gündüz..1 gece)
  function oda(o={}){const S=mk();let win;S.background=C(.42,.31,.22);S.fog=new THREE.Fog(C(.62,.47,.33),13,46);
    S.environment=envFrom(R,room([.50,.40,.31],[[0,-2.8,0,24,.1,24,[.26,.15,.08]],[-4,4,-11,5,6,.2,[9,7.2,5]],[9,6,6,.2,4,6,[2.4,2.2,2.0]],[0,8.8,0,24,.1,24,[.75,.68,.6]]]));S.environmentIntensity=.62;
  const par=woodMat([.20,.105,.05],[.40,.235,.12],[1,1],.42);const pl=inst(new THREE.BoxGeometry(3.4,.08,.62),par,420,(o,i,c)=>{const j=i%30,k=Math.floor(i/30);o.position.set(-22+k*3.42+(j%3)*1.14,-.16,-8+j*.635);c.setHSL(.07,.25,.55+.35*noise(i*3.3,1));return 1});S.add(pl);
   S.add(mesh(new THREE.PlaneGeometry(40,16),M({color:C(.60,.46,.33),roughness:.95,normalMap:ntex(512,512,(u,v)=>fbm(u*130,v*60,3),.55)}),[0,7,-7]));S.add(box(40,.7,.14,M({color:C(.74,.68,.6),roughness:.5}),[0,.2,-6.93]));
   // pencere: gökyüzü + bulanık bahçe
   const sky=tex(256,320,(u,v)=>{const h=.16+.12*fbm(u*5,1,3),t=fbm(u*9+3,v*9,4);if(v<h){const k=.5+t;return[.30*k,.42*k,.13*k]}const s=(v-h)/(1-h),c=sm(.45,.7,fbm(u*4,v*5+3,5));return[lerp(lerp(1,.62,s),1,c),lerp(lerp(.86,.78,s),.97,c),lerp(lerp(.62,.92,s),.90,c)]},{srgb:1});
   win=new THREE.Mesh(new THREE.PlaneGeometry(5,6.2),new THREE.MeshBasicMaterial({map:sky,color:C(1.45,1.35,1.2),fog:false}));win.position.set(-3.6,6.0,-6.9);S.add(win);const fr=M({color:C(.80,.76,.70),roughness:.45});for(const x of[-6.15,-3.6,-1.05])S.add(box(.2,6.5,.24,fr,[x,6,-6.82]));for(const y of[2.85,6.6,9.15])S.add(box(5.3,.2,.24,fr,[-3.6,y,-6.82]));S.add(box(5.9,.16,.7,fr,[-3.6,2.72,-6.6]));
   // perde (yer değiştirmeli)
   for(const sx of[-1,1]){const g=new THREE.PlaneGeometry(1.7,8.4,90,30),a=g.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i);a.setZ(i,.16*Math.sin(x*15+.6*Math.sin(y*.7))+.05*fbm(x*4,y,2))}g.computeVertexNormals();const m=mesh(g,new THREE.MeshPhysicalMaterial({color:C(.62,.30,.17),roughness:.9,side:2,sheen:.6,sheenColor:C(.9,.5,.3)}),[-3.6+sx*3.15,5.6,-6.35]);S.add(m)}
   // salon bitkisi (instancing yaprak)
   const lg=new THREE.PlaneGeometry(.5,1.5,6,14),la=lg.attributes.position;for(let i=0;i<la.count;i++){const y=la.getY(i)/1.5+.5,x=la.getX(i);la.setXYZ(i,x*Math.pow(Math.sin(Math.PI*clamp(.06+y*.94)),.7),y*1.5,.35*y*y*1.2-Math.abs(x)*.35)}lg.computeVertexNormals();const r=rng(3);
   S.add(inst(lg,M({color:C(.13,.27,.075),roughness:.45,side:2}),46,(o,i,c)=>{const a=i*2.4,h=1.6+2.6*(i/46);o.position.set(6.1+Math.cos(a)*.15,h,-5.0+Math.sin(a)*.15);o.rotation.set(0,a,0);o.rotateX(.5+.6*r());o.scale.setScalar(.8+r()*.6);c.setHSL(.28,.3,.5+r()*.4);return 1}));S.add(mesh(new THREE.CylinderGeometry(.85,.62,1.6,36),M({color:C(.78,.74,.68),roughness:.4}),[6.1,.7,-5]));
    const day=sun(S,[1,.80,.56],2.5,o.gunes||[-6.5,8.5,4.5],8),moon=sun(S,[.45,.60,1],0,[-5,9,3],8,0),wc=win.material.color.clone(),bg=S.background.clone(),fg=S.fog.color.clone();
    const night=n=>{day.intensity=2.5*(1-n)*(1-n);moon.intensity=1.15*n;S.environmentIntensity=lerp(.62,.26,n);win.material.color.copy(wc).lerp(C(.05,.09,.22),n);S.background.copy(bg).lerp(C(.02,.03,.07),n);S.fog.color.copy(fg).lerp(C(.03,.045,.10),n)};
    return{S,day,moon,win,night}}
  return{cam,R,mk,st,w,at,spans:S_,look,mx,grade,use,render,show,pop,boxOf,oda,get cur(){return cur}}}
