# Minik Yuvalar

Kodla çizilen 3D hayvan yuvası videolarını her gün otomatik üreten ve Instagram + YouTube'a yükleyen sistem.

- **Kurulum:** [docs/KURULUM.md](docs/KURULUM.md)
- **Durdurmak:** `config.yml` → `paused: true`
- **Bölümler:** `episodes/<id>/` — `episode.json` (durum, açıklamalar, YouTube bilgileri), `scene.html` (3D sahne), `timeline.py` (çekimler), `overlay.py` (yazılar), `audio.py` (efektler)
- **Durumlar:** `planned` → (gece Mac'te üretilir) → `ready` → (09:00 / 19:00) → `published`; hata olursa `failed` ve `error` alanı

```
engine/      3D render (Chrome + three.js) ve video birleştirme
pipeline/    ses (ElevenLabs), kontroller, üretim, yayın
.github/     produce (Mac, 02:00) · publish (09:00, 19:00) · Instagram token yenileme
```
