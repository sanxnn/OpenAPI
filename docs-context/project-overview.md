# Project Overview — OpenAPI Sanxnn

OpenAPI Sanxnn adalah gateway FastAPI untuk metadata film dan serial TV dari TMDB. Gateway menyediakan kontrak REST JSON `/v1` di `https://api.sanxnn.my.id` untuk backend Cineon dan situs pribadi Sanxnn. **Status: produksi v0.1.0.**

## Alur utama

1. Backend situs mengirim token aplikasi dan meminta metadata.
2. Gateway mengambil dan memvalidasi data TMDB atau memakai cache Redis.
3. Backend situs menerima respons Sanxnn untuk menampilkan katalog, pencarian, detail, musim, episode, kredit, dan referensi trailer.

## Kriteria penerimaan

Seluruh 13 rute metadata lulus smoke test. Autentikasi, error, OpenAPI, dan endpoint kesehatan dapat diverifikasi. Frontend Cineon dikerjakan di proyeknya sendiri.

[Rujukan produk](../PRD.md) · [Rujukan teknis](../TRD.md)
