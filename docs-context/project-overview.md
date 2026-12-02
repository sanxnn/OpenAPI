# OpenAPI Sanxnn

## Overview

Sanxnn menyediakan kontrak REST JSON `/v1` pada `https://api.sanxnn.my.id` untuk backend Cineon baru dan situs pribadi Sanxnn. FastAPI mengelola kredensial, menerjemahkan respons upstream, dan mengambil referensi playback drama dari DramaBos. PRD v0.4 (`PRD.md`) dan `TRD.md` v0.2 menjadi acuan produk dan teknis.

## Goals

1. Sediakan metadata film dan TV berdasarkan dokumentasi resmi TMDB API v3.
2. Sediakan katalog dan playback Melolo, DramaBox, ReelShort, serta PineDrama melalui kontrak yang sama.
3. Rilis kedua modul di home server dengan HTTPS, autentikasi per aplikasi, dan OpenAPI.

## Core User Flow

1. Backend Cineon meminta tren, hasil pencarian, detail judul, atau daftar episode TV ke Sanxnn.
2. Pengguna situs drama memilih katalog, judul, dan episode.
3. Sanxnn mengambil referensi episode dari DramaBos dan meneruskannya ke situs.
4. Player memutar URL dari sumber jika playback langsung didukung dan diizinkan.

## Features

- **Film dan TV** — tren, discover, pencarian, detail, musim, genre, kredit, trailer, serta URL gambar.
- **Drama** — katalog, detail, episode, dan playback melalui DramaBos.
- **Operasi** — health check, cache, cooldown kuota, dan pencatatan gangguan upstream.

## Scope

Cakupan v1 meliputi API gateway dan deployment-nya. Pembangunan UI Cineon, akun pengguna, watchlist, progres tontonan, playback penuh film dan TV berada di luar cakupan v1.

## Success Criteria

1. Klien uji menyelesaikan alur metadata film dan TV melalui kontrak Sanxnn.
2. Keempat katalog drama lulus uji browser. Uji minimal satu episode per katalog melalui DramaBos.
3. Cooldown, pemulihan, dan isolasi gangguan modul teruji.
4. HTTPS, autentikasi, OpenAPI, log, dan health check berfungsi pada domain target.
