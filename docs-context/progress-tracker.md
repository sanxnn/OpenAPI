# Progress Tracker — OpenAPI Sanxnn

## Current Phase

Fondasi FastAPI dan rute metadata TMDB. Integrasi drama dan deployment produksi menunggu implementasi serta verifikasi.

## Current Goal

Menyelesaikan persyaratan rilis pertama untuk modul TMDB dan drama.

## Completed

- PRD v0.3 dan TRD v0.1 tersedia.
- Enam dokumen konteks dibuat dari PRD dan TRD.
- Fondasi FastAPI, autentikasi per aplikasi, cache Redis metadata, rute TMDB, dan Compose ditambahkan.

## In Progress

Verifikasi kontrak dengan respons TMDB simulasi. Verifikasi langsung memerlukan API Read Access Token TMDB.

## Next Up

1. Verifikasi TMDB dengan kredensial proyek dari home server.
2. Tambahkan rate limiting per aplikasi, cooldown bersama, dan metrik.
3. Siapkan pemetaan drama, adapter, registry dukungan per operasi, health worker, dan routing.
4. Uji playback di browser dan deployment kedua modul di home server.

## Open Questions

- Paket, akses, batas kuota, dan cakupan `Retry-After` API drama.
- Endpoint dan format playback yang berfungsi serta diizinkan untuk setiap pasangan katalog dan API.
- Latensi upstream dari home server serta hasil kalibrasi timeout, interval probe, TTL, dan batas request per aplikasi.
- Jalur probe ringan untuk setiap upstream. Saat pengecekan implementasi awal, dokumentasi Sansekai mengembalikan HTTP 502.

## Architecture Decisions

- FastAPI, PostgreSQL, dan Redis dipakai untuk kontrak, pemetaan persisten, serta koordinasi lintas worker.
- Sansekai diprioritaskan. Failover ke Anichin diaktifkan per operasi dan pemetaan.
- Pemetaan lintas API diverifikasi manual pada v1.

## Session Notes

Gunakan dokumentasi resmi TMDB API v3 sebagai rujukan adapter TMDB. Cineon baru mengonsumsi kontrak Sanxnn.
