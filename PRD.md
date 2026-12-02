# PRD v0.4 — OpenAPI Sanxnn

| Atribut | Keputusan |
|---|---|
| Domain | `https://api.sanxnn.my.id` |
| Pengguna API | Backend Cineon baru dan situs web pribadi Sanxnn lainnya |
| Deployment | FastAPI di home server Sanxnn |
| Rilis pertama | Metadata film dan serial TV via TMDB, serta katalog dan playback drama via DramaBos |
| Dokumentasi kontrak | OpenAPI Sanxnn untuk endpoint `/v1` |

## 1. Tujuan produk

OpenAPI Sanxnn menjadi pintu masuk API untuk situs milik Sanxnn. Gateway mengelola kredensial provider, menormalisasi respons, menyimpan cache, dan menangani gangguan upstream. Backend setiap situs mengonsumsi kontrak Sanxnn.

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
- Simpan kredensial TMDB di gateway. Modul TMDB menyediakan metadata dan referensi video seperti trailer. Playback film dan serial penuh berada di luar cakupan rilis ini.

## 3. Modul streaming drama

DramaBos adalah satu-satunya upstream drama. V1 menargetkan empat katalog yang didaftarkan oleh DramaBos: DramaBox, ReelShort, Melolo, dan PineDrama. Pengguna memilih katalog, judul, dan episode. Gateway menerjemahkan permintaan ke DramaBos dan mengembalikan metadata atau referensi playback melalui kontrak Sanxnn. DramaBos menautkan APIShort dari halaman paketnya. APIShort dicatat sebagai referensi akses dan memiliki base URL yang didokumentasikan sendiri. Konfigurasi runtime v1 menargetkan satu integrasi DramaBos. [DramaBos](https://dramabos.live/) · [APIShort](https://apishort.com/)

| Endpoint Sanxnn yang direncanakan | Fungsi |
|---|---|
| `GET /v1/dramas?catalog=melolo&q=…` | Jelajahi atau cari dalam katalog yang dipilih |
| `GET /v1/dramas/{drama_id}` | Ambil detail judul |
| `GET /v1/dramas/{drama_id}/episodes` | Ambil daftar episode |
| `GET /v1/dramas/{drama_id}/episodes/{episode_id}/playback` | Ambil referensi playback untuk episode |

Playback menggunakan URL dari DramaBos jika format, izin penggunaan, dan kompatibilitas browser telah diverifikasi. Saat DramaBos mengalami gangguan atau kuota habis, kembalikan status sementara yang dapat ditangani klien. Hormati `Retry-After` jika tersedia. Modul TMDB tetap dapat beroperasi saat DramaBos terganggu.

## 4. Arsitektur dan operasi

FastAPI dan Pydantic menyediakan kontrak `/v1`. Adapter TMDB dan DramaBos menggunakan httpx. Redis mendukung cache metadata dan koordinasi cooldown. Docker Compose menjalankan gateway di home server dengan HTTPS melalui reverse proxy. Backend situs memakai kredensial per aplikasi. Pantau kesehatan, latensi, error, dan kuota upstream.

## 5. Kriteria penerimaan rilis pertama

1. Klien pengujian dapat menggunakan seluruh fitur metadata film dan serial yang tercantum dalam PRD.
2. Keempat katalog drama lulus uji katalog, pencarian, detail, episode, dan playback melalui DramaBos.
3. Timeout, `5xx`, dan `429` DramaBos menghasilkan respons sementara yang sesuai. Gangguan drama terisolasi dari modul TMDB.
4. HTTPS, autentikasi, OpenAPI, health check, dan log berfungsi di `api.sanxnn.my.id`.

## 6. Verifikasi sebelum rilis

Konfirmasi base URL aktif, kredensial dan kuota paket, dukungan operasi per katalog, bentuk respons, masa berlaku URL, dan izin playback di situs. Ukur latensi dan perilaku health check dari home server.
