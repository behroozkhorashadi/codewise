# toc_refresh.py in.docx rendered.pdf out.docx  -> rewrites static TOC page numbers from the render
import re
import sys

import docx
from docx.oxml.ns import qn
from pypdf import PdfReader

d = docx.Document(sys.argv[1])
pdf = PdfReader(sys.argv[2])
key = lambda s: re.sub(r'[\s ]+', '', s).lower()
pages = []
for pg in pdf.pages:
    ls = [l.strip() for l in pg.extract_text().splitlines() if l.strip()]
    lab = ls[0] if ls and ls[0].isdigit() else (ls[-1] if ls and re.fullmatch(r'[ivxlc]+', ls[-1]) else '?')
    pages.append((lab, {key(l) for l in ls}))
ptr = 0
changes = []
for p in d.paragraphs:
    if p.style.style_id not in ('TOC1', 'TOC2', 'TOC3') or p._p.find('.//' + qn('w:tab')) is None:
        continue
    ts = [t for t in p._p.iter(qn('w:t'))]
    title = ''.join(t.text for t in ts[:-1])
    k = key(title)
    while ptr < len(pages) and k not in pages[ptr][1]:
        ptr += 1
    assert ptr < len(pages), 'not found: ' + title
    if ts[-1].text != pages[ptr][0]:
        changes.append((title, ts[-1].text, pages[ptr][0]))
        ts[-1].text = pages[ptr][0]
d.save(sys.argv[3])
for c in changes:
    print('%s: %s -> %s' % c)
print(len(changes), 'changed')
