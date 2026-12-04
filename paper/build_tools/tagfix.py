import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

d = docx.Document(sys.argv[1])
st = d.styles
for sid, new in [('TableCaption', 'Table Title'), ('FigureCaption', 'Figure Title')]:
    [x for x in st if x.style_id == sid][0].name = new


def pin_spacing(p):
    pp = p._p.get_or_add_pPr()
    sp = pp.find(qn('w:spacing'))
    if sp is None:
        sp = OxmlElement('w:spacing')
        pp.append(sp)  # python-docx reorders on save? set via API instead
    if sp.get(qn('w:before')) is None:
        sp.set(qn('w:before'), '0')
    if sp.get(qn('w:after')) is None:
        sp.set(qn('w:after'), '0')


P = d.paragraphs
ab = [p for p in P if p.text.strip() == 'Abstract' and p.style.style_id == 'Normal'][0]
pin_spacing(ab)
ab.style = st['Heading 2']
for r in ab.runs:
    r.font.all_caps = False
for name in ['Statement of Problem', 'Sources of Data', 'Conclusions Reached']:
    p = [p for p in P if p.text.strip() == name][0]
    pin_spacing(p)
    p.style = st['Heading 3']
    for r in p.runs:
        r.font.bold = False
        r.font.italic = True
d.save(sys.argv[2])
print('ok')
d = docx.Document(sys.argv[2])
n = 0
for it in d.element.body.iter(qn('w:instrText')):
    for a, b in [('"Table Caption,', '"Table Title,'), ('"Figure Caption,', '"Figure Title,')]:
        if a in it.text:
            it.text = it.text.replace(a, b)
            n += 1
d.save(sys.argv[2])
print('fields', n)
