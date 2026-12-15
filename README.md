# Stüdyo — Minik Yuvalar + Avel Gibi (Mac'siz)

- **Panel (telefondan):** https://icmenyunus.github.io/minik-yuvalar/ — konular, saatler, izle, şimdi paylaş / durdur.
- **uret** iş akışı (günde 2 kez): boş paylaşım saatlerini doldurur → metin (Claude) → ses (ElevenLabs) → video → kapak → Release → GitHub bildirimi.
- **paylas** iş akışı (15 dakikada bir): saati gelen videoyu Instagram'a gönderir. Bildirim kaydı kapatılan video gönderilmez.
- Veri: `data/db.json`. Avel motoru: `studio/engine`. Minik Yuvalar 2D motoru: `studio/minik2d`.

Gerekli secret'lar: `ELEVENLABS_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`, `IG_MINIK_TOKEN`, `IG_AVEL_TOKEN` (isteğe bağlı `GH_PAT`: Instagram anahtarını otomatik yenilemek için).
