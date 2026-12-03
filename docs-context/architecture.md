# Architecture Context — OpenAPI Sanxnn

| Lapisan | Teknologi | Peran |
|---|---|---|
| API | FastAPI, Pydantic, Uvicorn | Routing, validasi, OpenAPI, dan runtime |
| Upstream | httpx.AsyncClient | Koneksi yang dipakai ulang ke TMDB |
| Cache | Redis | Metadata katalog, pencarian, detail, genre, dan konfigurasi gambar |
| Deployment produksi | Docker Compose dan Nginx Proxy Manager | Gateway di network eksternal `proxy` pada home server |

## Batas sistem

- Backend situs mengakses kontrak Sanxnn. Browser mendapat data melalui backend situs.
- `app/main.py` mengatur lifecycle, autentikasi, middleware, dan endpoint kesehatan. `app/tmdb.py` mendefinisikan rute metadata serta klien TMDB.
- Sanxnn memiliki skema `/v1`. Gabungan ID TMDB dan tipe media membedakan film dari serial. Kredensial gateway dan TMDB disimpan di server. Nginx Proxy Manager mengakses `openapi-sanxnn:8000` melalui network `proxy`. Cache opsional memakai Redis yang sudah berjalan pada network tersebut.

[TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started)
