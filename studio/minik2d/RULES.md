# Minik Yuvalar bölümü nasıl yazılır (scene.py)

Kanal: Türkçe Instagram, kodla çizilmiş 2D sevimli çizgi film (örnek: examples/hamster_scene.py — aynı çizim dili: kalın koyu kontur, düz renkler, OUT çizgi rengi, LW kalınlık).
Görevin: bu klasöre **scene.py** yazmak. Motoru (m2d.py) değiştirme.

## Sözleşme
- `camera(t, T) -> (cx, cy, zoom)`: dünya 1080x1920. Her cümleye **ayrı bir kadraj** (merkez/zoom farklı) ver, cümle içinde hafif itme.
- `draw(c, t, T)`: o anki dünyayı çiz. Zaman `t` saniye; `T.s(i)`, `T.e(i)`, `T.w(i, 'kelime')` (cümle i içindeki kelimenin başladığı an), `T.at(t)` (o anki cümle).
- `LABELS(T)`: [(başla, bitir, 'YAZI', dünya_x, dünya_y, '#renk')] — önemli öğe/ölçü (ör. '31°C', 'ISI LAMBASI'). Kısa, büyük harf.
- `SFX(T)`: [(zaman, 'pop'|'thump'|'splash'|'tick'|'bad'|'chime')]. Her öğe göründüğünde 'pop'. Kesimlere ses koyma (whoosh yok).
- `ANIMAL_BOX(t, T)`: hayvanın dünya kutusu (x0, y0, x1, y1). Motor yazıları hayvanın üstüne koymaz.
- `COVER_T`: kapak anı (hayvan yakın planda, sorunun göründüğü an; kapakta cevap görünmesin).

## Hikâye kuralları (metinle birebir)
- İlk kare: hayvanın yakın planı (kanca), yanlış kurulum görünür.
- Her öğe **kendi kelimesinde** belirir (`pop(t, T.w(i,'lamba'))` + `puff`). Metinde geçmeyen öğe ekleme, metinde geçen her öğe görünsün.
- "Geri saralım." cümlelerinde motor bir önceki cümleyi tersten oynatır; o cümle için ayrıca bir şey yapma.
- Yanlışta hayvan mutsuz (stress), doğruda mutlu (hearts/zzz). Twist cümlesinde sorun net görünsün.
- Hayvan nesnelerin içinden geçmesin; yerde dursun, havada kalmasın. Kapalı alan (kafes/kavanoz/teraryum) dışına taşmasın.
- Hayvan gerçek oranlarına ve rengine yakın, ama sevimli (iri göz). Yanlış hayvan türü çizme.
- Ortamı hayvana göre seç (kafes, teraryum, akvaryum, kümes, kavanoz…); her bölüm kafes olmasın.
- Yazılar: altyazıyı motor ekler; sen ekrana cümle yazma.
- [CHANGED] Beslenme cümlesinde söylenen yiyecek (mama, pelet, kan kurdu, sebze…) kapta ya da hayvanın önünde **o kelimede** belirsin, hayvan ona yönelsin; LABELS ile adını yaz (ör. 'BETA YEMİ').

## Kontrol
`python check.py` → sheet.png (her cümleden kare) ve cover_preview.png üretir, sorunları yazar.
sheet.png ve cover_preview.png'ye Read ile BAK. Hayvan görünüyor mu, öğeler doğru anda mı, içinden geçme var mı, kadraj her cümlede değişiyor mu? Düzelt, tekrar çalıştır. Sorun kalmayınca bitir.
