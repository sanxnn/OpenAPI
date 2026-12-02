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

Kelima uji otomatis lulus. Semua 13 rute metadata TMDB dan readiness mengembalikan HTTP 200 saat diuji langsung melalui gateway lokal dengan API key testing.

## Next Up

1. Ulangi smoke test TMDB dari home server setelah deployment.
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

### Status adapter Anichin

- Adapter transport mendukung `foryou?page=…`, `search?query=…`, `detail?id=…`, dan `episode?id=…&ep=…` pada Melolo, DramaBox, dan ReelShort.
- Adapter mengirim User-Agent sesuai contoh integrasi. Uji langsung `foryou?page=1` untuk DramaBox dan ReelShort mengembalikan HTTP 401 dengan pesan `invalid or expired API key`. Format respons sukses dan playback masih perlu diverifikasi dengan key aktif. Rute publik drama menunggu normalisasi payload dan pemetaan ID.
- Contoh respons DramaBox `foryou` memverifikasi normalisasi katalog dari `items` dan `hasMore`. Struktur respons sukses ReelShort serta respons detail dan episode masih perlu dikonfirmasi.

### Status adapter Sansekai

- Adapter internal mendukung katalog, pencarian, detail, dan request playback untuk DramaBox, ReelShort, Melolo, dan PineDrama.
- Pengecekan langsung memperoleh HTTP 200 untuk feed DramaBox dan PineDrama serta detail DramaBox, ReelShort, dan PineDrama. Feed Melolo dan ReelShort mengembalikan HTTP 429.
- Playback memerlukan `SANSEKAI_API_KEY` milik Sansekai. Path dan parameter diuji dengan simulasi. Normalisasi payload, pemetaan, rute publik, dan failover lintas sumber masih menunggu implementasi dan verifikasi.

[Dokumentasi Sansekai](https://api.sansekai.my.id/)
