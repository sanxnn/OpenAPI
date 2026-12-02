# PRD v0.6 — OpenAPI Sanxnn

| Atribut | Keputusan |
|---|---|
| Domain | `https://api.sanxnn.my.id` |
| Pengguna API | Backend Cineon baru dan situs web pribadi Sanxnn lainnya |
| Deployment | FastAPI di home server Sanxnn |
| Rilis pertama | Metadata film dan serial TV via TMDB |
| Dokumentasi kontrak | OpenAPI Sanxnn untuk endpoint `/v1` |

## 1. Tujuan produk

OpenAPI Sanxnn menjadi pintu masuk API untuk situs milik Sanxnn. Gateway mengelola kredensial TMDB, menormalisasi respons, menyimpan cache, dan menangani gangguan upstream. Backend setiap situs mengonsumsi kontrak Sanxnn.

Cineon akan dibangun ulang, termasuk frontend dan UI. Kontrak Sanxnn dirancang untuk kebutuhan baru dan memakai dokumentasi resmi TMDB API v3 sebagai rujukan integrasi metadata. Rilis gateway diuji melalui klien pengujian yang independen dari pembangunan ulang Cineon. UI, akun pengguna, watchlist, dan progres tontonan berada di luar cakupan PRD ini. [Referensi resmi TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started)

## 2. Modul film dan serial TV

| Kebutuhan | Endpoint Sanxnn | Rujukan upstream |
|---|---|---|
| Tren | `GET /v1/movies/trending`, `GET /v1/tv/trending` | [Trending Movies](https://developer.themoviedb.org/reference/trending-movies) · [Trending TV](https://developer.themoviedb.org/reference/trending-tv) |
| Jelajahi katalog | `GET /v1/movies`, `GET /v1/tv` | [Discover Movie](https://developer.themoviedb.org/reference/discover-movie) · [Discover TV](https://developer.themoviedb.org/reference/discover-tv) |
| Pencarian | `GET /v1/search` dengan `q`, `type`, dan `page` | [Search Movie](https://developer.themoviedb.org/reference/search-movie) · [Search TV](https://developer.themoviedb.org/reference/search-tv) · [Multi Search](https://developer.themoviedb.org/reference/search-multi) |
| Detail | `GET /v1/movies/{id}`, `GET /v1/tv/{id}` | [Movie Details](https://developer.themoviedb.org/reference/movie-details) · [TV Details](https://developer.themoviedb.org/reference/tv-series-details) |
| Musim dan episode | `GET /v1/tv/{id}/seasons/{season_number}` | [TV Season Details](https://developer.themoviedb.org/reference/tv-season-details) |
| Genre | `GET /v1/genres` dengan `type=movie` atau `type=tv` | [Movie Genres](https://developer.themoviedb.org/reference/genre-movie-list) · [TV Genres](https://developer.themoviedb.org/reference/genre-tv-list) |
| Kredit dan trailer | `GET /v1/movies/{id}/credits`, `GET /v1/movies/{id}/videos`, serta rute setara di `/v1/tv/{id}` | [Referensi TMDB API](https://developer.themoviedb.org/reference/intro/getting-started) |

- Gunakan ID TMDB untuk lookup. Hasil pencarian gabungan menyertakan `media_type` dan menampilkan film serta serial. Jika memakai Multi Search, dokumentasikan penyaringan hasil orang dan perilaku pagination setelah penyaringan.
- Katalog mendukung pagination, genre, dan opsi pengurutan yang terdokumentasi. Gateway mengembalikan URL poster dan backdrop dari konfigurasi gambar TMDB. [Panduan gambar TMDB](https://developer.themoviedb.org/docs/image-basics)
- Simpan kredensial TMDB di gateway. Cakupan media meliputi metadata serta referensi trailer.

## 3. Arsitektur dan operasi

FastAPI dan Pydantic menyediakan kontrak `/v1`. Klien httpx mengakses TMDB dan Redis menyimpan cache metadata. Docker Compose menjalankan gateway di home server dengan HTTPS melalui reverse proxy. Backend situs memakai kredensial per aplikasi.

## 4. Kriteria penerimaan rilis pertama

1. Klien pengujian dapat mengakses seluruh fitur metadata film dan serial melalui kontrak Sanxnn.
2. Autentikasi, validasi, pagination, serta bentuk error mengikuti kontrak API. Status pembatasan kuota TMDB diterjemahkan menjadi gangguan sementara dengan `Retry-After` jika tersedia.
3. HTTPS, OpenAPI, dan endpoint kesehatan berfungsi di `api.sanxnn.my.id`.
