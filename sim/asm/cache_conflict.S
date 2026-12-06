# Two 16-word arrays exactly 512 B apart, accessed alternately.
# In a 512 B direct-mapped cache both arrays map to the same set -> 100% miss.
# A 2-way or fully associative cache keeps both blocks -> all hits after warm-up.
# Build: python3 sim/gen_asm.py
.data
a:
    .word 1, 2, 3, 4, 5, 6, 7, 1
    .word 2, 3, 4, 5, 6, 7, 1, 2
    .zero 448            # pad a to 512 B so b lands in the same cache set
b:
    .word 2, 3, 4, 5, 6, 2, 3, 4
    .word 5, 6, 2, 3, 4, 5, 6, 2
.text
main:
    la   t0, a
    la   t1, b
    li   t2, 0            # index
    li   t3, 16           # count
    li   t4, 0            # sum
loop:
    lw   t5, 0(t0)
    lw   t6, 0(t1)
    add  t5, t5, t6
    add  t4, t4, t5
    addi t0, t0, 4
    addi t1, t1, 4
    addi t2, t2, 1
    blt  t2, t3, loop
    la   t5, result
    sw   t4, 0(t5)
    li   a7, 10
    ecall
.data
result: .word 0
