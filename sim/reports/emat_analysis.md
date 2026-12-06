# EMAT dengan page fault (service 100 us, NVMe)

EMAT = (1-p)*AMAT + p*service

| Trace | Frames | Algo | p (fault rate) | AMAT (ns) | EMAT (ns) |
|---|---|---|---|---|---|
| hotcold | 4 | FIFO | 0.70 | 1.28 | 70,000 |
| hotcold | 4 | LRU | 0.40 | 1.28 | 40,001 |
| belady | 4 | FIFO | 0.83 | 1.28 | 83,334 |
| belady | 4 | LRU | 0.67 | 1.28 | 66,667 |
