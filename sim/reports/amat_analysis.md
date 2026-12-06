# AMAT (ns; cycles at 4.4 GHz)

AMAT = L1 + m1*(L2 + m2*(L3 + m3*DRAM))

| CPU | Skenario | AMAT (ns) | AMAT (cycles @4.4 GHz) |
|---|---|---|---|
| i5-12400 (Golden Cove) | A. Office ringan (cache-friendly) | 1.28 | 6 |
| i5-12400 (Golden Cove) | B. Multitasking berat (working set > cache) | 3.88 | 17 |
| i5-12400 (Golden Cove) | C. Conflict-miss (pola uji Ripes, 1-way) | 6.17 | 27 |
| i5-12400 (Golden Cove) | D. Conflict-miss setelah 2-way | 2.38 | 10 |
| Ryzen 5 5600G (Zen 3) | A. Office ringan (cache-friendly) | 1.05 | 5 |
| Ryzen 5 5600G (Zen 3) | B. Multitasking berat (working set > cache) | 3.24 | 14 |
| Ryzen 5 5600G (Zen 3) | C. Conflict-miss (pola uji Ripes, 1-way) | 5.04 | 22 |
| Ryzen 5 5600G (Zen 3) | D. Conflict-miss setelah 2-way | 1.95 | 9 |
