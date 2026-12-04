import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

d = docx.Document(sys.argv[1])
body = d.element.body
W = lambda t: qn('w:' + t)


def ppr(p):
    x = p.find(W('pPr'))
    if x is None:
        x = OxmlElement('w:pPr')
        p.insert(0, x)
    return x


ORDER = [
    'pStyle',
    'keepNext',
    'keepLines',
    'pageBreakBefore',
    'framePr',
    'widowControl',
    'numPr',
    'suppressLineNumbers',
    'pBdr',
    'shd',
    'tabs',
    'suppressAutoHyphens',
    'kinsoku',
    'wordWrap',
    'overflowPunct',
    'topLinePunct',
    'autoSpaceDE',
    'autoSpaceDN',
    'bidi',
    'adjustRightInd',
    'snapToGrid',
    'spacing',
    'ind',
    'contextualSpacing',
    'mirrorIndents',
    'suppressOverlap',
    'jc',
    'textDirection',
    'textAlignment',
    'textboxTightWrap',
    'outlineLvl',
    'divId',
    'cnfStyle',
    'rPr',
    'sectPr',
    'pPrChange',
]


def put(pp, el):
    name = el.tag.split('}')[1]
    old = pp.find(el.tag)
    if old is not None:
        pp.remove(old)
    i = ORDER.index(name)
    for c in pp:
        cn = c.tag.split('}')[1]
        if cn in ORDER and ORDER.index(cn) > i:
            c.addprevious(el)
            return el
    pp.append(el)
    return el


def spacing(p):
    pp = ppr(p)
    s = pp.find(W('spacing'))
    return s if s is not None else put(pp, OxmlElement('w:spacing'))


gi = lambda s, a: int(s.get(W(a)) or 0)
txt = lambda p: ''.join(t.text or '' for t in p.iter(W('t')))


def is_blank(p):
    return (
        p.tag == W('p')
        and not txt(p).strip()
        and p.find('.//' + W('drawing')) is None
        and p.find('.//' + W('tab')) is None
        and p.find('.//' + W('fldChar')) is None
    )


stats = {'pagebreak': 0, 'section': 0, 'spacer': 0}
# 1) page-break-only paragraphs -> pageBreakBefore on next paragraph
for p in list(body.iterchildren(W('p'))):
    brs = [b for b in p.iter(W('br')) if b.get(W('type')) == 'page']
    if brs and not txt(p).strip() and p.find('.//' + W('sectPr')) is None:
        nxt = p.getnext()
        while nxt is not None and nxt.tag != W('p'):
            nxt = nxt.getnext()
        e = OxmlElement('w:pageBreakBefore')
        put(ppr(nxt), e)
        p.getparent().remove(p)
        stats['pagebreak'] += 1
# 2) empty section-break paragraphs -> move sectPr into previous paragraph
for p in list(body.iterchildren(W('p'))):
    sp = p.find(W('pPr') + '/' + W('sectPr'))
    if sp is not None and not txt(p).strip() and p.find('.//' + W('fldChar')) is None:
        prev = p.getprevious()
        while prev is not None and prev.tag != W('p'):
            prev = prev.getprevious()
        put(ppr(prev), sp)
        p.getparent().remove(p)
        stats['section'] += 1
# 3) blank spacer paragraphs -> fold their height into the next paragraph's space-before
for p in list(body.iterchildren(W('p'))):
    if not is_blank(p) or p.find(W('pPr') + '/' + W('sectPr')) is not None:
        continue
    s = p.find(W('pPr') + '/' + W('spacing')) if p.find(W('pPr')) is not None else None
    tiny = any(z.get(W('val')) == '2' for z in p.iter(W('sz')))
    insz = [int(z.get(W('val'))) for z in p.iter(W('sz'))]
    line = 30 if tiny else 276
    add = (gi(s, 'before') + gi(s, 'after') if s is not None else 0) + line
    nxt = p.getnext()
    pbb = p.find(W('pPr') + '/' + W('pageBreakBefore')) if p.find(W('pPr')) is not None else None
    if pbb is not None and nxt is not None and nxt.tag == W('p'):
        put(ppr(nxt), OxmlElement('w:pageBreakBefore'))
    if (
        nxt is not None
        and nxt.tag == W('p')
        and nxt.find(W('pPr') + '/' + W('pageBreakBefore')) is not None
        and pbb is None
    ):
        p.getparent().remove(p)
        stats['spacer'] += 1
        continue
    if nxt is None or nxt.tag != W('p'):
        prev = p.getprevious()
        ps = spacing(prev)
        ps.set(W('after'), str(gi(ps, 'after') + add))
    else:
        ns = spacing(nxt)
        ns.set(W('before'), str(gi(ns, 'before') + add))
    p.getparent().remove(p)
    stats['spacer'] += 1
# 4) code lines: leading spaces -> first-line indent (box border stays one piece)
code = 0
for p in body.iter(W('p')):
    if p.find(W('pPr') + '/' + W('pBdr')) is None:
        continue
    r = p.find(W('r'))
    t = r.find(W('t')) if r is not None else None
    if t is None or not t.text or not t.text.startswith(' '):
        continue
    n = len(t.text) - len(t.text.lstrip(' '))
    t.text = t.text.lstrip(' ')
    ind = ppr(p).find(W('ind'))
    ind.set(W('firstLine'), str(n * 60))
    code += 1
# 5) format-approval line: remove the double tab before the date line
for p in body.iter(W('p')):
    if 'Graduate Coordinator' in txt(p):
        rs = [r for r in p.findall(W('r'))]
        for r in rs:
            tabs = r.findall(W('tab'))
            if txt(r).startswith(', Graduate Coordinator') and tabs:
                for tb in tabs:
                    r.remove(tb)
                t = r.find(W('t'))
                t.text = t.text + ' '
                t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
print(stats, 'code lines re-indented', code)
d.save(sys.argv[2])
