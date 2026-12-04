import sys
from collections import defaultdict

import pikepdf

pdf = pikepdf.open(sys.argv[1])
root = pdf.Root.StructTreeRoot
pidx = {p.objgen: i for i, p in enumerate(pdf.pages)}
# 1) collect MCIDs used by structure, and owner element per MCID
owner = {}


def w(e, parent, pg):
    if isinstance(e, pikepdf.Array):
        for x in e:
            w(x, parent, pg)
    elif isinstance(e, int):
        owner[int(e)] = (parent, pg)
    elif isinstance(e, pikepdf.Dictionary):
        if e.get('/Type') == '/MCR':
            owner[int(e.MCID)] = (parent, pidx[e.Pg.objgen] if '/Pg' in e else pg)
            return
        if '/Type' in e and e.Type == '/OBJR':
            return
        pg2 = pidx[e.Pg.objgen] if '/Pg' in e else pg
        if '/K' in e:
            w(e.K, e, pg2)


w(root.K, None, None)
# 2) rewrite content streams: drop orphan MCIDs (outer wrappers), renumber per page from 0
newid = {}  # old mcid -> (page,new)
stats = defaultdict(int)
for i, p in enumerate(pdf.pages):
    ops = list(pikepdf.parse_content_stream(p))
    out = []
    nxt = 0
    stack = []
    for operands, op in ops:
        o = str(op)
        if o == 'BDC' and isinstance(operands[1], pikepdf.Dictionary) and '/MCID' in operands[1]:
            m = int(operands[1].MCID)
            if m in owner:
                assert owner[m][1] == i, (m, owner[m][1], i)
                d = pikepdf.Dictionary({k: v for k, v in operands[1].items()})
                d.MCID = nxt
                newid[m] = nxt
                nxt += 1
                out.append(pikepdf.ContentStreamInstruction([operands[0], d], op))
                stack.append('keep')
            else:
                # orphan: keep as plain marked content without MCID
                out.append(pikepdf.ContentStreamInstruction([pikepdf.Name('/Span')], pikepdf.Operator('BMC')))
                stack.append('orphan')
                stats['orphan'] += 1
            continue
        out.append(pikepdf.ContentStreamInstruction(operands, op))
    p.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    p.obj.StructParents = i
    stats['pages'] += 1
# 3) update structure MCIDs and build parent tree
nums = pikepdf.Array()
per_page = defaultdict(dict)


def u(e):
    if isinstance(e, pikepdf.Dictionary):
        if '/K' not in e:
            return
        k = e.K
        if isinstance(k, int):
            per_page[owner[int(k)][1]][newid[int(k)]] = e
            e.K = newid[int(k)]
            return
        if isinstance(k, pikepdf.Dictionary):
            if k.get('/Type') == '/MCR':
                per_page[owner[int(k.MCID)][1]][newid[int(k.MCID)]] = e
                k.MCID = newid[int(k.MCID)]
            else:
                u(k)
            return
        if isinstance(k, pikepdf.Array):
            for j in range(len(k)):
                x = k[j]
                if isinstance(x, int):
                    per_page[owner[int(x)][1]][newid[int(x)]] = e
                    k[j] = newid[int(x)]
                elif isinstance(x, pikepdf.Dictionary):
                    if x.get('/Type') == '/MCR':
                        per_page[owner[int(x.MCID)][1]][newid[int(x.MCID)]] = e
                        x.MCID = newid[int(x.MCID)]
                    else:
                        u(x)
    elif isinstance(e, pikepdf.Array):
        for x in e:
            u(x)


u(root.K)
for i in range(len(pdf.pages)):
    d = per_page.get(i, {})
    arr = pikepdf.Array([d.get(m, None) for m in range(max(d) + 1)] if d else [])
    assert all(x is not None for x in arr), ('gap on page', i)
    nums.append(i)
    nums.append(pdf.make_indirect(arr))
root.ParentTree = pdf.make_indirect(pikepdf.Dictionary(Nums=nums))
root.ParentTreeNextKey = len(pdf.pages)
pdf.save(sys.argv[2])
print(dict(stats), 'mcids', len(newid))
