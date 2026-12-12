---
title: Konteks dan Metode
tags:
  - oak
  - profil
  - metode
aliases:
  - Konteks dan Metode
  - Tiga Lapis Bukti
bab: 1
---

# 1.1 · Konteks, batasan, dan metode

[[00-peta-laporan|← Peta laporan]] · Bab 1 · Profil sistem

## Studi kasusnya apa

Laboratorium Informatika kampus memakai **PC kantor standar**: praktikum pemrograman, browser
e-learning, dan aplikasi perkantoran. Bukan workstation grafis, bukan server. Kelompok 6
menganalisis kelas perangkat ini lewat dua konfigurasi acuan:

| | PC Lab A (utama) | PC Kantor B (pembanding) |
|---|---|---|
| Platform | Intel LGA1700 | AMD AM4 |
| CPU | Core i5-12400 | Ryzen 5 5600G |
| Chipset | B660 | B550 |
| RAM | 2× 8 GB DDR4-3200 | 2× 8 GB DDR4-3200 |
| Storage | NVMe PCIe 4.0 x4 | NVMe PCIe 3.0 x4 |
| GPU | UHD 730 (iGPU) | Vega 7 (iGPU) |
| TDP | 65 W (PBP) | 65 W (TDP) |

## Kenapa justru dua CPU ini

Bukan karena "yang paling cepat", tetapi karena keduanya **sebanding** di semua variabel yang
relevan untuk lab:

- kelas harga dan TDP sama (65 W) → perbandingan daya jadi adil,
- 6 core / 12 thread → beban praktikum setara,
- punya iGPU → tidak perlu kartu grafis diskrit (murah, senyap, hemat daya),
- mewakili dua generasi platform yang paling banyak dipakai saat laporan ditulis.

Kalau membandingkan i5-12400 dengan Ryzen 9 7950X, kesimpulannya tidak berguna untuk lab: yang
menang jelas, tetapi anggaran pengadaan lab tidak realistis.

> [!important] Kalimat pembuka yang benar
> "Kami memilih dua platform **satu kelas**, supaya perbedaan yang muncul bisa diatribusikan ke
> arsitektur, bukan ke kelas harga."

## Lima langkah wajib panduan → di mana dijawab

Panduan UAS menetapkan lima langkah; laporan memetakannya begini:

| Langkah | Isi | Dijawab di | Catatan |
|---|---|---|---|
| 1 | Pembagian peran | §1.6 | 4 anggota, 4 subsistem, artefak masing-masing |
| 2 | Tabel spesifikasi | §1.2 | sumber vendor, bukan blog |
| 3 | Diagram blok buatan sendiri | §1.3 | SVG dari kode, bukan salinan internet |
| 4 | Simulasi + tabel perhitungan | Bab 2–3 | Ripes + skrip Python + workbook |
| 5 | Analisis bottleneck, keamanan, daya | Bab 4–5 | DMI, Spectre/fTPM, poin/W |

Ini penting saat sidang: kalau ditanya "mana langkah ke-4?", kamu bisa menunjuk bab dan berkas,
bukan menjelaskan ulang.

## Tiga lapis bukti

Setiap angka di laporan berasal dari salah satu lapis ini — tidak ada angka "feeling".

| Lapis | Alat | Contoh keluaran | Sifat |
|---|---|---|---|
| Vendor | Intel ARK, AMD, WikiChip, TechPowerUp | L2 1,25 MB, PCIe 5.0 x16, PBP 65 W | fakta spesifikasi |
| Simulasi | Ripes 2.3.1 (CLI) | 17 siklus, 0 % hit, 14 vs 8 fault | membuktikan mekanisme |
| Hitungan | `sim/analyze.py`, workbook `.xlsx` | 6,17 ns, 7,88 GB/s, 180 poin/W | turunan yang bisa diperiksa ulang |

Lapis ketiga yang paling sering diserang penguji ("dari mana 6,17 ns?"). Jawabannya selalu:
rumus + latensi literatur + hit rate hasil simulasi, dan ketiganya ada di berkas. Ditelusuri di
[[03-amat]].

## Batas yang harus kamu akui sendiri

> [!warning] Tiga batas yang tidak boleh disembunyikan
> 1. **Tidak ada pengukuran PC lab.** Konfigurasi acuan dari datasheet. §1.4 hanya berisi
>    perintah opsional untuk memverifikasi unit di ruangan.
> 2. **Ripes bukan Golden Cove atau Zen 3.** Ia model RISC-V in-order 5 tahap. Angka siklusnya
>    membuktikan mekanisme (hazard, conflict miss, ILP), bukan performa x86.
> 3. **Ripes tidak membebankan latensi cache ke siklus.** Program yang sama tetap 526/192 siklus
>    di semua asosiativitas. Karena itu hit rate dipakai sebagai **masukan AMAT**, bukan untuk
>    menjelaskan siklus.

Menyebut ketiganya di awal presentasi membuat sisa presentasi jauh lebih sulit dibantah.

## Di mana "metode" berhenti dan "hasil" mulai

- Bab 1 = **kerangka**: apa yang dianalisis, dari mana datanya, apa batasnya.
- Bab 2–5 = **bukti**: tiap bab punya satu variabel yang diuji dan satu artefak yang bisa dibuka.
- Lampiran A = **reproduksi**: dua perintah (`sim/run_all.sh`, `sim/analyze.py`) yang
  menghasilkan ulang semua angka.

Kalau penguji meminta "tunjukkan", yang dibuka adalah `sim/reports/`, bukan slide.

## Latihan

1. Kenapa membandingkan i5-12400 dengan Ryzen 9 7950X tidak berguna untuk laporan ini?
2. Kalau dosen bertanya "ini data lapangan atau data vendor?", jawaban jujur dan amannya apa?
3. Langkah wajib nomor berapa yang paling mudah terlewat, dan di bab mana ia dijawab?

<details>
<summary>Jawaban</summary>

1. Karena beda kelas harga, TDP, dan jumlah core — perbedaan hasil tidak bisa diatribusikan ke
   arsitektur. Perbandingan jadi tidak informatif untuk keputusan pengadaan lab.
2. "Data vendor untuk spesifikasi, simulasi untuk mekanisme, hitungan untuk turunannya; tidak ada
   pengukuran unit lab, dan §1.4 menyediakan perintah verifikasi bila diperlukan."
3. Langkah 3 (diagram blok buatan sendiri). Banyak kelompok menempel gambar dari internet; di sini
   diagram dihasilkan oleh `docs/diagram/build_diagrams.py` sebagai SVG, dan versi Draw.io-nya
   (11 halaman) ada di `docs/diagram/diagram-oak.drawio`.

</details>

→ Lanjut: [[02-tabel-spesifikasi]]
