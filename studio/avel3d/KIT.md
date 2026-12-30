# Avel 3D kiti — bölüm yazma kılavuzu
Bir bölüm = `bolum/<ad>/scene.js` + `bolum/<ad>/overlay.json` (ses.mp3 ve timing.json hazır gelir). Kaliteli, tamamlanmış örnek: `bolum/sac-beyazi/`. ÖNCE ONU BAŞTAN SONA OKU, aynı düzen ve kalitede yaz. `bolum/sakal-yagi/scene.js` ek örnek (DNA, kadran, para, yakın cilt sahneleri).

## scene.js
`import {THREE,clamp,lerp,ease,sm,back,rng,noise,fbm,tex,ntex,envFrom,V,C,M,Ph,mesh,box,inst,lathe,canvas,txt,points,setP,room,sun,kit} from './kit.js'`
`export async function build(W,H,EV){const k=await kit(W,H); ... function draw(t){...; k.render(); return{box:kisi?k.faceBox():[.2,.35,.8,.6],an:null}} return{draw,canvas:k.R.domElement}}`
- `draw(t)` t saniyesindeki kareyi BAŞTAN çizer: kareler 16 makinede karışık sırada çekilir. Önceki kareye bağlı durum, Math.random, Date YASAK (rng(tohum) kullan, sadece kurulumda). Görünürlük/konum/renk her karede yeniden atanır.
- Her karede ilk iş: `const {br,sw}=k.reset(t); k.goster(); A.beard(.42,.7,1);`
- Süre bitişi: son sahne son kelimeden sonra da (TOTAL = süre+0.6) çizmeye devam eder.
### k içindekiler
- Setler (THREE.Scene döner, `k.use(k.banyo())` ile seç; Avel otomatik oraya geçer, istemezsen `k.use(S,0)`): `banyo()` (+`k.mist(t)` buhar), `oda()` (duvar+parke; `k.calendar(yas,f)` 22–32 takvim), `kapi()` (`k.K.tabela='DOKTOR'` ilk kapi() çağrısından ÖNCE; `k.door.rotation.y`), `para()` (altın yığını, kişi yok), `final()` (turuncu fon; `k.army(u,t,t0)` Avel kalabalığı). KENDİ SETİNİ yaz: `const S=k.mk(); S.background=C(..); S.fog=..; S.environment=envFrom(k.R,room([ortam rgb],[[x,y,z,g,y,d,[ışık rgb 1–12]],..])); sun(S,[rgb],2.5,[-5,9,7],8)` + bir renkli PointLight. Konu mutfak/araba/sokak/telefon ise o mekânı kur.
- `k.look([kamera],[hedef],fov,.05)`, `k.mx(a,b,ease(..))` ara değer, `k.grade([lift],[gain],doygunluk 1.1,kontrast 1.06,vinyet .3,pozlama 1,bloom .24,eşik .92)` her sahnede çağrılır, `k.walk(t,w)` yürüme, `k.stream/k.setD` akan sıvı/damla, `k.bottle` SAKAL YAĞI şişesi (sadece o konu), `k.tak(ad,grup,'R',{dy,s})` + `k.goster(ad)` eldeki eşya.
### Avel (A=k.A, kök k.av)
Ayaklar y=0, boy 4.6; kafa merkezi (0,3.7,0), yüz z≈.6, saç tepesi y≈4.6; omuz (±.8,2.5,0); elin omuzdan erişimi EN FAZLA 1.42. +z kameraya bakar. L eli +x (ekranda sağ), R eli −x.
- `A.pose({x,y,z,yaw,t,bob:br,hy,hp,hr,tw,L:[öne,yana,0,dirsek],R:[..]})` (hy kafa sağ/sol, hp aşağı +, hr yana) her karede ÖNCE çağrılır; sonra `A.ik('R',[bilek x,y,z],{hint:[-1,-.6,0],grip:1,up:[..],dir:[..]})` (L için hint x +1). Hedef karakter uzayında.
- `A.face(a,b,karışım,t,konuşma,[bakış x,y],gözkırp)`; yüzler: smug happy shock angry sad neutral think. Konuşma (dudak) SADECE Avel'in kendi sözünde: `lip=EV.lips[Math.min(EV.lips.length-1,Math.round(t*30))]||0`.
- `A.P.head` / `A.P.torso` gruplarına aksesuar eklenebilir (kafa yerel uzayı: y−2.98).
### Malzeme
M (Standard), Ph (Physical, clearcoat/sheen). Düz renk plastik kutu bırakma: `tex` (renk dokusu, srgb:1) ve `ntex` (normal map) ile yüzeye doku ver, `inst` ile tekrar eden parçaları çoğalt, `lathe`/TubeGeometry/ CapsuleGeometry ile yuvarlak organik şekiller kur; yazı için `canvas`+`txt`. Yazılar kısa BÜYÜK HARF Türkçe.

## overlay.json
`{"labels":[[baş,son,"BÜYÜK HARF 2–3 KELİME","#renk",0]],"sfx":[[saniye,"pop|thump|splash|tick|bad|chime"]],"kapak":{"satir":["ÜST SATIR","VURGU SATIRI!","KÜÇÜK ÜST BİLGİ"],"renk":"#5BC8FF","t":2.3,"kaydir":-0.2}}`
- 5–8 etiket, yalnız ilgili kelime söylenirken, söylenen altyazının aynısı olmasın. Etiket ekranda üstte (y %17) çıkar, altyazı y %74'te: BU İKİ BANT BOŞ KALSIN (yüz ağzı ve asıl olay %22–%70 arasında).
- kapak: t = konuyu en iyi anlatan, Avel'in yüzünün göründüğü kare; kaydir eksi değer kadrajı aşağı iter, kafa yazıların altında (ekranın %38'inden aşağıda) kalsın. Kırmızı ok/daire/soru işareti yok. "SEN DE YAPIYOSUN" yazısı YASAK.

## Sahne kuralları
- Avel'in kıyafeti sabit: koyu yeşil kapüşonlu, siyah pantolon C(.016,.017,.022), kırmızı ayakkabı C(.46,.03,.035), krem taban. Ayrı el/bacak/ayak çizersen aynı renkleri kullan.
- 12–16 plan; 2–4 saniyede bir kamera açısı değişir. Kanca (1. paragraf) yanlışı YAPARKEN gösterir, ilk karede konu nesnesi görünür. "Olum mal mısın?" anında Avel'in yüzüne hızlı yaklaşma (shock).
- Bilgi paragraflarının her biri kendi canlı sahnesini alır: olayın İÇİNİ göster (kesit, büyütme, mekanizma, zaman geçişi). Anlatılan kelime söylendiği anda olay olur (timing.json kelime saniyeleri).
- Olay sözle aynı şeyi göstersin; yanlış bilgi veren görüntü olmaz. Gerçek marka/logo/kişi yok. Son sahne `final()` + `army`, konu eşyası Avel'in elinde.
- Eldeki eşya yüzü tamamen kapatmasın, nesneler birbirinin içinden geçmesin, havada asılı durmasın.
- Hız: sahne başına en çok ~400 bin üçgen, doku en çok 1024.
