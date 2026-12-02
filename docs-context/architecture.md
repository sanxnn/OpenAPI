# Architecture Context — OpenAPI Sanxnn

## Stack

| Lapisan | Teknologi | Peran |
|---|---|---|
| API | FastAPI, Pydantic, Uvicorn | Routing, validasi, OpenAPI, dan runtime |
| Upstream | httpx.AsyncClient | Koneksi ulang pakai ke TMDB, Sansekai, dan Anichin |
| Penyimpanan | PostgreSQL | Identitas serta pemetaan judul dan episode drama |
| Cache dan koordinasi | Redis | Cache, kesehatan jalur, dan cooldown kuota |
| Deployment | Docker Compose dan reverse proxy HTTPS | Gateway dan worker terjadwal di home server |

## System Boundaries

Struktur direktori berikut adalah usulan implementasi. Router HTTP terpisah dari aturan produk di modul film, TV, dan drama. Adapter menangani URL upstream, autentikasi provider, serta normalisasi respons. Satu worker terjadwal menjalankan probe. Backend situs mengonsumsi Sanxnn dan meneruskan data yang diperlukan browser.

## Storage Model

- PostgreSQL menyimpan `dramas`, `drama_episodes`, `drama_source_titles`, dan `drama_source_episodes`. Pembaruan pemetaan dilakukan secara transaksional dengan batasan unik untuk ID eksternal.
- Redis menyimpan hasil tervalidasi dan status operasional sementara. Sertakan versi, operasi, dan parameter yang memengaruhi hasil pada kunci cache.
- URL playback dikembalikan dengan `Cache-Control: private, no-store`. Player mengakses sumber langsung jika didukung dan diizinkan.

## Auth and Access Model

Backend situs memakai token server-to-server per aplikasi. Kredensial upstream disimpan sebagai secret gateway. Per aplikasi diberlakukan batas request. PostgreSQL dan Redis memakai jaringan internal.

## Invariants

1. Sanxnn memiliki skema `/v1`. ID TMDB dan tipe media mengidentifikasi film atau serial. Drama memakai ID Sanxnn yang stabil.
2. Failover dibatasi pada katalog dan operasi yang didukung. Detail, episode, dan playback memerlukan pemetaan yang sesuai. Playback lintas sumber memerlukan episode terverifikasi.
3. Sansekai menjadi prioritas otomatis. Anichin menjadi cadangan untuk Melolo, DramaBox, dan ReelShort. PineDrama memakai Sansekai selama jalur Anichin belum terverifikasi.
4. Mode otomatis mencoba maksimal satu alternatif dalam batas waktu request. Mode manual hanya mencoba sumber yang dipilih.
5. Gangguan jalur drama tidak menghentikan metadata TMDB. Rahasia dan URL bertanda tangan disamarkan dari log.

[TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started) · [Sansekai](https://api.sansekai.my.id/) · [Anichin](https://api.anichin.bio/docs)
