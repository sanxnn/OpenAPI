# Architecture Context — OpenAPI Sanxnn

| Lapisan | Teknologi | Peran |
|---|---|---|
| API | FastAPI, Pydantic, Uvicorn | Routing, validasi, OpenAPI, dan runtime |
| Upstream | httpx.AsyncClient | Koneksi yang dipakai ulang ke TMDB |
| Cache | Redis | Metadata katalog, pencarian, detail, genre, dan konfigurasi gambar |
| Deployment | Docker Compose dan reverse proxy HTTPS | Gateway dan Redis di home server |

## Batas sistem

- Backend situs mengakses kontrak Sanxnn. Browser mendapat data melalui backend situs.
- `app/main.py` mengatur lifecycle, autentikasi, middleware, dan endpoint kesehatan. `app/tmdb.py` mendefinisikan rute metadata serta klien TMDB.
- Sanxnn memiliki skema `/v1`. Gabungan ID TMDB dan tipe media membedakan film dari serial. Kredensial gateway dan TMDB disimpan di server. Redis memakai jaringan internal Compose.

[TMDB API v3](https://developer.themoviedb.org/reference/intro/getting-started)
