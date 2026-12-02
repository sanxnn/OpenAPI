# UI Context — OpenAPI Sanxnn

## Scope

OpenAPI Sanxnn adalah layanan backend. Desain UI, tema, token warna, tipografi, radius, pustaka komponen, dan ikon ditentukan di proyek frontend masing-masing. OpenAPI Sanxnn menjadi rujukan integrasi.

## Client Integration

- Situs drama menampilkan pilihan katalog Melolo, DramaBox, ReelShort, dan PineDrama. Alur pengguna adalah katalog → judul → episode.
- Mode Otomatis menjadi default. Frontend dapat menampilkan pilihan Sansekai atau Anichin berdasarkan endpoint `sources` ketika kedua jalur tersedia.
- Tampilkan sumber yang benar-benar dipakai berdasarkan respons `playback`. Jika player gagal memutar URL, frontend dapat meminta sumber alternatif yang tersedia.
- Tangani judul atau episode yang tidak ditemukan, pilihan sumber yang tidak tersedia, dan gangguan sementara sebagai kondisi UI yang berbeda. Untuk `503`, sediakan opsi coba lagi dan pertimbangkan `Retry-After` jika ada.
- Gunakan URL poster dan backdrop dari respons Sanxnn. Browser berkomunikasi dengan backend situs. Kredensial gateway dan upstream tetap di server.

## Validation

Uji alur katalog hingga playback melalui klien web pengujian untuk setiap katalog, termasuk PineDrama pada kondisi gangguan jalur tunggal.
