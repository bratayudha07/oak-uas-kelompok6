---
title: Tabel Spesifikasi
tags:
  - oak
  - profil
  - spesifikasi
aliases:
  - Tabel Spesifikasi
  - Spesifikasi i5-12400 vs 5600G
bab: 1
---

# 1.2 · Tabel spesifikasi: cara membaca dan jebakannya

[[00-peta-laporan|← Peta laporan]] · Bab 1 · Profil sistem

## Tabel lengkap (yang dipakai di laporan)

| Parameter | i5-12400 (B660) | Ryzen 5 5600G (B550) | Sumber |
|---|---|---|---|
| ISA / mikroarsitektur | x86-64 · Golden Cove (Alder Lake, Intel 7) | x86-64 · Zen 3 (Cezanne, TSMC 7 nm) | [1][3][4] |
| Core / thread | 6 P-core / 12 thread | 6 core / 12 thread (SMT) | [1][3] |
| Clock | 2,5 GHz base · 4,4 GHz boost | 3,9 GHz base · 4,4 GHz boost | [1][3] |
| L1 data | 48 KB · 12-way | 32 KB · 8-way | [1][3][5] |
| L1 instruksi | 32 KB · 8-way | 32 KB · 8-way | [1][3] |
| L2 per core | 1,25 MB (total 7,5 MB) | 512 KB (total 3 MB) | [1][4][5] |
| L3 shared | 18 MB Smart Cache | 16 MB (satu CCX) | [1][3] |
| Memori | DDR4-3200 / DDR5-4800, 2 kanal | DDR4-3200, 2 kanal | [1][3] |
| PCIe dari CPU | 5.0 x16 + 4.0 x4 | 3.0 x16 + 3.0 x4 | [1][3] |
| Chipset | B660: 6× PCIe 4.0 + 8× PCIe 3.0, DMI 4.0 x4, 4× SATA | B550: 10× PCIe 3.0, uplink 3.0 x4, 4–6× SATA | [2][3] |
| USB (chipset) | 2× 20 + 4× 10 + 6× 5 Gb/s | 2× 10 + 2× 5 + 6× USB 2.0 | [2][3] |
| iGPU | UHD 730 · 24 EU · 1,45 GHz | Vega 7 · 7 CU (448 SP) · 1,9 GHz | [1][3] |
| Daya | PBP 65 W · MTP 117 W (56 s) | TDP 65 W · cTDP 45–65 W · PPT 88 W | [1][3] |
| Keamanan | Intel PTT (fTPM) + Secure Boot | AMD fTPM + Secure Boot | [1][3] |

Referensi bernomor sama dengan Daftar Pustaka laporan: [1] Intel ARK i5-12400, [2] Intel B660,
[3] AMD 5600G, [4] WikiChip Cezanne, [5] TechPowerUp.

## Lima baris yang benar-benar menentukan

Tabel itu panjang, tetapi hanya beberapa baris yang mengubah kesimpulan:

| Baris | i5-12400 | 5600G | Konsekuensi di laporan |
|---|---|---|---|
| L2 per core | **1,25 MB** | 512 KB | strategi Intel menutupi L3 lambat dengan L2 besar (§3.1) |
| L3 shared | 18 MB | 16 MB | keduanya jauh di bawah working set 3,5–6,9 GB (§1.5) |
| PCIe CPU | **4.0/5.0** | 3.0 | NVMe 7,88 vs 3,94 GB/s (§4.1) |
| Jalur chipset | DMI 4.0 x4 = 7,88 GB/s | uplink 3.0 x4 = 3,94 GB/s | titik jenuh BUS (§4.2) |
| Daya | 65 W PBP | 65 W TDP, 76–77 W nyata | poin/W berbeda 29 % (§5.4) |

## Enam jebakan membaca spec sheet

> [!warning] 1. "18M Cache" bukan cache per core
> Angka itu L3 **shared** untuk seluruh CPU. Yang per core adalah L2 (1,25 MB). Kalau tertukar,
> analisis hierarki memori di Bab 3 jadi salah total.

> [!warning] 2. L2 1,25 MB × 6 core = 7,5 MB
> Intel memasarkan "total 7,5 MB"; AMD memasarkan "3 MB" untuk 5600G. Keduanya per-core × 6.
> Bandingkan per core, jangan total.

> [!warning] 3. 5600G tidak punya lane PCIe 4.0
> B550 menyediakan lane Gen4? Tidak — B550 hanya 10 lane **PCIe 3.0**. Dan CPU Cezanne juga hanya
> 3.0. Jadi tulisan "B550 PCIe 4.0" di beberapa artikel toko adalah salah.

> [!warning] 4. DDR5 hanya di platform Intel
> B660 mendukung DDR5-4800 (tergantung board), Cezanne hanya DDR4. Karena itu bandwidth memori
> bisa 76,8 GB/s di Intel dan mentok 51,2 GB/s di AMD — tetapi konfigurasi acuan memakai DDR4
> agar adil.

> [!warning] 5. "TDP 65 W" bukan konsumsi nyata
> Intel punya PBP 65 W dan MTP 117 W (56 detik); AMD punya TDP 65 W dan PPT 88 W. Yang diukur
> saat Cinebench adalah 65–66 W (Intel) vs 76–77 W (AMD). Selalu sebut angka mana yang dipakai.

> [!warning] 6. L1d 48 KB / 12-way itu tidak biasa
> Zen 3 memakai 32 KB / 8-way dengan 4 siklus; Golden Cove 48 KB / 12-way tetapi 5 siklus.
> Lebih besar belum tentu lebih cepat — ini masuk pembahasan latensi di [[01-hierarki-dan-latensi]].

## Turunan yang boleh kamu hitung sendiri

**Bandwidth memori** (dipakai Bab 4 dan analisis AI):

```
DDR4-3200, 2 kanal = 3200 MT/s × 8 byte × 2 = 51.200 MB/s = 51,20 GB/s
DDR5-4800, 2 kanal = 4800 × 8 × 2 = 76.800 MB/s = 76,80 GB/s
```

**Kapasitas cache L1 data** (dipakai eksperimen Bab 3):

```
32 set × 4 word × 4 byte = 512 byte per konfigurasi uji
```

**Jumlah lane**: i5-12400 menyediakan 16 lane Gen5 + 4 lane Gen4 langsung dari CPU; sisanya lewat
PCH. Artinya dua perangkat berbandwidth tinggi (GPU diskrit, NVMe) bisa langsung ke CPU, dan
periferal lain berbagi DMI. Topologinya dibahas di [[03-diagram-blok]].

## Latihan

1. Kalau seseorang menulis "i5-12400 punya L2 7,5 MB per core", apa yang salah?
2. Kenapa konfigurasi acuan memakai DDR4 padahal B660 bisa DDR5?
3. Berapa bandwidth DDR4-2933 dua kanal, dan apa efeknya ke angka AMAT?

<details>
<summary>Jawaban</summary>

1. 7,5 MB adalah **total** L2 (1,25 MB × 6 core). L2 selalu per core.
2. Supaya sebanding dengan 5600G yang hanya mendukung DDR4. Kalau Intel diberi DDR5, perbedaan
   bandwidth jadi 76,8 vs 51,2 GB/s dan perbandingan AMAT tidak lagi setara.
3. 2933 × 8 × 2 = 46,9 GB/s. Latensi DRAM naik sedikit dan AMAT naik; di laporan angka ini tidak
   dipakai karena konfigurasi acuan DDR4-3200.

</details>

→ Lanjut: [[03-diagram-blok]]
