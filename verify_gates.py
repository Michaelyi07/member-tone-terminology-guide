# -*- coding: utf-8 -*-
"""verify_gates.py — per-gate verification for #2668 deliverable (all fictional).

G1 glossary>=40 and four fields each
G2 prohibited>=30, replacement+risk label each, label in allowed set
G3 five format categories, each with a correct and an incorrect example
G4 button limit == 6 and title limit == 20 stated as exact integers
G5 no client name / no internal identifiers anywhere
G6 banned terms: zero hits in chapter prose (table rows excluded — the
   glossary's prohibited-form column and the prohibited-terms table list
   them by design)
G7 sample buttons <= 6 and sample titles <= 20 (NFC code points)
G8 docx exists and contains the mandated section headings
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
CHAPTER = ROOT / "docs" / "terms-and-formatting.md"
QUICKREF = ROOT / "docs" / "quick-reference.md"
GLOSSARY = ROOT / "tables" / "glossary.csv"
PROHIBITED = ROOT / "tables" / "prohibited-terms.csv"
DOCX = ROOT / "docs" / "terms-and-formatting.docx"

ALLOWED_LABELS = {"夸大类", "承诺收益类", "歧视与冒犯类", "内部黑话类", "英文缩写滥用类"}
# G5 scans content for client names and internal identifiers. The default
# patterns below are generic only — add the client's real name to
# tables/client-words.txt (one word per line) before publishing real-brand
# copy, so no client-specific string is hard-coded in this repository.
CLIENT_WORDS_FILE = ROOT / "tables" / "client-words.txt"
GENERIC_SCAN = re.compile(
    r"internal[-_ ]only|internal[-_ ]use|C:\\\\Users\\\\[A-Za-z]+|"
    r"sk-[A-Za-z0-9]{10,}|FIXME[-_ ]client",
    re.I,
)

results: list[tuple[str, bool, str]] = []


def gate(name: str, ok: bool, detail: str) -> None:
    results.append((name, ok, detail))


def rows_of(p: Path) -> list[list[str]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.reader(f) if any(c.strip() for c in r)]


text = CHAPTER.read_text(encoding="utf-8")
quick = QUICKREF.read_text(encoding="utf-8")
all_md = text + "\n" + quick

# G1 glossary
g = rows_of(GLOSSARY)
header, data = g[0], g[1:]
g_ok = len(data) >= 40 and all(len(r) == 4 and all(c.strip() for c in r) for r in data)
gate("G1 glossary>=40 & four fields each", g_ok,
     f"entries={len(data)}; schema={header}")

# G2 prohibited terms
p = rows_of(PROHIBITED)
pdata = p[1:]
labels_bad = [r[0] for r in pdata if len(r) < 3 or r[1].strip() not in ALLOWED_LABELS
              or not r[2].strip()]
gate("G2 prohibited>=30 & replacement+risk label each",
     len(pdata) >= 30 and not labels_bad,
     f"terms={len(pdata)}; bad_labels={labels_bad}")

# G3 five format categories with correct/incorrect examples
cats = ["数字", "日期", "时间", "金额", "标点"]
sec4 = text.split("## 四、", 1)[1].split("## 五、", 1)[0]
cat_ok = []
for c in cats:
    m = re.search(rf"\*\*{c}\*\*：(.*?)(?=\n\n\*\*|\Z)", sec4, re.S)
    block = m.group(1) if m else ""
    cat_ok.append(bool(re.search(r"正例", block)) and bool(re.search(r"反例", block)))
gate("G3 five categories with correct+incorrect examples", all(cat_ok) and len(cat_ok) == 5,
     f"categories={cats} each_ok={cat_ok}")

# G4 exact integer limits
g4 = bool(re.search(r"不超过 \*\*6\*\* 个汉字", text)) and \
     bool(re.search(r"不超过 \*\*20\*\* 个字", text))
gate("G4 button limit==6 & title limit==20 (exact ints stated)", g4,
     "chapter states 6 and 20 verbatim")

# G5 no client name / internal identifiers
content = all_md + GLOSSARY.read_text(encoding="utf-8-sig") + \
          PROHIBITED.read_text(encoding="utf-8-sig")
hits = GENERIC_SCAN.findall(content)
if CLIENT_WORDS_FILE.exists():
    for line in CLIENT_WORDS_FILE.read_text(encoding="utf-8").splitlines():
        w = line.strip()
        if w and w in content:
            hits.append(w)
gate("G5 no client name / internal identifiers", not hits, f"hits={hits[:5]}")

# G6 banned terms zero hits in prose (exclude table lines and CSVs)
prose = "\n".join(
    ln for ln in all_md.splitlines()
    if not ln.strip().startswith("|") and not ln.strip().startswith(">")
)
banned = [r[0] for r in pdata]
leak = []
for w in banned:
    w_core = w.split("（")[0].strip()
    if w_core and w_core in prose:
        leak.append(w)
gate("G6 banned terms zero hits in chapter prose", not leak, f"leaks={leak}")

# G7 sample buttons/titles within NFC code-point caps
btn = re.findall(r"按钮示例（均 ≤6 码点）：(.+?)。", text)
ttl = re.findall(r"标题示例（均 ≤20 码点）：(.+?)。", text)
btns = [s.strip() for s in btn[0].split("、")] if btn else []
ttls = [s.strip() for s in ttl[0].split("、")] if ttl else []
over_b = [s for s in btns if len(unicodedata.normalize("NFC", s)) > 6]
over_t = [s for s in ttls if len(unicodedata.normalize("NFC", s)) > 20]
gate("G7 sample buttons<=6 & titles<=20 NFC code points",
     len(btns) >= 5 and len(ttls) >= 3 and not over_b and not over_t,
     f"buttons={len(btns)} titles={len(ttls)} over_b={over_b} over_t={over_t}")

# G8 docx exists with mandated headings
if DOCX.exists():
    with zipfile.ZipFile(DOCX) as z:
        dx = z.read("word/document.xml").decode("utf-8", "replace")
    need = ["称谓", "术语表", "禁用词与慎用词", "数字、日期、时间与金额写法", "标点与混排", "长度上限"]
    missing = [h for h in need if h not in dx]
    gate("G8 docx contains six mandated sections", not missing,
         f"missing={missing}")
else:
    gate("G8 docx contains six mandated sections", False, "docx not built yet")

print("=" * 60)
ok_all = True
for name, ok, detail in results:
    mark = "PASS" if ok else "FAIL"
    ok_all = ok_all and ok
    print(f"[{mark}] {name}\n       {detail}")
print("=" * 60)
print("ALL GATES:", "PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
