# Build tools for the final project report

These scripts turned the formatted Word file into the accessible PDF that was
submitted to ProQuest (`paper/Submission/KhorashadiPeeja_Fall2026.pdf`). Use them
if the Office of Graduate Studies asks for revisions.

## Setup

```zsh
python3 -m venv .venv && .venv/bin/pip install -r paper/build_tools/requirements.txt
```

Apple Pages is used for the PDF export, because it produces a tagged PDF.

## Rebuilding after a revision

1. Edit `paper/Submission/Khorashadi Peeja Project - formatted.docx` (Word is fine).
   - The Table of Contents, List of Tables and List of Figures are **static text**,
     not Word fields. If page numbers move, update them by hand.
   - Keep table captions on the "Table Title" style and figure captions on
     "Figure Title". A style named "...Caption" is tagged as a heading (H1) by Pages.
   - Don't use blank paragraphs for spacing or page breaks. Use space-before and
     "Page break before" instead, or Acrobat flags empty tags.
2. Build the PDF:
   ```zsh
   PYTHON=.venv/bin/python paper/build_tools/build_pdf.sh \
     "paper/Submission/Khorashadi Peeja Project - formatted.docx" \
     paper/Submission/KhorashadiPeeja_Fall2026.pdf \
     "Evaluating the Impact of Call-Site Context on LLM-Based Code Review Using Abstract Syntax Tree Analysis" \
     "Peeja Khorashadi"
   ```
3. Check the printed heading list: only chapter titles and front-matter headings
   should be H1.
4. Open the PDF in Adobe Acrobat and run Accessibility > Full Check.

## What the PDF scripts fix

Pages-exported PDFs are tagged but have defects that Acrobat's checker fails.

| Script | Fixes |
| --- | --- |
| `pdffix.py IN OUT TITLE AUTHOR` | Tab order (`/Tabs /S`), document language `en-US`, title/author metadata, "show document title" |
| `structfix.py IN OUT` | Rebuilds the ParentTree and StructParents, renumbers MCIDs per page, untags orphan content (fixes "Other elements alternate text" on figures and equations) |
| `mctag.py IN OUT` | Renames content tags to match their structure element type |
| `tags.py PDF /H1,/H2` | Lists headings with their text (check only) |

## Word-file scripts (already applied)

These were one-time edits to the Word file. They're kept for reference and
shouldn't need to be run again.

| Script | What it did |
| --- | --- |
| `blanks.py IN OUT` | Removed blank paragraphs (page breaks, spacers), turned code-line leading spaces into indents |
| `tagfix.py IN OUT` | Renamed caption styles and set the Abstract headings |
| `staticlists.py IN OUT` | Replaced the List of Tables/Figures fields with static entries |
| `vmerge.py IN OUT` | Merged empty table header corner cells (empty headers fail the checker) |
| `toc_refresh.py IN OUT` | Matched TOC entries to headings. It asserts on the static list entries, so update it before reusing it |
