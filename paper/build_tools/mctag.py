import sys
from collections import Counter

import pikepdf

pdf = pikepdf.open(sys.argv[1])
nums = pdf.Root.StructTreeRoot.ParentTree.Nums
pt = {int(nums[k]): nums[k + 1] for k in range(0, len(nums), 2)}
c = Counter()
for i, p in enumerate(pdf.pages):
    arr = pt[int(p.obj.StructParents)]
    out = []
    for a, o in pikepdf.parse_content_stream(p):
        if str(o) == 'BDC' and isinstance(a[1], pikepdf.Dictionary) and '/MCID' in a[1]:
            s = arr[int(a[1].MCID)].S
            if str(s) != str(a[0]):
                c[(str(a[0]), str(s))] += 1
            out.append(pikepdf.ContentStreamInstruction([s, a[1]], o))
        else:
            out.append(pikepdf.ContentStreamInstruction(a, o))
    p.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
pdf.save(sys.argv[2])
print(c)
