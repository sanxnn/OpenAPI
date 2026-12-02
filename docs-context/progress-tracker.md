# Progress Tracker — OpenAPI Sanxnn

## Selesai

- FastAPI, autentikasi backend per aplikasi, cache metadata Redis, konfigurasi Compose, dan 13 rute TMDB tersedia.
- Uji langsung TMDB sebelumnya mengembalikan HTTP 200 pada seluruh 13 rute.
- PRD v0.4, TRD v0.2, dan dokumen konteks menetapkan DramaBos sebagai upstream tunggal drama. Klien drama lama sudah dikeluarkan dari runtime.

## Berikutnya

1. Konfirmasi base URL dan akses DramaBos untuk akun proyek.
2. Verifikasi katalog, pencarian, detail, episode, serta playback per katalog. Simpan fixture respons yang disamarkan.
3. Implementasikan adapter dan rute `/v1/dramas`, penanganan kuota, serta health check.
4. Uji playback dan isolasi gangguan, lalu verifikasi deployment home server.

## Keputusan dan verifikasi terbuka

- Empat katalog v1 tetap DramaBox, ReelShort, Melolo, dan PineDrama.
- Halaman DramaBos menautkan APIShort, yang mempublikasikan base URL sendiri. Dua contoh rute di domain DramaBos, `/api/status` dan pencarian DramaBox, mengembalikan HTTP 404 dari lingkungan pengujian. Base URL operasional dan autentikasi perlu dikonfirmasi.
- Validasi bentuk dan stabilitas ID, kuota, kompatibilitas browser, serta izin playback sebelum merilis integrasi.

[DramaBos](https://dramabos.live/) · [APIShort](https://apishort.com/)
