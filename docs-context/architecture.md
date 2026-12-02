# Architecture Context — OpenAPI Sanxnn

## Stack

| Lapisan | Teknologi | Peran |
|---|---|---|
| API | FastAPI, Pydantic, Uvicorn | Routing, validasi, OpenAPI, dan runtime |
| Upstream | httpx.AsyncClient | Koneksi ulang pakai ke TMDB dan DramaBos |
| Cache dan koordinasi | Redis | Cache, kesehatan jalur, dan cooldown kuota |
| Deployment | Docker Compose dan reverse proxy HTTPS | Gateway dan worker terjadwal di home server |

## System Boundaries

Struktur direktori berikut adalah usulan implementasi. Router HTTP terpisah dari aturan produk di modul film, TV, dan drama. Adapter menangani URL upstream, autentikasi provider, serta normalisasi respons. Satu worker terjadwal menjalankan probe. Backend situs mengonsumsi Sanxnn dan meneruskan data yang diperlukan browser.

## Storage Model

- Redis menyimpan hasil tervalidasi dan status operasional sementara. Sertakan versi, operasi, dan parameter yang memengaruhi hasil pada kunci cache.
- URL playback dikembalikan dengan `Cache-Control: private, no-store`. Player mengakses sumber langsung jika didukung dan diizinkan.

## Auth and Access Model

Backend situs memakai token server-to-server per aplikasi. Kredensial upstream disimpan sebagai secret gateway. Per aplikasi diberlakukan batas request. Redis memakai jaringan internal.

## Invariants

1. Sanxnn memiliki skema `/v1`. ID TMDB dan tipe media mengidentifikasi film atau serial. Drama memakai ID Sanxnn yang stabil.
2. DramaBos melayani semua katalog drama yang diaktifkan. Identitas judul dan episode mencakup katalog, dan episode terikat ke judulnya.
3. Gangguan DramaBos menghasilkan error sementara pada modul drama. Metadata TMDB tetap dapat dilayani.
4. Rahasia dan URL bertanda tangan disamarkan dari log.

[TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started) · [DramaBos](https://dramabos.live/) · [APIShort](https://apishort.com/)
