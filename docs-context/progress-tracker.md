# Progress Tracker

## Current Phase

Perencanaan dan dokumentasi. Implementasi, deployment, serta pengujian upstream belum diverifikasi dalam pekerjaan dokumentasi ini.

## Current Goal

Menyiapkan fondasi gateway `/v1` untuk modul TMDB dan drama dalam satu rilis.

## Completed

- PRD v0.3 dan TRD v0.1 tersedia.
- Enam dokumen konteks dibuat dari PRD, TRD, dan template.

## In Progress

Belum ada unit implementasi yang tercatat.

## Next Up

1. Siapkan FastAPI, konfigurasi secret, autentikasi, error, dan OpenAPI.
2. Implementasikan kontrak TMDB dan verifikasi klien pengujian.
3. Siapkan pemetaan drama, adapter, registry dukungan per operasi, health worker, dan routing.
4. Uji playback di browser dan deployment kedua modul di home server.

## Open Questions

- Paket, akses, batas kuota, dan cakupan `Retry-After` API drama.
- Endpoint dan format playback yang berfungsi serta diizinkan untuk setiap pasangan katalog dan API.
- Latensi upstream dari home server serta hasil kalibrasi timeout, interval probe, TTL, dan batas request per aplikasi.
- Jalur probe ringan yang tersedia untuk setiap upstream.

## Architecture Decisions

- FastAPI, PostgreSQL, dan Redis dipakai untuk kontrak, pemetaan persisten, serta koordinasi lintas worker.
- Sansekai diprioritaskan. Failover ke Anichin diaktifkan per operasi dan pemetaan.
- Pemetaan lintas API diverifikasi manual pada v1.

## Session Notes

Gunakan dokumentasi resmi TMDB API v3 sebagai rujukan adapter TMDB. Cineon baru mengonsumsi kontrak Sanxnn.
