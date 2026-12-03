# TRD v0.4 — OpenAPI Sanxnn

Dokumen persyaratan teknis berdasarkan PRD v0.6. Rilis produksi v0.1.0 mencakup metadata film dan serial TV melalui TMDB. Gateway berjalan pada `https://api.sanxnn.my.id` di home server dan tersedia untuk backend Cineon dan situs pribadi Sanxnn lainnya. Kontrak API dimiliki Sanxnn dan diterbitkan sebagai OpenAPI untuk `/v1`.

## 1. Arsitektur

```text
Browser → Backend situs → Reverse proxy HTTPS → FastAPI Sanxnn
                                                   ├─ Adapter TMDB
                                                   └─ Redis
```

- **FastAPI dan Pydantic** untuk routing, validasi, skema respons, error, dan OpenAPI. Klien TMDB menerjemahkan parameter dan respons upstream.
- **httpx.AsyncClient** dipakai ulang selama aplikasi berjalan, dengan batas waktu dan koneksi per upstream.
- **Redis** menyimpan cache metadata yang dapat dipakai bersama oleh worker.
- **Docker Compose, Uvicorn, dan reverse proxy** menyediakan deployment dan HTTPS. Backend situs yang berada dalam jaringan Docker yang sama dapat memakai alamat internal gateway dengan autentikasi yang sama.
- Browser menerima metadata dan referensi media dari backend situs.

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
| 503 | `UPSTREAM_UNAVAILABLE` | TMDB tidak tersedia, respons tidak valid, atau membatasi request |

Respons error memuat `error.code`, `error.message`, dan `request_id`. Sertakan `Retry-After` jika waktu coba ulang diketahui. Gateway menerjemahkan `429` TMDB menjadi `503` dan meneruskan `Retry-After` jika tersedia.

## 3. Integrasi TMDB

Dokumentasi resmi TMDB API v3 menjadi rujukan adapter. Gunakan ID TMDB untuk film dan serial, serta sertakan `media_type` pada hasil gabungan. Simpan kredensial TMDB di gateway. Modul ini mencakup metadata serta referensi video seperti trailer. [TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started)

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

## 4. Keandalan dan deployment

- Batas waktu request TMDB adalah 3 detik. TTL Redis adalah 5 menit untuk tren, katalog, dan pencarian, 30 menit untuk detail, musim, kredit, dan video, serta 24 jam untuk genre dan konfigurasi gambar.
- `/health/live` menunjukkan bahwa proses berjalan. `/health/ready` memeriksa konfigurasi token aplikasi dan kredensial TMDB. Gunakan smoke test terpisah untuk memverifikasi konektivitas upstream.
- Konfigurasikan `TMDB_ACCESS_TOKEN` atau `TMDB_API_KEY`. Jika keduanya tersedia, adapter memakai access token. Simpan nilai kredensial di lingkungan server dan redaksi dari log.
- Docker Compose menjalankan container `openapi-sanxnn` di network eksternal `proxy`. Nginx Proxy Manager menangani HTTPS dan meneruskan trafik ke `http://openapi-sanxnn:8000`. Cache memakai Redis yang sudah tersedia pada network tersebut jika `REDIS_URL` diisi.

## 5. Pengujian

| Uji | Syarat lulus |
|---|---|
| Kontrak | Autentikasi, validasi, pagination, serta respons sukses dan error sesuai kontrak Sanxnn |
| TMDB | Seluruh 13 rute metadata film dan serial lulus smoke test |
| Gangguan | Timeout, payload invalid, `5xx`, dan `429` diterjemahkan menjadi error gateway yang sesuai |
| Deployment | HTTPS, OpenAPI, serta endpoint kesehatan tervalidasi pada domain produksi |
