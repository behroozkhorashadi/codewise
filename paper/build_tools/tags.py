import sys

import pikepdf

pdf = pikepdf.open(sys.argv[1])
want = sys.argv[2].split(',')
pidx = {p.objgen: i for i, p in enumerate(pdf.pages)}
mc = {}
for i, p in enumerate(pdf.pages):
    stack = []
    for ops, op in pikepdf.parse_content_stream(p):
        o = str(op)
        if o == 'BDC':
            d = ops[1]
            m = d.get('/MCID') if isinstance(d, pikepdf.Dictionary) else None
            stack.append(int(m) if m is not None else None)
        elif o == 'BMC':
            stack.append(None)
        elif o == 'EMC' and stack:
            stack.pop()
        elif o in ('Tj', 'TJ') and stack and stack[-1] is not None:
            a = ops[0]
            s = ''.join(str(x) for x in a if isinstance(x, pikepdf.String)) if o == 'TJ' else str(a)
            mc.setdefault((i, stack[-1]), []).append(s)


def text(e, pg):
    if isinstance(e, pikepdf.Array):
        return ''.join(text(x, pg) for x in e)
    if isinstance(e, int):
        return ''.join(mc.get((pg, e), []))
    if isinstance(e, pikepdf.Dictionary):
        if '/Pg' in e:
            pg = pidx.get(e.Pg.objgen, pg)
        if e.get('/Type') == '/MCR':
            return ''.join(mc.get((pg, int(e.MCID)), []))
        if '/K' in e:
            return text(e.K, pg)
    return ''


def walk(e, pg=None):
    if isinstance(e, pikepdf.Array):
        for x in e:
            walk(x, pg)
        return
    if not isinstance(e, pikepdf.Dictionary):
        return
    if '/Pg' in e:
        pg = pidx.get(e.Pg.objgen, pg)
    s = str(e.get('/S', ''))
    if s in want:
        print(s, pg + 1 if pg is not None else '?', repr(text(e, pg)[:60]))
    if '/K' in e:
        walk(e.K, pg)


walk(pdf.Root.StructTreeRoot.K)
print(
    'Lang', pdf.Root.get('/Lang'), 'Title', pdf.docinfo.get('/Title'), 'ViewerPrefs', pdf.Root.get('/ViewerPreferences')
)
