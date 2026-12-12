---
title: Ripes — Peta Bacaan
tags:
  - oak
  - ripes
  - moc
aliases:
  - Peta Bacaan Ripes
  - Index Ripes
  - Bacaan OAK
status: selesai
---

# Ripes dari nol — peta bacaan

[[00-peta-laporan|← Peta seluruh laporan]] · Bab 2 dari 5

> [!info] Untuk siapa catatan ini
> Untuk kamu yang harus **menjelaskan** simulasi Ripes di sidang, bukan sekadar menampilkan
> tangkapan layar. Setelah membaca semuanya, kamu harus bisa menjawab "kenapa 17 siklus?",
> "kenapa tanpa hazard unit hasilnya salah?", dan "apa hubungannya dengan CPU x86 di laporan?"
> tanpa membaca slide.

> [!tip] Cara pakai
> Baca berurutan. Setiap catatan pendek (±5 menit) dan hanya bergantung pada catatan sebelumnya.
> Tanda `→` di akhir catatan adalah lanjutan yang disarankan.

> [!note] Cakupan
> Catatan ini khusus **bagian Ripes (Bab 2 laporan)**: ISA, pipeline, hazard, eksperimen,
> membaca grid, kegagalan senyap, dan skenario pendukung. Bab lain punya set sendiri:
> memori → [[01-hierarki-dan-latensi]], BUS → [[01-bandwidth]], keamanan/daya →
> [[01-keamanan-hardware]]. Semua bermuara di [[05-ringkasan-angka]].

## Urutan baca

| # | Catatan | Isi | Waktu |
|---|---|---|---|
| 1 | [[01-isa-vs-mikroarsitektur]] | Apa itu ISA, RISC-V, RV32I, dan apa yang sebenarnya disimulasikan Ripes | 5 mnt |
| 2 | [[02-pipeline-5-tahap]] | IF–ID–EX–MEM–WB, kenapa 10 instruksi = 14 siklus, CPI/IPC | 8 mnt |
| 3 | [[03-hazard-dan-forwarding]] | RAW, load-use, forwarding, hazard unit, hazard `ecall` | 10 mnt |
| 4 | [[04-eksperimen-hazard]] | Desain percobaan 2×2, program uji, perintah, tabel hasil | 8 mnt |
| 5 | [[05-membaca-grid-pipeline]] | Membaca grid 17 siklus baris per baris | 10 mnt |
| 6 | [[06-kegagalan-senyap]] | Kenapa `RV32_5S_NO_HZ` salah padahal terlihat lebih cepat | 7 mnt |
| 7 | [[07-skenario-pendukung]] | NOP, ILP/dual-issue, cache, FIFO vs LRU | 8 mnt |
| 8 | [[08-tanya-jawab]] | 12 pertanyaan sidang + 6 kesalahan umum | 10 mnt |
| 9 | [[09-glosarium]] | Semua istilah dalam satu halaman | rujukan |

Total ±60 menit. Kalau waktu mepet sebelum sidang, baca **3 → 5 → 6** lalu [[08-tanya-jawab]].

## Yang harus bisa kamu lakukan setelah selesai

- [ ] Menjelaskan beda **ISA** dan **mikroarsitektur** dengan satu kalimat masing-masing.
- [ ] Menghitung sendiri `n + k − 1` untuk 10 instruksi pada pipeline 5 tahap (= 14).
- [ ] Menjelaskan kenapa `lw` → `add` butuh **tepat satu** siklus stall.
- [ ] Menjelaskan kenapa `sub` juga terlihat `-` padahal bukan penyebab stall.
- [ ] Menjelaskan kenapa `ecall` butuh **dua** siklus stall.
- [ ] Menjelaskan kenapa tanpa hazard unit `x28` menjadi `0x1000000f` — dan kenapa angka itu
      bukan sampah acak.
- [ ] Menjawab "ini kan RISC-V, bukan Intel" tanpa gugup.

## Peta konsep

```mermaid
graph TD
    A[ISA: RISC-V RV32I] --> B[Pipeline 5 tahap]
    B --> C{Ada hazard?}
    C -->|tidak| D[1 instruksi / siklus<br/>CPI mendekati 1]
    C -->|ya: load-use| E[Stall 1 siklus<br/>+ forwarding]
    C -->|ya: ecall| F[Stall 2 siklus<br/>hazard unit menahan]
    E --> G[17 siklus, hasil benar]
    F --> G
    C -->|hazard unit dimatikan| H[10 siklus, hasil SALAH<br/>x28 = 0x1000000f]
```

## Catatan soal gambar

Beberapa catatan menyisipkan diagram dengan `![[...]]`. Obsidian hanya bisa menampilkannya
kalau **folder repo ini dibuka sebagai vault** (bukan hanya folder `docs/notes`), karena
gambarnya ada di `docs/diagram/` dan `evidence/lab/`. Kalau embed muncul sebagai tautan biasa,
klik saja — berkasnya ada.

Gambar yang dipakai:
- ![[pipeline-hazard.svg]] — timeline hasil render data Ripes (`docs/diagram/`).
- ![[ripes-5stage.png]], ![[ripes-no-hazard.png]], ![[ripes-no-hazard-pipeline.png]] —
  tangkapan antarmuka (`evidence/lab/`).

→ Lanjut: [[01-isa-vs-mikroarsitektur]]
