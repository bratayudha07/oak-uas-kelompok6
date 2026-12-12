---
title: Diagram Blok
tags:
  - oak
  - profil
  - diagram
aliases:
  - Diagram Blok
  - Topologi CPU PCH
bab: 1
---

# 1.3 · Diagram blok: siapa lewat jalur mana

[[00-peta-laporan|← Peta laporan]] · Bab 1 · Profil sistem

![[blok-sistem.svg]]

> [!note] Gambar 1 laporan
> Digambar sendiri oleh `docs/diagram/build_diagrams.py` (SVG dari primitif kode), lalu
> dikonversi ke halaman Draw.io oleh `docs/diagram/svg_to_drawio.py`. Bukan tangkapan layar
> dan bukan salinan gambar internet.

## Satu ide yang harus terlihat dari diagram

CPU dan chipset (PCH) adalah **dua hub berbeda**, dihubungkan satu jalur sempit. Semua yang
menempel di PCH berbagi jalur itu; semua yang menempel di CPU punya jalur sendiri.

```mermaid
graph LR
    subgraph CPU
      C[Core i5-12400]
      MC[Memory controller]
      PCIE[PCIe 5.0 x16 + 4.0 x4]
    end
    subgraph PCH
      B[B660]
      SATA[SATA x4]
      USB[USB 20/10/5 Gb/s]
      LAN[LAN / Wi-Fi]
      M2B[M.2 slot kedua]
    end
    RAM[DDR4-3200 2x8 GB] --- MC
    GPU[GPU diskrit - tidak ada] -.-> PCIE
    NVME[NVMe Gen4 x4] --- PCIE
    C ---|DMI 4.0 x4 · 7,88 GB/s| B
    B --- SATA
    B --- USB
    B --- LAN
    B --- M2B
```

## Jalur, pemilik, dan bandwidth

| Perangkat | Menempel di | Jalur | Bandwidth |
|---|---|---|---|
| RAM | CPU | 2 kanal DDR4-3200 | 51,20 GB/s |
| NVMe utama (M2_1) | CPU | PCIe 4.0 x4 | 7,88 GB/s |
| Slot x16 | CPU | PCIe 5.0 x16 | 63,02 GB/s (idle) |
| NVMe kedua (M2_2) | PCH | PCIe 4.0 x4 → DMI | berbagi 7,88 GB/s |
| SSD SATA | PCH | SATA 6 Gb/s | 0,60 GB/s |
| Webcam / flashdisk | PCH | USB 3.2 | 0,50–2,46 GB/s |
| LAN 2,5 GbE | PCH | PCIe → DMI | 0,31 GB/s |
| Seluruh PCH | CPU | **DMI 4.0 x4** | **7,88 GB/s** |

## Kenapa diagram ini penting (bukan sekadar gambar)

Tiga kesimpulan Bab 4 lahir langsung dari topologi ini:

1. **PCIe 5.0 x16 tidak terpakai.** Tanpa GPU diskrit, 63 GB/s menganggur. Uang sebaiknya
   dialihkan ke RAM.
2. **NVMe di M2_1 tidak melewati DMI.** Karena itu penempatan slot menentukan: M2_1 (CPU) aman,
   M2_2 (PCH) berebut jalur dengan SATA/USB/LAN.
3. **DMI 4.0 x4 adalah satu-satunya titik jenuh.** Satu NVMe Gen4 x4 secara teori sudah bisa
   menghabiskannya 7,88 GB/s. Perhitungannya di [[02-bottleneck-dmi]].

## Bedanya dengan platform 5600G

| | i5-12400 + B660 | 5600G + B550 |
|---|---|---|
| Jalur CPU | PCIe 5.0 x16 + 4.0 x4 | PCIe 3.0 x16 + 3.0 x4 |
| Uplink chipset | DMI 4.0 x4 (7,88 GB/s) | PCIe 3.0 x4 (3,94 GB/s) |
| Storage tercepat | 7,88 GB/s | 3,94 GB/s |

Jadi bukan hanya "Intel lebih baru": jalur CPU–chipset-nya dua kali lebih lebar, dan itu yang
membuat penempatan NVMe lebih longgar di platform Intel.

## Bagaimana diagram ini dibuat (kalau ditanya)

- Sumber: `docs/diagram/build_diagrams.py` — kotak, garis, dan label digambar dari kode.
- Versi editable: `docs/diagram/diagram-oak.drawio`, 11 halaman; halaman blok sistem berisi
  puluhan `mxCell` asli, bukan gambar tempel.
- Ekspor: `evidence/drawio/diagram-oak.pdf`, PNG 2000 px di `evidence/screenshots/blok-sistem.png`.
- Contoh konversi: setiap `<rect>` dan `<text>` di SVG menjadi satu shape Draw.io dengan koordinat
  yang sama.

> [!tip] Kalau penguji minta mengubah diagram di tempat
> Buka `diagram-oak.drawio` di app.diagrams.net, edit halaman "blok-sistem", ekspor ulang. Tidak
> perlu menyentuh kode. Kalau ingin versi cetak, `bash docs/build.sh` merender ulang PDF laporan.

## Latihan

1. Kalau NVMe dipindah dari M2_1 ke M2_2, perangkat apa saja yang berebut bandwidth?
2. Kenapa menambah GPU diskrit ke PC lab tidak menyelesaikan bottleneck I/O?
3. Kalau DMI hanya x4, kenapa B660 masih diberi 6 lane PCIe 4.0?

<details>
<summary>Jawaban</summary>

1. Semua yang menempel di PCH: NVMe kedua, SATA, USB, LAN/Wi-Fi, dan slot ekspansi PCH.
2. Karena GPU diskrit punya jalur sendiri ke CPU (x16), sementara beban I/O tetap lewat DMI.
   Yang terbantu hanya beban grafis, bukan salin file atau imaging.
3. Lane PCH adalah **fan-out** internal chipset; semuanya pada akhirnya bermuara ke satu uplink
   DMI 4.0 x4. Jumlah lane menentukan berapa perangkat bisa dipasang, bukan total bandwidth.

</details>

→ Lanjut: [[04-beban-kerja]]
