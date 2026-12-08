# latex article templates

This repository has latex templates for major publishers.
It tries to make it easy to change between publisher when submitting to journals.



## Journal templates

Every template starts with main as its name see below for templates.

- main.tex
- main-elsevier.tex
- main-IIEETransactions.tex
- main-sage.tex
- main-springer-nature.tex
- main-springer-svjour3.tex


Using latex input mechanism, template tries to be modular but some repetition still exists.
Templates use different mechanisms for author and addresses.
See below files.
You may have to add same information to different files due to this issue.


- authors.tex
- authors-elsevier.tex
- authors-IEEE.tex
- authors-sage.tex
- authors-springer.tex
- front-matter.tex
- front-matter-elsevier.tex
- front-matter-springer-svjour3.tex



## Github actions

Article templates have corresponding github action workflow so that you could see the pdf output.
Go to actions tab, and see the output files from workflows to see their outputs.

When you fork the repository, this will allow you to compile the latex in the github.


## Customizing Word output

`quarto render --profile docx` uses `templates/word/reference.docx` for all Word styling.
By default it has Times New Roman 12 pt, double-spaced body text and abstract
(tables, tight lists, captions and references stay single spaced), A4 pages and
continuous line numbers.

**Remove line numbers**

- In Word: open `templates/word/reference.docx`, *Layout → Line Numbers → None*, save.
- Or: delete the `<w:lnNumType .../>` line from `SECTPR` in
  `templates/word/make-reference-docx.py` and run
  `python3 templates/word/make-reference-docx.py`.

**Remove double spacing**

- In Word: open `templates/word/reference.docx`, modify the *Body Text* and *Abstract*
  styles (*Format → Paragraph → Line spacing: Single*), save.
- Or: change `w:line="480"` to `w:line="240"` in `DOUBLE` in
  `templates/word/make-reference-docx.py` and re-run it.

**Use a journal's own Word template**

Copy `_quarto-docx.yml` to `_quarto-docx-<journal>.yml`, set `reference-doc:` to the
journal's `.docx` template and `csl:` to its citation style
(<https://www.zotero.org/styles>), then `quarto render --profile docx-<journal>`.
Quarto takes only the styles (and page setup) from the template, so the journal's
template should use Word's built-in style names (Title, Heading 1, Body Text, ...).

The LaTeX profiles have the same options in `_quarto.yml`:
`linenumbers: false` and `doublespacing: false`.
