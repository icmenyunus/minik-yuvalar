import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,loadTortoise,makeStage,envFrom} from './stage.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),C=(r,g,b)=>new THREE.Color(r,g,b),FOOT=.445;
const M=(o)=>new THREE.MeshStandardMaterial(o);
const mesh=(g,m,p,sh=1)=>{const x=new THREE.Mesh(g,m);if(p)x.position.set(...p);x.castShadow=x.receiveShadow=!!sh;return x};
const box=(w,h,d,m,p,sh=1)=>mesh(new THREE.BoxGeometry(w,h,d),m,p,sh);
function inst(geo,mat,n,fn,sh=1){const o=new THREE.Object3D(),I=new THREE.InstancedMesh(geo,mat,n),c=new THREE.Color();for(let i=0;i<n;i++){o.position.set(0,0,0);o.rotation.set(0,0,0);o.scale.set(1,1,1);const k=fn(o,i,c);o.updateMatrix();I.setMatrixAt(i,o.matrix);if(k)I.setColorAt(i,c)}I.castShadow=I.receiveShadow=!!sh;return I}
const soft=(()=>{const t=tex(64,64,(u,v)=>{const d=Math.hypot(u-.5,v-.5)*2;return[1,1,1,Math.pow(clamp(1-d),1.6)]});return t})();
function points(n,size,color,op,add=0){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));const p=new THREE.Points(g,new THREE.PointsMaterial({size,map:soft,color,transparent:true,opacity:op,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending}));p.frustumCulled=false;return p}
const setP=(p,fn)=>{const a=p.geometry.attributes.position;for(let i=0;i<a.count;i++){const q=fn(i);a.setXYZ(i,q[0],q[1],q[2])}a.needsUpdate=true};
// ---------- dokular ----------
const woodH=(u,v)=>{const y=v*6+.35*fbm(u*3,v*2,3);return .5+.5*Math.sin((y+1.6*fbm(u*1.2+9,v*5,4))*18)};
const woodC=(a,b)=>(u,v)=>{const h=woodH(u,v),n=fbm(u*6,v*90,3),k=clamp(.25+.5*h*.6+.5*(n-.3));return[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)]};
const woodMat=(a,b,rep=[1,1],ro=.55)=>M({map:tex(512,512,woodC(a,b),{srgb:1,repeat:rep}),normalMap:ntex(512,512,(u,v)=>.5*fbm(u*8,v*110,3)+.12*woodH(u,v),1.4,{repeat:rep}),roughness:ro});
export async function build(W,H,EV){
  const cam=new THREE.PerspectiveCamera(30,W/H,.1,120),A=new THREE.Scene(),B=new THREE.Scene(),st=makeStage(W,H,A,cam),R=st.r;
  const T=await loadTortoise(),{P,frost,lid}=T.userData;
  // =================== A: KARLI BALKON ===================
  A.background=C(.40,.48,.60);A.fog=new THREE.Fog(C(.40,.48,.60),7,34);
  A.environment=envFrom(R,q=>{q.add(new THREE.Mesh(new THREE.SphereGeometry(20,32,16),new THREE.ShaderMaterial({side:2,vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;void main(){float y=normalize(p).y;vec3 c=mix(vec3(.30,.36,.46),vec3(.62,.74,.95),smoothstep(-.1,.8,y));gl_FragColor=vec4(y<-.05?vec3(.32,.35,.40):c*1.15,1.);}'})));const w=new THREE.Mesh(new THREE.BoxGeometry(.1,5,3),new THREE.MeshBasicMaterial({color:C(9,4.6,1.7)}));w.position.set(-8,2,-5);q.add(w)});
  A.environmentIntensity=.75;
  {const tileN=ntex(1024,1024,(u,v)=>{const a=(u*6)%1,b=(v*6)%1,e=Math.min(a,1-a,b,1-b);return sm(0,.03,e)*.5+.12*fbm(u*60,v*60,3)},3,{repeat:[2,2]}),tileC=tex(512,512,(u,v)=>{const a=(u*6)%1,b=(v*6)%1,e=Math.min(a,1-a,b,1-b),n=.75+.4*fbm(u*14,v*14,4),k=noise(Math.floor(u*6)*7.7,Math.floor(v*6)*3.1)*.12+.9,g=lerp(.35,1,sm(.0,.025,e));return[.50*n*k*g,.45*n*k*g,.42*n*k*g]},{srgb:1,repeat:[2,2]});
   const f=mesh(new THREE.PlaneGeometry(24,12),M({map:tileC,normalMap:tileN,roughness:.5}),[0,0,0]);f.rotation.x=-Math.PI/2;A.add(f);
   // kar: yer değiştirme (displacement)
   const sg=new THREE.PlaneGeometry(24,12,300,150),a=sg.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),d=Math.hypot(x*.62,(-y)*.95);let h=.42*fbm(x*.55+4,y*.55,4)-.215+.16*sm(1.0,4.2,d)+.40*sm(-1.6,-3.0,-y)-.24*(1-sm(.9,2.0,d));h+=.025*fbm(x*5,y*5,3);a.setZ(i,h)}sg.computeVertexNormals();
   const snowM=new THREE.MeshPhysicalMaterial({color:C(.60,.66,.77),roughness:.78,normalMap:ntex(512,512,(u,v)=>fbm(u*70,v*70,3),1.3,{repeat:[8,4]}),sheen:.4,sheenColor:C(.6,.75,1)});const s=mesh(sg,snowM);s.rotation.x=-Math.PI/2;A.add(s);
   const iron=M({color:C(.07,.075,.085),roughness:.45,metalness:.8});
   A.add(inst(new THREE.CylinderGeometry(.045,.045,2.5,10),iron,49,(o,i)=>{o.position.set(-12+i*.5,1.3,-3.6)}));A.add(box(24,.12,.16,iron,[0,2.56,-3.6]),box(24,.08,.1,iron,[0,.22,-3.6]));
   const cg=new THREE.CapsuleGeometry(.12,23.6,6,160),ca=cg.attributes.position;for(let i=0;i<ca.count;i++){const y=ca.getY(i),n=.75+.7*fbm(y*1.6+3,1,3);ca.setX(i,ca.getX(i)*n*1.05);ca.setZ(i,ca.getZ(i)*n*.95)}cg.computeVertexNormals();const cap=mesh(cg,snowM,[0,2.69,-3.6]);cap.rotation.z=Math.PI/2;A.add(cap);
   // şehir (instancing)
   const win=tex(256,512,(u,v)=>{const a=(u*8)%1,b=(v*18)%1,i=Math.floor(u*8),j=Math.floor(v*18),on=noise(i*9.3+.5,j*5.1+.5)>.60&&a>.24&&a<.76&&b>.25&&b<.78,w=a>.24&&a<.76&&b>.25&&b<.78;return on?[1,.72,.36]:w?[.03,.04,.06]:[0,0,0]},{srgb:1});
   const bl=tex(256,512,(u,v)=>{const a=(u*8)%1,b=(v*18)%1,w=a>.24&&a<.76&&b>.25&&b<.78;return w?[.10,.13,.18]:[.42,.40,.40]},{srgb:1});
   const r=rng(5);A.add(inst(new THREE.BoxGeometry(1,1,1),M({map:bl,emissive:C(1,1,1),emissiveMap:win,emissiveIntensity:1.1,roughness:.9}),34,(o,i,c)=>{const z=-13-r()*16,h=5+r()*11;o.position.set(-20+i*1.25+r()*2,h/2-7,z);o.scale.set(3+r()*2.5,h,3);o.rotation.y=(r()-.5)*.3;c.setHSL(.06+r()*.05,.2,.55+r()*.3);return 1},0));
   // sıcak balkon kapısı (ev içi) — soldan sıcak ışık
   const wall=M({color:C(.62,.58,.54),roughness:.95,normalMap:ntex(512,512,(u,v)=>fbm(u*50,v*50,4),2,{repeat:[2,2]})});A.add(box(.4,9,12,wall,[-5.4,4.4,-3.2]));
   const door=new THREE.Mesh(new THREE.PlaneGeometry(2.4,5.2),new THREE.MeshBasicMaterial({color:C(2.0,1.12,.50)}));door.position.set(-5.18,2.8,-1.2);door.rotation.y=Math.PI/2;A.add(door);const fr=M({color:C(.75,.74,.72),roughness:.5});for(const z of[-2.45,-1.2,.05])A.add(box(.14,5.4,.14,fr,[-5.14,2.8,z]));A.add(box(.14,.14,2.6,fr,[-5.14,5.45,-1.2]),box(.14,.3,2.6,fr,[-5.14,.2,-1.2]));
   const wl=new THREE.PointLight(C(1,.55,.22),26,11,1.6);wl.position.set(-4.3,2.2,-.8);A.add(wl);
   // saksı + donmuş yaprak + boş kap
   const terra=M({color:C(.42,.17,.09),roughness:.85,normalMap:ntex(256,256,(u,v)=>fbm(u*30,v*30,3),1.4)});
   const pot=mesh(new THREE.LatheGeometry([[0,0],[.42,0],[.58,.95],[.68,.95],[.68,1.15],[.58,1.15],[.55,1.0],[0,1.0]].map(p=>new THREE.Vector2(...p)),40),terra,[2.6,.02,-2.2]);A.add(pot);const sn=mesh(new THREE.SphereGeometry(.58,30,14,0,7,0,Math.PI/2),snowM,[2.6,1.02,-2.2]);sn.scale.y=.42;A.add(sn);
   const tw=M({color:C(.11,.075,.05),roughness:.95});for(let i=0;i<7;i++){const k=new THREE.CatmullRomCurve3([V(0,0,0),V(Math.cos(i)*.15,.6,Math.sin(i)*.15),V(Math.cos(i*1.9)*.5,1.1+.25*(i%3),Math.sin(i*1.9)*.5)]);A.add(mesh(new THREE.TubeGeometry(k,14,.024,6),tw,[2.6,1.05,-2.2]))}
   const L=new THREE.DirectionalLight(C(.72,.84,1),1.9);L.position.set(4.5,7,4);L.castShadow=true;L.shadow.mapSize.set(2048,2048);Object.assign(L.shadow.camera,{left:-6,right:6,top:6,bottom:-6,far:25});L.shadow.normalBias=.02;L.shadow.bias=-.0004;L.shadow.radius=5;A.add(L);}
  const r1=rng(11),SN=Array.from({length:1000},()=>[(r1()-.5)*13,r1()*7,(r1()-.5)*13,.75+r1()*.7,r1()*6.3]);const snowP=points(1000,.075,C(1,1,1),.9);A.add(snowP);
  const breath=points(26,.55,C(.9,.95,1),.11);A.add(breath);
  // =================== B: SICAK YUVA ===================
  B.background=C(.42,.31,.22);B.fog=new THREE.Fog(C(.62,.47,.33),13,46);
  B.environment=envFrom(R,q=>{const b=(x,y,z,w,h,d,c)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:c,side:2}));m.position.set(x,y,z);q.add(m)};b(0,3,0,24,12,24,C(.50,.40,.31));b(0,-2.8,0,24,.1,24,C(.26,.15,.08));b(-4,4,-11,5,6,.2,C(9,7.2,5));b(9,6,6,.2,4,6,C(2.4,2.2,2.0));b(0,8.8,0,24,.1,24,C(.75,.68,.6))});B.environmentIntensity=.62;
  {const par=woodMat([.20,.105,.05],[.40,.235,.12],[1,1],.42);const pl=inst(new THREE.BoxGeometry(3.4,.08,.62),par,420,(o,i,c)=>{const j=i%30,k=Math.floor(i/30);o.position.set(-22+k*3.42+(j%3)*1.14,-.16,-8+j*.635);c.setHSL(.07,.25,.55+.35*noise(i*3.3,1));return 1});B.add(pl);
   B.add(mesh(new THREE.PlaneGeometry(40,16),M({color:C(.60,.46,.33),roughness:.95,normalMap:ntex(512,512,(u,v)=>fbm(u*130,v*60,3),.55)}),[0,7,-7]));B.add(box(40,.7,.14,M({color:C(.74,.68,.6),roughness:.5}),[0,.2,-6.93]));
   // pencere: gökyüzü + bulanık bahçe
   const sky=tex(256,320,(u,v)=>{const h=.16+.12*fbm(u*5,1,3),t=fbm(u*9+3,v*9,4);if(v<h){const k=.5+t;return[.30*k,.42*k,.13*k]}const s=(v-h)/(1-h),c=sm(.45,.7,fbm(u*4,v*5+3,5));return[lerp(lerp(1,.62,s),1,c),lerp(lerp(.86,.78,s),.97,c),lerp(lerp(.62,.92,s),.90,c)]},{srgb:1});
   const w=new THREE.Mesh(new THREE.PlaneGeometry(5,6.2),new THREE.MeshBasicMaterial({map:sky,color:C(1.45,1.35,1.2),fog:false}));w.position.set(-3.6,6.0,-6.9);B.add(w);const fr=M({color:C(.80,.76,.70),roughness:.45});for(const x of[-6.15,-3.6,-1.05])B.add(box(.2,6.5,.24,fr,[x,6,-6.82]));for(const y of[2.85,6.6,9.15])B.add(box(5.3,.2,.24,fr,[-3.6,y,-6.82]));B.add(box(5.9,.16,.7,fr,[-3.6,2.72,-6.6]));
   // perde (yer değiştirmeli)
   for(const sx of[-1,1]){const g=new THREE.PlaneGeometry(1.7,8.4,90,30),a=g.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i);a.setZ(i,.16*Math.sin(x*15+.6*Math.sin(y*.7))+.05*fbm(x*4,y,2))}g.computeVertexNormals();const m=mesh(g,new THREE.MeshPhysicalMaterial({color:C(.62,.30,.17),roughness:.9,side:2,sheen:.6,sheenColor:C(.9,.5,.3)}),[-3.6+sx*3.15,5.6,-6.35]);B.add(m)}
   // salon bitkisi (instancing yaprak)
   const lg=new THREE.PlaneGeometry(.5,1.5,6,14),la=lg.attributes.position;for(let i=0;i<la.count;i++){const y=la.getY(i)/1.5+.5,x=la.getX(i);la.setXYZ(i,x*Math.pow(Math.sin(Math.PI*clamp(.06+y*.94)),.7),y*1.5,.35*y*y*1.2-Math.abs(x)*.35)}lg.computeVertexNormals();const r=rng(3);
   B.add(inst(lg,M({color:C(.13,.27,.075),roughness:.45,side:2}),46,(o,i,c)=>{const a=i*2.4,h=1.6+2.6*(i/46);o.position.set(6.1+Math.cos(a)*.15,h,-5.0+Math.sin(a)*.15);o.rotation.set(0,a,0);o.rotateX(.5+.6*r());o.scale.setScalar(.8+r()*.6);c.setHSL(.28,.3,.5+r()*.4);return 1}));B.add(mesh(new THREE.CylinderGeometry(.85,.62,1.6,36),M({color:C(.78,.74,.68),roughness:.4}),[6.1,.7,-5]));
   const S=new THREE.DirectionalLight(C(1,.80,.56),2.5);S.position.set(-6.5,8.5,4.5);S.castShadow=true;S.shadow.mapSize.set(2048,2048);Object.assign(S.shadow.camera,{left:-8,right:8,top:8,bottom:-8,far:32});S.shadow.normalBias=.025;S.shadow.bias=-.0004;S.shadow.radius=4;B.add(S);}
  // tahta yuva
  const TW=7.6,TD=5.0,wood=woodMat([.46,.30,.165],[.58,.40,.23],[1,.35],.6);
  {const h=1.15;for(const z of[-TD/2,TD/2])B.add(box(TW+.36,z>0?.42:h,.2,wood,[0,(z>0?.42:h)/2-.1,z]));for(const x of[-TW/2,TW/2])B.add(box(.2,h*.85,TD,wood,[x,h*.85/2-.1,0]));B.add(box(TW,.1,TD,woodMat([.50,.36,.21],[.66,.50,.31],[3,2],.7),[0,-.05,0]));
   const br=M({color:C(.6,.45,.2),metalness:1,roughness:.35});B.add(inst(new THREE.SphereGeometry(.05,12,8),br,8,(o,i)=>{o.position.set((i%2?1:-1)*(TW/2-.25),.02+.18*(Math.floor(i/2)%2),TD/2+.1);o.scale.z=.4}))}
  // toprak (displacement)
  const soilG=new THREE.Group();B.add(soilG);const sN=220,sM=130,sg=new THREE.PlaneGeometry(TW-.2,TD-.2,sN,sM);sg.rotateX(-Math.PI/2);const sa=sg.attributes.position,base=new Float32Array(sa.count);for(let i=0;i<sa.count;i++){const x=sa.getX(i),z=sa.getZ(i);base[i]=.22*(fbm(x*.7+3,z*.7,4)-.47)+.055*fbm(x*6,z*6,3)}
  const soilC=tex(512,512,(u,v)=>{const n=fbm(u*26,v*26,5),m=noise(u*170,v*170);const k=.45+1.0*n+.25*(m-.5);return m>.93?[.42,.31,.19]:[.225*k,.130*k,.070*k]},{srgb:1,repeat:[3,2]});
  const soil=mesh(sg,M({map:soilC,roughness:1,normalMap:ntex(512,512,(u,v)=>fbm(u*60,v*60,4)+.4*noise(u*170,v*170),4,{repeat:[3,2]})}));soilG.add(soil);
  const soilH=(x,z)=>.22*(fbm(x*.7+3,z*.7,4)-.47)+.055*fbm(x*6,z*6,3),r2=rng(8);
  soilG.add(inst(new THREE.IcosahedronGeometry(.045,1),M({roughness:.9}),620,(o,i,c)=>{const x=(r2()-.5)*7.1,z=(r2()-.5)*4.6;o.position.set(x,soilH(x,z)+.005,z);o.scale.set(.5+r2(),.4+r2()*.6,.5+r2());o.rotation.y=r2()*6;c.setHSL(.07+r2()*.03,.25,.06+r2()*.13);return 1}));
  soilG.add(inst(new THREE.BoxGeometry(.20,.022,.06),M({roughness:.95}),420,(o,i,c)=>{const x=(r2()-.5)*7.1,z=(r2()-.5)*4.6;o.position.set(x,soilH(x,z)+.015,z);o.rotation.set((r2()-.5)*.6,r2()*6,(r2()-.5)*.6);o.scale.setScalar(.5+r2()*.8);c.setHSL(.075,.45,.10+r2()*.12);return 1}));
  let lastDig=-1;const setDig=k=>{if(Math.abs(k-lastDig)<.002)return;lastDig=k;for(let i=0;i<sa.count;i++){const x=sa.getX(i),z=sa.getZ(i),d=Math.hypot((x-1.05)*1.0,z*.72),b=Math.hypot((x+.3)*.8,z*.7);let h=base[i]-.34*k*Math.exp(-d*d/.26);h+=.20*k*Math.exp(-Math.pow(d-1.0,2)/.06)*(x<1.35?.5:1);sa.setY(i,h)}sa.needsUpdate=true;sg.computeVertexNormals()};
  // ısı lambası
  const metal=M({color:C(.80,.80,.82),metalness:1,roughness:.24}),dark=M({color:C(.05,.05,.055),roughness:.5,metalness:.3});
  const heat=new THREE.Group();{const c=new THREE.CatmullRomCurve3([V(0,0,0),V(0,2.6,0),V(.12,3.5,.12),V(.75,3.95,.6),V(1.35,3.6,1.1)]);heat.add(mesh(new THREE.TubeGeometry(c,60,.055,12),dark));heat.add(mesh(new THREE.BoxGeometry(.34,.5,.42),dark,[0,.05,0]));
   const d=new THREE.Group();d.position.set(1.35,3.6,1.1);d.add(mesh(new THREE.LatheGeometry([[.0,.12],[.16,.12],[.2,.0],[.24,-.12],[.62,-.52],[.80,-.86],[.77,-.86],[.60,-.5],[.2,-.12],[0,-.1]].map(p=>new THREE.Vector2(...p)),56),new THREE.MeshStandardMaterial({color:C(.78,.36,.16),metalness:.85,roughness:.32,side:2})));const bu=new THREE.Mesh(new THREE.SphereGeometry(.27,32,20),new THREE.MeshBasicMaterial({color:C(1,1,1)}));bu.position.y=-.46;d.add(bu);d.rotation.set(.18,0,.22);heat.add(d);heat.userData={bu}}
  heat.position.set(-3.15,.95,-2.45);B.add(heat);const hs=new THREE.SpotLight(C(1,.50,.18),0,12,.62,.75,1.4);hs.position.set(-1.75,4.0,-1.3);hs.target.position.set(-1.0,0,.0);hs.castShadow=true;hs.shadow.mapSize.set(1024,1024);hs.shadow.normalBias=.02;B.add(hs,hs.target);
  const cone=new THREE.Mesh(new THREE.ConeGeometry(1.9,3.7,48,1,true),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,blending:THREE.AdditiveBlending,uniforms:{k:{value:0}},vertexShader:'varying float y;varying vec3 n,e;void main(){y=uv.y;vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);e=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:'uniform float k;varying float y;varying vec3 n,e;void main(){float f=pow(abs(dot(n,e)),1.6);gl_FragColor=vec4(vec3(1.,.55,.22)*k*f*y*y*.30,1.);}'}));cone.position.set(-1.35,2.0,-.72);cone.rotation.set(.18,0,.22);B.add(cone);
  // güneş (UVB) lambası
  const uvb=new THREE.Group();{uvb.add(mesh(new THREE.CylinderGeometry(.05,.05,2.9,14),metal,[-1.25,1.45,0]),mesh(new THREE.CylinderGeometry(.05,.05,2.9,14),metal,[1.25,1.45,0]));const hd=new THREE.Group();hd.position.set(0,2.9,.45);const sh=mesh(new THREE.CylinderGeometry(.42,.42,2.9,40,1,true,Math.PI*.5,Math.PI),new THREE.MeshStandardMaterial({color:C(.92,.92,.95),metalness:.6,roughness:.28,side:2}));sh.rotation.set(0,0,Math.PI/2);const q=new THREE.Group();q.add(sh);q.rotation.x=0;hd.add(q);const tb=new THREE.Mesh(new THREE.CylinderGeometry(.10,.10,2.65,20),new THREE.MeshBasicMaterial({color:C(1,1,1)}));tb.rotation.z=Math.PI/2;tb.position.y=-.06;hd.add(tb);uvb.add(hd);uvb.userData={tb,sh}}
  uvb.position.set(1.75,.95,-2.45);B.add(uvb);const ul=new THREE.SpotLight(C(.80,.84,1),0,11,.95,.9,1.3);ul.position.set(1.75,3.8,-1.8);ul.target.position.set(1.2,0,.4);B.add(ul,ul.target);
  // karahindiba + yeşillik
  const jag=new THREE.Shape();{const pts=[];const n=7;for(let i=0;i<=n;i++){const y=i/n,w=.03+.15*Math.sin(Math.PI*Math.min(1,.12+y*.88))*(.5+.8*y);pts.push([w,y*1.1]);if(i<n)pts.push([w*.42,y*1.1+.055])}jag.moveTo(0,0);for(const p of pts)jag.lineTo(p[0],p[1]);jag.lineTo(0,1.2);for(const p of pts.reverse())jag.lineTo(-p[0],p[1]);jag.closePath()}
  const jg=new THREE.ShapeGeometry(jag,1);{const s=jg.toNonIndexed(),a=s.attributes.position;for(let i=0;i<a.count;i++){const y=a.getY(i),x=a.getX(i);a.setZ(i,.42*y*y-Math.abs(x)*.5)}s.computeVertexNormals();jg.copy(s)}
  const leafM=new THREE.MeshPhysicalMaterial({color:C(.20,.40,.075),roughness:.5,side:2,sheen:.3,sheenColor:C(.5,.8,.2)});const food=new THREE.Group();B.add(food);const FX=1.95,FZ=.35,plants=[[.0,0,1],[.75,-.55,.8],[.95,.45,.9],[.35,.85,.75],[1.35,-.1,.8]];const r3=rng(21);
  const LV=[];for(const[px,pz,ps]of plants)for(let i=0;i<13;i++)LV.push([FX+px,FZ+pz,i/13*6.28+r3()*.4,.55+r3()*.55,ps*(.62+r3()*.45)]);
  const leaves=inst(jg,leafM,LV.length,(o,i,c)=>{const[x,z,a,t,s]=LV[i];o.position.set(x,soilH(x,z)+.02,z);o.rotation.set(0,a,0);o.rotateX(t);o.scale.setScalar(s);c.setHSL(.26+r3()*.05,.35,.55+r3()*.4);return 1});food.add(leaves);
  const FL=[];for(const[px,pz,ps]of plants)for(let k=0;k<2;k++){const a=r3()*6.28,h=(.75+r3()*.55)*ps,b=V(FX+px,soilH(FX+px,FZ+pz),FZ+pz),e=b.clone().add(V(Math.cos(a)*.28,h,Math.sin(a)*.28));FL.push(e);food.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([b,b.clone().lerp(e,.5).add(V(0,.1,0)),e]),12,.018,7),M({color:C(.35,.42,.13),roughness:.6})))}
  const pg=new THREE.PlaneGeometry(.034,.17,1,3);pg.translate(0,.085,0);food.add(inst(pg,M({color:C(1,.66,.03),emissive:C(.35,.18,0),roughness:.6,side:2}),FL.length*90,(o,i,c)=>{const e=FL[Math.floor(i/90)],j=i%90,q=j/90,a=j*2.39996;o.position.copy(e);o.rotation.set(0,a,0,'YXZ');o.rotateX(1.35-1.25*(1-q));o.scale.setScalar(.6+.55*q);c.setHSL(.125-.02*q,1,.55+.1*r3());return 1}));
  // su kabı
  const bowl=new THREE.Group();{bowl.add(mesh(new THREE.LatheGeometry([[0,0],[.95,0],[1.12,.24],[1.10,.29],[1.02,.28],[.86,.10],[0,.08]].map(p=>new THREE.Vector2(...p)),72),new THREE.MeshPhysicalMaterial({color:C(.44,.20,.115),roughness:.45,clearcoat:.5,clearcoatRoughness:.25,normalMap:ntex(256,256,(u,v)=>fbm(u*26,v*26,3),1)})));const wN=ntex(256,256,(u,v)=>{const q=6.28318;return .20*Math.sin((3*u+2*v)*q)+.16*Math.sin((5*u-4*v)*q+1.3)+.12*Math.sin((-7*u+6*v)*q+2.1)+.08*Math.sin((11*u+9*v)*q+.5)},1.2);const w=mesh(new THREE.CircleGeometry(.985,64),new THREE.MeshPhysicalMaterial({color:C(.05,.15,.17),roughness:.22,metalness:0,normalMap:wN,normalScale:new THREE.Vector2(.10,.10),envMapIntensity:.18,specularIntensity:.35}),[0,.215,0]);w.rotation.x=-Math.PI/2;w.castShadow=false;bowl.add(w);bowl.userData={wN}}B.add(bowl);
  // taşlar
  const rockT=tex(512,512,(u,v)=>{const n=fbm(u*9,v*9,5),m=noise(u*110,v*110),k=.55+.95*n+.18*(m-.5);return[.40*k,.365*k,.32*k]},{srgb:1}),rockN=ntex(512,512,(u,v)=>fbm(u*24,v*24,5),5);
  const rock=(sx,sy,sz,seed,flat)=>{const g=new THREE.IcosahedronGeometry(1,40),a=g.attributes.position,uv=[];for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i);const n=fbm(x*1.3+seed,z*1.3+y*1.7+seed,5)-.47,c=Math.abs(fbm(x*2.6+seed+7,y*2.6-z*2+3,3)-.45);let k=1+.55*n-.10*Math.exp(-c*c/.0009);let Y=y*k;if(flat)Y=Y>flat?flat+(Y-flat)*.10:Y;a.setXYZ(i,x*k*sx,Y*sy,z*k*sz);uv.push(x*.5+z*.3+.5,y*.5+z*.3+.5)}g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
     const w=g.clone();w.deleteAttribute('normal');w.computeVertexNormals();return mesh(w,M({map:rockT,normalMap:rockN,roughness:.92}))};
  const steep=rock(.95,1.75,1.0,3.1,0),flat=rock(1.45,.50,1.2,9.4,.55);B.add(steep,flat);
  // toz + kazma parçacığı
  const r4=rng(31),DU=Array.from({length:150},()=>[(r4()-.5)*11,r4()*5+.3,(r4()-.5)*8,r4()*6.3,r4()]);const dust=points(150,.035,C(1,.85,.6),.45,1);B.add(dust);
  const DG=Array.from({length:130},()=>[r4(),r4()*2-1,.7+r4()*1.3,1.2+r4()*1.6,r4()]);const dig=inst(new THREE.IcosahedronGeometry(.035,0),M({color:C(.17,.095,.05),roughness:1}),130,()=>{});B.add(dig);
  // =================== OYUNCU ===================
  const root=new THREE.Group();root.add(T);const tmp=new THREE.Object3D();
  const pose=o=>{root.position.set(o.x||0,(o.y||0)+FOOT+(o.dy||0),o.z||0);root.rotation.set(o.roll||0,o.yaw||0,o.pitch||0,'YZX');
    const w=o.walk||0,ph=o.ph||0;const L=(p,a,s,l)=>{p.rotation.set(0,0,Math.sin(ph+a)*.42*w);p.rotation.z+=(o.leg||0)*Math.sin((o.lt||0)*7+a*1.3)*.55;p.rotation.x=(o.leg||0)*s*(.35+.25*Math.sin((o.lt||0)*6+a));p.position.y=l+Math.max(0,Math.cos(ph+a))*.075*w};
    L(P.FL,0,-1,.02);L(P.BR,0,1,.02);L(P.FR,Math.PI,1,.02);L(P.BL,Math.PI,-1,.02);
    if(o.dig){P.FL.rotation.z+=.15+.55*Math.sin(o.dig*11);P.FR.rotation.z+=.15-.55*Math.sin(o.dig*11)}
    const r=o.ret||0;P.head.position.set(.62-.52*r,.32-.05*r,0);P.head.rotation.set(0,o.hy||0,(o.hp||0)-.12*r,'YZX');P.head.scale.setScalar(1.08);
    for(const k of['FL','FR','BL','BR']){const s=k[1]==='L'?1:-1;P[k].position.z=(.40)*s*(1-.28*r);P[k].position.x=(k[0]==='F'?.52:-.56)*(1-.12*r)}
    root.position.y-=.17*r;P.tail.rotation.y=.25*Math.sin((o.lt||ph||0)*2);
    const bl=o.t!==undefined&&((o.t+.6)%2.7)<.16?1:0;lid(Math.max(o.lid||.10,bl));frost.value=o.fr||0};
  // ---------- kamera ----------
  const look=(p,l,f=30,off=.07)=>{cam.fov=f;cam.position.set(...p);cam.lookAt(...l);cam.setViewOffset(W,H,0,H*(off+(window.OFF||0)),W,H);cam.updateProjectionMatrix()};
  const mix3=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
  const G={L:st.gr.uniforms};const grade=(l,g,s,c,v)=>{G.L.uLift.value.set(...l);G.L.uGain.value.set(...g);G.L.uSat.value=s;G.L.uCon.value=c;G.L.uVig.value=v};
  const show=(o,k)=>{o.visible=k>.001;o.scale.setScalar(Math.max(.001,k))};
  const S=EV.spans,E=EV.ev;let cur=null;
  const use=s=>{if(cur!==s){cur=s;st.c.passes[0].scene=s;if(st.ao.scene)st.ao.scene=s;s.add(root)}};
  const pop=(t,e)=>t<e?0:back((t-e)/.45);
  function draw(t){
    let i=0;while(i<S.length-1&&t>=S[i][1])i++;const[a,b]=S[i],u=(t-a),k=clamp(u/(b-a));
    const gy=(x,z,k=1)=>.10+soilH(x,z)*k;
    if(i<2){use(A);R.toneMappingExposure=1.02;st.bl.strength=.30;st.bl.threshold=.85;grade([.0,.006,.022],[.96,1.0,1.06],1.05,1.08,.42);
      setP(snowP,j=>{const q=SN[j];let y=((q[1]-t*q[3]*1.05)%7+7)%7;return[q[0]+.25*Math.sin(t*1.1+q[4])-t*.12%1,y,q[2]+.2*Math.cos(t*.9+q[4])]});
      if(i===0){const w=1-sm(1.6,2.8,u);pose({x:.0+.10*u,z:0,yaw:-.95,walk:.30*w,ph:u*2.4,hp:.05+.05*Math.sin(u*2),hy:.10*Math.sin(u*1.3),lid:.20,fr:.10,t,dy:.012*Math.sin(u*26)*.6});const q=ease(u/1.5);look(mix3([1.75,1.25,5.0],[3.0,2.3,9.2],q),mix3([.42,.92,.4],[.0,.85,0],q),lerp(27,32,q),lerp(.03,.06,q))}
      else{const r=sm(.9,2.6,u);pose({x:.05,z:0,yaw:-.35,walk:.30*(1-sm(0,.8,u)),ph:u*1.6,hp:-.22*sm(.3,1.6,u),ret:.82*r,lid:lerp(.35,.93,sm(.8,2.4,u)),fr:.10+.42*sm(.2,2.8,u),t:0,dy:.010*Math.sin(u*34)});look(mix3([4.6,1.75,6.6],[3.5,1.5,5.4],ease(k)),[.25,.62,.1],31,.07)}
      const hd=P.head.localToWorld(V(.92,.22,0));setP(breath,j=>{const c=((t*.55+j/26)%1);const n=Math.floor(t*.55+j/26);const on=(j%26)<26;return[hd.x+c*.75*Math.cos(root.rotation.y)+.08*Math.sin(j*5),hd.y+c*.38+.05*Math.sin(j*3+n),hd.z-c*.75*Math.sin(root.rotation.y)+.10*Math.cos(j*7)]});breath.material.opacity=.055+.05*Math.max(0,Math.sin(t*3.4));
    }else{use(B);R.toneMappingExposure=1.14;st.bl.strength=.26;st.bl.threshold=.92;grade([.012,.004,-.004],[1.03,1.0,.955],1.10,1.06,.30);
      const lampK=pop(t,E.lamp),on=sm(E.lamp+.35,E.lamp+.75,t),uK=pop(t,E.uvb),uo=sm(E.uvb+.35,E.uvb+.7,t),so=ease((t-E.soil)/.9),fo=pop(t,E.food),wa=pop(t,E.water);
      const inRock=i===9||i===10,inFlat=i>=11,fl=i>11?1:i===11?pop(t,E.flat):0,stp=inRock?1:i===11?1-ease((t-E.flat+.35)/.3):0;
      show(heat,lampK);heat.userData.bu.material.color.setRGB(lerp(.6,9,on),lerp(.55,4.6,on),lerp(.5,1.7,on));hs.intensity=60*on*(1+.01*Math.sin(t*31));cone.visible=on>.01;cone.material.uniforms.k.value=on;
      show(uvb,uK);uvb.userData.tb.material.color.setRGB(lerp(.6,3.2,uo),lerp(.6,3.3,uo),lerp(.62,4.4,uo));ul.intensity=26*uo;
      soilG.visible=so>.001;soilG.position.y=lerp(-.35,.10,so);const G0=lerp(0,.10,so);
      show(food,1);food.visible=fo>.001;food.position.y=.10-(1-clamp(fo))*1.4;food.scale.set(1,1,1);
      show(bowl,wa*.78);bowl.position.set(.25,.10+soilH(.25,1.5)-.02,1.45);bowl.userData.wN.offset.set(t*.05,t*.035);
      steep.visible=stp>.01;steep.scale.set(1,Math.max(.01,stp),1);steep.position.set(1.15,.25,-.95);show(flat,fl);flat.position.set(-1.45,.16,-.35);
      setDig(i===5?sm(E.soil+.9,b,t):0);dig.visible=false;
      setP(dust,j=>{const q=DU[j];return[q[0]+.3*Math.sin(t*.35+q[3]),q[1]+.25*Math.sin(t*.5+q[3]*2),q[2]+.3*Math.cos(t*.3+q[3])]});
      const br=.012*Math.sin(t*2.2);
      if(i===3){pose({x:lerp(-.2,.15,sm(0,1.5,u))-.9*sm(E.lamp-a+.5,b-a,u),z:.2,yaw:-.55,walk:1*(u>E.lamp-a+.5?.8:.35),ph:u*5,hp:.02+.22*on,hy:.45*on,lid:lerp(.55,.12,on),t,dy:br});const q=ease((t-E.lamp+.15)/.6);look(mix3([3.0,2.3,7.4],[1.6,4.0,13.2],q),mix3([.25,.75,.1],[-.9,2.0,-.5],q),lerp(31,33,q),lerp(.06,.03,q))}
      else if(i===4){pose({x:.4,z:.25,yaw:-.25+.12*u*.3,walk:.5,ph:u*4,hp:.18*uo,lid:.1,t,dy:br});const q=ease((t-E.uvb+.15)/.6);look(mix3([-1.5,2.6,8.9],[-.6,4.0,13.4],q),mix3([.72,.85,0],[.75,2.0,-.6],q),lerp(31,33,q),lerp(.06,.03,q))}
      else if(i===5){const d=sm(E.soil+.8,E.soil+1.1,t);pose({x:.0,y:G0,z:0,yaw:0,dig:d?(t-E.soil):0,pitch:-.10*d,hp:-.10*d+.05*Math.sin(t*11)*d,lid:.12,t,dy:br+.012*Math.sin(t*22)*d});
        if(d>0){dig.visible=true;const tt=t-E.soil-.85;for(let j=0;j<130;j++){const q=DG[j],life=.75,c=((tt/life+q[0])%1)*life,ok=tt/life+q[0]>=1;tmp.position.set(1.0-q[2]*c*1.1*(j%3?1:-.7),.12+q[3]*c-3.4*c*c,q[1]*.45*(1+c*2)+.0);tmp.rotation.set(c*9,c*7*q[4],0);tmp.scale.setScalar(ok&&tmp.position.y>.05?.5+q[4]*1.2:.001);tmp.updateMatrix();dig.setMatrixAt(j,tmp.matrix)}dig.instanceMatrix.needsUpdate=true}
        const q=ease((t-E.soil-.75)/.55);look(mix3([1.6,5.4,12.6],[4.6,2.0,6.0],q),mix3([.0,1.0,0],[.45,.55,0],q),32,lerp(.03,.07,q))}
      else if(i===6){const e=sm(E.food+.5,E.food+.9,t),ch=Math.sin(t*9);pose({x:.12+.42*sm(0,E.food-a+.7,u),y:gy(.4,.3),z:.30,yaw:-.02,walk:1-e,ph:u*5.5,hp:-.20*e+.05*ch*e,hy:.10*Math.sin(t*2.1)*e,lid:.14,t,dy:br});look(mix3([3.4,3.2,9.6],[2.9,2.3,8.0],ease(k)),[.80,.75,.2],32,.07)}
      else if(i===7){const e=sm(E.water+.5,E.water+.95,t);pose({x:.15,y:gy(-.25,.1),z:lerp(-1.05,-.62,sm(0,1.2,u)),yaw:-Math.PI/2+.10,walk:1-e,ph:u*5.5,hp:-.42*e+.03*Math.sin(t*6)*e,lid:.18,t,dy:br});look(mix3([3.2,4.2,7.6],[2.4,3.0,6.6],ease(k)),[.15,.55,.6],32,.06)}
      else if(i===8){pose({x:lerp(-.6,.15,k),y:gy(0,0),z:-.60,yaw:-.22,walk:.9,ph:u*5.2,hp:.16+.05*Math.sin(t*3),hy:.12*Math.sin(t*1.6),lid:.14,t,dy:br});look(mix3([2.6,2.8,9.0],[.6,4.4,14.6],ease(k)),mix3([.0,.9,0],[-.1,1.45,-.6],ease(k)),33,.03)}
      else if(i===9){const c=sm(.1,1.15,u),f=clamp((u-1.35)/.62),F=f*f*(3-2*f),af=Math.max(0,u-1.97);const x=lerp(-1.1,-.05,c),pit=lerp(0,.95,sm(.45,1.2,u));const px=lerp(x,-1.35,F),bk=F;
        const rk=af>0?Math.exp(-af*1.5)*.30*Math.sin(af*8):0;pose({x:px,z:-.2,yaw:-.35,y:gy(-1,0)+lerp(.62*sm(.45,1.2,u),0.70-FOOT,F)+.42*Math.sin(Math.PI*f)*(f<1?1:0),pitch:lerp(pit,Math.PI,F)+rk*.5,roll:rk,walk:(1-F)*1,ph:u*8,leg:sm(1.3,1.7,u),lt:u,hp:-.2*F+.18*Math.sin(u*7)*F,lid:.05,t:0});const q=ease((u-1.2)/.5);look(mix3([2.2,2.4,9.4],[1.3,3.6,8.8],q),mix3([.35,1.35,-.4],[-1.0,.85,-.2],q),32,.06)}
      else if(i===11){const q=ease((t-E.flat+.1)/.5);pose({x:lerp(.75,.55,k),y:gy(.7,-.5),z:-.62,yaw:Math.PI+.12,walk:.6,ph:u*4.6,hp:.08,hy:-.10,lid:.13,t,dy:br});look(mix3([2.2,3.2,8.6],[.6,3.3,9.6],q),mix3([.45,.85,.1],[-.15,.95,0],q),32,.05)}
      else if(i===12){pose({x:-1.42,y:.46,z:-.28,yaw:-.50,hp:.20+.02*Math.sin(t*1.5),lid:lerp(.35,.92,sm(.5,1.8,u)),leg:0,ret:.10,t:0,dy:.010*Math.sin(t*2)});look(mix3([.9,2.6,6.8],[.3,2.2,5.9],ease(k)),[-1.15,1.05,-.15],31,.06)}
      else{pose({x:-1.42,y:.46,z:-.28,yaw:-.50-.0,hp:.15+.06*Math.sin(t*2),hy:.25*Math.sin(t*1.1),lid:.22,t,ret:0,dy:.008*Math.sin(t*2)});const q=ease(k);look(mix3([1.2,2.8,8.6],[-.3,4.3,14.6],q),mix3([-.9,.9,-.2],[-.35,1.45,-.6],q),33,lerp(.04,.03,q))}
    }
    root.updateMatrixWorld(true);cam.updateMatrixWorld();st.c.render();
    // kaplumbağanın ekrandaki kutusu (altyazı üstüne binmesin)
    const bx=[1e9,1e9,-1e9,-1e9];for(const q of[[1.55,.9,.2],[1.55,.1,-.2],[-1.05,.1,.8],[-1.05,.1,-.8],[0,.95,0],[.9,-.45,.8],[.9,-.45,-.8],[-.8,-.45,.7],[-.8,-.45,-.7]]){const p=root.localToWorld(V(...q)).project(cam),x=(p.x*.5+.5),y=(.5-p.y*.5);bx[0]=Math.min(bx[0],x);bx[1]=Math.min(bx[1],y);bx[2]=Math.max(bx[2],x);bx[3]=Math.max(bx[3],y)}
    const an=k=>{const p={heat:[-1.75,4.85,-1.3],uvb:[1.75,4.55,-2],soil:[-1.6,.35,1.6],food:[2.4,2.1,.3],water:[.25,.2,1.45],flat:[-1.45,1.5,-.3]}[k];const q=V(...p).project(cam);return[(q.x*.5+.5),(.5-q.y*.5)]};return{box:bx,an:cur===B?Object.fromEntries(['heat','uvb','soil','food','water','flat'].map(k=>[k,an(k)])):{}}}
  return{draw,canvas:R.domElement}}
