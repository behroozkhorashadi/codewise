import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

d = docx.Document(sys.argv[1])
n = 0
for t in d.tables:
    if t._tbl.find('.//' + qn('w:gridSpan')) is None:
        continue
    trs = t._tbl.findall(qn('w:tr'))
    c1 = trs[0].findall(qn('w:tc'))[0]
    c2 = trs[1].findall(qn('w:tc'))[0]
    t1 = ''.join(x.text or '' for x in c1.iter(qn('w:t')))
    t2 = ''.join(x.text or '' for x in c2.iter(qn('w:t')))
    print('table', repr(t1), repr(t2))
    assert t1.strip() == '' and t2.strip()
    if sys.argv[3:] == ['dry']:
        continue
    # move content: c1 gets c2's paragraphs, c2 gets an empty paragraph copy
    for p in c1.findall(qn('w:p')):
        c1.remove(p)
    ps = c2.findall(qn('w:p'))
    import copy

    for p in ps:
        c1.append(copy.deepcopy(p))
    for p in ps[1:]:
        c2.remove(p)
    for r in ps[0].findall(qn('w:r')):
        ps[0].remove(r)
    for c, val in ((c1, 'restart'), (c2, None)):
        pr = c.find(qn('w:tcPr'))
        vm = OxmlElement('w:vMerge')
        if val:
            vm.set(qn('w:val'), val)
        # insert vMerge after gridSpan/tcW per schema order: tcW, gridSpan, hMerge, vMerge, tcBorders...
        anchor = None
        for tag in ('w:tcW', 'w:gridSpan', 'w:hMerge'):
            x = pr.find(qn(tag))
            anchor = x if x is not None else anchor
        (anchor.addnext(vm) if anchor is not None else pr.insert(0, vm))
        if c is c1:
            va = pr.find(qn('w:vAlign'))
            if va is None:
                va = OxmlElement('w:vAlign')
                after = [
                    qn('w:hideMark'),
                    qn('w:headers'),
                    qn('w:cellIns'),
                    qn('w:cellDel'),
                    qn('w:cellMerge'),
                    qn('w:tcPrChange'),
                ]
                nxt = [x for x in pr if x.tag in after]
                (nxt[0].addprevious(va) if nxt else pr.append(va))
            va.set(qn('w:val'), 'bottom')
    n += 1
d.save(sys.argv[2])
print('merged', n)
