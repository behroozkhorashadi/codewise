import copy
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

d = docx.Document(sys.argv[1])
P = d.paragraphs
nums = {'TableCaption': [11, 13, 32, 35, 36, 37, 38, 40, 53], 'FigureCaption': [24, 27]}
fields = [
    p
    for p in P
    if p._p.find('.//' + qn('w:instrText')) is not None
    and 'TOC' in ''.join(t.text for t in p._p.iter(qn('w:instrText')))
]
assert len(fields) == 2
for fp, sid in zip(fields, ['TableCaption', 'FigureCaption']):
    caps = [p.text.strip() for p in P if p.style.style_id == sid]
    assert len(caps) == len(nums[sid]), (sid, len(caps))
    sect = fp._p.pPr.find(qn('w:sectPr'))
    new = []
    for t, n in zip(caps, nums[sid]):
        np_ = OxmlElement('w:p')
        pp = OxmlElement('w:pPr')
        ps = OxmlElement('w:pStyle')
        ps.set(qn('w:val'), 'TOC2')
        pp.append(ps)
        np_.append(pp)
        for txt, tab in [(t, False), (None, True), (str(n), False)]:
            r = OxmlElement('w:r')
            if tab:
                r.append(OxmlElement('w:tab'))
            else:
                e = OxmlElement('w:t')
                e.text = txt
                e.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                r.append(e)
            np_.append(r)
        fp._p.addprevious(np_)
        new.append(np_)
    if sect is not None:
        new[-1].find(qn('w:pPr')).append(sect)
    fp._p.getparent().remove(fp._p)
d.save(sys.argv[2])
print('ok')
