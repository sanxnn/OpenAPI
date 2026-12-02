# AI Workflow Rules — OpenAPI Sanxnn

## Approach

Gunakan PRD untuk ruang lingkup produk dan TRD untuk kontrak, penyimpanan, serta operasional. Kerjakan satu unit yang dapat diverifikasi pada satu waktu. Nilai konfigurasi yang masih usulan dapat dikalibrasi berdasarkan pengukuran home server.

## Scoping Rules

- Pisahkan fondasi gateway, integrasi TMDB, adapter DramaBos, playback, serta deployment.
- Pisahkan perubahan kontrak dari penyesuaian adapter jika dapat diverifikasi sendiri.
- Catat kebutuhan yang belum jelas dan dampaknya di `progress-tracker.md`. Lanjutkan pekerjaan yang tidak bergantung pada jawaban tersebut.

## Protected Files and Data

Jaga kompatibilitas kontrak `/v1` dan integritas migrasi database yang sudah diterapkan. Gunakan fixture yang disamarkan. Simpan token dan kredensial di secret store sesuai deployment.

## Keeping Docs in Sync

Perbarui konteks terkait saat kontrak, batas modul, penyimpanan, atau cakupan implementasi berubah. Catat keputusan teknis dan hasil verifikasi di tracker.

## Before Moving to the Next Unit

1. Verifikasi unit melalui entry point normal dan uji Python yang relevan.
2. Untuk perubahan endpoint, periksa kontrak OpenAPI dan respons error.
3. Untuk perubahan routing drama, verifikasi pemilihan katalog yang valid, penanganan gangguan, dan isolasi TMDB sesuai cakupan perubahan.
4. Perbarui tracker dengan hasil aktual serta verifikasi yang masih tertunda.
