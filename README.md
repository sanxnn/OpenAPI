# OpenAPI Sanxnn

Gateway terpusat berbasis FastAPI untuk backend Cineon baru dan situs web pribadi Sanxnn. Domain targetnya adalah `https://api.sanxnn.my.id`, dengan kontrak REST JSON `/v1` dan dokumentasi OpenAPI.

## Cakupan rilis pertama

- **Film dan serial TV** — metadata dari TMDB API v3, termasuk katalog, pencarian, detail, musim, episode, dan referensi trailer.
- **Drama** — katalog dan playback Melolo, DramaBox, ReelShort, dan PineDrama. Sansekai diprioritaskan. Anichin menjadi alternatif untuk katalog dan episode yang cocok. PineDrama memakai Sansekai selama dukungan Anichin belum terverifikasi.
- **Operasional** — autentikasi antarserver, health check upstream, cache dan cooldown melalui Redis, pemetaan episode di PostgreSQL, serta deployment Docker Compose di home server.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [PRD](PRD.md) | Tujuan, cakupan, kontrak awal, dan kriteria rilis |
| [TRD](TRD.md) | Arsitektur, penyimpanan, routing, dan persyaratan teknis |
| [Konteks proyek](docs-context/) | Ringkasan proyek, arsitektur, standar kode, alur kerja, integrasi frontend, dan tracker |

## Status

Fondasi FastAPI dan kontrak metadata TMDB tersedia. Progres implementasi dan verifikasi upstream dicatat di [progress tracker](docs-context/progress-tracker.md).

## Menjalankan gateway

1. Salin `.env.example` ke `.env`.
2. Isi `TMDB_ACCESS_TOKEN` dengan API Read Access Token TMDB atau `TMDB_API_KEY` dengan API key v3. Jika keduanya diisi, gateway memakai Read Access Token. Ganti nilai token contoh di `SANXNN_APP_TOKENS` dengan token acak untuk setiap backend.
3. Jalankan `docker compose up --build`.
4. Buka `http://localhost:8000/docs` untuk kontrak OpenAPI. Untuk mencoba endpoint, masukkan token aplikasi lewat tombol **Authorize**.

```bash
curl http://localhost:8000/health/ready
curl -H "Authorization: Bearer ${SANXNN_TOKEN}" \
  'http://localhost:8000/v1/search?q=interstellar&type=movie'
```

Compose mengikat gateway ke localhost pada port 8000. Di home server, arahkan reverse proxy HTTPS untuk `api.sanxnn.my.id` ke port tersebut.

Untuk menjalankan uji lokal, gunakan Python 3.12 dan jalankan `python -m pip install -r requirements.txt`, lalu `python -m unittest discover -s tests -v`. Uji memakai respons upstream simulasi dan dapat berjalan tanpa kredensial.

Modul film dan TV sudah memiliki rute API. Implementasi drama, health worker upstream, rate limiting per aplikasi, dan verifikasi produksi masih tercatat sebagai pekerjaan lanjutan pada [progress tracker](docs-context/progress-tracker.md).
