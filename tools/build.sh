#!/usr/bin/env bash
# 사용: tools/build.sh <라운드 폴더> [쪽번호...]
#   예) tools/build.sh j15        → 전 쪽 렌더링 점검 + PDF 합본(barsa-j15-review.pdf)
#       tools/build.sh j15 03 04  → 해당 쪽만 렌더링 점검(PDF 만들지 않음)
# 렌더링 점검 결과: "bad" 목록이 비어 있어야 한다. 표지 배경 글자(ghost)와
# 확대 피치 SVG의 rect가 잡히는 것은 의도한 잘림이라 무시해도 된다.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="${1:?라운드 폴더를 주세요 (예: j15)}"; shift || true
OUT="out/$DIR"
PAGES="$DIR" OUT="$OUT" node tools/render.js "$@"
if [ "$#" -eq 0 ]; then
  PAGES="$DIR" OUT="$OUT" node tools/pdf.js >/dev/null
  NAME="barsa-${DIR}-review.pdf"
  [ "$DIR" = pages ] && NAME="barsa-j13-review.pdf"
  python3 - "$OUT" "$NAME" <<'EOF'
import glob, sys, pypdf
o, n = sys.argv[1], sys.argv[2]
w = pypdf.PdfWriter()
for f in sorted(glob.glob(f'{o}/page-*.pdf')):
    w.append(f)
w.write(n)
print(n, len(w.pages), '쪽')
EOF
  python3 - "$OUT" <<'EOF'
import glob, sys
from PIL import Image
ims = [Image.open(f) for f in sorted(glob.glob(f'{sys.argv[1]}/[0-9][0-9].png'))]
w, h = ims[0].size; cols = 5
rows = (len(ims) + cols - 1) // cols
m = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims):
    m.paste(im, ((i % cols) * w, (i // cols) * h))
m.save(f'{sys.argv[1]}/sheet.png'); print('미리보기', f'{sys.argv[1]}/sheet.png')
EOF
fi
