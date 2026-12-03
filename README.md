# OpenAPI Sanxnn

**Status: Rilis produksi v0.1.0.** OpenAPI Sanxnn melayani metadata film dan serial TV untuk backend Cineon dan situs web pribadi Sanxnn.

| Akses produksi | URL |
|---|---|
| Base URL | [https://api.sanxnn.my.id](https://api.sanxnn.my.id/) |
| Swagger UI | [`/docs`](https://api.sanxnn.my.id/docs) |
| Skema OpenAPI | [`/openapi.json`](https://api.sanxnn.my.id/openapi.json) |
| Readiness | [`/health/ready`](https://api.sanxnn.my.id/health/ready) |

Endpoint metadata memakai REST JSON `/v1` dan memerlukan token Bearer aplikasi.

## Cakupan rilis v0.1.0

- **Film dan serial TV** — metadata dari TMDB API v3, termasuk katalog, pencarian, detail, musim, episode, dan referensi trailer.
- **Operasional** — autentikasi antarserver, endpoint kesehatan, cache metadata melalui Redis, dan deployment Docker Compose di home server.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [PRD](PRD.md) | Tujuan, cakupan, kontrak awal, dan kriteria rilis |
| [TRD](TRD.md) | Arsitektur, penyimpanan, routing, dan persyaratan teknis |
| [Konteks proyek](docs-context/) | Ringkasan proyek, arsitektur, standar kode, alur kerja, integrasi frontend, dan tracker |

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

Jika sudah punya `.env` dari versi sebelumnya, pastikan JSON pada `SANXNN_APP_TOKENS` dibungkus kutip tunggal agar Bash mempertahankan kutip di dalam JSON. Pilih salah satu kredensial TMDB. Jika keduanya diisi, gateway memakai access token. Isi `REDIS_URL='redis://127.0.0.1:6379/0'` jika Redis lokal sudah berjalan. Git mengabaikan `.env`.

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

## Deployment Docker di home server

Compose menjalankan satu container bernama `openapi-sanxnn` di network eksternal `proxy`. Nginx Proxy Manager dan Redis yang sudah ada juga menggunakan network tersebut. Port 8000 dapat diakses antar-container.

1. Salin `.env.example` ke `.env` jika belum ada. Isi token aplikasi dan kredensial TMDB seperti pada panduan lokal.
2. Untuk memakai Redis yang sudah berjalan, isi `REDIS_URL` dengan nama container atau alias Redis pada network `proxy`. Misalnya, jika namanya `redis`, gunakan `REDIS_URL=redis://redis:6379/0`. Biarkan kosong jika cache belum diperlukan.
3. Verifikasi network dan jalankan gateway dari direktori proyek.

```bash
docker network inspect proxy
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 api
```

Jika server memakai Compose standalone, gunakan `docker-compose` sebagai pengganti `docker compose`.

### Nginx Proxy Manager

| Pengaturan | Nilai |
|---|---|
| Domain Names | `api.sanxnn.my.id` |
| Scheme | `http` |
| Forward Hostname / IP | `openapi-sanxnn` |
| Forward Port | `8000` |

Atur sertifikat HTTPS di Nginx Proxy Manager, lalu uji gateway.

```bash
curl --fail-with-body https://api.sanxnn.my.id/health/ready
```

Root domain mengarahkan browser ke Swagger UI. Untuk mencoba endpoint metadata, masukkan token aplikasi lewat **Authorize**.

### Migrasi dari Compose lama

Jika Compose melaporkan `openapi_redis_1` sebagai orphan, periksa statusnya dengan `docker ps -a --filter name=openapi_redis_1`. Konfigurasi baru memakai Redis yang ditentukan di `.env`, sehingga container Redis lama khusus proyek ini dapat dibersihkan setelah memastikan tidak ada aplikasi yang memakainya. Network `openapi_default` lama juga dapat tetap tercatat pada Docker setelah migrasi.
