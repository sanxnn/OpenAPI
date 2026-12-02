# Sanxnn API Gateway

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

Repo ini dimulai dari dokumentasi. Progres implementasi dan verifikasi upstream dicatat di [progress tracker](docs-context/progress-tracker.md).
