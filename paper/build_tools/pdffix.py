import sys

import pikepdf

title = sys.argv[3]
author = sys.argv[4]
with pikepdf.open(sys.argv[1]) as pdf:
    [p.obj.__setitem__("/Tabs", pikepdf.Name.S) for p in pdf.pages]
    pdf.Root.Lang = pikepdf.String('en-US')
    vp = pdf.Root.get('/ViewerPreferences') or pikepdf.Dictionary()
    vp.DisplayDocTitle = True
    pdf.Root.ViewerPreferences = vp
    with pdf.open_metadata(set_pikepdf_as_editor=False) as m:
        m['dc:title'] = title
        m['dc:creator'] = [author]
        m['dc:language'] = ['en-US']
    pdf.docinfo['/Title'] = title
    pdf.docinfo['/Author'] = author
    pdf.save(sys.argv[2])
