# Six independent ALU ops: enough ILP for a dual-issue core.
# Build: python3 sim/gen_asm.py

.text
main:
    li   t0, 3
    addi t1, t0, 1
    addi t2, t0, 2
    addi t3, t0, 3
    addi t4, t0, 4
    addi t5, t0, 5
    addi t6, t0, 6
    add  a0, t1, t2
    add  a1, t3, t4
    add  a2, t5, t6
    li   a7, 10
    ecall
