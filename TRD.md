# TRD v0.3 — OpenAPI Sanxnn

Dokumen persyaratan teknis berdasarkan PRD v0.5. Rilis pertama mencakup metadata film dan serial TV melalui TMDB serta katalog dan playback drama melalui DramaBos. Gateway berjalan pada `https://api.sanxnn.my.id` di home server dan dikonsumsi oleh backend Cineon baru serta situs pribadi Sanxnn lainnya. Kontrak API dimiliki Sanxnn dan diterbitkan sebagai OpenAPI untuk `/v1`.

## 1. Arsitektur

```text
Browser → Backend situs → Reverse proxy HTTPS → FastAPI Sanxnn
                                                   ├─ Adapter TMDB
                                                   ├─ Adapter DramaBos (rencana)
                                                   └─ Redis
```

- **FastAPI dan Pydantic** untuk routing, validasi, skema respons, error, dan OpenAPI. Modul film, serial TV, dan drama mendefinisikan aturan produk. Adapter menerjemahkan parameter dan respons provider.
- **httpx.AsyncClient** dipakai ulang selama aplikasi berjalan, dengan batas waktu dan koneksi per upstream.
- **Redis** menyimpan cache metadata, status kesehatan, dan cooldown kuota lintas worker.
- **Docker Compose, Uvicorn, dan reverse proxy** menyediakan deployment dan HTTPS. Backend situs yang berada dalam jaringan Docker yang sama dapat memakai alamat internal gateway dengan autentikasi yang sama. Satu proses terjadwal menjalankan health check agar probe tidak berlipat saat worker HTTP bertambah.
- Browser menerima metadata dan referensi media dari backend situs. Untuk drama, player mengambil video dari sumber jika pemutaran langsung didukung dan diizinkan.

## 2. Kontrak API Sanxnn

- Gunakan REST JSON dan skema Pydantic. Tanggal memakai ISO 8601 dan timestamp memakai UTC. Data opsional yang tidak diketahui boleh bernilai `null`.
- Endpoint daftar mengembalikan `items`, `page`, dan `has_next`. Dokumentasikan batas halaman serta contoh respons sukses dan gagal dalam OpenAPI.
- Perubahan kompatibel dapat masuk ke `/v1`. Penghapusan field, perubahan makna field, atau perubahan format ID memerlukan versi mayor baru.
- Endpoint `/health/live` dan `/health/ready` berada di luar versi kontrak produk.

| HTTP | Kode | Kondisi |
|---|---|---|
| 401 | `UNAUTHORIZED` | Kredensial aplikasi hilang atau tidak valid |
| 404 | `NOT_FOUND` | Judul atau episode tidak ditemukan |
| 422 | `VALIDATION_ERROR` | Parameter, ID, atau katalog tidak valid |
| 429 | `RATE_LIMITED` | Aplikasi mencapai batas request gateway |
| 503 | `UPSTREAM_UNAVAILABLE` | Semua jalur yang sesuai sedang gagal atau cooldown |

Respons error memuat `error.code`, `error.message`, dan `request_id`. Sertakan `Retry-After` jika waktu coba ulang diketahui. Gateway menangani `429` upstream sebagai cooldown.

## 3. Integrasi TMDB

Dokumentasi resmi TMDB API v3 menjadi rujukan adapter. Gunakan ID TMDB untuk film dan serial, serta sertakan `media_type` pada hasil gabungan. Simpan kredensial TMDB di gateway. Modul ini mencakup metadata serta referensi video seperti trailer. Playback film atau serial penuh berada di luar cakupan. [TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started)

| Endpoint Sanxnn | Operasi adapter |
|---|---|
| `GET /v1/movies/trending`, `GET /v1/tv/trending` | Tren film atau serial dengan jendela waktu yang didukung |
| `GET /v1/movies`, `GET /v1/tv` | Discover dengan pagination, genre, dan opsi pengurutan Sanxnn |
| `GET /v1/search` | Pencarian dengan `q`, `type` dengan nilai `movie`, `tv`, atau `all`, serta `page` |
| `GET /v1/movies/{id}`, `GET /v1/tv/{id}` | Detail judul, sinopsis, tanggal, dan gambar |
| `GET /v1/tv/{id}/seasons/{season_number}` | Detail musim dan daftar episode |
| `GET /v1/genres` | Genre berdasarkan `type=movie` atau `type=tv` |
| `GET /v1/movies/{id}/credits`, `GET /v1/movies/{id}/videos`, serta padanannya untuk TV | Kredit dan referensi video |

Untuk `type=all`, adapter dapat memakai TMDB Multi Search dan menyaring hasil ke film serta serial. `has_next` mengikuti halaman upstream, sehingga halaman hasil bisa kosong sementara halaman berikutnya masih tersedia. Bentuk URL gambar dari konfigurasi TMDB. [Multi Search](https://developer.themoviedb.org/reference/search-multi) · [TV Season Details](https://developer.themoviedb.org/reference/tv-season-details) · [Panduan gambar TMDB](https://developer.themoviedb.org/docs/image-basics)

## 4. Integrasi DramaBos

Gunakan satu adapter dengan base URL dan autentikasi yang telah dikonfirmasi untuk akun DramaBos. Tetapkan daftar katalog yang diizinkan di gateway: `dramabox`, `shortmax`, `melolo`, dan `pinedrama`. Catat route, parameter, pagination, serta skema payload per operasi dan katalog. Gunakan pola APIShort `https://apishort.com/v1/{platform}/{path}` dan kirim kredensial melalui header `X-API-Key`. Verifikasi endpoint aktual dan akses akun pada empat katalog sebelum mengaktifkan adapter. [DramaBos](https://dramabos.live/) · [APIShort](https://apishort.com/)

- Jika identitas upstream terbukti stabil, bentuk ID Sanxnn dari katalog dan ID upstream melalui encoding yang dapat dibalik. Episode harus terikat pada judulnya. Gunakan penyimpanan persisten jika hasil verifikasi menunjukkan perlunya pemetaan stabil. Pemetaan antar-API dan PostgreSQL khusus untuk pemetaan tersebut dihapus dari persyaratan v1.
- Normalisasi katalog, detail, episode, dan playback ke model Pydantic milik Sanxnn. Pertahankan bentuk pagination yang sesuai kemampuan upstream. Kembalikan URL playback dengan `Cache-Control: private, no-store` dan masa berlaku jika tersedia.
- Kontrak rute drama mengikuti PRD v0.5. Pemilihan di UI dilakukan pada katalog. Playback mengambil episode dari DramaBos.

## 5. Keandalan dan deployment

- Usulan awal: batas 3 detik per request upstream, probe setiap 60 detik, TTL 5 menit untuk katalog/pencarian, 30 menit untuk detail/episode, dan 24 jam untuk genre serta konfigurasi gambar TMDB. Kalibrasi setelah pengukuran dari home server.
- Saat timeout, kegagalan upstream, atau cooldown DramaBos, kembalikan `503 UPSTREAM_UNAVAILABLE`. Hormati `Retry-After` dari upstream dan simpan cooldown bersama di Redis sesuai cakupan kuota. Pertahankan `429 RATE_LIMITED` untuk pembatasan request oleh gateway.
- Pantau upstream per modul. Status DramaBos tidak menentukan kesiapan modul TMDB. Redaksi token, header autentikasi, dan URL playback bertanda tangan dari log.
- Jalankan FastAPI dan Redis melalui Docker Compose. Terminasikan HTTPS di reverse proxy. Simpan konfigurasi deployment dan kredensial di lingkungan server.

## 6. Pengujian

| Uji | Syarat lulus |
|---|---|
| Kontrak | Autentikasi, validasi, pagination, dan error sesuai OpenAPI |
| TMDB | Seluruh operasi metadata film dan serial lulus smoke test |
| DramaBos | Keempat katalog lulus uji operasi dan playback di browser |
| Gangguan | Timeout, `5xx`, dan `429` menghasilkan error yang sesuai, sementara TMDB tetap berfungsi |
| Deployment | HTTPS, health check, serta log tervalidasi pada domain target |
