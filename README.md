# OpenAPI Sanxnn

Gateway terpusat berbasis FastAPI untuk backend Cineon baru dan situs web pribadi Sanxnn. Domain targetnya adalah `https://api.sanxnn.my.id`, dengan kontrak REST JSON `/v1` dan dokumentasi OpenAPI.

## Cakupan rilis pertama

- **Film dan serial TV** — metadata dari TMDB API v3, termasuk katalog, pencarian, detail, musim, episode, dan referensi trailer.
- **Operasional** — autentikasi antarserver, endpoint kesehatan, cache metadata melalui Redis, dan deployment Docker Compose di home server.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [PRD](PRD.md) | Tujuan, cakupan, kontrak awal, dan kriteria rilis |
| [TRD](TRD.md) | Arsitektur, penyimpanan, routing, dan persyaratan teknis |
| [Konteks proyek](docs-context/) | Ringkasan proyek, arsitektur, standar kode, alur kerja, integrasi frontend, dan tracker |

## Status

Fondasi FastAPI dan kontrak metadata TMDB tersedia. Progres implementasi dan verifikasi upstream dicatat di [progress tracker](docs-context/progress-tracker.md).

## Menjalankan lokal di Linux tanpa Docker

Siapkan Git, curl, dan Python 3.12 dengan modul `venv`.

### 1. Siapkan virtual environment

```bash
git clone https://github.com/sanxnn/OpenAPI.git
cd OpenAPI
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Jika repo sudah di-clone, mulai dari direktori `OpenAPI`.

### 2. Buat konfigurasi lokal

Buat token untuk klien gateway.

```bash
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Salin template ke `.env` jika file itu belum ada.

```bash
test -f .env || cp .env.example .env
```

Edit `.env` di root repo. Untuk Linux lokal tanpa Redis, gunakan konfigurasi berikut.

```bash
SANXNN_APP_TOKENS='{"cineon":"ganti-dengan-token-gateway"}'
TMDB_API_KEY='ganti-dengan-api-key-v3'
TMDB_ACCESS_TOKEN=''
REDIS_URL=''
```

Jika sudah punya `.env` dari versi sebelumnya, pastikan JSON pada `SANXNN_APP_TOKENS` dibungkus kutip tunggal agar Bash mempertahankan kutip di dalam JSON. Pilih salah satu kredensial TMDB. Jika keduanya diisi, gateway memakai access token. Isi `REDIS_URL='redis://127.0.0.1:6379/0'` jika Redis lokal sudah berjalan. Hostname `redis` pada template digunakan di jaringan Docker Compose. Git mengabaikan `.env`.

### 3. Jalankan Uvicorn

Jalankan dari root repo pada terminal Bash dengan virtual environment aktif.

```bash
set -a
source ./.env
set +a
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Coba gateway

Buka [alamat gateway](http://127.0.0.1:8000/). Browser akan diarahkan ke Swagger UI di `/docs`. Pilih **Authorize**. Masukkan token gateway yang disimpan pada `SANXNN_APP_TOKENS`. Atau jalankan perintah ini di terminal lain.

```bash
curl --fail-with-body http://127.0.0.1:8000/health/ready
read -rsp 'Token gateway: ' SANXNN_TOKEN; printf '\n'
curl --fail-with-body -H "Authorization: Bearer ${SANXNN_TOKEN}" \
  'http://127.0.0.1:8000/v1/search?q=interstellar&type=movie'
unset SANXNN_TOKEN
```

Jika readiness mengembalikan `503`, cek apakah konfigurasi aplikasi dan TMDB sudah dimuat. Jika pencarian mengembalikan `401`, cek token gateway. Readiness memeriksa konfigurasi. Request pencarian menguji koneksi dan kredensial TMDB.

Jalankan tes otomatis dengan `python -m unittest discover -s tests -v` dari virtual environment. Tes memakai respons simulasi dan dapat berjalan tanpa kredensial TMDB.

## Menjalankan dengan Docker Compose

1. Salin `.env.example` ke `.env` jika belum ada. Gunakan `REDIS_URL=redis://redis:6379/0` untuk Redis yang disediakan Compose.
2. Isi `TMDB_ACCESS_TOKEN` dengan API Read Access Token TMDB atau `TMDB_API_KEY` dengan API key v3. Jika keduanya diisi, gateway memakai Read Access Token. Ganti nilai token contoh di `SANXNN_APP_TOKENS` dengan token acak untuk setiap backend.
3. Pastikan network Docker eksternal `proxy` tersedia dan container reverse proxy juga tergabung di dalamnya. Jika network belum ada, buat dengan `docker network create proxy`.
4. Jalankan `docker compose up -d --build`.
5. Konfigurasikan reverse proxy untuk meneruskan `https://api.sanxnn.my.id` ke `http://openapi-sanxnn:8000`. Buka domain tersebut untuk menuju Swagger UI. Untuk mencoba endpoint, masukkan token aplikasi lewat tombol **Authorize**.

```bash
curl https://api.sanxnn.my.id/health/ready
curl -H "Authorization: Bearer ${SANXNN_TOKEN}" \
  'https://api.sanxnn.my.id/v1/search?q=interstellar&type=movie'
```

Gateway menerima trafik melalui network `proxy`. Port 8000 tersedia antar-container, dan Redis berada di jaringan default Compose.
