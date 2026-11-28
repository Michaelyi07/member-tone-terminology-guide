# Verification Log — #2668 用词与格式规范（S4-BRAND-003）

All commands were run for real on this machine; outputs below are raw.
Environment: Windows (bash), Python 3.x, docx pipeline = docx-formal-report
(md build → layout precheck → output QA). Date: 2026-11-28.

## 1. Per-gate verification (verify_gates.py)

```
$ python verify_gates.py
[PASS] G1 glossary>=40 & four fields each
       entries=43; schema=['标准写法', '释义', '禁用写法', '示例句']
[PASS] G2 prohibited>=30 & replacement+risk label each
       terms=34; bad_labels=[]
[PASS] G3 five categories with correct+incorrect examples
       categories=['数字', '日期', '时间', '金额', '标点'] each_ok=[True, True, True, True, True]
[PASS] G4 button limit==6 & title limit==20 (exact ints stated)
       chapter states 6 and 20 verbatim
[PASS] G5 no client name / internal identifiers
       hits=[]
[PASS] G6 banned terms zero hits in chapter prose
       leaks=[]
[PASS] G7 sample buttons<=6 & titles<=20 NFC code points
       buttons=6 titles=3 over_b=[] over_t=[]
[PASS] G8 docx contains six mandated sections
       missing=[]
ALL GATES: PASS
```

Gate notes:
- G6 scope: the banned-term strings legitimately appear inside the two
  tables (the glossary's prohibited-form column and the prohibited-terms
  table ARE the deliverable); the gate scans prose paragraphs only.
- G2 risk labels use the order's own categories: 夸大类 / 承诺收益类 /
  歧视与冒犯类 / 内部黑话类 / 英文缩写滥用类（counts 10/10/6/5/3 = 34）.
- Glossary has 43 entries (committed 42 in the proposal; ≥40 required).

## 2. Word build pipeline (md → docx)

```
$ python <skill>/md_content_gate.py docs/terms-and-formatting.md --strip
→ 8 semantic flags, all inside the glossary/prohibited-term tables
  (the banned words are the table's own content — documented exception
  for a compliance word-list document; tables verified intact after strip)

$ python <skill>/build_docx_md.py docs/terms-and-formatting.md \
    -o docs/terms-and-formatting.docx --date "2026年11月28日"
OK -> docs/terms-and-formatting.docx

$ python <skill>/docx_precheck.py docs/terms-and-formatting.docx
  pBdr: 0 / fonts cleared / media: []
结果: 全部清零，可交付

$ python <skill>/docx_output_qa.py docs/terms-and-formatting.docx
[1] 真实表格 <w:tbl> 数量: 3
[2] 文本层残留 markdown 标记: 无
[3] 声明性文字/版本说明残留: 无
[4] !! 绝对化措辞: ['零风险', '稳赚']        ← inside the prohibited-terms
[5] emoji: 无                                  table itself, by design
[5b] 装饰符号: 无
[6] 易混字码位抽查: 无
```

The only remaining QA flag [4] is the prohibited-terms table content
(a compliance list must contain the banned words to define them); the same
exception was recorded for the md content gate.

## 3. Content-source discipline

- Ad-law citations verified verbatim against official sources (statute text
  + SAMR 2023 enforcement guide) during a dedicated knowledge-extraction
  round; the word table's replacements and risk rationale follow that card.
- Amount format follows the order text verbatim (「元」 + two decimals;
  internal cents never shown); date format follows the order text verbatim
  (YYYY 年 M 月 D 日) — the earlier ISO-format example in our proposal is
  superseded by the order original.
- All example data fictional (dates/prices/names are demo values); the
  platform name is the order-designated placeholder 「会员空间平台」.
