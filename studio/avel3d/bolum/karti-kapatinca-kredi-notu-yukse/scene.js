// Avel · "Kartı kapatınca kredi notu yükselir mi?"
import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,envFrom,V,C,M,Ph,mesh,box,inst,lathe,canvas,txt,points,setP,room,sun,kit} from './kit.js';
const steel=()=>M({color:C(.82,.84,.88),metalness:1,roughness:.18});
const tube=(p,r,m,seg=50)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(q=>V(...q))),seg,r,10),m);
const cyl=(a,b,h,m,p,n=40)=>mesh(new THREE.CylinderGeometry(a,b,h,n),m,p);
const pl=(c,r=.4)=>Ph({color:C(...c),roughness:r,clearcoat:.6});
export async function build(W,H,EV){
  const k=await kit(W,H),{A,av,look,mx,grade,use}=k;
  // ---- yazılı levha ----
  const yazi=(lines,w,h,bg,fg,res=256)=>canvas(Math.round(w*res),Math.round(h*res),(x,cw,ch)=>{x.fillStyle=bg;x.fillRect(0,0,cw,ch);x.strokeStyle=fg;x.lineWidth=ch*.035;x.strokeRect(ch*.07,ch*.07,cw-ch*.14,ch-ch*.14);const n=lines.length,s=Math.min(ch/(n+.7),cw/6.2);lines.forEach((l,i)=>txt(x,l,s,cw/2,ch/2+(i-(n-1)/2)*s*1.15+s*.05,fg,cw*.86))});
  const levha=(lines,w,h,bg='#FBF6EA',fg='#1d1d22')=>{const m=M({map:yazi(lines,w,h,bg,fg),roughness:.55}),s=M({color:C(.25,.22,.2),roughness:.6});return mesh(new THREE.BoxGeometry(w,h,.07),[s,s,s,s,m,s])};
  const at=(o,x,y,z)=>{o.position.set(x,y,z);return o};
  // ---- kredi kartı (iki yarım) ----
  const kartTex=(c1,c2,ad)=>canvas(640,404,(x,w,h)=>{const g=x.createLinearGradient(0,0,w,h);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(0,0,w,h);x.fillStyle='rgba(255,255,255,.12)';x.beginPath();x.arc(w*.82,h*.2,190,0,7);x.fill();x.fillStyle='#E9C15A';x.fillRect(60,130,110,84);x.strokeStyle='#8A6A20';x.lineWidth=5;for(const q of[158,186]){x.beginPath();x.moveTo(60,q);x.lineTo(170,q);x.stroke()}txt(x,ad,68,w/2,64,'#fff',w*.9);txt(x,'••••  ••••  ••••  2032',46,w/2,272,'#fff',w*.9);txt(x,'AVEL',44,130,348,'#fff')});
  const T1=kartTex('#1553C7','#5B2AA8','KREDİ KARTI');
  function kart(map=T1,s=1){const g=new THREE.Group(),half=[];for(const q of[-1,1]){const t=map.clone();t.repeat.set(.5,1);t.offset.set(q<0?0:.5,0);t.needsUpdate=true;const f=M({map:t,roughness:.3,metalness:.1,emissive:C(1,1,1),emissiveMap:t,emissiveIntensity:.18}),e=pl([.75,.77,.82],.3),b=mesh(new THREE.BoxGeometry(.525,.66,.035),[e,e,e,e,f,e]),h=new THREE.Group();b.position.x=q*.2625;h.add(b);g.add(h);half.push(h)}g.scale.setScalar(s);return{g,half}}
  function makas(s=1){const g=new THREE.Group(),L=[];for(const q of[-1,1]){const b=new THREE.Group();const bl=mesh(new THREE.ConeGeometry(.075,.80,4),steel(),[q*.025,.42,0]);bl.scale.z=.35;b.add(bl,tube([[q*.02,.05,0],[-q*.06,-.18,0],[-q*.12,-.30,0]],.035,steel()),mesh(new THREE.TorusGeometry(.14,.045,12,30),pl([.95,.35,.05],.3),[-q*.17,-.43,0]));g.add(b);L.push(b)}g.add(cyl(.055,.055,.12,steel(),[0,0,0],18).rotateX(Math.PI/2));g.scale.setScalar(s);return{g,open:a=>{L[0].rotation.z=a;L[1].rotation.z=-a}}}
  // Avel'in elindekiler (karakter uzayı)
  const HK=kart(T1,.85),HM=makas(1.05);av.add(HK.g,HM.g);
  const kartKoy=(x,y,z,rz=0,ry=0)=>{HK.g.visible=true;HK.g.position.set(x,y,z);HK.g.rotation.set(0,ry,rz);HK.half.forEach(h=>{h.visible=true;h.position.set(0,0,0);h.rotation.set(0,0,0)})};
  const makasKoy=(x,y,z,rz,a)=>{HM.g.visible=true;HM.g.position.set(x,y,z);HM.g.rotation.set(0,0,rz);HM.open(a)};
  // ---- ortak set ----
  function set(bg,wall,floor,amb=[.45,.42,.40]){const S=k.mk();S.background=C(...wall);S.fog=new THREE.Fog(C(...bg),24,60);S.environment=envFrom(k.R,room(amb,[[-7,7,7,5,5,.2,[7,6.2,5.2]],[8,5,4,.2,5,6,[2.2,2.6,3]]]));S.environmentIntensity=.65;
    S.add(mesh(new THREE.PlaneGeometry(50,30),M({color:C(...wall),roughness:.92,normalMap:ntex(512,512,(u,v)=>fbm(u*130,v*70,3),.6)}),[0,10,-3]));
    const f=mesh(new THREE.PlaneGeometry(50,40),Ph({map:tex(512,512,(u,v)=>{const j=Math.floor(u*10),n=fbm(u*60,v*5+j*3,3),g=sm(0,.04,Math.min((u*10)%1,1-(u*10)%1)),s=(.75+.4*n)*(.55+.45*g);return[floor[0]*s,floor[1]*s,floor[2]*s]},{srgb:1,repeat:[4,3]}),roughness:.38,clearcoat:.3}));f.rotation.x=-Math.PI/2;S.add(f);
    S.add(box(50,.35,.1,pl([.88,.84,.76]),[0,.17,-2.93]));sun(S,[1,.92,.82],2.4,[-5,10,8],9);const p=new THREE.PointLight(C(.55,.8,1),18,16,1.6);p.position.set(4,5,3);S.add(p);return S}
  // ===== EV (kanca) =====
  const EVS=set([.3,.55,.55],[.10,.34,.36],[.62,.42,.24]);
  {const S=EVS,wd=pl([.40,.22,.11]);S.add(box(2.6,.12,.7,wd,[-2.6,3.3,-2.6]),box(2.6,.12,.7,wd,[2.7,4.4,-2.6]));const r=rng(6);S.add(inst(new THREE.BoxGeometry(.2,.8,.5),pl([1,1,1],.6),16,(o,i,c)=>{const a=i<8;o.position.set((a?-3.5:1.8)+(i%8)*.24,(a?3.76:4.86)-(r()*.06),-2.6);o.scale.y=.8+r()*.25;o.position.y-=(1-o.scale.y)*.4;c.setHSL(r(),.55,.45);return 1}));
   const pot=lathe([[0,0],[.35,0],[.48,.7],[.42,.72],[0,.72]],28);S.add(mesh(pot,pl([.80,.32,.14]),[-2.7,0,-1.9]));S.add(inst(new THREE.SphereGeometry(.22,14,10),pl([.15,.42,.18],.7),40,o=>{const a=r()*6.28,h=r();o.position.set(-2.7+Math.cos(a)*.55*(1-h*.5),.9+h*1.3,-1.9+Math.sin(a)*.4);o.scale.set(.6,1.3,.4);o.rotation.set(r(),r(),r()-.5)}))}
  // ===== KREDİ NOTU KADRANI =====
  const GS=set([.1,.14,.28],[.07,.11,.24],[.30,.22,.20],[.3,.32,.45]);let ibre;
  {const S=GS,g=new THREE.Group();g.position.set(0,3.9,0);
   const dial=canvas(1024,1024,(x,w,h)=>{x.fillStyle='#FBF6EA';x.fillRect(0,0,w,h);const cols=['#D8342B','#EE7A21','#F2C230','#9CCB3B','#2E9E4F'];cols.forEach((c,i)=>{x.beginPath();x.arc(512,512,390,Math.PI+i*Math.PI/5,Math.PI+(i+1)*Math.PI/5);x.lineWidth=150;x.strokeStyle=c;x.stroke()});txt(x,'DÜŞÜK',66,190,590,'#B3241D');txt(x,'YÜKSEK',66,830,590,'#1F7A3A');txt(x,'KREDİ NOTU',104,512,780,'#1d1d22')});
   const d=mesh(new THREE.CircleGeometry(1.8,72),M({map:dial,roughness:.5}),[0,0,.14]);g.add(d,cyl(1.92,1.92,.24,pl([.85,.6,.2],.25),[0,0,0],72).rotateX(Math.PI/2),mesh(new THREE.TorusGeometry(1.84,.09,16,80),M({color:C(1,.72,.28),metalness:1,roughness:.25}),[0,0,.16]));
   ibre=new THREE.Group();ibre.position.z=.26;const n=mesh(new THREE.ConeGeometry(.11,1.5,20),pl([.04,.04,.05],.25),[0,.75,0]);n.scale.z=.4;ibre.add(n);g.add(ibre,mesh(new THREE.SphereGeometry(.18,24,18),M({color:C(1,.72,.28),metalness:1,roughness:.2}),[0,0,.28]));S.add(g);
   S.add(cyl(.18,.22,2.1,pl([.5,.38,.16],.3),[0,1.05,-.05]),cyl(.9,1.05,.25,pl([.5,.38,.16],.3),[0,.12,-.05]))}
  // ===== BANKA =====
  const BS=set([.5,.55,.65],[.55,.62,.70],[.40,.40,.44]);let evrak,muhur,damga,yeniKart,eskiKart;const alev=[];
  {const S=BS,wd=pl([.36,.19,.09],.35);S.add(at(levha(['BANKA'],2.6,.75,'#163A63','#ffffff'),0,5.5,-2.9));
   S.add(box(4.6,1.85,.9,wd,[0,.93,1.35]),box(4.9,.14,1.15,pl([.86,.84,.80],.2),[0,1.92,1.35]));for(let i=-2;i<=2;i++)S.add(box(.74,1.35,.05,pl([.46,.26,.12],.4),[i*.9,.95,1.82]));
   evrak=levha(['KREDİ','BAŞVURUSU'],1.5,1.0);evrak.rotation.x=-1.05;evrak.scale.setScalar(.8);evrak.position.set(.6,2.33,1.5);S.add(evrak);
   damga=at(levha(['RİSKLİ!'],1.0,.34,'#C4261D','#ffffff'),.6,2.31,1.72);damga.rotation.set(-1.05,0,.16);S.add(damga);
   muhur=new THREE.Group();muhur.scale.setScalar(.8);muhur.add(cyl(.42,.45,.22,pl([.08,.08,.1],.3),[0,.11,0]),cyl(.13,.19,.5,wd,[0,.46,0]),mesh(new THREE.SphereGeometry(.25,24,18),wd,[0,.82,0]));S.add(muhur);
   const a=kart(kartTex('#B3241D','#5A0E0A','AİDATLI'),1.25),b=kart(kartTex('#159C55','#0B5B6E','AİDATSIZ'),1.25);eskiKart=a.g;yeniKart=b.g;S.add(eskiKart,yeniKart);
   for(let i=0;i<9;i++){const f=mesh(new THREE.ConeGeometry(.12,.55,12),new THREE.MeshBasicMaterial({color:i%2?C(3,.7,.05):C(3,1.8,.15)}),null,0);S.add(f);alev.push(f)}}
  // ===== LİMİT DEPOLARI =====
  const cam_=()=>Ph({color:C(.7,.85,1),roughness:.05,transparent:true,opacity:.13,clearcoat:1,depthWrite:false,side:2}),sivi=M({color:C(.36,.004,.004),roughness:.4,envMapIntensity:.35});
  const halka=M({color:C(.92,.93,.96),metalness:1,roughness:.2});
  const kap=(h,r)=>{const g=new THREE.Group();g.add(mesh(new THREE.CylinderGeometry(r,r,h,48,1,true),cam_(),[0,h/2,0],0));for(const y of[0,h])g.add(mesh(new THREE.TorusGeometry(r,.05,12,60).rotateX(Math.PI/2),halka,[0,y,0]));return g};
  const dolu=r=>{const m=cyl(r,r,1,sivi,null,48);return{m,set:h=>{m.visible=h>.01;m.scale.y=Math.max(.01,h);m.position.y=h/2}}};
  const LS=set([.28,.14,.36],[.20,.09,.28],[.34,.26,.30],[.38,.3,.45]);let ust,l20,l10;
  {const S=LS,L1=new THREE.Group(),alt=kap(1.7,1.0);ust=kap(1.7,1.0);ust.position.y=1.7;L1.add(alt,ust);L1.position.y=.5;S.add(L1,cyl(1.35,1.45,.5,pl([.85,.6,.2],.3),[0,.25,0]));
   alt.add(at(levha(['KART 2','10 BİN'],1.3,.8,'#5B2AA8','#ffffff'),0,.85,1.06));ust.add(at(levha(['KART 1','10 BİN'],1.3,.8,'#1553C7','#ffffff'),0,.85,1.06));
   l20=at(levha(['TOPLAM LİMİT','20 BİN'],2.3,.9),0,4.75,0);l10=at(levha(['TOPLAM LİMİT','10 BİN'],2.3,.9,'#FFD23F'),0,4.75,0);S.add(l20,l10)}
  const KS=set([.28,.14,.36],[.20,.09,.28],[.34,.26,.30],[.38,.3,.45]),kd=[],pct=[];
  {const S=KS;[[-1.1,3.0,'20 BİN LİMİT','%25 DOLU','ÖNCE'],[1.1,1.5,'10 BİN LİMİT','%50 DOLU','SONRA']].forEach(([x,h,lim,p,ad],i)=>{const g=kap(h,.78),d=dolu(.74);g.add(d.m);g.position.set(x,.8,0);S.add(g,cyl(.95,1.0,.8,pl([.85,.6,.2],.3),[x,.4,0]));S.add(at(levha([ad,lim],1.8,.75),x,h+1.35,0));const q=at(levha([p],1.6,.55,i?'#C4261D':'#2E7D46','#ffffff'),x,.95,1.1);S.add(q);kd.push(d);pct.push(q)});S.add(at(levha(['AYNI BORÇ','5 BİN'],1.8,.75,'#FFD23F'),1.1,4.5,0))}
  // ===== MASA: borç silinmiyor =====
  const MS=set([.5,.3,.18],[.55,.30,.14],[.40,.26,.16]);let silgi,kesik;
  {const S=MS,wd=pl([.34,.17,.08],.3);S.add(box(4.6,.22,2.6,wd,[0,1.9,0]));for(const x of[-2,2])for(const z of[-1,1])S.add(box(.22,1.8,.22,wd,[x,.9,z]));
   const borc=levha(['KART BORCU','5.000 TL'],2.4,1.75,'#FBF6EA','#B3241D');borc.position.set(0,2.95,-.35);borc.rotation.x=-.12;S.add(borc);
   const K=kart(T1,1.75);K.g.position.set(0,2.26,.88);K.g.rotation.x=-1.18;K.half[0].position.x=-.3;K.half[0].rotation.z=.25;K.half[1].position.x=.32;K.half[1].rotation.z=-.18;S.add(K.g);
   silgi=new THREE.Group();silgi.add(box(.5,.34,.26,pl([.95,.45,.55],.6),[-.14,0,0]),box(.30,.36,.28,pl([.15,.3,.75],.4),[.22,0,0]));S.add(silgi);const r=rng(14);kesik=inst(new THREE.CapsuleGeometry(.032,.11,3,8),pl([.95,.5,.6],.7),50,o=>{o.position.set((r()-.5)*2.2,2.05,.05+r()*.35);o.rotation.set(1.57,0,r()*6)});S.add(kesik)}
  // ===== TAKSİT =====
  const TS=set([.35,.45,.5],[.16,.28,.40],[.55,.40,.26]),tks=[],odendi=[],paralar=[];
  {const S=TS;for(let i=0;i<6;i++){const x=.55+(i%2)*1.1,y=4.48-Math.floor(i/2)*.95,a=at(levha([`${i+1}. TAKSİT`,'BEKLİYO'],1.05,.8),x,y,-.5),b=at(levha([`${i+1}. TAKSİT`,'ÖDE!'],1.05,.8,'#FFD23F','#8A1A10'),x,y,-.5);S.add(a,b);tks.push(a);odendi.push(b)}
   S.add(box(2.5,.1,.3,pl([.4,.22,.1]),[1.22,1.75,-.5]),box(.12,1.75,.12,pl([.4,.22,.1]),[.2,.87,-.6]),box(.12,1.75,.12,pl([.4,.22,.1]),[2.25,.87,-.6]));
   const gold=M({color:C(1,.66,.2),metalness:1,roughness:.25});for(let i=0;i<6;i++){const c=cyl(.2,.2,.06,gold,null,28);S.add(c);paralar.push(c)}}
  // ===== GEÇMİŞ PANOSU =====
  const HS=set([.14,.3,.24],[.08,.22,.18],[.36,.25,.17],[.35,.42,.38]),hucre=[],yillar=[];let eski;
  {const S=new THREE.Group();S.position.y=.3;HS.add(S);S.add(box(4.1,3.9,.16,pl([.40,.22,.10]),[0,3.4,-.5]),box(3.9,3.7,.1,pl([.93,.90,.82],.7),[0,3.4,-.40]),box(.16,1.8,.16,pl([.4,.22,.1]),[-1.6,.6,-.5]),box(.16,1.8,.16,pl([.4,.22,.1]),[1.6,.6,-.5]));
   S.add(at(levha(['ÖDEME GEÇMİŞİ'],3.4,.56,'#163A63','#ffffff'),0,4.9,-.3));
   const tik=canvas(128,128,x=>{x.fillStyle='#2E9E4F';x.fillRect(0,0,128,128);x.strokeStyle='#fff';x.lineWidth=18;x.lineCap='round';x.beginPath();x.moveTo(28,66);x.lineTo(54,92);x.lineTo(102,38);x.stroke()}),bos=pl([.70,.68,.62],.7),yes=M({map:tik,roughness:.4,emissive:C(1,1,1),emissiveMap:tik,emissiveIntensity:.2});
   ['2023','2024','2025','2026'].forEach((y,j)=>{const yl=at(levha([y],.72,.42),-1.5,4.2-j*.55,-.3);yillar.push(yl);S.add(yl);for(let i=0;i<6;i++){const a=box(.36,.42,.08,bos,[-.86+i*.47,4.2-j*.55,-.31]),b=box(.38,.44,.1,yes,[-.86+i*.47,4.2-j*.55,-.28]);S.add(a,b);hucre.push(b)}});
   eski=kart(kartTex('#6B5A45','#3A2E22','ESKİ KART'),1.4);eski.g.position.set(0,1.5,.35);eski.g.rotation.x=-.1;HS.add(eski.g,box(1.8,1.04,.7,pl([.85,.6,.2],.3),[0,.52,.2]))}
  // ===== TERAZİ =====
  const ZS=set([.12,.2,.35],[.10,.17,.33],[.32,.22,.18],[.32,.35,.48]),kefe=[];let kol,agir;
  {const S=ZS,au=M({color:C(1,.7,.26),metalness:1,roughness:.28});S.add(cyl(.95,1.15,.3,au,[0,.15,0]),cyl(.11,.17,4.2,au,[0,2.3,-.3]),mesh(new THREE.SphereGeometry(.22,24,18),au,[0,4.5,-.3]));
   kol=new THREE.Group();kol.position.set(0,4.35,-.12);kol.add(box(3.0,.14,.14,au,[0,0,0]));S.add(kol);
   for(const q of[-1,1]){const g=new THREE.Group();g.add(cyl(.82,.68,.12,au,[0,-2.1,0]));for(const[a,b]of[[-.8,0],[.8,0],[0,-.6]])g.add(tube([[0,0,0],[a,-2.08,b]],.018,au,4));S.add(g);kefe.push(g)}
   agir=new THREE.Group();agir.add(box(.94,.70,.62,pl([.10,.55,.26],.35),[0,.35,0]),at(levha(['ÖDEME','ALIŞKANLIĞI'],.92,.66,'#1F7A3A','#ffffff'),0,.35,.34));kefe[0].add(agir);
   for(const[x,y]of[[-.28,0],[.28,0],[0,.5]])kefe[1].add(box(.5,.48,.5,pl([.55,.58,.66],.4),[x,-1.8+y,0]));kefe[1].add(at(levha(['DİĞER'],.95,.36),0,-1.82,.34))}
  // ===== SON ÖDEME =====
  const OS=set([.6,.4,.25],[.72,.40,.17],[.55,.36,.2]);let tak1,tak2;
  {const S=OS;tak1=at(levha(['SON ÖDEME','15 OCAK'],1.6,1.15),1.05,4.4,-1.2);tak2=at(levha(['ÖDENDİ ✓','ZAMANINDA'],1.6,1.15,'#2E9E4F','#ffffff'),1.05,4.4,-1.2);S.add(tak1,tak2,cyl(.07,.07,3.4,pl([.3,.18,.1]),[1.05,1.9,-1.35]),cyl(.6,.7,.15,pl([.3,.18,.1]),[1.05,.08,-1.35]))}
  const tel=new THREE.Group();{const sc=canvas(240,432,(x,w,h)=>{x.fillStyle='#0F7A5A';x.fillRect(0,0,w,h);txt(x,'BORÇ',82,w/2,h*.20,'#fff',w*.92);txt(x,'ÖDE',104,w/2,h*.43,'#FFE27A',w*.92)});tel.add(box(.56,.98,.09,pl([.03,.03,.04],.2),[0,0,0]),mesh(new THREE.PlaneGeometry(.48,.88),M({map:sc,emissive:C(1,1,1),emissiveMap:sc,emissiveIntensity:.5}),[0,0,.047]));av.add(tel)}
  // ===== LİMİTİ DOLDURMA =====
  const DS=set([.28,.14,.36],[.20,.09,.28],[.34,.26,.30],[.38,.3,.45]),d3=dolu(.96);let musluk,akis;
  {const S=DS,g=kap(3.2,1.0);g.add(d3.m);g.position.y=.5;S.add(g,cyl(1.35,1.45,.5,pl([.85,.6,.2],.3),[0,.25,0]));
   S.add(mesh(new THREE.TorusGeometry(1.02,.06,12,60).rotateX(Math.PI/2),pl([.95,.08,.05]),[0,3.38,0]),at(levha(['LİMİT SINIRI'],1.5,.4,'#C4261D','#ffffff'),0,3.38,1.12),at(levha(['BOŞ KALSIN'],1.5,.46,'#2E7D46','#ffffff'),0,2.62,1.1));
   S.add(tube([[-2.6,4.4,0],[-.8,4.4,0],[-.45,4.2,0],[-.45,3.8,0]],.14,steel()));musluk=new THREE.Group();musluk.position.set(-1.1,4.65,0);musluk.add(cyl(.07,.07,.4,steel(),[0,-.1,0]),box(.7,.11,.16,pl([.9,.1,.08]),[0,.14,0]));S.add(musluk);akis=cyl(.09,.09,1,sivi,null,20);S.add(akis)}

  const sh=(t,a,d)=>ease(clamp((t-a)/d));
  function draw(t){
    const lip=EV.lips[Math.min(EV.lips.length-1,Math.round(t*30))]||0,{br,sw}=k.reset(t);k.goster();A.beard(.42,.7,1);HK.g.visible=HM.g.visible=tel.visible=false;let who=1;const kol0=[.1,.12,0,.35];
    const tutK=(x,y,z)=>A.ik('L',[x,y,z],{hint:[1,-.7,0],grip:1}),tutM=(x,y,z)=>A.ik('R',[x,y,z],{hint:[-1,-.7,0],grip:1});
    if(t<5.5){use(EVS);grade([.0,.008,.010],[1.03,1,.97],1.12,1.07,.30,1);
      const kx=.34,ky=2.68,kz=1.16;
      if(t<2.55){const konus=sm(1.15,1.25,t),u=sm(1.9,2.4,t);A.pose({t,bob:br,hy:.06*Math.sin(t*2.6),hp:.02+.05*lip*konus,hr:.05*sw});A.face('smug','happy',u,t,lip*konus,[.05,-.2*(1-konus)]);kartKoy(kx,ky,kz,Math.PI/2+.03*Math.sin(t*3));makasKoy(-.40,2.69,1.22,-Math.PI/2+.05*Math.sin(t*5),.18+.14*Math.abs(Math.sin(t*5)));tutK(.78,2.34,1.10);tutM(-.86,2.62,1.14);look(mx([.5,3.7,10.2],[.1,3.7,9.0],ease(t/2.55)),[.02,3.22,0],30,.065)}
      else if(t<3.6){const u=t-2.55,p=sh(t,2.67,.45);A.pose({t,bob:br,hy:-.16*p,hr:.07});A.face('smug','happy',.4,t,0,[-.5,-.15]);kartKoy(kx,ky,kz,Math.PI/2);makasKoy(lerp(-.40,-.58,p),lerp(2.69,2.65,p),1.3,lerp(-Math.PI/2,-1.0,p),.15+.3*Math.abs(Math.sin(t*10)));tutK(.78,2.34,1.10);tutM(lerp(-.86,-.98,p),lerp(2.62,2.40,p),1.15);look(mx([-2.0,3.7,8.4],[-1.4,3.7,7.6],ease(u)),[-.1,3.15,.4],30,.06)}
      else{const u=t-3.6,gir=sh(t,3.63,.45),kes=sh(t,4.05,.4),cut=t>4.45,ayr=back(clamp((t-4.45)/.22)),cek=sh(t,4.47,.25),f=clamp((t-5.08)/.42);A.pose({t,bob:br,hp:.08,hr:-.04});A.face('think','happy',cut?1:.2,t,0,[.15,-.75]);kartKoy(kx,ky,kz,Math.PI/2);
        const px=lerp(-.55,-.28,gir)+.30*kes;makasKoy(px-.42*cek,2.67,1.22,-Math.PI/2,cut?.30*cek:.38*(1-kes)+.06+.12*Math.abs(Math.sin(t*14))*(kes>0&&kes<1?1:0));tutK(.78,2.34,1.10);tutM(px-.42*cek-.48,2.65,1.14);
        if(cut){const h=HK.half[1];h.position.set(.26*ayr-2.3*f*f,-.14*ayr-.3*f,.1*ayr+.3*f);h.rotation.z=-.42*ayr-1.3*f}
        look(mx([.5,3.2,8.2],[.3,3.1,7.4],ease(u/1.9)),[.1,2.95,.5],30,.05)}
    }else if(t<6.75){use(EVS);const z=back((t-5.62)/.28);grade([.0,.006,.010],[1.06,1,.95],1.12,1.10,.42,1);A.pose({t,hr:.035*Math.sin(t*32)*Math.exp(-Math.max(0,t-5.75)*4),L:[.3,.35,.1,1.2],R:[.3,.35,.1,1.2]});A.face('neutral','shock',z,t,0,[0,-.1],0);look(mx([0,3.8,9.0],[0,3.75,5.4],z),[0,3.62,0],31,.02)
    }else if(t<10.35){use(GS,0);who=0;grade([.0,.004,.01],[1.04,1,.98],1.12,1.07,.34,1);const u=t-6.75;
      // açı: +1.57 en düşük, -1.57 en yüksek
      let a=.05;const yuk=sh(t,7.05,.35),geri=sh(t,7.45,.35),dus=sh(t,7.96,.55);a-=.35*yuk*(1-geri);a+=.95*dus+(t>8.5?.08*Math.sin((t-8.5)*14)*Math.exp(-(t-8.5)*3):0);ibre.rotation.z=a;
      look(mx([1.6,3.5,14.0],[-.2,3.7,11.6],ease(u/3.6)),[0,3.45,0],32,.02)
    }else if(t<12.55){use(BS);grade([.0,.004,.008],[1.02,1,.98],1.06,1.06,.30,1);const u=t-10.35,vur=sh(t,11.5,.25),kalk=sh(t,11.9,.35);
      A.pose({z:-.1,t,bob:br,hp:.06+.12*vur,L:kol0,R:kol0});A.face('happy','sad',vur,t,0,[.5,-.6]);eskiKart.visible=yeniKart.visible=false;alev.forEach(f=>f.visible=false);evrak.visible=true;
      muhur.visible=t>11.3&&kalk<.95;muhur.position.set(lerp(1.3,.78,sh(t,10.9,.5))+1.7*kalk,lerp(3.3,2.34,vur)+.8*kalk,1.76);muhur.rotation.set(.52*vur*(1-kalk),0,0);damga.visible=t>11.76;
      look(mx([-1.6,4.4,12.2],[-.5,4.2,10.4],ease(u/2.2)),[0,3.0,.6],31,.02)
    }else if(t<15.9){use(LS,0);who=0;grade([.004,0,.008],[1.03,1,.99],1.10,1.06,.32,1);const u=t-12.55,git=sh(t,13.75,.8);
      ust.position.set(3.8*git,1.7+.3*sh(t,13.5,.25),0);ust.rotation.z=-.5*git;ust.visible=git<.98;const yeni=t>14.7;l20.visible=!yeni;l10.visible=yeni;l10.scale.setScalar(1+.18*Math.sin(clamp((t-14.7)/.4)*Math.PI));l10.position.y=l20.position.y=lerp(4.75,3.15,sh(t,14.7,.4));
      look(mx([-2.6,4.2,14.6],[.8,3.6,13.2],ease(u/3.3)),[0,2.2,0],32,.02)
    }else if(t<19.15){use(KS,0);who=0;grade([.004,0,.008],[1.03,1,.99],1.10,1.06,.32,1);const u=t-15.9,d=.75*sh(t,16.6,.9);kd[0].set(d);kd[1].set(d);pct[0].visible=t>17.4;pct[1].visible=t>18.0;pct[1].scale.setScalar(1+.25*Math.sin(clamp((t-18.0)/.5)*Math.PI));
      look(mx([.8,3.9,16.6],[.1,3.2,15.2],ease(u/3)),[0,2.25,0],32,.02)
    }else if(t<21.65){use(MS,0);who=0;grade([.008,.003,0],[1.03,1,.96],1.08,1.06,.32,1);const u=t-19.15,gel=sh(t,20.0,.4),sur=clamp((t-20.4)/1.0),git=sh(t,21.35,.3);
      silgi.visible=t>20.0;silgi.position.set(lerp(2.2,.02,gel)+.24*Math.sin(sur*Math.PI*7)+2.2*git,2.32+.06*Math.sin(sur*Math.PI*3),-.02);silgi.rotation.z=.4+.12*Math.sin(t*20);kesik.count=Math.floor(50*sur);
      look(mx([2.4,5.0,11.6],[.4,4.4,10.6],ease(u/2.5)),[0,2.5,0],31,.02)
    }else if(t<24.15){use(TS);grade([.0,.004,.008],[1.02,1,.98],1.08,1.06,.30,1);const u=t-21.65,ic=sh(t,22.9,.25);
      A.pose({x:-1.12,yaw:.22,t,bob:br-.07*sm(21.75,22.1,t)*(1-sm(22.6,23,t)),hp:.14*sm(21.7,22.1,t)*(1-ic*.7),hy:.25*ic,R:kol0});A.face('sad','neutral',.2,t,0,[.6,.1]);A.ik('L',[.80,2.25,.9],{hint:[1,-1,0]});
      tks.forEach((a,i)=>{const t0=22.25+i*.25,on=t>t0+.25;a.visible=!on;odendi[i].visible=on;odendi[i].scale.setScalar(1+.2*Math.sin(clamp((t-t0-.25)/.3)*Math.PI));const p=clamp((t-t0)/.28),c=paralar[i];c.visible=p>0;c.position.set(lerp(-.2,.42+i*.33,p),1.84+.36*(1-p)*(1-p),lerp(.9,-.4,p));c.rotation.set(1.1*(1-p),(1-p)*9,0)});
      look(mx([.2,3.9,15.4],[0,3.8,14.2],ease(u/2.5)),[.1,2.9,0],31,.02)
    }else if(t<27.4){use(HS,0);who=0;grade([.0,.006,.004],[1.02,1,.97],1.08,1.06,.30,1);const n=Math.floor(24*clamp((t-25.2)/1.75));hucre.forEach((h,i)=>{h.visible=i<n;h.scale.setScalar(i===n-1?1.25:1)});eski.g.rotation.y=.18*Math.sin(t*2);
      const q=sh(t,24.9,.9);yillar.forEach(y=>y.visible=q>.8);look(mx([.9,2.7,8.6],[-.3,3.6,14.8],q),mx([0,1.7,.3],[0,3.0,0],q),31,lerp(.02,.08,sm(.75,1,q)))
    }else if(t<30.45){use(ZS,0);who=0;grade([.0,.004,.01],[1.04,1,.97],1.12,1.07,.34,1);const u=t-27.4,koy=sh(t,27.45,.35),e=sh(t,27.75,.4),a=.22*e+(t>28.15?.035*Math.sin((t-28.15)*13)*Math.exp(-(t-28.15)*3.5):0);
      kol.rotation.z=a;kefe.forEach((g,i)=>{const q=i?1:-1;g.position.set(q*1.45*Math.cos(a),4.35+q*1.45*Math.sin(a),0)});agir.position.y=-2.04+.9*(1-koy);agir.visible=true;
      look(mx([-1.8,3.6,14.8],[.5,3.4,13.8],ease(u/3)),[0,2.75,0],32,.02)
    }else if(t<33.15){use(OS);grade([.010,.004,0],[1.03,1,.96],1.08,1.06,.30,1);const u=t-30.45,bas=sh(t,32.25,.3),ok=t>32.69;tak1.visible=!ok;tak2.visible=ok;tak2.scale.setScalar(1+.18*Math.sin(clamp((t-32.69)/.35)*Math.PI));
      A.pose({x:-.7,yaw:.12,t,bob:br,hp:.14*(1-sm(32.6,32.9,t)),hy:.3*sm(32.7,33,t),hr:.03*sw});A.face('neutral','happy',sm(32.6,32.9,t),t,0,ok?[.6,.2]:[.2,-.7]);
      tel.visible=true;tel.scale.setScalar(1.35);tel.position.set(-.48,2.54,1.22);tel.rotation.set(-.25,0,-.06);A.ik('L',[-.14,2.22,1.12],{hint:[1,-1,0],grip:1});A.ik('R',[lerp(-1.40,-1.04,bas),lerp(2.2,2.40,bas),lerp(1.0,1.24,bas)],{hint:[-1,-.8,0],grip:1});
      look(mx([-1.1,4.0,12.0],[-.2,3.8,11.2],ease(u/2.7)),[.12,3.1,0],31,.03)
    }else if(t<35.25){use(DS,0);who=0;grade([.004,0,.008],[1.03,1,.99],1.10,1.06,.32,1);const u=t-33.15,p=sh(t,33.25,1.15),kapa=sh(t,34.35,.3),h=.4+1.25*p;d3.set(h);musluk.rotation.y=1.45*kapa;akis.visible=kapa<.6;const top=3.83,bot=.5+h;akis.position.set(-.45,(top+bot)/2,0);akis.scale.set(1-kapa,top-bot,1-kapa);
      look(mx([1.8,4.3,15.4],[-.3,3.8,14.2],ease(u/2.1)),[-.1,2.35,0],32,.02)
    }else if(t<38.65){use(BS);grade([.0,.004,.008],[1.02,1,.98],1.08,1.06,.30,1);const u=t-35.25,gel=sh(t,37.2,.55),git=sh(t,36.5,.5),yan=sm(35.75,36.0,t)*(1-git);
      evrak.visible=damga.visible=muhur.visible=false;eskiKart.visible=git<.98;eskiKart.position.set(-.1-3.4*git,2.45,1.6);eskiKart.rotation.set(-.35,0,.04*Math.sin(t*30)*yan);
      alev.forEach((f,i)=>{f.visible=yan>.02;const q=(i%5)/4-.5,s=yan*(.5+.35*Math.abs(Math.sin(t*13+i*2.1)));f.position.set(eskiKart.position.x+q*1.25+(i>4?.14:0),2.78+.22*s+(i>4?.06:0),i>4?1.30:1.40);f.scale.set(s,s,s*.5)});
      yeniKart.visible=gel>.01;yeniKart.position.set(lerp(2.9,0,gel),2.45,1.65);yeniKart.rotation.set(-.35,0,0);
      A.pose({z:-.1,t,bob:br,hp:.08,hy:.1*sm(36.5,36.9,t)*(1-gel),L:kol0,R:kol0});if(t<36.6)A.face('neutral','angry',sm(35.5,35.9,t),t,0,[0,-.6]);else A.face('neutral','happy',sm(37.4,38,t),t,0,[.3*(1-gel),-.5]);
      look(mx([1.4,4.2,11.6],[.2,4.0,10.6],ease(u/3.4)),[0,3.05,.6],31,.02)
    }else{use(k.final());const u=t-38.65,hop=Math.abs(Math.sin(t*6.2));grade([.012,.004,0],[1.03,1,.96],1.10,1.06,.26,1);A.pose({t,y:.08*hop,bob:-.02*hop,hr:.08*Math.sin(t*6.2),R:kol0});A.face('happy','smug',sm(1.3,1.8,u),t,0,[.1,0]);
      kartKoy(.80,2.85+.04*Math.sin(t*9),1.12,.10*Math.sin(t*5),-.15);tutK(1.12,2.50,1.0);const q=ease(clamp((u-.7)/1.2));k.army(u,t,.75);look(mx([.2,3.8,9.0],[0,4.2,15.6],q),mx([.1,3.2,0],[0,2.85,-1],q),31,.02)}
    k.render();return{box:who?k.faceBox():[.2,.35,.8,.6],an:null}}
  return{draw,canvas:k.R.domElement}}
