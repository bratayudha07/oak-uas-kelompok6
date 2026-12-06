# Same sequence, software fix: one NOP inserted after each load.
# Build: python3 sim/gen_asm.py

.data
arr: .word 11, 22, 33, 44
.text
main:
    la   t0, arr
    lw   t1, 0(t0)
    lw   t2, 4(t0)
    nop                   # manual stall: removes the load-use hazard
    add  t3, t1, t2
    sub  t4, t3, t1
    addi t5, t4, 5
    sw   t5, 8(t0)
    li   a7, 10
    ecall
