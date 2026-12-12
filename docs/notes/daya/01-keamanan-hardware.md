---
title: Keamanan Hardware
tags:
  - oak
  - daya
  - keamanan
aliases:
  - Keamanan Hardware
  - TPM dan Secure Boot
bab: 5
---

# 5.1–5.3 · Permukaan serangan tingkat arsitektur

[[00-peta-laporan|← Peta laporan]] · Bab 5 · Keamanan & daya

## Kenapa PC lab jadi target menarik

Banyak pengguna bergantian, BIOS jarang diperbarui, dan port USB bebas dicabut-pasang. Tiga kelas
serangan yang relevan dengan **arsitektur** (bukan sekadar software):

| Kelas | Contoh | Yang dieksploitasi | Mitigasi |
|---|---|---|---|
| Side-channel cache | Spectre, Meltdown, MDS | eksekusi spekulatif meninggalkan jejak di cache | KPTI, IBRS/eIBRS, constant-time code, isolasi proses |
| Rantai boot | bootkit, USB live OS | bootloader bisa diganti sebelum OS | Secure Boot (verifikasi tiap tahap) |
| Penyimpanan kunci | pencurian disk | kunci tidak terikat perangkat | TPM 2.0 + enkripsi disk |

## Side-channel: sambungan ke eksperimen Bab 3

Ini bagian yang membuat laporan terasa koheren: **conflict miss yang kita ukur di [[02-cache-asosiativitas]]
adalah mekanisme dasar side-channel cache.**

Penyerang tidak membaca isi cache; ia mengukur **waktu akses** ke set tertentu. Kalau korban
mengakses alamat yang memetakan ke set yang sama, penyerang melihat waktu yang berbeda. Pada
direct-mapped, tabrakan set mudah dipaksa — itulah dasar serangan *Prime+Probe*.

| Di Bab 3 (kinerja) | Di Bab 5 (keamanan) |
|---|---|
| dua array 512 B terpisah → set sama | penyerang dan korban berbagi set |
| akibatnya 0 % hit | akibatnya waktu akses bocor |
| solusi: padding / asosiativitas | solusi: isolasi, KPTI, constant-time |

> [!important] Kalimat penghubung yang kuat
> "Pemetaan cache yang kami uji di Bab 3 bukan hanya soal performa. Pola yang sama dipakai untuk
> membocorkan data antar-proses; karena itu mitigasi Spectre bekerja dengan mengisolasi ruang
> alamat dan menghapus cache di titik pergantian konteks."

## Kontrol platform: apa yang tersedia

| Kontrol | i5-12400 + B660 | 5600G + B550 | Risiko bila mati |
|---|---|---|---|
| TPM 2.0 | Intel PTT (fTPM firmware) | AMD fTPM (AGESA) | kunci disk tidak terikat platform, *measured boot* hilang |
| Secure Boot | UEFI + key Microsoft/OEM | UEFI + key Microsoft/OEM | bootkit, USB live OS tanpa otorisasi |
| Enkripsi memori | tidak ada pada SKU non-vPro | tidak ada | cold-boot / DMA membaca DRAM |
| IOMMU | VT-d (harus diaktifkan) | AMD-Vi (harus diaktifkan) | DMA attack dari PCIe/USB4 |

Keduanya memakai **fTPM**, bukan chip TPM diskrit. fTPM bergantung pada integritas firmware dan
punya serangan *fault injection* yang terdokumentasi. Untuk workstation data sensitif, TPM diskrit
lebih tepat; untuk PC lab, fTPM + Secure Boot + password BIOS sudah menaikkan biaya serangan secara
signifikan.

> [!warning] Yang sering lupa diaktifkan
> IOMMU/VT-d dan Secure Boot biasanya **ada** tetapi nonaktif di BIOS pabrik. Audit BIOS harus
> memeriksa status, bukan hanya spesifikasi. Ini bagian yang masuk tabel audit di laporan.

## Biaya performa mitigasi (5.3)

Mitigasi tidak gratis:

| Mitigasi | Dampak performa | Kapan terasa |
|---|---|---|
| KPTI | beberapa % pada syscall-heavy | kompilasi, kontainer, database |
| IBRS / retpoline | **5–15 %** | beban dengan banyak indirect call |
| Enhanced IBRS | lebih kecil | CPU generasi baru |

Implikasi untuk audit daya: pisahkan "daya untuk kerja" dan "daya untuk mitigasi". PC lab yang
menjalankan banyak kontainer akan lebih boros secara absolut meski TDP-nya sama, karena mitigasi
menambah instruksi per pekerjaan.

## Rekomendasi untuk image lab

| Prioritas | Tindakan |
|---|---|
| 1 | Aktifkan TPM 2.0 (PTT/fTPM) + Secure Boot + password BIOS |
| 2 | Aktifkan IOMMU/VT-d atau AMD-Vi |
| 3 | Enkripsi disk dengan kunci terikat TPM untuk perangkat portabel |
| 4 | Batasi boot dari USB pada BIOS; gunakan allow-list |
| 5 | Perbarui microcode/BIOS berkala; catat versi di image |

## Latihan

1. Kenapa fTPM dianggap lebih lemah daripada TPM diskrit?
2. Bagaimana conflict miss yang diukur di Bab 3 bisa menjadi side-channel?
3. Kalau mitigasi memakan 10 % performa, apakah berarti PC lab butuh CPU 10 % lebih cepat?

<details>
<summary>Jawaban</summary>

1. Karena kunci dan pengukuran disimpan di firmware yang berjalan di CPU yang sama; serangan fault
   injection atau bug firmware dapat membocorkan/memalsukan status. TPM diskrit punya batas
   perangkat keras terpisah.
2. Dengan memaksa korban dan penyerang memakai set cache yang sama, waktu akses menjadi sinyal
   tentang alamat yang diakses korban. Pola akses = informasi.
3. Tidak selalu. Yang turun adalah throughput pada beban tertentu (syscall-heavy). Untuk beban
   office/browser, dampaknya kecil; untuk kompilasi berat, terasa.

</details>

→ Lanjut: [[02-perf-per-watt]]
