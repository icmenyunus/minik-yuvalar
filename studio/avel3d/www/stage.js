// 12 teknik: displacement, modelleme, instancing, normal/bump, PBR, shadow map, AO, HDRI(PMREM), sis, parçacık, bloom, renk düzeltme
import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
export {THREE};
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,t)=>a+(b-a)*t, ease=x=>{x=clamp(x);return x*x*(3-2*x)}, sm=(a,b,x)=>ease((x-a)/(b-a));
export const back=x=>{x=clamp(x);const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// ---- noise ----
const NP=(()=>{const r=rng(7),a=new Float32Array(65536);for(let i=0;i<65536;i++)a[i]=r();return a})();
export function noise(x,y){const s=v=>v*v*(3-2*v),X=Math.floor(x),Y=Math.floor(y),u=s(x-X),v=s(y-Y),g=(i,j)=>NP[((i&255)<<8)|(j&255)];return lerp(lerp(g(X,Y),g(X+1,Y),u),lerp(g(X,Y+1),g(X+1,Y+1),u),v)}
export function fbm(x,y,o=5){let a=0,k=.5;for(let i=0;i<o;i++){a+=k*noise(x,y);x=x*2.03+11.3;y=y*2.03+5.7;k*=.5}return a}
// texture from fn(u,v)->[r,g,b] (0..1) ; h → normal map from height fn (tileable not required)
export function tex(w,h,fn,o={}){const d=new Uint8Array(w*h*4);for(let j=0;j<h;j++)for(let i=0;i<w;i++){const c=fn(i/w,j/h),k=(j*w+i)*4;for(let q=0;q<3;q++)d[k+q]=clamp(c[q])*255;d[k+3]=c.length>3?clamp(c[3])*255:255}
  const t=new THREE.DataTexture(d,w,h);fin(t,o);if(o.srgb)t.colorSpace=THREE.SRGBColorSpace;return t}
function fin(t,o){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(o.repeat)t.repeat.set(...o.repeat);t.needsUpdate=true}
export function ntex(w,h,fn,k=3,o={}){const H=new Float32Array(w*h);for(let j=0;j<h;j++)for(let i=0;i<w;i++)H[j*w+i]=fn(i/w,j/h);
  const g=(i,j)=>H[((j+h)%h)*w+(i+w)%w];const d=new Uint8Array(w*h*4);for(let j=0;j<h;j++)for(let i=0;i<w;i++){let x=(g(i-1,j)-g(i+1,j))*k*w/256,y=(g(i,j-1)-g(i,j+1))*k*h/256,l=Math.hypot(x,y,1),q=(j*w+i)*4;d[q]=(x/l*.5+.5)*255;d[q+1]=(y/l*.5+.5)*255;d[q+2]=(1/l*.5+.5)*255;d[q+3]=255}
  const t=new THREE.DataTexture(d,w,h);fin(t,o);return t}
// ---- tortoise ----
export async function loadTortoise(){
  const [info,buf]=await Promise.all([fetch('tortoise.json').then(r=>r.json()),fetch('tortoise.bin').then(r=>r.arrayBuffer())]);
  const skinN=ntex(512,512,(u,v)=>fbm(u*40,v*40,4),2.2);
  const shellM=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.42,metalness:0,clearcoat:.35,clearcoatRoughness:.38});
  const skinM=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.72,sheen:.25,sheenRoughness:.6,sheenColor:new THREE.Color(.5,.42,.28)});
  // ince pürüz (triplanar bump) + kar/kırağı uniform'u
  const frost={value:0};
  for(const m of [shellM,skinM]){m.onBeforeCompile=s=>{s.uniforms.uFrost=frost;
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vOP;varying vec3 vON;').replace('#include <begin_vertex>','#include <begin_vertex>\nvOP=position;vON=normal;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vOP;varying vec3 vON;uniform float uFrost;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return n3(p)*.5+n3(p*2.1)*.3+n3(p*4.3)*.2;}
vec3 bumpN(vec3 n,vec3 vp,float h){vec3 dx=dFdx(vp),dy=dFdy(vp);vec3 r1=cross(dy,n),r2=cross(n,dx);float d=dot(dx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}`)
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
float bh=fb(vOP*${m===shellM?'38.':'60.'})*${m===shellM?'.0035':'.006'};normal=bumpN(normal,-vViewPosition,bh);`)
    .replace('#include <color_fragment>',`#include <color_fragment>
float fr=uFrost*smoothstep(.15,.85,vON.y*.8+fb(vOP*9.)*.75-.15);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.92,1.),fr);`)
    .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
roughnessFactor=mix(roughnessFactor+(fb(vOP*22.)-.5)*.25,.55,fr);`)}}
  const g=new THREE.Group(),P={};
  for(const p of info){const [o,n,c,f]=p.off,geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(buf,o[0],o[1]),3));geo.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(buf,n[0],n[1]),3));
    geo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(buf,c[0],c[1]),3));geo.setIndex(new THREE.BufferAttribute(new Uint32Array(buf,f[0],f[1]),1));
    const m=new THREE.Mesh(geo,p.name==='shell'?shellM:skinM);m.castShadow=m.receiveShadow=true;const h=new THREE.Group();h.position.set(...p.pivot);h.add(m);g.add(h);P[p.name]=h}
  // gözler
  const pv=info.find(p=>p.name==='head').pivot,eyes=[];
  const irisT=tex(256,128,(u,v)=>{const a=(v-.5)*Math.PI,b=(u-.5)*2*Math.PI,x=Math.cos(a)*Math.cos(b),r=Math.acos(clamp(x,-1,1));if(r<.36)return[.004,.003,.003];if(r<.70){const n=fbm(Math.atan2(Math.sin(a),Math.cos(a)*Math.sin(b))*9+20,r*4,3);const k=.5+n;return[.26*k,.135*k,.045*k]}return[.045,.03,.022]},{srgb:true});
  const eyeM=new THREE.MeshPhysicalMaterial({map:irisT,roughness:.08,clearcoat:1,clearcoatRoughness:.03});
  const lidM=new THREE.MeshStandardMaterial({color:new THREE.Color(.085,.062,.034),roughness:.85,side:2,envMapIntensity:.6});
  for(const s of[-1,1]){const e=new THREE.Group();e.position.set(1.345-pv[0],.592-pv[1],s*.137);
    const b=new THREE.Mesh(new THREE.SphereGeometry(.052,40,28),eyeM);b.rotation.y=s>0?-Math.PI/2+.42:Math.PI/2-.42;b.castShadow=true;e.add(b);
    const mk=(up)=>{const l=new THREE.Mesh(new THREE.SphereGeometry(.0565,32,16,0,Math.PI*2,0,Math.PI/2),lidM);const q=new THREE.Group();q.add(l);if(!up)l.rotation.x=Math.PI;e.add(q);return q};
    e.userData={up:mk(1),dn:mk(0),s};P.head.add(e);eyes.push(e)}
  g.userData={P,eyes,frost,shellM,skinM};
  // lid: 0 açık … 1 kapalı
  g.userData.lid=k=>{for(const e of eyes){const s=e.userData.s;e.userData.up.rotation.x=s*lerp(-1.0,-.02,k)*1;e.userData.dn.rotation.x=s*lerp(.95,.12,k)}};
  g.userData.lid(.12);return g}
// ---- post ----
export function makeStage(W,H,scene,cam,o={}){
  const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});r.setPixelRatio(1);r.setSize(W,H);document.body.style.margin=0;document.body.appendChild(r.domElement);
  r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1;
  const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:+(o.msaa||2)});const c=new EffectComposer(r,rt);
  c.addPass(new RenderPass(scene,cam));
  const ao=new GTAOPass(scene,cam,W,H);ao.updateGtaoMaterial({radius:.35,distanceExponent:1.4,thickness:1,scale:1.1,samples:8,distanceFallOff:1,screenSpaceRadius:false});ao.updatePdMaterial({lumaPhi:10,depthPhi:2,normalPhi:3,radius:4,radiusExponent:1,rings:2,samples:8});ao.blendIntensity=.95;if(!o.noao)c.addPass(ao);
  const bl=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.22,.7,.9);c.addPass(bl);c.addPass(new OutputPass());
  const gr=new ShaderPass({uniforms:{tDiffuse:{value:null},uT:{value:0},uLift:{value:new THREE.Vector3(0,0,0)},uGain:{value:new THREE.Vector3(1,1,1)},uSat:{value:1.08},uCon:{value:1.06},uVig:{value:.32}},
    vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D tDiffuse;uniform float uT,uSat,uCon,uVig;uniform vec3 uLift,uGain;varying vec2 v;
    void main(){vec3 c=texture2D(tDiffuse,v).rgb;c=c*uGain+uLift*(1.-c);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uSat);c=(c-.5)*uCon+.5;vec2 q=v-.5;c*=1.-uVig*smoothstep(.25,.95,length(q*vec2(1.,1.05))*1.35);gl_FragColor=vec4(clamp(c,0.,1.),1.);}`});c.addPass(gr);
  return{r,c,ao,bl,gr}}
export function envFrom(r,fn,blur=.02){const s=new THREE.Scene();fn(s);const p=new THREE.PMREMGenerator(r),t=p.fromScene(s,blur,.1,200);p.dispose();return t.texture}
