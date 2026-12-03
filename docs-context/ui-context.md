# UI Context — OpenAPI Sanxnn

## Integrasi klien

Backend situs dapat memakai base URL produksi `https://api.sanxnn.my.id`. Dokumentasi kontrak tersedia melalui [Swagger UI](https://api.sanxnn.my.id/docs).

- Frontend Cineon dapat menampilkan tren, pencarian, detail film dan serial, serta daftar musim dan episode melalui backend situs.
- Gunakan URL poster dan backdrop yang disediakan gateway. Field gambar atau metadata opsional dapat bernilai `null`.
- Dalam pencarian gabungan, gunakan pasangan `media_type` dan `id` untuk memilih rute detail. Jika `has_next` benar, frontend dapat melanjutkan pagination walaupun halaman saat ini kosong.
- Tangani kondisi validasi, konten tidak ditemukan, dan gangguan sementara. Jika tersedia, gunakan `Retry-After` untuk mengatur percobaan ulang.
- Simpan kredensial aplikasi dan TMDB di server. Rujuk skema OpenAPI Sanxnn untuk kontrak data.
