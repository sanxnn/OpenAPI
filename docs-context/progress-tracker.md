# Progress Tracker — OpenAPI Sanxnn

## Status produksi

- Rilis layanan `v0.1.0` aktif di `https://api.sanxnn.my.id`. Skema produksi memuat 13 rute metadata TMDB.
- Pada 3 Desember 2026, HTTPS, Swagger UI, OpenAPI, liveness, dan readiness mengembalikan respons yang diharapkan. Root mengembalikan `307` ke `/docs`. Endpoint metadata yang diuji mengembalikan `401` tanpa token.
- Uji TMDB terautentikasi sebelumnya dilakukan melalui gateway lokal. Verifikasi produksi di atas memakai endpoint publik dan request tanpa token.

## Operasional

- Pantau endpoint kesehatan, error TMDB, penggunaan kuota, dan efektivitas cache jika Redis diaktifkan.
- Setelah perubahan deployment, ulangi smoke test melalui domain produksi dan uji request terautentikasi dari backend konsumen.

[Swagger UI produksi](https://api.sanxnn.my.id/docs) · [Skema OpenAPI produksi](https://api.sanxnn.my.id/openapi.json)
