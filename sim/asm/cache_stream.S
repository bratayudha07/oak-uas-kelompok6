# Sequential 64-word scan: every block is touched once (compulsory misses only).
# Build: python3 sim/gen_asm.py
.data
arr:
    .word 1, 2, 3, 4, 5, 6, 7, 8
    .word 9, 1, 2, 3, 4, 5, 6, 7
    .word 8, 9, 1, 2, 3, 4, 5, 6
    .word 7, 8, 9, 1, 2, 3, 4, 5
    .word 6, 7, 8, 9, 1, 2, 3, 4
    .word 5, 6, 7, 8, 9, 1, 2, 3
    .word 4, 5, 6, 7, 8, 9, 1, 2
    .word 3, 4, 5, 6, 7, 8, 9, 1
.text
main:
    la   t0, arr
    li   t1, 0            # index
    li   t2, 64           # count
    li   t3, 0            # sum
loop:
    lw   t4, 0(t0)
    add  t3, t3, t4
    addi t0, t0, 4
    addi t1, t1, 1
    blt  t1, t2, loop
    la   t5, result
    sw   t3, 0(t5)
    li   a7, 10
    ecall
.data
result: .word 0
