# Progress Tracker — OpenAPI Sanxnn

## Selesai

- FastAPI, autentikasi backend per aplikasi, cache metadata Redis, konfigurasi Compose, dan 13 rute TMDB tersedia.
- Uji langsung TMDB sebelumnya mengembalikan HTTP 200 pada seluruh 13 rute.
- PRD v0.5, TRD v0.3, dan dokumen konteks menetapkan DramaBos sebagai upstream tunggal drama. Klien drama lama sudah dikeluarkan dari runtime.

## Berikutnya

1. Verifikasi akses akun melalui base URL APIShort dan header `X-API-Key`.
2. Verifikasi katalog, pencarian, detail, episode, serta playback per katalog. Simpan fixture respons yang disamarkan.
3. Implementasikan adapter dan rute `/v1/dramas`, penanganan kuota, serta health check.
4. Uji playback dan isolasi gangguan, lalu verifikasi deployment home server.

## Keputusan dan verifikasi terbuka

- Empat katalog v1 tetap DramaBox, ShortMax, Melolo, dan PineDrama.
- APIShort menjadi acuan endpoint DramaBos. Base URL terdokumentasi adalah `https://apishort.com/v1/{platform}/{path}`. Uji langsung dengan API key aktif masih tertunda.
- Validasi bentuk dan stabilitas ID, kuota, kompatibilitas browser, serta izin playback sebelum merilis integrasi.

[DramaBos](https://dramabos.live/) · [APIShort](https://apishort.com/)
