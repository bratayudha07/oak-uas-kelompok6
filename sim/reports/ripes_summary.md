# Ringkasan Ripes

| Program | Proc | Cache | Cycles | Retired | CPI | L1d hit rate |
|---|---|---|---|---|---|---|
| hazard_loaduse | RV32_5S | - | 17 | 10 | 1.7 | - |
| hazard_loaduse | RV32_5S_NO_FW | - | 28 | 10 | 2.8 | - |
| hazard_loaduse | RV32_5S_NO_HZ | - | 10 | 6 | 1.6667 | - |
| hazard_loaduse | RV32_5S_NO_FW_HZ | - | 10 | 6 | 1.6667 | - |
| hazard_loaduse | RV32_6S_DUAL | - | 18 | 10 | 1.8 | - |
| hazard_nopfix | RV32_5S | - | 17 | 11 | 1.5455 | - |
| hazard_nopfix | RV32_5S_NO_FW | - | 28 | 11 | 2.5455 | - |
| hazard_nopfix | RV32_5S_NO_HZ | - | 11 | 7 | 1.5714 | - |
| hazard_nopfix | RV32_5S_NO_FW_HZ | - | 11 | 7 | 1.5714 | - |
| ilp_dependent | RV32_5S | - | 15 | 9 | 1.6667 | - |
| ilp_independent | RV32_5S | - | 18 | 12 | 1.5 | - |
| ilp_dependent | RV32_6S_DUAL | - | 15 | 9 | 1.6667 | - |
| ilp_independent | RV32_6S_DUAL | - | 15 | 12 | 1.25 | - |
| cache_stream | RV32_5S | 32-entry 4-word direct-mapped | 526 | 330 | 1.5939 | 0.7385 |
| cache_stream | RV32_5S | 32-entry 4-word 2-way set associative | 526 | 330 | 1.5939 | 0.7385 |
| cache_stream | RV32_5S | 32-entry 4-word fully associative | 526 | 330 | 1.5939 | 0.7385 |
| cache_conflict | RV32_5S | 32-entry 4-word direct-mapped | 192 | 140 | 1.3714 | 0 |
| cache_conflict | RV32_5S | 32-entry 4-word 2-way set associative | 192 | 140 | 1.3714 | 0.7273 |
| cache_conflict | RV32_5S | 32-entry 4-word fully associative | 192 | 140 | 1.3714 | 0.7273 |
