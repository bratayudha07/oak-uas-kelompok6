# Six chained ALU ops: no instruction-level parallelism.
# Build: python3 sim/gen_asm.py

.text
main:
    li   t0, 3
    add  t0, t0, t0
    add  t0, t0, t0
    add  t0, t0, t0
    add  t0, t0, t0
    add  t0, t0, t0
    add  t0, t0, t0
    li   a7, 10
    ecall
