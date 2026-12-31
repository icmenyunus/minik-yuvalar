# Minik Yuvalar 3D kiti — bölüm yazma kılavuzu
Bölüm = `bolum/<ad>/`: `scene.js`, `overlay.json`, gerekirse `model.py` (hayvanın şekli) + `hayvan.js` (iskelet, poz). ses.mp3 ve timing.json hazır gelir. Biten iki örnek aynı kalitenin ölçüsüdür: `bolum/tetra` (su), `bolum/jako` (kafes).

## scene.js
`import {...} from './kit.js'` · `export async function build(W,H,EV){const k=await kit(W,H,EV); ... return{draw,canvas:k.R.domElement}}`; `draw(t)` → `{box:[x0,y0,x1,y1] (hayvanın ekran kutusu 0..1), an:null}`.
- Kareler 16 makinede karışık sırada çekilir: `draw(t)` HER şeyi t'den baştan hesaplar (görünürlük, konum, ölçek, renk). Math.random/Date/önceki kareye bağlı durum YASAK; `rng(tohum)` yalnız kurulumda.
- İlk satır `k.use(S)`. `const[i,u,q]=k.at(t)`: cümle no, cümle içi süre, 0..1. `k.w(i,'kelime başı')`: o kelimenin söylendiği saniye (küçük harf). Eşya, adı söylendiği anda `k.pop(t,saniye)` ile belirir.
- `k.oda()` → `{S,night(0..1),day,moon}` sıcak salon (zemin y=−.12, arka duvar z=−7, pencere solda, bitki sağda x≈6). `k.mk()` boş sahne. `k.look([kamera],[hedef],fov≈31,.05)`, `k.mx(a,b,ease(q))`, `k.grade([lift],[gain],doygunluk≈1.12,kontrast≈1.07,vinyet≈.3,pozlama≈1.15)`, `k.show(nesne,k)`, `k.boxOf([V..])`, `k.render()`.
- Yardımcılar: V C M(Standard) Ph(Physical) mesh box inst lathe canvas txt points setP tex ntex woodMat sun noao. Saydam/ışıyan nesneyi `noao(...)` ile sar. Düz renkli plastik kutu bırakma: her yüzeye `tex`/`ntex` dokusu, tekrar eden parçalara `inst`.
- `akvaryum.js`: tank, serit, genis, sap, kutuk, filtre, isitici, termometre, kabarcik, `balikTuru({boy,en,karin,goz,renk,...})` (yeni balık türü buradan üretilir).
## Hayvan
- `model.py`: numpy SDF + marching cubes, parçalar pivotlu (`../../www/<dosya>.bin/.json` yazar). Tür ilk bakışta tanınmalı: doğru oranlar, renk, desen; tüy/pul/kürk dokusu renkte VE yüzey kabartmasında. Kürk için kısa kıl `inst` edilebilir (en çok 9000). Göz: beyaz/iris + büyük parlak siyah göz bebeği + ışık noktası + göz kapağı (jako'daki gibi). Toplam ≤ 400 bin üçgen.
- `hayvan.js` `poz({x,y,z,yaw,...})` verir; nefes, göz kırpma, baş hareketi hep var. Ayaklar zemine/dala basar, havada durmaz, eşyanın içinden geçmez.
## Kurallar
- Her cümlede yeni kamera açısı/plan. İlk karede hayvan yakın planda, YANLIŞ olan şey görünür (hikâye yanlışla başlar). Doğrular sırayla eklenir ve hep sahnede kalır. İkinci sorun (twist) ve çözümü ayrı ayrı görünür. Son cümle hayvan + bütün yuva geniş planda.
- Olay sözle aynı şeyi göstersin; hayvana zararlı/yanlış bakım görüntüsü yalnız "yanlış" cümlelerinde olur ve kan/yara/ölüm GÖSTERİLMEZ. Gerçek marka/logo/kişi yok. İnsan gerekirse yalnız el/kol.
- Altyazı bandı y %70–78: hayvanın yüzü ve asıl olay %18–%68 arasında. Etiket y %17'de çıkar; o anda yüz orada olmasın. "kuş" deme, "papağan" de.
- Kapak: hayvan yakın planda, başı ekranın %38'inden aşağıda; kırmızı ok/daire yok.
## overlay.json
`{"labels":[[baş,son,"BÜYÜK HARF 1–3 KELİME","#renk",0]],"sfx":[[saniye,"pop|thump|splash|tick|bad|chime"]],"kapak":{"satir":["ÜST","VURGU?!","KÜÇÜK BİLGİ"],"renk":"#..","t":1.2,"kaydir":-0.13}}` · 5–8 etiket; son 3 saniyede etiket yok (Takip et düğmesi çıkar); etiket altyazının aynısı olmasın.
