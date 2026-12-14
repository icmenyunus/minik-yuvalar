# Minik Yuvalar otomasyonu: kurulum

Bir kerelik kurulum, yaklaşık 40 dakika. Sırayla git; her adımın sonunda neyin hazır olduğunu yazdım.

## Nasıl çalışıyor

| Saat (TR) | Nerede | Ne yapıyor |
|---|---|---|
| 02:00 | Mac (self-hosted runner) | `produce`: ses → 3D render → altyazı/efekt → kontrol → videoyu repo'nun Releases kısmına koyar. Hep 4 günlük video yedekte tutar. |
| 09:00 ve 19:00 | GitHub sunucusu | `publish`: sıradaki hazır videoyu YouTube'a ve Instagram'a yükler. |
| Ayın 1'i ve 15'i | GitHub sunucusu | Instagram anahtarını yeniler (60 günde bir sona eriyor). |

Her şeyi durdurmak için `config.yml` içinde `paused: true` yap.

---

## 1. Mac hazırlığı

Terminal'de:

```bash
cd ~ && git clone https://github.com/icmenyunus/minik-yuvalar.git
cd minik-yuvalar && bash setup/mac_setup.sh
```

Bu komut Python, Node, ffmpeg, cairo ve gh'yi kurar, Poppins yazı tipini ekler ve Mac'i her gece 01:55'te uyanacak şekilde ayarlar (şifren sorulur). Google Chrome kurulu olmalı.

> Mac kapalıyken değil, **uykudayken** uyanabilir. Geceleri kapatma, uyku modunda bırak; şarja takılı olsun.

## 2. Mac'i GitHub'a "runner" olarak ekle

1. github.com/icmenyunus/minik-yuvalar → **Settings → Actions → Runners → New self-hosted runner**
2. **macOS** ve **ARM64** seç. Sayfadaki komutları sırayla Terminal'e yapıştır (Download ve Configure bölümleri).
3. `./config.sh` çalışırken sorulanlar:
   - runner group: Enter
   - runner name: Enter
   - **additional labels: `minik-mac`** yaz (önemli)
   - work folder: Enter
4. `./run.sh` yerine arka planda kalıcı çalışsın diye:
   ```bash
   ./svc.sh install && ./svc.sh start
   ```
5. Runners sayfasında Mac'in **Idle** (yeşil) göründüğünü kontrol et.

## 3. ElevenLabs

1. elevenlabs.io → Profile → **API Keys** → yeni anahtar oluştur.
2. Kullandığın sesin **Voice ID**'sini kopyala (Voices → sesin yanındaki ⋯ → Copy voice ID).
3. Repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - `ELEVENLABS_API_KEY`
   - `ELEVENLABS_VOICE_ID`

Not: günde 2 video ≈ ayda 100 bin karakter. ElevenLabs planının aylık kotasını kontrol et.

## 4. YouTube

1. console.cloud.google.com → yeni proje: `minik-yuvalar`.
2. **APIs & Services → Library → YouTube Data API v3 → Enable**.
3. **OAuth consent screen**: User type **External**; uygulama adı `Minik Yuvalar`, e-postanı yaz; Scopes adımını geç; Test users'a kendi Gmail'ini ekle.
4. Aynı ekranda **Publish app → In production** yap. (Test modunda kalırsa giriş izni 7 günde bir düşer.)
5. **Credentials → Create credentials → OAuth client ID → Desktop app**. JSON'u indir, adını `client_secret.json` yap, repo klasörüne koy.
6. Terminal'de:
   ```bash
   ~/minik-env/bin/python pipeline/youtube_auth.py client_secret.json
   ```
   Tarayıcı açılır; kanal hesabını seç. "Google bu uygulamayı doğrulamadı" uyarısında **Gelişmiş → devam et** de (uygulama senin). Ekrana 3 değer yazılır.
7. Bu üçünü secret olarak ekle: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
8. `client_secret.json`'ı sil (repo'ya girmesin).

## 5. Instagram

1. Instagram hesabın **Profesyonel** olmalı (Ayarlar → Hesap türü → İçerik üreticisi veya İşletme).
2. developers.facebook.com → **My Apps → Create app** → kullanım alanı olarak **Instagram API**'yi seç (Facebook Sayfası gerekmez).
3. App → **Instagram → API setup with Instagram login** → **Add account** ile Minik Yuvalar hesabını bağla → **Generate token**.
4. Secret olarak ekle:
   - `IG_ACCESS_TOKEN`: oluşan token
   - `IG_USER_ID`: aynı ekranda hesabın yanında yazan ID

## 6. Instagram için video barındırma + GitHub anahtarı

Instagram videoyu herkese açık bir adresten çekiyor. Gizli repo bunu veremediği için ayrı, **boş ve herkese açık** küçük bir repo kullanıyoruz; video yüklenip yayınlanınca oradan hemen silinir.

1. Yeni repo: `minik-yuvalar-media`, **Public**, README işaretli olsun.
2. github.com/settings/personal-access-tokens → **Generate new token (fine-grained)**:
   - Repository access: `minik-yuvalar` ve `minik-yuvalar-media`
   - Permissions → **Contents: Read and write**, **Secrets: Read and write**
   - Süre: 1 yıl
3. Token'ı `minik-yuvalar` reposuna secret olarak ekle: `GH_PAT`.
4. Aynı sayfada **Variables** sekmesi → **New repository variable**: `MEDIA_REPO` = `icmenyunus/minik-yuvalar-media`.

## 7. Claude (Faz 2: otomatik bölüm yazımı)

Mac'te:
```bash
npm install -g @anthropic-ai/claude-code && claude setup-token
```
Çıkan token'ı secret olarak ekle: `CLAUDE_CODE_OAUTH_TOKEN`. (Pro aboneliğini kullanır, ek ücret yok.)

## 8. Test

1. Repo → **Actions → produce → Run workflow**, episode: `001-civciv`. Mac'te render alır ve Releases'a `ep-001-civciv` koyar.
2. **Actions → publish → Run workflow**: episode `001-civciv`, only `youtube`, privacy `private`. Video YouTube'a **gizli** olarak gider; YouTube Studio'da kontrol et.
3. Instagram testi gerçek bir paylaşım yapar (Instagram'da gizli paylaşım yok). Bunu ilk otomatik bölümde birlikte yaparız.

Bir adımda takılırsan ekran görüntüsünü at.
