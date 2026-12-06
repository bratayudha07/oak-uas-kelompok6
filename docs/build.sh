#!/usr/bin/env bash
# Build the deliverable PDFs from the HTML sources with headless Chromium.
#   bash docs/build.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHROME="${CHROME:-chromium}"

"$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
  --print-to-pdf="$ROOT/docs/Kelompok3_PC-Lab-Kampus_OAK2026.pdf" \
  "file://$ROOT/docs/laporan.html"
"$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
  --print-to-pdf="$ROOT/docs/salindia.pdf" \
  "file://$ROOT/docs/salindia.html"

pdfinfo "$ROOT/docs/Kelompok3_PC-Lab-Kampus_OAK2026.pdf" | grep -E "Pages|Page size"
pdfinfo "$ROOT/docs/salindia.pdf" | grep -E "Pages|Page size"
