#!/usr/bin/env python3
"""Generate the Ripes assembly programs used in the OAK report.

Deterministic: re-running overwrites sim/asm/*.S with identical content.
Arrays are emitted as explicit .word lists because the Ripes assembler
supports .zero but not .space, and its .align directive is unreliable
(verified: .align 9 does not align to 512 B).
"""
from pathlib import Path

ASM = Path(__file__).resolve().parent / "asm"
ASM.mkdir(parents=True, exist_ok=True)

WORDS_PER_BLOCK = 4          # 16 B cache block used in the experiments
CONFLICT_GAP_WORDS = 128     # 512 B gap -> same set in a 512 B direct-mapped cache


def emit(name: str, text: str) -> None:
    (ASM / name).write_text(text)
    print("wrote", ASM / name)


def header(comment: str) -> str:
    return f"# {comment}\n# Build: python3 sim/gen_asm.py\n"


# ---------------------------------------------------------------- hazard -----
emit("hazard_loaduse.S", header("Load-use hazard: lw result consumed by the next ALU op.") + """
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
""")

emit("hazard_nopfix.S", header("Same sequence, software fix: one NOP inserted after each load.") + """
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
""")

# ------------------------------------------------------------------ ILP -----
emit("ilp_dependent.S", header("Six chained ALU ops: no instruction-level parallelism.") + """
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
""")

emit("ilp_independent.S", header("Six independent ALU ops: enough ILP for a dual-issue core.") + """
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
""")

# ---------------------------------------------------------------- memory -----
stream = [
    "# Sequential 64-word scan: every block is touched once (compulsory misses only).",
    "# Build: python3 sim/gen_asm.py",
    ".data",
    "arr:",
]
for i in range(0, 64, 8):
    stream.append("    .word " + ", ".join(str((j % 9) + 1) for j in range(i, i + 8)))
stream += [
    ".text",
    "main:",
    "    la   t0, arr",
    "    li   t1, 0            # index",
    "    li   t2, 64           # count",
    "    li   t3, 0            # sum",
    "loop:",
    "    lw   t4, 0(t0)",
    "    add  t3, t3, t4",
    "    addi t0, t0, 4",
    "    addi t1, t1, 1",
    "    blt  t1, t2, loop",
    "    la   t5, result",
    "    sw   t3, 0(t5)",
    "    li   a7, 10",
    "    ecall",
    ".data",
    "result: .word 0",
    "",
]
emit("cache_stream.S", "\n".join(stream))

conflict = [
    "# Two 16-word arrays exactly 512 B apart, accessed alternately.",
    "# In a 512 B direct-mapped cache both arrays map to the same set -> 100% miss.",
    "# A 2-way or fully associative cache keeps both blocks -> all hits after warm-up.",
    "# Build: python3 sim/gen_asm.py",
    ".data",
    "a:",
]
for i in range(0, 16, 8):
    conflict.append("    .word " + ", ".join(str((j % 7) + 1) for j in range(i, i + 8)))
conflict.append("    .zero 448            # pad a to 512 B so b lands in the same cache set")
conflict.append("b:")
for i in range(0, 16, 8):
    conflict.append("    .word " + ", ".join(str((j % 5) + 2) for j in range(i, i + 8)))
conflict += [
    ".text",
    "main:",
    "    la   t0, a",
    "    la   t1, b",
    "    li   t2, 0            # index",
    "    li   t3, 16           # count",
    "    li   t4, 0            # sum",
    "loop:",
    "    lw   t5, 0(t0)",
    "    lw   t6, 0(t1)",
    "    add  t5, t5, t6",
    "    add  t4, t4, t5",
    "    addi t0, t0, 4",
    "    addi t1, t1, 4",
    "    addi t2, t2, 1",
    "    blt  t2, t3, loop",
    "    la   t5, result",
    "    sw   t4, 0(t5)",
    "    li   a7, 10",
    "    ecall",
    ".data",
    "result: .word 0",
    "",
]
emit("cache_conflict.S", "\n".join(conflict))
