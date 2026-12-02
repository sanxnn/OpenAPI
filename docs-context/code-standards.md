# Code Standards — OpenAPI Sanxnn

## General

- Tempatkan validasi HTTP di router, aturan produk di service, dan detail provider di adapter.
- Gunakan tipe Python pada antarmuka modul dan model Pydantic pada batas API. Validasi input klien serta payload upstream sebelum mengandalkannya.
- Gunakan operasi I/O asinkron di handler dan pakai ulang `httpx.AsyncClient` melalui lifecycle aplikasi.

## API Routes

- Gunakan `/v1`, autentikasi per aplikasi, timestamp UTC, serta `items`, `page`, dan `has_next` pada daftar.
- Pertahankan format `error.code`, `error.message`, dan `request_id`. Gunakan `409` untuk sumber manual yang tidak terpetakan, `429` untuk pembatasan gateway, dan `503` ketika semua jalur yang sesuai gagal atau cooldown.
- Batas awal yang diusulkan ialah 3 detik per percobaan upstream dan 7 detik total dengan failover. Hormati `Retry-After` upstream.
- Hindari log rahasia, header autentikasi, dan URL playback bertanda tangan.

## Data and Storage

- Gunakan transaksi serta constraint unik untuk upsert pemetaan yang aman dijalankan ulang.
- Simpan hasil tervalidasi di cache. TTL awal mengikuti TRD. Playback memakai `private, no-store`.
- Jaga health check dan cooldown sesuai cakupan operasi atau kuota yang terdampak.

## File Organization

Susunan berikut diusulkan untuk implementasi awal.

| Direktori | Isi |
|---|---|
| `app/api/` | Router, dependensi autentikasi, dan error HTTP |
| `app/services/` | Aturan katalog, pencarian, dan routing playback |
| `app/adapters/` | Klien TMDB, Sansekai, dan Anichin |
| `app/storage/` | Akses PostgreSQL dan Redis |
| `tests/` | Uji kontrak, adapter, routing, dan isolasi kegagalan |
