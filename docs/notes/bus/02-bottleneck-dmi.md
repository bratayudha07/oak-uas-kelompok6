---
title: Bottleneck DMI
tags:
  - oak
  - bus
  - bottleneck
aliases:
  - Bottleneck DMI
  - Titik Jenuh BUS
bab: 4
---

# 4.2 · Analisis bottleneck: satu jalur, banyak perangkat

[[00-peta-laporan|← Peta laporan]] · Bab 4 · BUS & I/O

## Topologi dulu, baru angka

Dari [[03-diagram-blok]]: NVMe di M2_1 menempel **CPU**, sedangkan SATA, USB, LAN, dan M.2 kedua
menempel **PCH** — dan seluruh PCH masuk ke CPU lewat **satu** DMI 4.0 x4 (7,88 GB/s).

```
CPU ──── PCIe 4.0 x4 ──── NVMe utama        7,88 GB/s (jalur sendiri)
 │
 └────── DMI 4.0 x4 ───── 7,88 GB/s total ──┬── NVMe M2_2
                                            ├── SATA (0,60)
                                            ├── USB (0,50–2,46)
                                            ├── LAN 2,5G (0,31)
                                            └── slot PCH
```

## Uji kejenuhan

Beban I/O realistis satu PC lab: NVMe sistem + SSD SATA untuk image + webcam USB + sinkronisasi file.

| Skenario | Jalur | Permintaan | Kapasitas | Status |
|---|---|---|---|---|
| NVMe di M2_1 (CPU) | terpisah | 7,88 | 7,88 | aman, tidak berebut |
| NVMe + SATA + webcam via PCH | DMI | 7,88 + 0,60 + 0,06 = **8,54** | 7,88 | **jenuh** |
| + LAN 2,5 GbE | DMI | 8,54 + 0,31 = **8,85** | 7,88 | makin jenuh |

Satu NVMe Gen4 x4 **sendirian** sudah bisa menghabiskan seluruh DMI. Karena itu penempatan slot
bukan detail sepele: memindahkan NVMe dari M2_1 ke M2_2 mengubah beban dari "jalur sendiri" menjadi
"berbagi dengan seluruh periferal".

> [!important] Bottleneck utama: DMI 4.0 x4
> Bukan NVMe-nya, bukan SATA-nya, bukan CPU-nya. Antreannya ada di DMI. Gejala di lab: kecepatan
> salin file turun drastis ketika banyak PC melakukan imaging serentak.

## Contoh kuantitatif: menyalin image 50 GB

| Penempatan NVMe | Jalur pembatas | Throughput | Waktu 50 GB |
|---|---|---|---|
| M.2 CPU-attached (Gen4 x4) | NVMe sendiri 7,88 GB/s | 7,88 GB/s | **6,3 s** |
| M.2 dari PCH + mirror SATA | DMI 7,88 dibagi dua aliran (permintaan 8,48) | 7,32 + 0,56 GB/s | **6,8 s** |
| Platform 5600G (Gen3 x4) | NVMe 3,94 GB/s | 3,94 GB/s | **12,7 s** |

Hitungan: `50 GB ÷ 7,88 GB/s = 6,3 s`. Pada kasus PCH, DMI membagi proporsional: aliran NVMe
mendapat 7,88 × (7,88/8,48) = 7,32 GB/s, SATA 7,88 × (0,60/8,48) = 0,56 GB/s, sehingga
`50 ÷ 7,32 = 6,8 s`.

> [!warning] Angka ini teoretis
> NVMe nyata menulis 3–5 GB/s, jadi waktu sebenarnya lebih lama. Yang dibandingkan adalah
> **struktur** biayanya, bukan hasil benchmark. Jangan klaim "PC lab menyalin 50 GB dalam 6,3 detik".

## Mitigasi

| Tindakan | Efek |
|---|---|
| NVMe utama di M2_1 (CPU-attached) | lalu lintas storage tidak melewati DMI |
| Batasi imaging serentak / pakai multicast | menghindari antrean di switch dan DMI |
| Slot PCH hanya untuk drive sekunder | beban DMI tetap rendah |
| 2,5 GbE (0,31 GB/s) | jauh di bawah DMI, bukan penyebab bottleneck |
| Bifurkasi x16 → 2× NVMe x4 | memanfaatkan lane idle tanpa GPU diskrit |

## Kenapa bukan PCIe 5.0 x16 yang jadi bottleneck

Justru sebaliknya: 63 GB/s itu **menganggur**. Bottleneck terjadi pada jalur paling sempit yang
dilewati beban nyata, bukan pada jalur terlebar. Dalam sistem ini, jalur tersempit yang relevan
adalah DMI 4.0 x4.

Prinsip umumnya bisa kamu bawa ke kasus lain:

```
bottleneck = jalur dengan (permintaan / kapasitas) terbesar,
             bukan jalur dengan bandwidth terkecil.
```

SATA 0,60 GB/s lebih kecil dari DMI, tetapi hanya satu perangkat yang memakainya; DMI dipakai
semua periferal sekaligus.

## Latihan

1. Kalau NVMe dipasang di M2_2 dan hanya ada satu perangkat itu, apakah tetap terjadi antrean?
2. Kenapa menambah port USB tidak menambah total bandwidth?
3. Berapa lama menyalin 50 GB lewat LAN 2,5 GbE (0,31 GB/s), dan apa implikasinya untuk imaging?

<details>
<summary>Jawaban</summary>

1. Tidak signifikan. Satu NVMe butuh 7,88 GB/s dan DMI menyediakan 7,88 GB/s — pas, meski tanpa
   ruang untuk perangkat lain. Begitu SATA atau webcam aktif, antrean muncul.
2. Karena semua port USB di PCH berbagi uplink DMI yang sama. Menambah port menambah konektor,
   bukan kapasitas.
3. `50 ÷ 0,31 ≈ 161 s` (≈2,7 menit). Artinya imaging lewat jaringan jauh lebih lambat daripada
   copy lokal; multicast/imaging terjadwal lebih tepat daripada menambah lane.

</details>

→ Lanjut: [[03-igpu-ai]]
