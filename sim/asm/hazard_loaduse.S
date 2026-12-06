# Load-use hazard: lw result consumed by the next ALU op.
# Build: python3 sim/gen_asm.py

.data
arr: .word 11, 22, 33, 44
.text
main:
    la   t0, arr
    lw   t1, 0(t0)        # load a[0]
    lw   t2, 4(t0)        # load a[1]
    add  t3, t1, t2       # RAW on t2: load-use hazard
    sub  t4, t3, t1       # EX->EX forwarding
    addi t5, t4, 5
    sw   t5, 8(t0)        # keep result observable
    li   a7, 10
    ecall
