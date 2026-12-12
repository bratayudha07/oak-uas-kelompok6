---
title: Anggaran Listrik Lab
tags:
  - oak
  - daya
  - biaya
aliases:
  - Anggaran Listrik
  - kWh per Tahun
bab: 5
---

# 5.5 · Anggaran daya dan panas 20 PC

[[00-peta-laporan|← Peta laporan]] · Bab 5 · Keamanan & daya

## Asumsi (sebut dulu, baru angka)

| Parameter | Nilai |
|---|---|
| Jumlah PC | 20 unit |
| Monitor | 25 W per unit |
| Pemakaian | 8 jam/hari |
| Hari efektif | 250 hari/tahun |
| Tarif listrik | Rp1.700/kWh |

## Tabel hasil

| Parameter | 20 PC i5-12400 | 20 PC 5600G | Selisih |
|---|---|---|---|
| Daya paket beban penuh (per unit) | 65 W | 76,5 W | +11,5 W |
| Daya sistem + monitor (per unit) | 90 W | 101,5 W | +11,5 W |
| Beban listrik lab | 1,80 kW | 2,03 kW | +0,23 kW |
| Energi per hari (8 jam) | 14,4 kWh | 16,2 kWh | +1,8 kWh |
| Energi per tahun (250 hari) | 3.600 kWh | 4.060 kWh | +460 kWh |
| Biaya per tahun (Rp1.700/kWh) | Rp6,12 juta | Rp6,90 juta | **+Rp0,78 juta** |
| Panas yang harus dibuang | 1.800 W | 2.030 W | +230 W |

## Verifikasi aritmetika (biar bisa dijawab satu per satu)

```
per unit      = 65 + 25 = 90 W
20 unit       = 90 × 20 = 1.800 W = 1,80 kW
per hari      = 1,80 kW × 8 h = 14,4 kWh
per tahun     = 14,4 × 250 = 3.600 kWh
biaya         = 3.600 × Rp1.700 = Rp6.120.000
selisih       = (4.060 − 3.600) × Rp1.700 = 460 × 1.700 = Rp782.000
per hari      = 14,4 × 1.700 = Rp24.480 ≈ Rp24.500
```

## Panas: 230 W itu seberapa?

```
230 W × 3,412 BTU/jam per W ≈ 785 BTU/jam
785 / 12.000 BTU/jam per ton ≈ 0,07 ton pendinginan
```

Kecil per ruangan, tetapi menentukan bila ruang lab **tidak ber-AC**: suhu bisa naik 1–2 °C pada
jam praktikum terpadat, dan itu memengaruhi kenyamanan serta throttling CPU.

> [!tip] Kalimat penutup yang seimbang
> "Selisih Rp782 ribu per tahun untuk 20 unit lebih besar daripada selisih harga kedua CPU di
> pasaran. Tetapi angka ini bergantung pada tarif dan jam pakai — ganti asumsinya, dan angkanya
> berubah, bukan kesimpulannya."

## Uji sensitivitas

| Perubahan asumsi | Energi/tahun (Intel) | Biaya/tahun |
|---|---|---|
| 250 hari (dasar) | 3.600 kWh | Rp6,12 juta |
| 300 hari | 4.320 kWh | Rp7,34 juta |
| 5 jam/hari, 250 hari | 2.250 kWh | Rp3,83 juta |
| Tarif Rp2.000/kWh, 250 hari | 3.600 kWh | Rp7,20 juta |

Untuk AMD, kalikan dengan rasio daya 101,5/90 = 1,128. Pada 250 hari: 4.060 kWh ≈ Rp6,90 juta.

## Apa yang **tidak** dihitung

| Komponen | Alasan tidak dimasukkan |
|---|---|
| AC | beban panas sudah dilaporkan terpisah (W dan BTU) |
| Monitor saat standby | di luar jam pakai, kecil |
| Charger/periferal | <5 W per unit |
| PSU efficiency (80+) | daya paket sudah di sisi DC; PSU menambah ~10–15 % di sisi AC |

Kalau penguji menanyakan PSU: sebutkan bahwa 90 W adalah daya DC komponen, sehingga di sisi AC
akan lebih tinggi tergantung efisiensi PSU. Struktur perhitungan tetap sama.

## Latihan

1. Berapa kWh/tahun kalau lab hanya memakai 15 PC, 6 jam/hari, 240 hari?
2. Berapa ton pendinginan untuk 20 PC AMD (2.030 W)?
3. Kalau tarif listrik naik 20 %, berapa selisih biaya tahunan antara kedua platform?

<details>
<summary>Jawaban</summary>

1. 15 × 90 W = 1,35 kW; × 6 h = 8,1 kWh/hari; × 240 = **1.944 kWh/tahun**.
2. 2.030 × 3,412 = 6.927 BTU/jam; ÷ 12.000 ≈ **0,58 ton** (hampir 0,6 ton).
3. Selisih energi tetap 460 kWh; 460 × (1.700 × 1,2) = 460 × 2.040 = **Rp938.400**.

</details>

→ Lanjut: [[05-ringkasan-angka]]
