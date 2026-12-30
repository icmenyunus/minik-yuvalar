// Avel · "Depo ful olunca araba daha çok yakar mı?"
import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,envFrom,V,C,M,Ph,mesh,box,inst,lathe,canvas,txt,points,setP,room,sun,kit} from './kit.js';
const tube=(p,r,m,seg=40)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(q=>V(...q))),seg,r,12),m);
const cyl=(a,b,h,m,p,n=40)=>mesh(new THREE.CylinderGeometry(a,b,h,n),m,p);
const paint=(r,g,b,ro=.3)=>Ph({color:C(r,g,b),roughness:ro,clearcoat:.8,clearcoatRoughness:.08});
const metal=(c=.8,ro=.25)=>M({color:C(c,c,c*1.03),metalness:1,roughness:ro});
const rbox=(w,h,d,r,m,p)=>{const s=new THREE.Shape(),x=w/2-r,y=h/2-r;s.absarc(x,y,r,0,Math.PI/2);s.absarc(-x,y,r,Math.PI/2,Math.PI);s.absarc(-x,-y,r,Math.PI,Math.PI*1.5);s.absarc(x,-y,r,Math.PI*1.5,Math.PI*2);const g=new THREE.ExtrudeGeometry(s,{depth:d-.08,bevelThickness:.04,bevelSize:.04,bevelOffset:-.04,bevelSegments:3,curveSegments:10});g.translate(0,0,-(d-.08)/2);return mesh(g,m,p)};
// yazılı düz levha
const sign=(w,h,lines,bg,o={})=>{const t=canvas(512,Math.round(512*h/w),(x,W,H)=>{x.fillStyle=bg;x.fillRect(0,0,W,H);x.strokeStyle=o.kenar||'#ffffff';x.lineWidth=10;x.strokeRect(10,10,W-20,H-20);lines.forEach(([s,px,y,col])=>txt(x,s,px,W/2,H*y,col||'#fff',W-50))});return mesh(new THREE.PlaneGeometry(w,h),M({map:t,roughness:.5,emissive:C(1,1,1),emissiveMap:t,emissiveIntensity:o.e??.22}),null,0)};
// canlı ekran: metin değişince yeniden çizer
function live(w,h,cw,ch,fn){let last=null;const c=document.createElement('canvas');c.width=cw;c.height=ch;const x=c.getContext('2d'),t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=mesh(new THREE.PlaneGeometry(w,h),M({map:t,roughness:.35,emissive:C(1,1,1),emissiveMap:t,emissiveIntensity:.4}),null,0);m.userData.set=v=>{if(v===last)return;last=v;fn(x,cw,ch,v);t.needsUpdate=true};return m}

export async function build(W,H,EV){
  const k=await kit(W,H),{A,av,look,mx,grade,use}=k;
  // =================== ARABA (önü +x) ===================
  const tireM=Ph({color:C(.018,.018,.02),roughness:.75,normalMap:ntex(256,64,(u,v)=>.5+.5*Math.sin(u*400)*sm(.2,.3,v),1.2)});
  function tireGeo(flat){const g=new THREE.TorusGeometry(.53,.25,20,56),a=g.attributes.position;if(flat){for(let i=0;i<a.count;i++){let x=a.getX(i),y=a.getY(i),z=a.getZ(i);if(y<-.42){const d=-.42-y;y=-.42-d*.08;z*=1+d*1.3;x*=1+d*.45}a.setXYZ(i,x,y,z)}g.computeVertexNormals()}return g}
  const gOk=tireGeo(false),gFlat=tireGeo(true);
  function car(){const g=new THREE.Group(),body=new THREE.Group();g.add(body);const red=paint(.03,.30,.55,.28),dk=paint(.02,.025,.03,.5);
    const s=new THREE.Shape();s.moveTo(-4.05,.62);s.lineTo(-4.1,1.6);s.quadraticCurveTo(-4.05,1.95,-3.6,1.95);s.lineTo(-1.25,1.95);s.lineTo(-1.05,1.45);s.lineTo(1.15,1.45);s.lineTo(1.4,1.95);s.lineTo(1.9,1.95);s.quadraticCurveTo(3.9,1.85,4.05,1.35);s.lineTo(4.05,.62);s.quadraticCurveTo(4.0,.45,3.57,.45);s.absarc(2.7,.78,.93,-.36,Math.PI+.36,false);s.lineTo(-1.83,.45);s.absarc(-2.7,.78,.93,-.36,Math.PI+.36,false);s.lineTo(-4.05,.62);
    const bg=new THREE.ExtrudeGeometry(s,{depth:2.9,bevelThickness:.2,bevelSize:.12,bevelOffset:-.04,bevelSegments:5,curveSegments:24});bg.translate(0,0,-1.45);body.add(mesh(bg,red));
    // kabin
    body.add(tube([[-3.0,1.9,1.45],[-2.5,3.3,1.42],[-2.0,4.35,1.36]],.13,red),tube([[1.75,1.9,1.45],[1.25,3.3,1.42],[.75,4.35,1.36]],.11,red),tube([[-1.75,1.9,1.45],[-1.62,4.37,1.36]],.09,dk),
      tube([[-3.0,1.9,-1.45],[-2.0,4.35,-1.36]],.13,red),tube([[1.75,1.9,-1.45],[.75,4.35,-1.36]],.11,red));
    const roof=rbox(3.3,.3,3.0,.14,red,[-.62,4.45,0]);body.add(roof);
    const gl=Ph({color:C(.55,.8,.95),roughness:.03,transparent:true,opacity:.16,depthWrite:false,side:2,clearcoat:1});
    const win=(pts)=>{const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(pts.flat(),3));q.setIndex([0,1,2,0,2,3]);q.computeVertexNormals();return mesh(q,gl,null,0)};
    body.add(win([[-2.95,1.95,-1.4],[1.7,1.95,-1.4],[.72,4.32,-1.32],[-1.98,4.32,-1.32]]),win([[1.75,1.95,-1.4],[1.75,1.95,1.4],[.75,4.32,1.32],[.75,4.32,-1.32]]));
    for(const z of[-1.3,1.3])body.add(box(.16,.06,.4,dk,[-2.2,1.98,z]));
    body.add(rbox(.5,.34,.08,.14,paint(1,.85,.35,.1),[3.78,1.3,1.64]),rbox(.3,.42,.08,.1,paint(.85,.04,.03,.15),[-3.82,1.4,1.63]));
    body.add(rbox(.32,.55,3.1,.14,dk,[4.08,.72,0]),rbox(.32,.55,3.1,.14,dk,[-4.08,.72,0]),box(3.5,.16,3.36,dk,[0,.5,0]));
    body.add(rbox(.5,.13,.08,.06,metal(.85),[.05,1.2,1.66]),rbox(.42,.16,.34,.07,red,[1.95,2.15,1.68]));
    const cap=cyl(.21,.21,.08,metal(.75),[-1.45,1.45,1.66]);cap.rotation.x=Math.PI/2;const hole=cyl(.11,.11,.09,dk,[-1.45,1.45,1.67]);hole.rotation.x=Math.PI/2;body.add(cap,hole);
    const ex=cyl(.14,.14,.55,metal(.5,.35),[-4.25,.52,.9]);ex.rotation.z=Math.PI/2;body.add(ex);
    const wheels=[];for(const x of[-2.7,2.7])for(const z of[-1.42,1.42]){const w=new THREE.Group();w.position.set(x,.78,z);const tire=mesh(gOk,tireM);const rim=new THREE.Group(),sz=Math.sign(z);const d=cyl(.38,.38,.3,metal(.35,.4),[0,0,0]);d.rotation.x=Math.PI/2;rim.add(d,mesh(new THREE.TorusGeometry(.37,.05,10,40),metal(.9),[0,0,sz*.17]));for(let i=0;i<5;i++){const sp=box(.11,.36,.06,metal(.9),[0,0,sz*.17]);sp.geometry.translate(0,.18,0);sp.rotation.z=i*Math.PI*.4;rim.add(sp)}rim.add(mesh(new THREE.SphereGeometry(.1,16,12),metal(.9),[0,0,sz*.2]));w.add(tire,rim);g.add(w);wheels.push({w,tire,rim})}
    // koltuk + direksiyon
    const seat=rbox(1.5,1.7,.3,.14,dk,[0,0,0]),wheel=new THREE.Group();wheel.add(mesh(new THREE.TorusGeometry(.46,.075,14,48),dk),box(.9,.09,.06,dk,[0,0,0]),cyl(.12,.12,.1,metal(.7),[0,0,0]).rotateX(Math.PI/2));wheel.visible=seat.visible=false;body.add(seat,wheel);
    g.userData={body,wheels,seat,wheel,
      set(dist=0,flat=false){body.rotation.z=0;body.position.set(0,0,0);seat.visible=wheel.visible=false;wheels.forEach((q,i)=>{q.rim.rotation.z=-dist/.78;const f=flat&&i===3;q.tire.geometry=f?gFlat:gOk;q.w.position.y=f?.66:.78})}};
    return g}
  // Avel sürücü koltuğunda: göğüs ve kollar kapının üstünde, eller direksiyonda (bacaklar gizli)
  const inCar=(car,x,z,q={})=>{const yaw=q.yaw??.6,{seat,wheel}=car.userData,sn=Math.sin(yaw),cs=Math.cos(yaw);A.pose({...q,x:x-.25,y:-.45,z,yaw});for(const s of'LR')for(const n of['le','sh','so'])A.P[n+s].visible=false;
    seat.visible=wheel.visible=true;seat.position.set(-.25-sn*.82,1.75,-cs*.82);seat.rotation.y=yaw;wheel.position.set(-.25+sn*1.02,1.62,cs*1.02);wheel.rotation.set(-.35,yaw,0,'YXZ');
    for(const[s,k]of[['L',1],['R',-1]])A.ik(s,[k*.42,2.12,.9],{hint:[k,-.7,0],grip:1,up:[-k*.4,1,0],dir:[0,.1,1]})};
  const asfalt=(rx,ry)=>Ph({map:tex(512,512,(u,v)=>{const n=noise(u*220,v*220)*.12+fbm(u*6,v*6,4)*.1;return[.13+n,.135+n,.15+n]},{srgb:1,repeat:[rx,ry]}),roughness:.75,normalMap:ntex(512,512,(u,v)=>noise(u*180,v*180),1.4,{repeat:[rx,ry]})});
  const gok=(S,bg)=>{S.background=C(...bg);S.fog=new THREE.Fog(C(...bg),30,75);S.environment=envFrom(k.R,room([.5,.6,.72],[[-7,7,7,5,6,.2,[8,7,5.6]],[8,5,3,.2,5,6,[2.6,3,3.6]],[0,9.8,0,10,.1,8,[3,3,3]]]));S.environmentIntensity=.7;sun(S,[1,.92,.78],2.5,[-6,12,10],11);const f=mesh(new THREE.PlaneGeometry(120,120),null);f.rotation.x=-Math.PI/2;S.add(f);return f};
  // =================== BENZİNLİK ===================
  const BZ=k.mk(),ST=car(),nozzle=new THREE.Group(),hose=new THREE.Group(),clock=new THREE.Group();let lcd,gelis,hM,hH,bsign;
  {const S=BZ;gok(S,[.45,.70,.88]).material=asfalt(14,14);
    S.add(box(18,.14,.3,paint(.95,.72,.08),[0,.02,3.9]));
    // sundurma + market
    S.add(box(15,.7,6,paint(.92,.92,.9),[0,8.6,-2.5]),box(15.05,.28,6.05,paint(.95,.45,.04),[0,8.4,-2.5]));
    for(const x of[-5.2,5.2])S.add(cyl(.22,.22,8.4,metal(.8),[x,4.2,-3.2]));
    bsign=sign(4.6,1.0,[['BENZİNLİK',92,.52]],'#E8590C');bsign.position.set(0,7.55,-3.6);S.add(bsign,cyl(.06,.06,.6,metal(),[-1.8,8.1,-3.65]),cyl(.06,.06,.6,metal(),[1.8,8.1,-3.65]));
    S.add(box(16,4.6,1,M({color:C(.90,.82,.66),roughness:.85,normalMap:ntex(256,256,(u,v)=>fbm(u*80,v*80,3),.6)}),[0,2.3,-9]),box(16.4,.4,1.3,paint(.95,.45,.04),[0,4.8,-9]));
    S.add(inst(new THREE.BoxGeometry(1.7,2.3,.1),Ph({color:C(.12,.35,.5),roughness:.08,clearcoat:1}),7,(o,i)=>{o.position.set(-6.6+i*2.2,2.0,-8.45)}));
    const r=rng(31);S.add(inst(new THREE.IcosahedronGeometry(1,3),M({color:C(.16,.42,.12),roughness:.9}),40,(o,i,c)=>{o.position.set(-24+i*1.2+r(),3+r()*2.5,-16-r()*4);o.scale.setScalar(1.3+r()*1.4);c.setHSL(.29,.5,.4+r()*.3);return 1}));
    ST.position.set(0,0,-1);S.add(ST);
    // pompa
    const P=new THREE.Group();P.add(rbox(1.5,.3,1.2,.1,paint(.35,.36,.38,.6),[0,.15,0]),rbox(1.2,3.5,.8,.14,paint(.92,.35,.02),[0,2.0,0]),rbox(1.32,.55,.9,.16,paint(.93,.93,.9),[0,4.0,0]));
    const ps=sign(1.0,.34,[['YAKIT',96,.55]],'#1D2A3A');ps.position.set(0,4.0,.46);P.add(ps);
    lcd=live(1.02,.9,512,452,(x,w,h,v)=>{x.fillStyle='#0D1C14';x.fillRect(0,0,w,h);x.strokeStyle='#7FE0A0';x.lineWidth=10;x.strokeRect(8,8,w-16,h-16);txt(x,'TUTAR',70,w/2,70,'#8FB9A0');txt(x,String(v),230,w/2,250,v>=100?'#FFE45A':'#8CFFB0');txt(x,'TL',96,w/2,395,'#8CFFB0')});lcd.position.set(0,2.95,.45);P.add(lcd);
    P.add(rbox(.8,.9,.1,.1,paint(.14,.15,.18),[0,1.55,.41]),cyl(.12,.12,.12,metal(),[0,1.6,.5]).rotateX(Math.PI/2));P.position.set(2.7,0,1.2);S.add(P);
    // tabanca + hortum
    const y=paint(.85,.03,.02),dk=paint(.03,.03,.035,.5);nozzle.add(tube([[-1.7,1.45,.66],[-1.74,1.55,1.05],[-1.6,1.86,1.3]],.1,metal(.85),30),tube([[-1.64,1.83,1.27],[-1.32,2.0,1.4],[-.92,1.93,1.45]],.18,y,20),tube([[-1.5,1.84,1.36],[-1.3,1.55,1.45],[-.98,1.76,1.45]],.05,dk,20),tube([[-.95,1.93,1.45],[-.8,1.86,1.43]],.11,dk,8),mesh(new THREE.TorusGeometry(.2,.055,12,36),y,[-1.7,1.45,.72]));
    hose.add(tube([[-.82,1.87,1.43],[-.55,1.0,1.3],[0,.25,1.0],[1.2,.2,.9],[2.0,.8,1.2],[2.15,1.6,1.4]],.085,dk,80));S.add(nozzle,hose);
    // geliş sayacı
    gelis=live(2.0,1.15,512,294,(x,w,h,v)=>{x.fillStyle='#C8321E';x.fillRect(0,0,w,h);x.strokeStyle='#fff';x.lineWidth=12;x.strokeRect(14,14,w-28,h-28);txt(x,v+'. GELİŞ',98,w/2,h/2+6,'#fff',w-70)});gelis.position.set(0,5.55,.1);S.add(gelis);
    // saat
    clock.add(mesh(new THREE.TorusGeometry(.85,.1,16,60),paint(.93,.4,.03)),cyl(.85,.85,.1,M({color:C(.93,.92,.88),roughness:.4}),[0,0,-.06]).rotateX(Math.PI/2));clock.add(inst(new THREE.BoxGeometry(.06,.18,.04),dk,12,(o,i)=>{const a=i*Math.PI/6;o.position.set(Math.sin(a)*.65,Math.cos(a)*.65,.02);o.rotation.z=-a}));
    hM=box(.07,.62,.04,paint(.8,.06,.03),[0,0,.08]);hM.geometry.translate(0,.28,0);hH=box(.1,.42,.04,dk,[0,0,.05]);hH.geometry.translate(0,.18,0);clock.add(hM,hH,mesh(new THREE.SphereGeometry(.09,16,12),dk,[0,0,.1]),cyl(.09,.09,4.4,metal(.7),[0,-3.1,-.15]));clock.position.set(1.15,4.5,.55);S.add(clock)}
  // =================== YOL ===================
  const YO=k.mk(),RD=car(),dash=[],trees=[],smoke=points(46,1.0,C(.5,.5,.52),.5),skid=new THREE.Group();let meter,needle;
  {const S=YO;gok(S,[.55,.76,.92]).material=M({color:C(.22,.45,.12),roughness:.95,normalMap:ntex(512,512,(u,v)=>noise(u*200,v*200),2,{repeat:[20,20]})});
    const road=mesh(new THREE.PlaneGeometry(120,8),asfalt(30,2),[0,.01,0]);road.rotation.x=-Math.PI/2;S.add(road);
    const wm=M({color:C(.92,.9,.82),roughness:.5});for(let i=0;i<14;i++){const d=box(1.6,.03,.18,wm,[0,.03,2.6]);S.add(d);dash.push(d)}
    S.add(box(120,.04,.14,wm,[0,.03,-3.6]));
    const trunk=M({color:C(.3,.18,.08),roughness:.9}),leaf=M({color:C(.14,.40,.10),roughness:.85,normalMap:ntex(128,128,(u,v)=>noise(u*30,v*30),3)}),r=rng(41);
    for(let i=0;i<12;i++){const g=new THREE.Group();g.add(cyl(.2,.3,2.2,trunk,[0,1.1,0],10));for(let j=0;j<3;j++)g.add(mesh(new THREE.IcosahedronGeometry(1.1-j*.22,3),leaf,[(r()-.5)*.5,2.4+j*.8,(r()-.5)*.4]));g.userData={x:i*5+r()*2,z:-8-r()*5,s:.8+r()*.6};S.add(g);trees.push(g)}
    RD.position.set(0,0,0);S.add(RD);S.add(smoke);
    for(const z of[1.42,-1.42])skid.add(box(4.5,.02,.42,M({color:C(.015,.015,.017),roughness:.9}),[0,.03,z]));S.add(skid);
    // yakıt sarfiyatı kadranı (direkte)
    meter=new THREE.Group();meter.add(rbox(3.0,2.3,.2,.2,paint(.06,.08,.12),[0,0,0]));const f=canvas(512,390,(x,w,h)=>{x.fillStyle='#10192E';x.fillRect(0,0,w,h);x.lineWidth=40;for(let i=0;i<30;i++){x.strokeStyle=`hsl(${lerp(125,0,i/29)} 80% 50%)`;x.beginPath();x.arc(256,300,170,Math.PI*(1+i/30),Math.PI*(1+(i+.9)/30));x.stroke()}txt(x,'YAKIT TÜKETİMİ',46,256,45,'#fff');txt(x,'AZ',40,80,350,'#8BF09A');txt(x,'ÇOK',40,432,350,'#FF8A75')});
    const fp=mesh(new THREE.PlaneGeometry(2.75,2.1),M({map:f,emissive:C(1,1,1),emissiveMap:f,emissiveIntensity:.45}),[0,0,.16],0);needle=new THREE.Group();const n=box(.09,.95,.05,paint(1,1,1),[0,0,0]);n.geometry.translate(0,.42,0);needle.add(n,mesh(new THREE.SphereGeometry(.14,16,12),metal()));needle.position.set(0,-.57,.22);meter.add(fp,needle,cyl(.1,.1,4.6,metal(.6),[0,-3.4,-.1]));meter.position.set(.0,5.9,-2.3);S.add(meter)}
  const yol=(dist,flat)=>{RD.userData.set(dist,flat);dash.forEach((d,i)=>d.position.x=((i*3.2-dist)%44.8+44.8)%44.8-22.4);trees.forEach(g=>{const q=g.userData;g.position.set(((q.x-dist*.8)%60+60)%60-30,0,q.z);g.scale.setScalar(q.s)});skid.visible=false;smoke.visible=false;meter.visible=false};
  // =================== ATÖLYE: kantar / kıyas / depo / gösterge / pedal ===================
  const studio=(bg,fl)=>{const S=k.mk();S.background=C(...bg);S.fog=new THREE.Fog(C(...bg),24,60);S.environment=envFrom(k.R,room([.36,.42,.52],[[-7,7,7,5,6,.2,[8,7,5.6]],[8,5,3,.2,5,6,[2.4,3,4]],[0,9.8,0,10,.1,8,[2,2,2.2]]]));S.environmentIntensity=.8;sun(S,[1,.93,.82],2.2,[-5,10,8],8);const f=mesh(new THREE.PlaneGeometry(60,60),Ph({color:C(...fl),roughness:.35,clearcoat:.4,normalMap:ntex(512,512,(u,v)=>{const a=(u*4)%1,b=(v*4)%1;return sm(0,.02,Math.min(a,1-a,b,1-b))},1.3,{repeat:[7,7]})}));f.rotation.x=-Math.PI/2;S.add(f);return S};
  const fuelM=(o=.82)=>Ph({color:C(.85,.30,.0),roughness:.06,clearcoat:1,transparent:true,opacity:o,depthWrite:false,emissive:C(.16,.045,0)});
  const glass=(o=.14)=>Ph({color:C(.7,.88,1),roughness:.02,clearcoat:1,transparent:true,opacity:o,depthWrite:false});
  // kantar
  const KA=studio([.10,.30,.40],[.20,.34,.40]);let kF,kS,kL,kN;const bub=points(40,.09,C(1,.9,.6),.9,1);
  {const S=KA;S.add(rbox(3.6,1.6,2.4,.2,paint(.8,.13,.08),[0,.8,0]),rbox(3.9,.22,2.6,.1,metal(.75,.3),[0,1.72,0]));
    const df=canvas(512,512,(x)=>{x.fillStyle='#FBF6EA';x.beginPath();x.arc(256,256,250,0,7);x.fill();for(let v=0;v<=60;v+=10){const a=Math.PI*(.75+v/60*1.5);txt(x,String(v),54,256+Math.cos(a)*180,256+Math.sin(a)*180,'#1d1d22')}for(let i=0;i<=60;i+=2){const a=Math.PI*(.75+i/60*1.5);x.strokeStyle='#1d1d22';x.lineWidth=i%10?3:8;x.beginPath();x.moveTo(256+Math.cos(a)*225,256+Math.sin(a)*225);x.lineTo(256+Math.cos(a)*245,256+Math.sin(a)*245);x.stroke()}txt(x,'KİLO',52,256,400,'#C8321E')});
    const d=mesh(new THREE.CircleGeometry(.72,60),M({map:df,roughness:.4,emissive:C(1,1,1),emissiveMap:df,emissiveIntensity:.3}),[0,.82,1.27],0);S.add(d,mesh(new THREE.TorusGeometry(.73,.07,14,60),metal(.9),[0,.82,1.27]));kN=new THREE.Group();const n=box(.06,.62,.03,paint(.85,.05,.03),[0,0,0]);n.geometry.translate(0,.26,0);kN.add(n,mesh(new THREE.SphereGeometry(.08,14,10),metal()));kN.position.set(0,.82,1.31);S.add(kN);
    S.add(rbox(3.0,2.5,1.7,.35,glass(.16),[0,3.12,0]));kF=box(2.82,2.2,1.52,fuelM(.85),[0,0,0],0);kF.geometry.translate(0,1.1,0);kF.position.y=1.95;S.add(kF);
    S.add(cyl(.3,.3,.3,paint(.05,.05,.06),[-.9,4.5,0]),bub);
    kL=sign(1.9,.62,[['50 LİTRE',106,.54,'#1d1d22']],'#FFF1C9',{kenar:'#1d1d22'});kL.position.set(0,2.75,.9);S.add(kL);
    kS=sign(2.3,.8,[['≈ 40 KİLO',92,.54]],'#1D2A3A');kS.position.set(0,3.95,.95);S.add(kS)}
  // kıyas: iki ölçü silindiri
  const KY=studio([.12,.20,.34],[.22,.26,.36]);let kyR,kyExtra,kyTag;const kyP=new THREE.Group();
  {const S=KY;S.add(rbox(5,1.2,2,.15,M({color:C(.45,.25,.12),roughness:.5}),[0,.6,0]));
    for(const[x,t,h]of[[-1.05,'BOŞA YAKIN',3.0],[1.05,'DOLU DEPO',3.0]]){S.add(cyl(.68,.68,4.0,glass(.18),[x,3.25,0]),cyl(.8,.8,.14,metal(.7),[x,1.27,0]),mesh(new THREE.TorusGeometry(.69,.035,10,48).rotateX(Math.PI/2),metal(.9),[x,5.25,0]));const q=cyl(.61,.61,h,fuelM(.9),[x,1.34+h/2,0]);S.add(q);if(x>0)kyR=q;const s=sign(1.85,.55,[[t,70,.54]],'#1D2A3A');s.position.set(x,2.15,.8);S.add(s)}
    S.add(box(3.6,.025,.03,M({color:C(1,1,1),emissive:C(.6,.6,.6)}),[0,4.34,.7],0));
    kyExtra=cyl(.625,.625,.09,M({color:C(1,.08,.03),emissive:C(.8,.03,0),roughness:.3}),[1.05,4.39,0]);S.add(kyExtra);
    kyTag=sign(1.35,.7,[['≈ %1',160,.54]],'#C8321E');kyTag.position.set(1.05,5.65,.75);S.add(kyTag);
    const t=sign(3.6,.7,[['YAKILAN BENZİN',62,.54]],'#E8590C');t.position.set(0,6.75,-.6);kyP.add(t,cyl(.05,.05,6.4,metal(),[-1.9,3.2,-.7]),cyl(.05,.05,6.4,metal(),[1.9,3.2,-.7]));S.add(kyP)}
  // depo kesiti + pompa
  const DP=studio([.07,.13,.22],[.14,.17,.24]);let dF,dSurf,pmp,rot,pM,cool,heat=points(36,.45,C(1,.35,.1),.55,1),flowP=points(30,.13,C(1,.8,.2),1,1),dL,dLn;
  {const S=DP;const shell=paint(.20,.23,.27,.35);S.add(rbox(4.6,.25,2.2,.1,shell,[0,1.0,0]),rbox(.25,2.9,2.2,.1,shell,[-2.2,2.4,0]),rbox(.25,2.9,2.2,.1,shell,[2.2,2.4,0]),rbox(1.9,.25,2.2,.1,shell,[-1.35,3.75,0]),rbox(1.9,.25,2.2,.1,shell,[1.35,3.75,0]),box(4.5,2.9,.12,M({color:C(.34,.38,.44),metalness:.4,roughness:.55}),[0,2.4,-1.05]));
    for(const x of[-1.5,1.5])S.add(cyl(.12,.12,.9,metal(.4),[x,.45,0]));
    S.add(tube([[-1.9,3.8,0],[-2.1,4.4,0],[-2.6,4.9,0],[-3.4,5.2,0]],.24,shell));
    dF=box(4.15,1,1.8,fuelM(.42),[0,0,0],0);dF.geometry.translate(0,.5,0);dF.position.y=1.13;S.add(dF);dSurf=box(4.15,.04,1.8,fuelM(.9),[0,0,0],0);S.add(dSurf);
    pmp=new THREE.Group();pM=Ph({color:C(.72,.74,.78),metalness:.85,roughness:.28});pmp.add(cyl(.52,.52,1.55,pM,[0,1.0,0]),cyl(.56,.56,.14,paint(.04,.04,.05),[0,1.82,0]),cyl(.56,.56,.14,paint(.04,.04,.05),[0,.2,0]),rbox(1.15,.22,.9,.1,M({color:C(.85,.82,.7),roughness:.9,normalMap:ntex(256,256,(u,v)=>noise(u*90,v*90),3)}),[0,0,0]));
    rot=new THREE.Group();for(let i=0;i<6;i++){const b=box(.09,.3,.05,paint(.95,.45,.03),[0,0,0]);b.geometry.translate(0,.17,0);b.rotation.z=i*Math.PI/3;rot.add(b)}rot.add(mesh(new THREE.SphereGeometry(.09,14,10),paint(.05,.05,.06)));rot.position.set(0,.95,.56);pmp.add(mesh(new THREE.TorusGeometry(.4,.05,10,40),metal(.9),[0,.95,.55]),rot);
    pmp.add(tube([[0,1.85,0],[0,2.7,0],[.2,3.4,0],[.2,4.1,0],[1.0,4.5,0],[3.4,4.5,0]],.13,paint(.03,.03,.035,.4),60));pmp.position.set(0,1.28,.1);S.add(pmp);
    cool=new THREE.Group();for(let i=0;i<3;i++)cool.add(mesh(new THREE.TorusGeometry(.72,.028,10,60).rotateX(Math.PI/2),M({color:C(.2,.7,1),emissive:C(.1,.6,1.2),transparent:true,opacity:.85}),[0,0,0],0));S.add(cool,heat,flowP);
    dL=sign(2.6,.7,[['YAKIT POMPASI',58,.54]],'#1D2A3A');dL.position.set(-1.25,5.0,.4);dLn=tube([[-1.0,4.65,.4],[-.75,4.0,.7],[-.35,3.3,.8]],.025,M({color:C(1,1,1),emissive:C(.5,.5,.5)}));S.add(dL,dLn)}
  // yakıt göstergesi
  const GS=studio([.03,.04,.07],[.04,.05,.07]);let gN,lamp,gBand;
  {const S=GS;const lm=Ph({color:C(.035,.03,.035),roughness:.6,normalMap:ntex(512,512,(u,v)=>noise(u*150,v*150),2,{repeat:[3,3]})});S.add(rbox(6.4,6.0,.5,1.4,lm,[0,3.2,-.45]));
    const f=canvas(1024,1024,(x)=>{x.fillStyle='#0E1420';x.beginPath();x.arc(512,512,505,0,7);x.fill();const A0=Math.PI*1.15,A1=Math.PI*1.85,an=q=>lerp(A0,A1,q);x.lineWidth=46;x.strokeStyle='#E8432B';x.beginPath();x.arc(512,640,430,an(0),an(.25));x.stroke();x.strokeStyle='#DDE6F0';x.beginPath();x.arc(512,640,430,an(.25),an(1));x.stroke();for(const q of[0,.25,.5,.75,1]){const a=an(q);x.strokeStyle='#fff';x.lineWidth=16;x.beginPath();x.moveTo(512+Math.cos(a)*380,640+Math.sin(a)*380);x.lineTo(512+Math.cos(a)*465,640+Math.sin(a)*465);x.stroke()}for(const[q,s,r]of[[0,'BOŞ',310],[.25,'¼',300],[.5,'½',315],[1,'FUL',310]]){const a=an(q);txt(x,s,q===.25||q===.5?130:84,512+Math.cos(a)*r,640+Math.sin(a)*r,q===.25?'#FFD23A':'#fff')}});
    S.add(mesh(new THREE.CircleGeometry(2.45,80),M({map:f,roughness:.3,emissive:C(1,1,1),emissiveMap:f,emissiveIntensity:.55}),[0,3.4,-.12],0),mesh(new THREE.TorusGeometry(2.5,.14,18,90),metal(.85,.22),[0,3.4,-.1]));
    gN=new THREE.Group();const n=box(.11,2.05,.05,M({color:C(1,.35,.03),emissive:C(.9,.2,0)}),[0,0,0]);n.geometry.translate(0,.85,0);gN.add(n,mesh(new THREE.SphereGeometry(.24,24,16),paint(.05,.05,.06)));gN.position.set(0,2.8,.05);S.add(gN);
    // uyarı lambası: pompa simgesi
    const lt=canvas(256,256,(x)=>{x.fillStyle='#000';x.fillRect(0,0,256,256);x.fillStyle='#fff';x.fillRect(62,50,100,160);x.fillRect(46,205,132,18);x.fillStyle='#000';x.fillRect(80,68,64,50);x.strokeStyle='#fff';x.lineWidth=14;x.beginPath();x.moveTo(162,100);x.lineTo(196,120);x.lineTo(196,185);x.lineTo(214,185);x.lineTo(214,90);x.lineTo(182,60);x.stroke()});
    lamp=mesh(new THREE.PlaneGeometry(.9,.9),M({color:C(0,0,0),emissive:C(1,.6,0),emissiveMap:lt,transparent:true,alphaMap:lt}),[0,1.8,.0],0);S.add(lamp);
    gBand=new THREE.Group();const gm=M({color:C(.1,.8,.2),emissive:C(.05,.8,.15)});gBand.add(mesh(new THREE.TorusGeometry(2.17,.075,10,60,Math.PI*.525),gm,[0,0,0],0));gBand.children[0].rotation.z=Math.PI*.15;gBand.position.set(0,2.8,.0);S.add(gBand)}
  // gaz pedalı
  const PD=studio([.10,.09,.11],[.07,.07,.08]);const foot=new THREE.Group(),pedal=new THREE.Group();let pN,leg;
  {const S=PD,rub=Ph({color:C(.05,.05,.06),roughness:.7});
    pedal.add(rbox(1.3,.18,2.2,.08,metal(.6,.35),[0,0,1.1]),inst(new THREE.BoxGeometry(1.1,.08,.13),rub,7,(o,i)=>o.position.set(0,.12,.35+i*.28)));pedal.position.set(0,.6,-.6);S.add(pedal);S.add(cyl(.12,.12,1.6,metal(.4),[0,.55,-.65]).rotateZ(Math.PI/2));
    const jean=Ph({color:C(.016,.017,.022),roughness:.9,normalMap:ntex(256,256,(u,v)=>noise(u*90,v*30),2)}),shoe=paint(.46,.030,.035,.45),sole=paint(.72,.70,.66,.6);
    const sh=new THREE.Group();sh.add(rbox(1.05,.2,2.3,.09,sole,[0,.1,0]));const up=mesh(new THREE.CapsuleGeometry(.52,1.15,10,24),shoe,[0,.55,-.05]);up.rotation.x=Math.PI/2;up.scale.z=.82;sh.add(up,cyl(.48,.52,.6,shoe,[0,.85,.55]));for(let i=0;i<4;i++){const l=mesh(new THREE.CapsuleGeometry(.04,.5,4,8),rub,[0,1.0,-.55+i*.24]);l.rotation.z=Math.PI/2;sh.add(l)}
    sh.position.set(0,.12,.85);foot.add(sh);foot.position.copy(pedal.position);leg=mesh(new THREE.BufferGeometry(),jean);S.add(foot,leg);
    // araç içi yandan kesit: paspas, ön panel, direksiyon, karşı kapı, cam direği, koltuk, kapüşonlu gövde
    const trim=Ph({color:C(.035,.04,.05),roughness:.65,normalMap:ntex(256,256,(u,v)=>noise(u*90,v*90),1.5)}),blue=paint(.03,.30,.55,.28);
    S.add(box(4.6,.14,7.4,trim,[-.3,.05,1.7]),rbox(4.2,2.7,.5,.2,trim,[-.3,1.45,-2.0]),rbox(4.2,.8,1.3,.3,trim,[-.3,3.0,-1.75]),
      rbox(.3,2.9,7.4,.12,blue,[-2.5,1.5,1.7]),rbox(.12,1.7,5.6,.06,trim,[-2.3,1.5,1.9]),rbox(.14,.18,.9,.07,metal(.8),[-2.2,2.2,1.6]),
      tube([[-2.4,2.9,-2.1],[-2.4,5.0,-.9],[-2.4,6.3,.5],[-2.4,6.6,2.5],[-2.4,6.5,5.2]],.2,blue,50));
    const sw2=mesh(new THREE.TorusGeometry(.62,.1,16,60),metal(.3,.45),[0,3.95,1.75]);sw2.rotation.set(-.35,.5,0);S.add(sw2,tube([[0,3.95,1.75],[-.2,3.2,-1.4]],.13,metal(.3),10));
    S.add(rbox(2.6,.75,1.9,.3,trim,[-.3,2.05,3.2]),rbox(2.6,3.4,.6,.28,trim,[-.3,3.8,4.35]),box(1.8,1.7,1.4,trim,[-.3,.95,3.3]));
    const pano=new THREE.Group();pano.position.set(0,5.25,-.2);pano.rotation.y=Math.PI/2;S.add(pano);const dial=sign(2.6,.75,[['YUMUŞAK',100,.54]],'#1F8A3B');dial.position.set(0,.75,0);pano.add(dial);
    const bar=new THREE.Group();bar.add(rbox(3.2,.55,.15,.2,paint(.02,.02,.03),[0,0,0]));pN=box(3.0,.35,.1,M({color:C(.1,.8,.25),emissive:C(.02,.45,.1)}),[0,0,.1],0);pN.geometry.translate(1.5,0,0);pN.position.x=-1.5;bar.add(pN);pano.add(bar)}
  // eldeki 100 TL
  const note=new THREE.Group();{const nt=canvas(512,260,(x,w,h)=>{x.fillStyle='#7FB7E8';x.fillRect(0,0,w,h);x.strokeStyle='#1D4E7A';x.lineWidth=14;x.strokeRect(14,14,w-28,h-28);txt(x,'100 TL',140,w/2,h/2+8,'#12395C')});const n=mesh(new THREE.PlaneGeometry(1.35,.69),M({map:nt,side:2,roughness:.6,emissive:C(1,1,1),emissiveMap:nt,emissiveIntensity:.2}),[-.25,.5,0]);n.rotation.z=.08;note.add(n)}
  k.tak('para',note,'R',{dy:.1});

  function draw(t){
    const lip=EV.lips[Math.min(EV.lips.length-1,Math.round(t*30))]||0,{br,sw}=k.reset(t);k.goster();A.beard(.42,.7,1);let who=1;av.visible=true;const kol=[.1,.12,0,.35];
    for(const s of'LR')for(const n of['le','sh','so'])A.P[n+s].visible=true;
    ST.userData.set(0);ST.position.set(-.25,0,-1);nozzle.visible=hose.visible=true;gelis.visible=false;clock.visible=false;bsign.visible=true;lcd.userData.set(100);
    const tut=(q={})=>{A.pose({x:.6,z:1.7,t,bob:br,L:kol,...q});A.ik('R',[-1.57,2.1,-.25],{hint:[-1,-.2,.2],grip:1,up:[.3,.5,.8],dir:[-.3,-.7,-.5]})};
    if(t<3.4){use(BZ);grade([.004,.004,.008],[1.03,1.0,.97],1.12,1.06,.26,1);lcd.userData.set(Math.min(99,Math.floor(38+t*14)));
      if(t<1.15){tut({hy:.08*sw,hr:.04*sw});A.face('smug','happy',.4,t,0,[.1,0]);look(mx([-3.6,4.4,20.4],[-3.0,4.2,19.6],ease(t/1.15)),[.3,2.85,.9],33,.04)}
      else{const u=t-1.15,g=sm(1.7,2.1,t);tut({hy:.14*Math.sin(t*3),hp:-.03+.05*lip,hr:.05*sw});A.ik('L',[.95,lerp(2.2,3.05,g)+.1*Math.sin(t*6)*g,.55],{hint:[1,-1,0],up:[0,.2,1],dir:[.3,1,0]});A.face('smug','happy',.3+.4*g,t,lip,[0,0]);look(mx([-3.0,4.2,19.8],[-2.2,4.1,19.0],ease(u/2.25)),[.35,3.0,1.1],33,.05)}
    }else if(t<5.3){use(BZ);grade([.004,.004,.008],[1.03,1.0,.97],1.12,1.06,.26,1);nozzle.visible=hose.visible=false;lcd.userData.set(0);
      const u=t-3.4,p=1-Math.pow(1-clamp(u/1.5),2.4),x=lerp(-6,0,p),d=sm(1.35,1.75,u);ST.position.x=x;ST.userData.set(x);ST.userData.body.rotation.z=-.02*Math.sin(d*Math.PI);
      inCar(ST,x,-1,{t,bob:br,yaw:.6,hy:-.25,hr:.04*Math.sin(t*5)});A.face('smug','happy',.6,t,0,[.6,0]);look(mx([-1.0,4.6,22],[1.2,4.2,19.5],ease(u/1.9)),[.15,2.6,-.5],34,.04)
    }else if(t<7.7){use(BZ);grade([.004,.004,.008],[1.03,1.0,.97],1.12,1.06,.28,1);const u=t-5.3,v=Math.min(100,Math.floor(lerp(62,100.5,sm(5.3,6.0,t))));lcd.userData.set(v);const st=sm(6.0,6.25,t);
      tut({hy:lerp(.45,0,sm(6.5,6.9,t)),hp:.02,hr:.05*sw});A.face('neutral','happy',st,t,0,[lerp(.7,0,sm(6.5,6.9,t)),0]);
      if(u<1.25)look(mx([1.5,3.3,14.4],[1.5,3.2,13.6],ease(u/1.25)),[1.6,2.95,1.4],31,.04);
      else{A.ik('L',[.9,2.9,.55],{hint:[1,-1,0],up:[0,.3,1],dir:[.2,1,0]});look(mx([-.6,4.1,19.6],[-.3,4.0,18.8],ease((u-1.25)/1.15)),[.4,2.9,1.2],32,.04)}
    }else if(t<8.85){use(BZ);const u=t-7.7,z=back(u/.28);grade([.004,.002,.008],[1.05,1.0,.96],1.14,1.10,.40,1);
      tut({hr:.03*Math.sin(u*30)*Math.exp(-u*4)});A.face('neutral','shock',clamp(z),1,0,[0,-.05],0);look(mx([.45,4.0,12],[.6,3.75,7.0],z),mx([.6,3.2,1.7],[.6,3.55,1.7],z),31,.03)
    }else if(t<11.35){use(BZ);grade([.004,.004,.008],[1.03,1.0,.97],1.12,1.06,.28,1);nozzle.visible=hose.visible=false;bsign.visible=false;gelis.visible=true;const u=t-8.85,T=.86,n=Math.min(2,Math.floor(u/T)),q=clamp(u/T-n);
      // gelir, azıcık alır, gider; tekrar
      const x=-2.3+(q<.3?lerp(-7,0,1-Math.pow(1-q/.3,2)):q<.78||n>1?0:lerp(0,9,Math.pow((q-.78)/.22,2)));ST.position.x=x;ST.userData.set(x+n*7);gelis.userData.set(n+2);lcd.userData.set(q<.34?0:Math.min(100,Math.floor((q-.34)/.26*100)));
      inCar(ST,x,-1,{t,bob:br,yaw:.6,hy:-.25,hr:.05*Math.sin(t*9)});A.face('smug',n>1?'sad':'happy',.6,t,0,[.5,0]);look(mx([.4,5.2,24.5],[-.8,4.9,23.0],ease(u/2.5)),[-.7,3.0,-.3],34,.03)
    }else if(t<12.45){use(BZ);grade([.008,.004,0],[1.05,.99,.95],1.08,1.08,.34,1);nozzle.visible=hose.visible=false;clock.visible=true;const u=t-11.35;hM.rotation.z=-u*14;hH.rotation.z=-1-u*3.2;
      A.pose({x:-.75,z:1.9,t,bob:br,hy:.3,hp:-.08,L:kol,R:kol});A.face('sad','think',.2,t,0,[.7,.45]);look(mx([-.4,4.1,13.4],[0,4.1,12.2],ease(u/1.1)),[.15,3.6,1.6],31,.04)
    }else if(t<15.95){use(KA,t<13.35?1:0);grade([.0,.006,.012],[1.03,1.0,.98],1.12,1.07,.34,1);const u=t-12.45,fill=sm(13.35,15.05,t),kg=40*fill;
      kF.scale.y=Math.max(.02,fill);kN.rotation.z=Math.PI*.75-kg/60*Math.PI*1.5+(t>15.05?.07*Math.sin((t-15.05)*22)*Math.exp(-(t-15.05)*6):0);kS.visible=t>14.85;kL.visible=t>=13.35;kS.scale.setScalar(Math.max(.01,back(clamp((t-14.88)/.3))));
      bub.visible=fill>.03&&fill<.99;setP(bub,i=>[-.9+.25*Math.sin(i*2.3+t*7),4.35-((i*.137+t*1.9)%1)*(2.4-2.2*fill),.2*Math.cos(i*1.7)]);
      if(t<13.35){kF.scale.y=.02;A.pose({x:-2.45,z:1.2,yaw:.2,t,bob:br,hy:.05,L:kol});A.ik('R',[-.95,3.05,.75],{hint:[-1,-1,0],grip:0,up:[0,1,0],dir:[0,1,.2]});A.face('neutral','smug',.4,t,0,[0,0]);look(mx([-2.9,3.9,11],[-2.6,3.85,10],ease(u/.9)),[-2.0,3.25,1.1],31,.03)}
      else{who=0;av.visible=false;look(mx([1.6,4.0,16.5],[0,3.4,15.5],ease((t-13.35)/2.0)),[0,2.25,0],34,.04)}
    }else if(t<19.55){use(KY,0);who=0;grade([.0,.004,.012],[1.02,1.0,1.02],1.12,1.07,.34,1);const u=t-15.95,z=sm(17.3,17.95,t);
      const e=sm(17.55,17.9,t);kyExtra.visible=e>.01;kyExtra.scale.y=Math.max(.01,e*(1+.35*Math.sin(t*9)*sm(17.9,18.1,t)*(1-sm(18.6,19,t))));kyTag.visible=t>17.57;kyTag.scale.setScalar(Math.max(.01,back(clamp((t-17.57)/.3))));
      kyP.visible=z<.3;look(mx(mx([-1.6,5.0,19],[0,4.2,18],ease(u/1.3)),[.5,4.9,15.2],z),mx([0,2.3,0],[0,3.6,0],z),33,.04)
    }else if(t<23.65){use(YO);grade([.004,.004,.008],[1.04,1.0,.96],1.12,1.06,.26,1);const u=t-19.55;yol(u*13,false);RD.userData.body.position.y=.025*Math.sin(t*11);
      const n=sm(21.9,22.3,t);inCar(RD,0,0,{t,bob:br+.025*Math.sin(t*11),yaw:lerp(.85,.55,n),hy:lerp(-.2,-.5,n)+.08*Math.sin(t*2),hr:.06*Math.sin(t*2.6)});A.face('happy','neutral',n,t,0,[lerp(.4,0,n),0]);
      if(t<21.6)look(mx([8,4.8,19],[4,4.2,19],ease(u/2.05)),[0,2.5,0],33,.03);else look(mx([1.4,3.9,13],[.6,3.7,11.4],ease((t-21.6)/2.05)),[-.2,2.85,0],31,.03)
    }else if(t<27.55){use(YO);grade([.006,.003,.006],[1.04,1.0,.96],1.12,1.08,.28,1);const gaz=sm(23.7,23.95,t)*(1-sm(25.25,25.35,t)),fr=sm(25.32,25.5,t)*(1-sm(25.9,26.05,t)),flat=t>=25.95;
      const dist=t<25.35?(t-23.65)*9+(t-23.65)**2*7:t<25.9?35.5+14*(1-Math.pow(1-clamp((t-25.35)/.5),2.5)):49.5+(t-25.9)*6;
      yol(dist,flat);meter.visible=t<26.0;const hi=sm(23.75,24.05,t);needle.rotation.z=lerp(1.0,-1.2,hi)+.08*Math.sin(t*30)*hi;
      RD.userData.body.rotation.z=.075*gaz-.075*fr;RD.userData.body.position.y=.02*Math.sin(t*12);skid.visible=t>25.45&&t<25.98;skid.position.x=-3.5-(t<25.85?0:(t-25.85)*6);
      smoke.visible=gaz>.05;setP(smoke,i=>{const q=(t*3.2+i*.137)%1;return[-4.6-q*3.2,.55+q*1.3*((i*.61)%1)+.2*Math.sin(i),.9+.6*Math.sin(i*2.3)*q]});
      inCar(RD,0,0,{t,bob:br,yaw:.65,hy:-.3,hp:-.22*gaz+.26*fr,hr:.03*sw});A.face(gaz>.3?'angry':fr>.3?'shock':'neutral','neutral',0,t,0,[.3,0]);
      if(t<26.0)look(mx([2.4,4.6,22],[1.0,4.4,21],ease((t-23.65)/2.3)),[0,3.3,0],34,.03);
      else{const v=t-26.0;RD.userData.body.rotation.z=-.028*sm(0,.3,v);who=0;av.visible=false;look(mx([5.4,2.6,12.5],[4.4,1.8,8.4],ease(v/1.0)),mx([1.8,1.6,.8],[2.7,.9,1.4],ease(v/1.0)),32,.03)}
    }else if(t<34.6){use(DP,0);who=0;grade([.0,.005,.014],[1.02,1.0,1.02],1.12,1.08,.36,1);const u=t-27.55,dry=sm(31.55,32.3,t),lv=lerp(2.2,.16,dry),hot=sm(32.7,33.5,t),sh=hot*.025;
      dF.scale.y=lv;dSurf.position.y=1.13+lv+.02*Math.sin(t*5)*(1-dry);pmp.position.set(sh*Math.sin(t*47),1.28+sh*.5*Math.sin(t*53),.1);rot.rotation.z=-(t<32.7?t*9:32.7*9+(t-32.7)*4);
      pM.color.setRGB(lerp(.72,1,hot),lerp(.74,.12,hot),lerp(.78,.05,hot));pM.emissive.setRGB(.7*hot*(.8+.2*Math.sin(t*14)),.03*hot,0);
      const cl=sm(30.55,30.9,t)*(1-dry);cool.visible=cl>.02;cool.children.forEach((c,i)=>{const q=(t*.8+i/3)%1;c.position.set(0,1.45+q*1.7,.1);c.scale.setScalar(cl*(1.05+.12*Math.sin(q*Math.PI)))});
      heat.visible=hot>.05;setP(heat,i=>{const q=(t*1.3+i*.137)%1;return[Math.sin(i*2.4)*.75+.1*Math.sin(t*8+i),2.2+q*2.0,.5+Math.cos(i*1.3)*.35]});
      setP(flowP,i=>{const q=(t*(.9-.55*hot)+i/30)%1;return q<.55?[0,3.1+q/.55*2.55,.28]:[(q-.55)/.45*3.3,5.72,.25]});flowP.visible=lv>.2;dL.visible=dLn.visible=t<31.6;
      if(t<31.7)look(mx([2.2,5.2,19],[.4,3.9,15.5],ease(u/2.6)),mx([0,3.4,0],[0,3.3,0],ease(u/2.6)),34,.04);else look(mx([-1.8,4.4,16.5],[0,3.6,13.2],ease((t-31.7)/2.6)),[0,3.0,0],34,.04)
    }else if(t<38.3){use(GS,0);who=0;grade([.0,.003,.01],[1.02,1.0,1.0],1.12,1.08,.40,1);const u=t-34.6;
      // ibre boşa iner, ışık yanar; kural: çeyrekte doldur
      const q=t<36.6?lerp(.62,.08,sm(35.0,36.0,t)):lerp(.08,.3,sm(36.6,37.15,t));gN.rotation.z=lerp(Math.PI*.35,-Math.PI*.35,q);
      const on=t>35.68&&t<36.75&&Math.sin((t-35.68)*16)>-.3;lamp.material.emissive.setRGB(...(on?[2.2,1.1,0]:[.09,.07,.05]));gBand.visible=t>36.75;gBand.children[0].scale.setScalar(1);
      look(mx([-1.2,3.2,18.5],[0,2.8,16.5],ease(u/3.2)),[0,2.55,0],33,.04)
    }else if(t<39.75){use(PD);grade([.008,.004,.002],[1.04,1.0,.96],1.10,1.08,.36,1);A.pose({y:1.75,z:3.15,yaw:Math.PI,t,bob:br,hy:-.85,hr:.02*sw});for(const s of'LR')for(const n of['le','sh','so'])A.P[n+s].visible=false;for(const[s,k]of[['L',1],['R',-1]])A.ik(s,[k*.45,2.2,1.2],{hint:[k,-.7,0],grip:1,up:[-k*.4,1,0],dir:[0,.1,1]});A.face('happy','neutral',.3,t,0,[-.4,0]);const u=t-38.3,p=sm(.25,1.3,u),a=-.34+.2*p;pedal.rotation.x=a;foot.rotation.x=a;pN.scale.x=.08+.45*p;
      // kalça sabit, ayak bileği pedalı izler
      const ay=.6+Math.cos(a)-1.4*Math.sin(a),az=-.6+Math.sin(a)+1.4*Math.cos(a);leg.geometry.dispose();leg.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0,ay,az),V(0,ay+.6,az+.15),V(0,2.75,1.75),V(0,2.9,2.5),V(0,2.9,3.2)]),40,.4,14);
      look(mx([19.5,5.2,3.4],[18.4,4.9,2.4],ease(u/1.45)),[0,3.2,.9],35,.03)
    }else{use(k.final());const u=t-39.75,hop=Math.abs(Math.sin(t*6.2));grade([.012,.004,0],[1.03,1,.96],1.10,1.06,.26,1);k.goster('para');A.pose({t,y:.10*hop,bob:-.02*hop,hr:.10*Math.sin(t*6.2),L:kol});A.face('smug','happy',.7,t,0,[0,0]);A.ik('R',[-1.12,2.2+.05*Math.sin(t*12),.9],{hint:[-1,-.6,0],grip:1,up:[.1*Math.sin(t*6),1,0],dir:[.6,.1,.8]});k.army(u,t,.95);const q=ease(clamp((u-.8)/1.1));look(mx([0,3.9,10.6],[0,4.2,16],q),mx([-.6,3.3,0],[0,2.95,-1],q),31,.03)}
    k.render();return{box:who?k.faceBox():[.2,.35,.8,.6],an:null}}
  return{draw,canvas:k.R.domElement}}
