# Sanxnn API Gateway

## Overview

Sanxnn menyediakan kontrak REST JSON `/v1` pada `https://api.sanxnn.my.id` untuk backend Cineon baru dan situs pribadi Sanxnn. FastAPI mengelola kredensial, menerjemahkan respons upstream, dan memilih sumber playback drama. PRD v0.3 (`PRD.md`) dan `TRD.md` v0.1 menjadi acuan produk dan teknis.

## Goals

1. Sediakan metadata film dan TV berdasarkan dokumentasi resmi TMDB API v3.
2. Sediakan katalog dan playback Melolo, DramaBox, ReelShort, serta PineDrama melalui kontrak yang sama.
3. Rilis kedua modul di home server dengan HTTPS, autentikasi per aplikasi, dan OpenAPI.

## Core User Flow

1. Backend Cineon meminta tren, hasil pencarian, detail judul, atau daftar episode TV ke Sanxnn.
2. Pengguna situs drama memilih katalog, judul, dan episode.
3. Sanxnn memilih sumber otomatis atau menghormati pilihan manual yang tersedia. Situs menerima URL playback dan sumber aktual.
4. Player memutar URL dari sumber jika playback langsung didukung dan diizinkan.

## Features

- **Film dan TV** — tren, discover, pencarian, detail, musim, genre, kredit, trailer, serta URL gambar.
- **Drama** — katalog, detail, episode, sumber, dan playback. Sansekai diprioritaskan. Anichin menjadi alternatif jika operasi dan pemetaan konten cocok.
- **Operasi** — health check, cache, cooldown kuota, dan pencatatan failover.

## Scope

Cakupan v1 meliputi API gateway dan deployment-nya. Pembangunan UI Cineon, akun pengguna, watchlist, progres tontonan, playback penuh film dan TV, serta pembagian trafik berbobot berada di luar cakupan v1.

## Success Criteria

1. Klien uji menyelesaikan alur metadata film dan TV melalui kontrak Sanxnn.
2. Keempat katalog drama lulus uji browser. Minimal satu episode per katalog Melolo, DramaBox, dan ReelShort dapat diputar lewat kedua API.
3. Failover otomatis, pilihan manual, cooldown, dan pemulihan teruji. PineDrama memakai Sansekai selama dukungan Anichin belum terverifikasi.
4. HTTPS, autentikasi, OpenAPI, log, dan health check berfungsi pada domain target.
