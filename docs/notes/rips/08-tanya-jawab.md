---
title: Tanya Jawab
tags:
  - oak
  - ripes
  - sidang
aliases:
  - Tanya Jawab Ripes
  - Latihan Sidang
---

# 08 · Tanya jawab + kesalahan umum

[[00-peta-bacaan|← Peta bacaan]]

> [!tip] Cara memakai halaman ini
> Tutup semua jawaban (callout abu-abu bisa diklik). Jawab dulu dengan kata-katamu sendiri,
> baru buka. Kalau jawabanmu menyebut angka, angka itu harus sama dengan laporan.

## Pertanyaan sidang

> [!question]- 1. Dari mana angka 17 siklus?
> 14 siklus ideal + 1 stall load-use + 2 stall `ecall`. Idealnya `n + k − 1 = 10 + 4 = 14`.
> Rinciannya ada di [[05-membaca-grid-pipeline]].

> [!question]- 2. Kenapa 14 disebut "ideal"?
> Karena itu waktu yang dibutuhkan 10 instruksi bila pipeline tidak pernah berhenti: 4 siklus
> untuk mengisi pipeline, lalu satu instruksi selesai tiap siklus. Lihat
> [[02-pipeline-5-tahap]].

> [!question]- 3. Kenapa load-use hanya butuh satu siklus stall, bukan tiga?
> Karena forwarding memperpendek jalur: data `lw` tersedia di akhir MEM, dan dengan forwarding
> bisa langsung masuk EX siklus berikutnya. Yang tidak bisa ditutup hanya selisih satu siklus
> antara "akhir MEM" dan "awal EX".

> [!question]- 4. Kenapa `sub` juga punya `-` padahal bukan penyebabnya?
> Hazard unit membekukan PC dan IF/ID selama stall. Semua instruksi di belakang ikut mundur satu
> siklus. `sub` hanya korban antrean; dependensinya ke `add` sudah ditangani forwarding.

> [!question]- 5. Kenapa `ecall` butuh dua siklus?
> `ecall` dianggap bergantung pada **seluruh** register, karena syscall bisa membaca register apa
> pun. Hazard unit menahannya sampai tidak ada penulisan yang tertunda di MEM/WB. Di program ini
> `addi x17` (penulis `a7`) sedang di MEM lalu WB → tepat dua siklus.

> [!question]- 6. Kenapa tanpa hazard unit jadi 10 siklus? Berarti lebih efisien?
> Bukan. Programnya berhenti di siklus 10 dengan hanya 6 dari 10 instruksi selesai, karena
> `ecall` mengeksekusi `a7 = 0` (syscall tidak dikenal). Lebih cepat karena **tidak
> menyelesaikan pekerjaan**, bukan karena lebih efisien.

> [!question]- 7. Dari mana nilai `0x1000000f`?
> `lw` menghitung alamat `a[1] = 0x10000004` di ALU. Tanpa interlock, forwarding meneruskan
> hasil ALU itu (alamat), bukan data hasil load. `11 + 0x10000004 = 0x1000000f`. Penjelasan
> lengkap: [[06-kegagalan-senyap]].

> [!question]- 8. Ini kan RISC-V, bukan Intel Core i5. Apa relevansinya?
> Yang dibuktikan adalah **mekanisme**: hazard, stall, forwarding, interlock. Mekanisme itu ada
> di semua CPU modern, termasuk x86; yang berbeda hanya cara menyembunyikannya (out-of-order).
> Angka siklus Ripes tidak dipakai untuk menyimpulkan performa i5-12400.

> [!question]- 9. Kenapa `RV32_6S_DUAL` malah 18 siklus, lebih lambat dari 17?
> Pipeline 6 tahap punya satu tahap tambahan, sehingga `n + k − 1 = 15` untuk 10 instruksi.
> Ditambah rantai dependen yang tidak bisa di-*dual-issue*, hasilnya 18. Dual-issue baru
> menguntungkan pada kode independen (18 → 15 siklus).

> [!question]- 10. Apakah menyisipkan NOP memperbaiki?
> Tidak. Siklusnya tetap 17; yang bertambah hanya jumlah instruksi (10 → 11), sehingga CPI
> terlihat turun ke 1,55. NOP mengisi slot stall, bukan menghapusnya.

> [!question]- 11. Kalau cache-nya miss, apakah siklus di Ripes bertambah?
> Tidak. Ripes tidak membebankan latensi cache ke pipeline: program yang sama tetap 526/192
> siklus di semua asosiativitas. Karena itu hit rate dipakai untuk menghitung AMAT secara
> terpisah, bukan untuk menjelaskan siklus.

> [!question]- 12. Kalau programnya lain, apakah kesimpulannya berubah?
> Kesimpulan **mekanisme** tidak: hazard unit tetap wajib. Yang berubah hanya angkanya. Contoh:
> kode tanpa load-use tidak punya stall 1 siklus, dan `ecall` yang jauh dari `li a7` bisa tanpa
> stall. Yang penting adalah dekomposisi siklusnya, bukan angka 17 itu sendiri.

## Enam kesalahan yang paling sering muncul

> [!warning] 1. "17 kolom siklus itu register x0–x17"
> Tidak. Kolom adalah **siklus clock** (0–16), register adalah **penyimpan** (x0–x31). Kebetulan
> angkanya mirip karena programnya memakai `x17` sebagai `a7`.

> [!warning] 2. "Tanpa hazard unit lebih cepat, jadi lebih baik"
> 10 siklus itu bukan penyelesaian: 6 instruksi saja, dan hasilnya salah. Bandingkan selalu
> siklus **bersama** jumlah instruksi retire dan nilai register.

> [!warning] 3. "Forwarding dan hazard unit itu hal yang sama"
> Bukan. Forwarding = **kabel** yang mempercepat. Hazard unit = **detektor** yang memutuskan
> kapan harus menahan. Kombinasi keduanya yang membuat 17 siklus dan benar.

> [!warning] 4. "NOP mempercepat karena menghilangkan hazard"
> NOP tidak menghilangkan hazard; ia hanya mengisi siklus tunggu. Waktunya tetap.

> [!warning] 5. "CPI lebih kecil berarti lebih cepat"
> CPI = siklus ÷ instruksi. Kalau instruksinya bertambah (NOP) atau programnya berhenti lebih
> awal (`NO_HZ`), CPI bisa terlihat bagus tanpa ada percepatan.

> [!warning] 6. "Ripes membuktikan performa i5-12400"
> Ripes memodelkan mikroarsitektur in-order RISC-V. Ia membuktikan mekanisme, bukan performa
> SKU x86. Angka vendor (Intel ARK, AMD) dipakai terpisah untuk spesifikasi.

## Naskah 30 detik

> "Kami memakai satu program load-use dan menjalankannya di empat model. Dengan forwarding dan
> hazard unit: 17 siklus, hasil benar — 14 ideal, 1 stall load-use, 2 stall ecall. Tanpa
> forwarding: 28 siklus, masih benar, karena hazard unit menunggu sampai register file ditulis.
> Tanpa hazard unit: 10 siklus tetapi `x28` menjadi `0x1000000f` dan `a7` terbaca 0 — gagal
> senyap, dan justru itu alasan hazard unit tidak boleh dihilangkan."

→ Lanjut: [[09-glosarium]]
