# Minik Yuvalar otomasyonu: adım adım kurulum

Toplam süre yaklaşık 45 dakika. Adımları sırayla yap. Her adımın sonunda "✔ Bitti sayılır" satırı var; o durumu gördüysen sonraki adıma geç. Bir yerde ekran beklediğim gibi değilse ekran görüntüsü at.

---

## Genel bakış

| Saat (TR) | Nerede çalışır | Ne yapar |
|---|---|---|
| Her gece 02:00 | Senin Mac'in | **produce**: ses → 3D render → yazılar/efektler → kontrol → videoyu kaydeder. Hep 4 günlük video yedekte tutar. |
| 09:00 ve 19:00 | GitHub'ın sunucusu | **publish**: sıradaki hazır videoyu YouTube'a ve Instagram'a yükler. Mac'in açık olması gerekmez. |
| Ayın 1'i ve 15'i | GitHub'ın sunucusu | Instagram anahtarını yeniler. |

**Panel:** Repodaki `STATUS.md` dosyası. Hangi bölüm hangi durumda, YouTube ve Instagram linkleri, hatalar orada. GitHub telefon uygulamasından da açılır. Ayrıntısı en altta.

### Kurulum boyunca toplayacağın 9 değer

Bunların hepsi GitHub'a **secret** (gizli değer) olarak girilecek. Nasıl girileceği hemen aşağıda.

| Ad | Nereden | Adım |
|---|---|---|
| `ELEVENLABS_API_KEY` | ElevenLabs | 3 |
| `ELEVENLABS_VOICE_ID` | ElevenLabs | 3 |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Google + Mac'teki script | 4 |
| `IG_ACCESS_TOKEN`, `IG_USER_ID` | Meta geliştirici paneli | 5 |
| `GH_PAT` | GitHub | 6 |
| `CLAUDE_CODE_OAUTH_TOKEN` | Mac'teki komut | 7 |

Bir de 1 tane **variable** (gizli olmayan değer) var: `MEDIA_REPO` (adım 6).

### GitHub'a secret nasıl eklenir (her adımda bunu yapacaksın)

1. Tarayıcıda **github.com/icmenyunus/minik-yuvalar** adresini aç.
2. Üstteki sekmelerden en sağdaki **Settings**'e tıkla (dişli simgesi).
3. Sol menüde aşağı in: **Security** başlığının altında **Secrets and variables** → açılan alt menüden **Actions**.
4. **Secrets** sekmesinde yeşil **New repository secret** butonuna bas.
5. **Name** kutusuna tablodaki adı aynen yaz (büyük harf, alt çizgi dahil), **Secret** kutusuna değeri yapıştır.
6. **Add secret**.

Eklediğin değer bir daha görünmez, sadece adı listede kalır. Yanlış girersen adın yanındaki kalemle yeniden yazabilirsin.

---

## 1. Mac'i kontrol et (önce sadece kontrol, hiçbir şey kurmaz)

1. github.com/icmenyunus/minik-yuvalar adresinde yeşil **Code** butonu → **Download ZIP**. Downloads'a iner; çift tıklayıp aç. `minik-yuvalar-main` klasörü oluşur.
2. Terminal'i aç ve şunu yapıştır:
   ```bash
   cd ~/Downloads/minik-yuvalar-main && bash setup/mac_setup.sh --check
   ```
3. Ekranda her araç için ✅ (var) ya da ❌ (yok) çıkar: Homebrew, Python (3.10+), Node, ffmpeg, cairo, GitHub CLI, Chrome, Poppins yazı tipi, proje ortamı, render kütüphanesi, gece uyanma ayarı. **Bu komut hiçbir şey kurmaz.**
4. Çıktının ekran görüntüsünü bana at. Eksikleri birlikte değerlendiririz.
5. Kurmaya karar verince aynı komutu `--check` olmadan çalıştır:
   ```bash
   bash setup/mac_setup.sh
   ```
   Sadece eksik olanları tek tek sorar (`e` = kur, `h` = geç). Kurulu olanlara dokunmaz. Gece uyanma ayarı için Mac şifren sorulur.

> **Gece uyanma neden gerekli:** Render gece 02:00'de senin Mac'inde yapılıyor. Mac **uykudaysa** 01:55'te kendiliğinden uyanır; **tamamen kapalıysa** uyanamaz. Geceleri kapatma, kapağı açık ya da şarjda uyku modunda bırak. Bir gece kaçarsa sorun olmaz, 4 günlük yedek var.

✔ **Bitti sayılır:** `--check` her satırda ✅ gösteriyor.

---

## 2. Mac'i GitHub'a "runner" olarak bağla

Runner, GitHub'ın gece işini senin Mac'ine göndermesini sağlayan küçük bir program.

1. github.com/icmenyunus/minik-yuvalar → **Settings** → sol menüde **Actions** → altında **Runners**.
2. Sağ üstte yeşil **New self-hosted runner**.
3. **Runner image**: **macOS**; **Architecture**: **ARM64**.
4. Sayfada **Download** başlığı altında birkaç komut var. Terminal'de sırayla, satır satır yapıştır (ilk komut `mkdir actions-runner && cd actions-runner` ile başlar; klasör ana dizinine, yani `~/actions-runner` olarak açılır).
5. **Configure** başlığı altındaki `./config.sh --url ... --token ...` komutunu yapıştır. Sırayla sorar:
   - `Enter the name of the runner group` → **Enter** (boş geç)
   - `Enter the name of runner` → **Enter**
   - `Enter any additional labels` → **`minik-mac`** yaz, Enter (bu önemli; iş bu etikete gönderiliyor)
   - `Enter name of work folder` → **Enter**
6. Sayfadaki son komut `./run.sh`'tır; **onu çalıştırma**. Onun yerine, Mac her açıldığında kendiliğinden çalışsın diye:
   ```bash
   ./svc.sh install && ./svc.sh start
   ```
7. GitHub'da **Settings → Actions → Runners** sayfasını yenile.

✔ **Bitti sayılır:** Listede Mac'in adı ve yanında yeşil **Idle** yazıyor.

---

## 3. ElevenLabs

1. **elevenlabs.io**'ya giriş yap.
2. Sol menünün en altında **Developers** → **API Keys** sekmesi → **Create API Key** (ya da **+ Create Key**).
3. İsim: `minik-yuvalar`. İzinlerde **Text to Speech** erişimi açık olsun. **Create**.
4. Çıkan anahtarı kopyala (bir daha gösterilmez) → GitHub'a secret: **`ELEVENLABS_API_KEY`**.
5. Sol menüde **Voices** → **My Voices** → seslendirmede kullandığın sesin satırı → sağdaki **⋯** → **Copy voice ID** → GitHub'a secret: **`ELEVENLABS_VOICE_ID`**.

> Günde 2 video ayda yaklaşık 100 bin karakter eder. ElevenLabs'te **Subscription** sayfasından planının aylık karakter kotasına bak.

✔ **Bitti sayılır:** GitHub'daki secret listesinde bu iki ad görünüyor.

---

## 4. YouTube

Google, YouTube'a otomatik yükleme için bir "uygulama" kaydı istiyor. Bu kayıt senin hesabında, sadece sen kullanıyorsun.

**4a. Proje ve API**
1. **console.cloud.google.com**'a YouTube kanalının bağlı olduğu Gmail ile gir. Şartları kabul et.
2. Sol üstteki proje seçiciye tıkla (Google Cloud logosunun yanında) → **New Project** → ad: `minik-yuvalar` → **Create**. Bildirim gelince **Select Project**.
3. Üstteki arama kutusuna **YouTube Data API v3** yaz → sonuca tıkla → mavi **Enable**.

**4b. İzin ekranı (OAuth consent)**
4. Arama kutusuna **OAuth consent screen** yaz → aç. "Google Auth Platform" sayfası gelir → **Get started**.
5. **App Information**: App name `Minik Yuvalar`, User support email: kendi Gmail'in → **Next**.
6. **Audience**: **External** → **Next**.
7. **Contact Information**: Gmail'in → **Next** → şartları işaretle → **Continue** → **Create**.
8. Sol menüde **Audience** → **Publishing status** altında **Publish app** → **Confirm**. Durum **In production** olmalı.
   > Bu önemli: "Testing" durumunda kalırsa izin 7 günde bir düşer ve yüklemeler durur.

**4c. Anahtar dosyası**
9. Sol menüde **Clients** → **+ Create client**.
10. **Application type**: **Desktop app** · Name: `minik-mac` → **Create**.
11. Açılan pencerede **Download JSON**. İnen dosyanın adını `client_secret.json` yap ve 1. adımdaki `minik-yuvalar-main` klasörüne koy.

**4d. İzni ver ve 3 değeri al**
12. Terminal'de:
    ```bash
    cd ~/Downloads/minik-yuvalar-main && ~/minik-env/bin/python pipeline/youtube_auth.py client_secret.json
    ```
13. Tarayıcı açılır → kanalın bağlı olduğu hesabı seç → "Google hasn't verified this app" uyarısı çıkar → **Advanced** → **Go to Minik Yuvalar (unsafe)** → izinlerde **Continue**. (Uygulama senin; uyarı Google'ın incelemesinden geçmediği için çıkıyor.)
14. Terminal'e 3 satır yazılır. Her birini GitHub'a secret olarak ekle: **`YT_CLIENT_ID`**, **`YT_CLIENT_SECRET`**, **`YT_REFRESH_TOKEN`**.
15. `client_secret.json` dosyasını sil.

✔ **Bitti sayılır:** 3 YouTube secret'ı listede.

---

## 5. Instagram (Meta geliştirici paneli)

**5a. Instagram hesabı**
1. Telefonda Minik Yuvalar hesabı → **Ayarlar ve hareketler** → **Hesap türü ve araçlar** → **Profesyonel hesaba geç** (İçerik üreticisi ya da İşletme; ikisi de olur). Zaten profesyonelse geç.
2. Hesap **herkese açık** olmalı.

**5b. Meta uygulaması**
3. Bilgisayarda **developers.facebook.com** → sağ üst **Log in** (Facebook hesabınla). İlk kezse "Get Started" ile geliştirici kaydını tamamla (telefon doğrulaması isteyebilir).
4. Sağ üst **My Apps** → yeşil **Create App**.
5. **App details**: App name `Minik Yuvalar`, App contact email: e-postan → **Next**.
6. **Use cases**: listeden **Manage messaging & content on Instagram** → **Next**.
7. **Business**: "I don't want to connect a business portfolio yet" → **Next** → **Create app** (Facebook şifren sorulabilir).

**5c. Paylaşım iznini ekle**
8. Uygulama panelinde sol menü **Use cases** → **Manage messaging & content on Instagram** satırında **Customize**.
9. **Permissions and features** bölümünde **instagram_business_content_publish** satırını bul → **Add** (eklenmişse "Ready for testing" yazar).

**5d. Hesabı bağla ve token al**
10. Aynı sayfada sol tarafta **API setup with Instagram login**.
11. **Generate access tokens** bölümü → **Add account** → **Continue** → açılan pencerede Minik Yuvalar Instagram hesabıyla giriş yap → izinleri onayla → **Save** → **Got it**.
12. Hesap listede görünür. Hesap adının altındaki uzun sayıyı kopyala → GitHub'a secret: **`IG_USER_ID`**.
13. Aynı satırda **Generate token** → Instagram girişi tekrar sorulabilir → çıkan uzun metni kopyala → GitHub'a secret: **`IG_ACCESS_TOKEN`**.
    > Bu token 60 gün geçerli; sistem ayda iki kez kendiliğinden yeniliyor.

Uygulamayı "Live" moda almana gerek yok: kendi hesabına yaptığın paylaşımlar geliştirme modunda da çalışır.

✔ **Bitti sayılır:** `IG_USER_ID` ve `IG_ACCESS_TOKEN` listede.

---

## 6. Instagram için video adresi + GitHub anahtarı

Instagram videoyu herkese açık bir internet adresinden kendisi indiriyor. Gizli repo bunu veremediği için ayrı, boş, herkese açık küçük bir repo kullanıyoruz. Video oraya konuyor, Instagram'a gider gitmez siliniyor.

**6a. Medya reposu**
1. GitHub'da sağ üst **+** → **New repository**.
2. Ad: `minik-yuvalar-media` · **Public** · **Add README: On** → **Create repository**.

**6b. Anahtar (GH_PAT)**
3. Sağ üstte profil fotoğrafın → **Settings** → sol menünün en altında **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
4. Token name: `minik-yuvalar-bot` · Expiration: **Custom** → 1 yıl sonrası.
5. **Repository access**: **Only select repositories** → `minik-yuvalar` ve `minik-yuvalar-media`'yı seç.
6. **Permissions** → **Repository permissions** → **Add permissions**:
   - **Contents** → **Read and write**
   - **Secrets** → **Read and write** (Instagram token'ını yenileyip kaydetmek için)
7. **Generate token** → çıkan `github_pat_...` metnini kopyala → `minik-yuvalar` reposuna secret: **`GH_PAT`**.

**6c. Variable**
8. `minik-yuvalar` → **Settings → Secrets and variables → Actions** → üstte **Variables** sekmesi → **New repository variable**.
9. Name: **`MEDIA_REPO`** · Value: **`icmenyunus/minik-yuvalar-media`** → **Add variable**.

✔ **Bitti sayılır:** `GH_PAT` secret listesinde, `MEDIA_REPO` variables listesinde.

---

## 7. Claude anahtarı (bölümleri otomatik yazması için)

Mac'te Terminal:
```bash
npm install -g @anthropic-ai/claude-code
claude setup-token
```
Tarayıcı açılır → Claude hesabınla giriş → onay. Terminale `sk-ant-oat...` ile başlayan bir token yazılır → GitHub'a secret: **`CLAUDE_CODE_OAUTH_TOKEN`**. Pro aboneliğini kullanır, ek ücret yok.

---

## 8. İlk test

**8a. Üretim (Mac)**
1. Repo → üstte **Actions** sekmesi → solda **produce** → sağda **Run workflow** → episode kutusuna `001-civciv` → yeşil **Run workflow**.
2. Birkaç saniye sonra listede sarı dönen bir satır çıkar; tıklayıp ilerlemeyi izleyebilirsin. 10–20 dakika sürer.
3. Bitince satır yeşil ✔ olur. Sağ taraftaki **Releases**'ta `ep-001-civciv` görünür.

**8b. YouTube'a gizli yükleme**
4. **Actions** → **publish** → **Run workflow**:
   - episode: `001-civciv`
   - only: `youtube`
   - privacy: `private`
5. Bitince YouTube Studio → İçerik'te video **Gizli** olarak görünür. Başlık, açıklama ve kapak doğru mu kontrol et.

**8c. Instagram:** Instagram'da gizli paylaşım yok, test gerçek bir paylaşım olur. Bunu ilk yeni bölümle birlikte yapacağız.

Kırmızı ✖ çıkan bir adım olursa satıra tıkla, kırmızı adımın ekran görüntüsünü bana at.

---

## Panel ve kontrol

**Panel:** Repo ana sayfasında **STATUS.md** dosyası. Her üretim ve yayından sonra kendiliğinden güncellenir. Gösterdikleri:
- Genel durum: çalışıyor ya da duraklatıldı, kaç bölüm yayında, kaç gün yedek var
- Her bölüm: hayvan, durum (planlandı, hazır, yayında, hata), YouTube linki, Instagram linki, yayın saati, varsa hata notu

Telefonda: GitHub uygulaması → repo → STATUS.md.

**Kontrol butonları:** **Actions** → solda **kontrol** → **Run workflow** → menüden seç:

| Seçenek | Ne yapar |
|---|---|
| `paneli-guncelle` | STATUS.md'yi hemen yeniler |
| `duraklat` | Üretim ve yayın durur (ayarlar kalır) |
| `devam-et` | Kaldığı yerden devam eder |
| `simdi-uret` | Geceyi beklemeden üretimi başlatır (Mac açık olmalı) |
| `simdi-yayinla` | Saati beklemeden sıradaki videoyu yayınlar |
| `otomasyonu-tamamen-kapat` | Tüm otomatik işleri kapatır; hiçbir şey kendiliğinden çalışmaz |
| `otomasyonu-yeniden-ac` | Kapattığın otomasyonu geri açar |

**Mac'i bu işten tamamen çıkarmak:** Terminal'de
```bash
cd ~/Downloads/minik-yuvalar-main && bash setup/kaldir.sh
```
Her adım için sorar: runner'ı durdurup GitHub kaydını siler, gece uyanma ayarını kaldırır, proje ortamını siler. Homebrew ile kurulan genel araçlara dokunmaz.
