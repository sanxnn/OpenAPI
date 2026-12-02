# Code Standards — OpenAPI Sanxnn

## General

- Tempatkan validasi HTTP di router, aturan produk di service, dan detail provider di adapter.
- Gunakan tipe Python pada antarmuka modul dan model Pydantic pada batas API. Validasi input klien serta payload upstream sebelum mengandalkannya.
- Gunakan operasi I/O asinkron di handler dan pakai ulang `httpx.AsyncClient` melalui lifecycle aplikasi.

## API Routes

- Gunakan `/v1`, autentikasi per aplikasi, timestamp UTC, serta `items`, `page`, dan `has_next` pada daftar.
- Pertahankan format `error.code`, `error.message`, dan `request_id`. Gunakan `429` untuk pembatasan gateway, dan `503` ketika upstream gagal atau sedang cooldown.
- Batas awal yang diusulkan ialah 3 detik per request upstream. Hormati `Retry-After` upstream.
- Hindari log rahasia, header autentikasi, dan URL playback bertanda tangan.

## Data and Storage

- Simpan hasil tervalidasi di cache. TTL awal mengikuti TRD. Playback memakai `private, no-store`.
- Jaga health check dan cooldown sesuai cakupan operasi atau kuota yang terdampak.

## File Organization

Susunan berikut diusulkan untuk implementasi awal.

| Direktori | Isi |
|---|---|
| `app/api/` | Router, dependensi autentikasi, dan error HTTP |
| `app/services/` | Aturan katalog, pencarian, dan routing playback |
| `app/adapters/` | Klien TMDB dan DramaBos |
| `app/storage/` | Akses Redis |
| `tests/` | Uji kontrak, adapter, routing, dan isolasi kegagalan |
