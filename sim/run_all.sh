#!/usr/bin/env bash
# Regenerate every Ripes measurement used by the report.
#   bash sim/run_all.sh
# Writes JSON + text reports to sim/reports/ and a flat summary CSV.
#
# Verified gotchas (ripes-bin 2.3.1):
#   * --src/--output need ABSOLUTE paths (the wrapper cd's to /usr/lib/ripes)
#   * --output does not create directories
#   * programs must end with `li a7,10; ecall`, otherwise the model spins
#   * any L1 cache simulation aborts at teardown (exit 134) AFTER the report
#     is written, so validate the report file, not the process exit code
#   * use --cache-preset, NOT --cache-config: the JSON "blocks"/"lines"/"ways"
#     fields behave non-monotonically (see AGENTS.md)
set -u
ulimit -c 0

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ASM="$ROOT/sim/asm"
OUT="$ROOT/sim/reports"
mkdir -p "$OUT"
CSV="$OUT/summary.csv"
echo "program,proc,cache,cycles,iret,cpi,ipc,l1d_acc,l1d_hits,l1d_misses,l1d_hitrate,l1i_hitrate" > "$CSV"

DM="32-entry 4-word direct-mapped"
W2="32-entry 4-word 2-way set associative"
FA="32-entry 4-word fully associative"

ripes_run() {   # $1=asm base, $2=proc, $3=cache preset or "-", $4=tag
    local src="$ASM/$1.S" proc="$2" cache="$3" tag="$4"
    local json="$OUT/$1.$tag.json" txt="$OUT/$1.$tag.txt"
    local args=(--mode cli --src "$src" -t asm --proc "$proc" --json --all
                --output "$json" --timeout 20000)
    [[ "$cache" != "-" ]] && args+=(--cache-preset "$cache")
    ripes "${args[@]}" >/dev/null 2>&1
    [[ -s "$json" ]] || { echo "FAILED: $1 $tag" >&2; return 1; }
    python3 - "$json" "$1" "$proc" "${cache:--}" >> "$CSV" <<'PY'
import json, sys
path, prog, proc, cache = sys.argv[1:5]
d = json.load(open(path))
c = d.get("cache statistics", {})
def num(v):
    if v == "" or v is None:
        return ""
    return round(v, 4) if isinstance(v, float) else v
print(",".join(str(x) for x in [
    prog, proc, cache,
    d.get("cycles", ""), d.get("# instructions retired", ""),
    num(d.get("CPI")), num(d.get("IPC")),
    num(c.get("L1d accesses")), num(c.get("L1d hits")), num(c.get("L1d misses")),
    num(c.get("L1d hit rate")), num(c.get("L1i hit rate")),
]))
PY
    # readable text report (pipeline grid, registers) for the evidence folder
    local targs=(--mode cli --src "$src" -t asm --proc "$proc" --all --timeout 20000)
    [[ "$cache" != "-" ]] && targs+=(--cache-preset "$cache")
    ripes "${targs[@]}" > "$txt" 2>/dev/null
    printf '%-22s %-16s %s\n' "$1" "$proc" "${cache:--}"
}

for p in RV32_5S RV32_5S_NO_FW RV32_5S_NO_HZ RV32_5S_NO_FW_HZ RV32_6S_DUAL; do
    ripes_run hazard_loaduse "$p" - "$p"
done
for p in RV32_5S RV32_5S_NO_FW RV32_5S_NO_HZ RV32_5S_NO_FW_HZ; do
    ripes_run hazard_nopfix "$p" - "$p"
done
for p in RV32_5S RV32_6S_DUAL; do
    ripes_run ilp_dependent "$p" - "$p"
    ripes_run ilp_independent "$p" - "$p"
done
for prog in cache_stream cache_conflict; do
    ripes_run "$prog" RV32_5S "$DM" dm
    ripes_run "$prog" RV32_5S "$W2" 2way
    ripes_run "$prog" RV32_5S "$FA" fa
done

echo
column -s, -t "$CSV"
