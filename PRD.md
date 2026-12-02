# PRD v0.3 — Sanxnn API Gateway

| Atribut | Keputusan |
|---|---|
| Domain | `https://api.sanxnn.my.id` |
| Pengguna API | Backend Cineon baru dan situs web pribadi Sanxnn lainnya |
| Deployment | FastAPI di home server Sanxnn |
| Rilis pertama | Metadata film dan serial TV via TMDB, serta katalog dan playback drama via Sansekai dan Anichin |
| Dokumentasi kontrak | OpenAPI Sanxnn untuk endpoint `/v1` |

## 1. Tujuan produk

Sanxnn API Gateway menjadi pintu masuk API untuk situs milik Sanxnn. Gateway mengelola kredensial provider, menormalisasi respons, menyimpan cache, dan menangani gangguan upstream. Backend setiap situs mengonsumsi kontrak Sanxnn.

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

Pengguna memilih katalog, judul, dan episode. Gateway memilih API upstream berdasarkan dukungan katalog, ketersediaan episode, kesehatan, dan cooldown kuota.

| Katalog | API default | API cadangan |
|---|---|---|
| Melolo | Sansekai | Anichin jika episode yang sama tersedia |
| DramaBox | Sansekai | Anichin jika episode yang sama tersedia |
| ReelShort | Sansekai | Anichin jika episode yang sama tersedia |
| PineDrama | Sansekai | Jalur tunggal selama dukungan Anichin belum terverifikasi |

Dukungan katalog pada dokumentasi menjadi dasar matriks. Kecocokan episode dan pemutaran langsung di browser diverifikasi sebelum setiap jalur diaktifkan. [Dokumentasi Sansekai](https://api.sansekai.my.id/) · [Dokumentasi Anichin](https://api.anichin.bio/docs)

### Routing dan playback

1. Mode Otomatis memprioritaskan Sansekai ketika jalurnya sehat, kuota tersedia, dan episode cocok. Anichin dipakai jika Sansekai tidak memenuhi syarat dan episode yang sama tersedia di Anichin.
2. Setelah timeout, `5xx`, atau `429` dari Sansekai, gateway mencoba Anichin maksimal sekali dalam batas waktu request. Hormati `Retry-After` jika tersedia dan catat cooldown sesuai cakupan kuota. Jika Sansekai gagal pada PineDrama, kembalikan status gangguan.
3. Frontend dapat menawarkan pilihan sumber manual ketika episode tersedia melalui beberapa jalur. Gateway menghormati pilihan manual dan frontend dapat menawarkan sumber lain jika pilihan itu gagal.
4. Respons playback menyertakan URL, sumber aktual, dan masa berlaku jika diketahui. Player mengambil video langsung ketika provider mendukung dan mengizinkannya. Jika URL gagal di player, frontend dapat meminta sumber alternatif.
5. Gunakan ID drama dan episode Sanxnn yang stabil. Pemetaan lintas API boleh diverifikasi manual pada v1. Cocokkan versi konten dan urutan episode sebelum mengaktifkan failover. Judul yang sama di katalog berbeda memiliki entri masing-masing.

Kebijakan v1 memakai prioritas Sansekai dan failover. Pembagian trafik berbobot berada di luar cakupan v1.

### Endpoint drama

| Endpoint | Fungsi |
|---|---|
| `GET /v1/dramas?catalog=melolo&q=…` | Jelajahi atau cari dalam satu katalog. |
| `GET /v1/dramas/{drama_id}` | Ambil detail judul. |
| `GET /v1/dramas/{drama_id}/episodes` | Ambil daftar episode. |
| `GET /v1/dramas/{drama_id}/episodes/{episode_id}/sources` | Ambil sumber yang tersedia dan sumber default. |
| `GET /v1/dramas/{drama_id}/episodes/{episode_id}/playback` | Ambil URL playback. Parameter opsional `source=sansekai` atau `source=anichin` memilih jalur manual. |

## 4. Arsitektur dan operasi

- **FastAPI dan Pydantic** untuk validasi, kontrak `/v1`, dan OpenAPI. **httpx** untuk adapter TMDB, Sansekai, dan Anichin dengan koneksi yang dipakai ulang, timeout, dan batas konkurensi.
- **PostgreSQL** untuk ID dan pemetaan judul serta episode. **Redis** untuk cache metadata dan katalog, status kesehatan, dan cooldown antarworker.
- **Docker Compose, Uvicorn, dan reverse proxy HTTPS** untuk deployment di home server. Backend situs memakai kredensial server-to-server per aplikasi. Rahasia upstream dan URL playback bertanda tangan disamarkan dari log.
- **`/health/live` dan `/health/ready`** memantau proses dan kesiapan gateway. Untuk upstream, gabungkan pemeriksaan ringan dan hasil request aktual. Catat latensi, error, `429`, dan failover per upstream dan katalog bila memungkinkan.
- **Error API** memakai kode stabil untuk input invalid, konten yang tidak ditemukan, sumber manual yang tidak tersedia, dan gangguan sementara pada semua sumber yang cocok. Gunakan `503` untuk kondisi terakhir.

## 5. Kriteria penerimaan rilis pertama

1. Klien pengujian dapat mengambil tren, menjelajahi katalog, mencari, membuka detail, dan membaca musim serta episode melalui Sanxnn. Respons, pagination, dan error mengikuti OpenAPI.
2. Melolo, DramaBox, ReelShort, dan PineDrama masing-masing lulus uji katalog, detail, episode, dan playback di browser.
3. Untuk Melolo, DramaBox, dan ReelShort, minimal satu episode yang sama per katalog dapat diputar lewat kedua API. Uji prioritas Sansekai, pilihan manual, failover saat timeout, `5xx`, atau `429`, dan pemulihan prioritas saat Sansekai sehat.
4. PineDrama memakai Sansekai. Jika Sansekai gagal, gateway mengembalikan status gangguan tanpa mencoba Anichin.
5. Gangguan provider drama tidak mengganggu endpoint film dan TV selama TMDB tersedia.
6. HTTPS, autentikasi, OpenAPI, health check, dan pencatatan failover berfungsi di `api.sanxnn.my.id`.

## 6. Verifikasi sebelum rilis

- Konfirmasi akses dan kuota Anichin serta batas kuota Sansekai.
- Uji katalog, pencocokan episode, kompatibilitas player, masa berlaku URL, dan izin pemutaran untuk setiap jalur yang diaktifkan.
- Ukur latensi upstream dari home server untuk menetapkan timeout, interval health check, dan TTL cache.
