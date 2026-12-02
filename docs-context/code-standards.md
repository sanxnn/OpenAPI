# Code Standards — OpenAPI Sanxnn

## General

- Tempatkan validasi HTTP di router, aturan produk di service, dan detail provider di adapter.
- Gunakan tipe Python pada antarmuka modul dan model Pydantic pada batas API. Validasi input klien serta payload upstream sebelum mengandalkannya.
- Gunakan operasi I/O asinkron di handler dan pakai ulang `httpx.AsyncClient` melalui lifecycle aplikasi.

## API Routes

- Gunakan `/v1`, autentikasi per aplikasi, timestamp UTC, serta `items`, `page`, dan `has_next` pada daftar.
- Pertahankan format `error.code`, `error.message`, dan `request_id`. Gunakan `503` saat TMDB gagal atau membatasi request.
- Batas awal yang diusulkan ialah 3 detik per request upstream. Hormati `Retry-After` upstream.
- Hindari log rahasia, header autentikasi,.

## Data and Storage

- Simpan hasil tervalidasi di cache. TTL mengikuti TRD.
- Jaga cache opsional agar gangguan Redis tidak menghentikan request TMDB.

## File Organization

| Lokasi | Isi |
|---|---|
| `app/main.py` | Lifecycle, autentikasi, error HTTP, dan endpoint kesehatan |
| `app/tmdb.py` | Rute film dan TV, normalisasi respons, serta cache |
| `app/errors.py` | Tipe error API |
| `tests/` | Uji kontrak gateway dan integrasi dengan fixture TMDB |
