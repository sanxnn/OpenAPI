# TRD v0.1 — Sanxnn API Gateway

Dokumen persyaratan teknis berdasarkan PRD v0.3. Rilis pertama mencakup metadata film dan serial TV melalui TMDB serta katalog dan playback drama melalui Sansekai dan Anichin. Gateway berjalan pada `https://api.sanxnn.my.id` di home server dan dikonsumsi oleh backend Cineon baru serta situs pribadi Sanxnn lainnya. Kontrak API dimiliki Sanxnn dan diterbitkan sebagai OpenAPI untuk `/v1`.

## 1. Arsitektur

```text
Browser → Backend situs → Reverse proxy HTTPS → FastAPI Sanxnn
                                                   ├─ Adapter TMDB
                                                   ├─ Adapter Sansekai
                                                   ├─ Adapter Anichin
                                                   ├─ PostgreSQL
                                                   └─ Redis
```

- **FastAPI dan Pydantic** untuk routing, validasi, skema respons, error, dan OpenAPI. Modul film, serial TV, dan drama mendefinisikan aturan produk. Adapter menerjemahkan parameter dan respons provider.
- **httpx.AsyncClient** dipakai ulang selama aplikasi berjalan, dengan batas waktu dan koneksi per upstream.
- **PostgreSQL** menyimpan identitas dan pemetaan judul serta episode drama. **Redis** menyimpan cache metadata, status kesehatan, dan cooldown kuota lintas worker.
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
| 409 | `SOURCE_UNAVAILABLE` | Sumber manual yang dipilih tidak tersedia untuk episode itu |
| 422 | `VALIDATION_ERROR` | Parameter, ID, atau katalog tidak valid |
| 429 | `RATE_LIMITED` | Aplikasi mencapai batas request gateway |
| 503 | `UPSTREAM_UNAVAILABLE` | Semua jalur yang sesuai sedang gagal atau cooldown |

Respons error memuat `error.code`, `error.message`, dan `request_id`. Sertakan `Retry-After` jika waktu coba ulang diketahui. Gateway menangani `429` upstream sebagai cooldown dan dapat menjalankan failover.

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

## 4. Integrasi drama

| Katalog | API default | API cadangan |
|---|---|---|
| Melolo | Sansekai | Anichin |
| DramaBox | Sansekai | Anichin |
| ReelShort | Sansekai | Anichin |
| PineDrama | Sansekai | Jalur tunggal selama dukungan Anichin belum terverifikasi |

Catat dukungan per kombinasi upstream, katalog, dan operasi. Aktifkan jalur setelah operasi yang dibutuhkan lulus uji. Failover katalog dan pencarian memerlukan dukungan operasi pada katalog yang sama. Detail, daftar episode, dan playback juga memerlukan pemetaan objek yang sesuai. [Dokumentasi Sansekai](https://api.sansekai.my.id/) · [Dokumentasi Anichin](https://api.anichin.bio/docs)

### Model data minimum

| Tabel | Isi dan batasan |
|---|---|
| `dramas` | ID Sanxnn, katalog, dan metadata judul |
| `drama_episodes` | ID Sanxnn, relasi judul, urutan tayang, dan judul episode jika tersedia |
| `drama_source_titles` | Relasi judul ke upstream. Kombinasi katalog, upstream, dan ID eksternal unik. |
| `drama_source_episodes` | Relasi episode ke judul upstream, referensi episode yang unik dalam satu judul upstream, dan status verifikasi |

Pakai ID Sanxnn yang stabil. Verifikasi versi konten dan urutan episode sebelum menghubungkan dua sumber. Pemetaan lintas API dikelola manual untuk v1. Lakukan upsert dalam transaksi agar impor ulang dan request bersamaan tidak menghasilkan duplikat.

### Resolusi playback

1. Validasi pasangan `drama_id` dan `episode_id`. Ambil jalur yang mendukung katalog dan operasi playback serta memiliki pemetaan episode terverifikasi.
2. Mode otomatis memprioritaskan Sansekai. Lewati jalur yang tidak sehat atau sedang cooldown. Gunakan Anichin langsung jika hanya jalur itu yang memenuhi syarat.
3. Setelah timeout, `5xx`, atau `429`, coba maksimal satu jalur alternatif dalam batas waktu total. PineDrama menggunakan Sansekai saja dan mengembalikan `503` saat jalur itu gagal.
4. Mode manual menggunakan sumber yang dipilih. Kembalikan `409` jika pemetaan sumber tidak tersedia dan `503` jika sumber terpetakan sedang gagal atau cooldown.
5. Respons memuat `url`, `source`, dan `expires_at` jika diketahui. Gunakan `Cache-Control: private, no-store` dan hanya kembalikan URL HTTPS dari sumber yang dikonfigurasi serta telah diverifikasi untuk playback.

Pembagian trafik berbobot berada di luar v1.

| Endpoint | Fungsi |
|---|---|
| `GET /v1/dramas?catalog=melolo&q=…` | Jelajahi atau cari dalam satu katalog |
| `GET /v1/dramas/{drama_id}` | Ambil detail judul |
| `GET /v1/dramas/{drama_id}/episodes` | Ambil daftar episode dengan ID Sanxnn |
| `GET /v1/dramas/{drama_id}/episodes/{episode_id}/sources` | Ambil sumber terpetakan, status, dan prioritas |
| `GET /v1/dramas/{drama_id}/episodes/{episode_id}/playback` | Ambil referensi playback. Parameter opsional `source=sansekai` atau `source=anichin` menetapkan sumber manual. |

## 5. Cache, health check, dan batas waktu

| Konfigurasi awal | Nilai usulan |
|---|---|
| Batas satu percobaan upstream | 3 detik |
| Batas total dengan failover | 7 detik |
| Interval health check | 60 detik dengan variasi kecil antarprobe |
| Ambang jalur tidak sehat | 3 kegagalan berturut-turut |
| Pemulihan jalur | Satu probe sukses setelah cooldown berakhir, jika berlaku |
| TTL tren, pencarian, dan katalog | 5 menit |
| TTL detail dan daftar episode | 30 menit |
| TTL konfigurasi gambar dan genre | 24 jam |

- Kunci cache menyertakan versi, operasi, katalog atau tipe media, dan parameter yang memengaruhi respons. Cache hanya menyimpan hasil tervalidasi. Gunakan penguncian singkat per kunci untuk mengurangi permintaan serentak saat cache kedaluwarsa.
- Gabungkan probe ringan dengan hasil request aktual. Bedakan kegagalan koneksi dan `5xx` dari `404` untuk satu judul. Batasi perubahan status pada operasi atau jalur yang terdampak ketika cakupannya diketahui.
- Untuk `429`, hormati `Retry-After` bila tersedia. Terapkan cooldown sesuai cakupan kuota. Jika cakupan belum diketahui, gunakan kredensial upstream yang terdampak sebagai cakupan. Sediakan durasi cooldown yang dapat dikonfigurasi jika header tidak tersedia.
- Jika Redis gagal, cache dapat dinonaktifkan. Saat status kuota bersama tak dapat dibaca, gunakan batas konkurensi lokal dan hentikan percobaan failover tambahan sampai status pulih. Gangguan PostgreSQL memengaruhi operasi drama yang membutuhkan pemetaan. Metadata TMDB tetap dapat dilayani selama jalurnya tersedia.

## 6. Deployment dan operasional

- Jalankan gateway, health worker, PostgreSQL, dan Redis di Docker Compose. Reverse proxy menyediakan HTTPS untuk `api.sanxnn.my.id`. PostgreSQL dan Redis memakai jaringan internal.
- Simpan token server-to-server terpisah per aplikasi sebagai secret. Terapkan batas request per aplikasi. Samarkan rahasia upstream, header autentikasi, dan URL playback bertanda tangan dari log.
- `/health/live` memeriksa proses. `/health/ready` memeriksa kesiapan runtime. Gangguan satu upstream dicatat sebagai degradasi modul yang terdampak.
- Log terstruktur menyertakan `request_id`, route, upstream, katalog, latensi, status, dan hasil failover. Metrik mengukur latensi, error, cache hit, `429`, dan failover per jalur.
- Gunakan volume PostgreSQL persisten. Jalankan migrasi secara eksplisit, buat cadangan sebelum migrasi produksi, dan uji pemulihan pemetaan drama.

## 7. Verifikasi dan syarat rilis

| Uji | Syarat lulus |
|---|---|
| Kontrak | Validasi, autentikasi, pagination, respons sukses, dan error sesuai OpenAPI. |
| TMDB | Klien pengujian dapat memakai katalog, pencarian, detail, musim, dan episode melalui gateway. Gambar dapat dirender. |
| Empat katalog drama | Melolo, DramaBox, ReelShort, dan PineDrama lulus alur katalog, detail, episode, dan playback di browser. |
| Episode lintas API | Minimal satu episode yang sama per katalog Melolo, DramaBox, dan ReelShort dapat diputar melalui Sansekai dan Anichin. |
| Routing | Prioritas, pilihan manual, failover pada timeout, `5xx` dan `429`, cooldown, dan pemulihan lulus uji. PineDrama hanya memakai Sansekai selama jalur kedua belum tersedia. |
| Isolasi | Gangguan drama tidak mengganggu modul TMDB. Sumber tanpa pemetaan episode tidak dicoba. |
| Deployment | HTTPS, autentikasi, health check, dan log berfungsi pada domain target. Cadangan PostgreSQL dapat dipulihkan. |

Sebelum menetapkan konfigurasi produksi, ukur latensi dari home server, konfirmasi akses dan kuota kedua upstream drama, dan uji kompatibilitas URL playback di browser. Kedua modul harus memenuhi kriteria untuk rilis pertama.
