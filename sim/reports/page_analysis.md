# Page replacement (page size 4 KiB)

## hotcold (hot set 1-3 + stream) (n=20)

| # | page | FIFO | LRU |
|---|---|---|---|
| 1 | 1 | FAULT | FAULT |
| 2 | 2 | FAULT | FAULT |
| 3 | 3 | FAULT | FAULT |
| 4 | 4 | FAULT | FAULT |
| 5 | 1 | hit | hit |
| 6 | 2 | hit | hit |
| 7 | 3 | hit | hit |
| 8 | 5 | FAULT | FAULT |
| 9 | 1 | FAULT | hit |
| 10 | 2 | FAULT | hit |
| 11 | 3 | FAULT | hit |
| 12 | 6 | FAULT | FAULT |
| 13 | 1 | hit | hit |
| 14 | 2 | hit | hit |
| 15 | 3 | hit | hit |
| 16 | 7 | FAULT | FAULT |
| 17 | 1 | FAULT | hit |
| 18 | 2 | FAULT | hit |
| 19 | 3 | FAULT | hit |
| 20 | 8 | FAULT | FAULT |

4 frames: FIFO 14 faults, LRU 8 faults (LRU saves 6).

## belady anomaly (n=12)

| # | page | FIFO | LRU |
|---|---|---|---|
| 1 | 1 | FAULT | FAULT |
| 2 | 2 | FAULT | FAULT |
| 3 | 3 | FAULT | FAULT |
| 4 | 4 | FAULT | FAULT |
| 5 | 1 | FAULT | FAULT |
| 6 | 2 | FAULT | FAULT |
| 7 | 5 | FAULT | FAULT |
| 8 | 1 | hit | hit |
| 9 | 2 | hit | hit |
| 10 | 3 | FAULT | FAULT |
| 11 | 4 | FAULT | FAULT |
| 12 | 5 | hit | FAULT |

3 frames: FIFO 9 faults, LRU 10 faults (LRU saves -1).

4 frames: FIFO 10 faults, LRU 8 faults (LRU saves 2).

## sequential scan (n=12)

| # | page | FIFO | LRU |
|---|---|---|---|
| 1 | 2 | FAULT | FAULT |
| 2 | 4 | FAULT | FAULT |
| 3 | 6 | FAULT | FAULT |
| 4 | 8 | FAULT | FAULT |
| 5 | 10 | FAULT | FAULT |
| 6 | 12 | FAULT | FAULT |
| 7 | 14 | FAULT | FAULT |
| 8 | 16 | FAULT | FAULT |
| 9 | 18 | FAULT | FAULT |
| 10 | 20 | FAULT | FAULT |
| 11 | 22 | FAULT | FAULT |
| 12 | 24 | FAULT | FAULT |

4 frames: FIFO 12 faults, LRU 12 faults (LRU saves 0).

