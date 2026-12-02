# Progress Tracker — OpenAPI Sanxnn

## Selesai

- FastAPI, autentikasi per aplikasi, cache metadata Redis, konfigurasi Compose, dan 13 rute TMDB tersedia.
- Uji langsung TMDB sebelumnya mengembalikan HTTP 200 pada seluruh 13 rute.
- Cakupan rilis saat ini adalah metadata TMDB, sesuai PRD v0.6 dan TRD v0.4.

## Berikutnya

1. Uji deployment Docker Compose di home server dan konfigurasi HTTPS untuk domain target.
2. Ulangi smoke test 13 rute dari home server, lalu validasi alur backend Cineon terhadap OpenAPI.
3. Ukur latensi, penggunaan kuota, dan efektivitas cache dari home server.
