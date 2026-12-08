# Journal article template (Quarto)

Write your article once in Markdown and render it in the format of the journal you
submit to: Elsevier, Springer, IEEE, Sage, or Word.
Changing journal is a single command; authors, affiliations and references are
written only once.

This is a [Quarto project](https://quarto.org/docs/projects/quarto-projects.html).
Each target journal is a [project profile](https://quarto.org/docs/projects/profiles.html).

## Requirements

- [Quarto](https://quarto.org/docs/get-started/) (tested with 1.11.9)
- A LaTeX distribution for PDF output. The simplest is TinyTeX:
  `quarto install tinytex` (missing LaTeX packages are installed automatically).
- Python 3 (used by the submission bundle script)

## Rendering

```bash
quarto render                              # quick preview: plain PDF + Word
quarto render --profile elsevier           # one journal profile
```

| Profile            | Output                                        | Citation style (CSL)          |
|--------------------|-----------------------------------------------|-------------------------------|
| `elsevier`         | Elsevier journals (elsarticle)                | Elsevier numeric, with titles |
| `elsevier-crc`     | Elsevier CRC, e.g. Procedia (elsarticle + ecrc) | Elsevier numeric, with titles |
| `springer-nature`  | Springer Nature journals (sn-jnl)             | Springer basic, brackets      |
| `springer-svjour3` | Older Springer journals (svjour3)             | Springer basic, brackets      |
| `ieee`             | IEEE journals / conferences (IEEEtran)        | IEEE                          |
| `sage`             | Sage journals (sagej)                         | Sage Vancouver                |
| `docx`             | Word manuscript (`templates/word/reference.docx`) | IEEE                      |

Output goes to `_output/<profile>/` (git-ignored):

- `article.pdf` or `article.docx`
- `submission/` and `<profile>-submission.zip`: everything a journal's submission
  system needs to compile the article: `article.tex`, the journal class and its
  companion files, images and `.bib` files. Built by `scripts/bundle-submission.py`.

## Writing the article

| File / folder        | What goes in it                                                |
|----------------------|----------------------------------------------------------------|
| `article.qmd`        | Title, keywords and the list of included sections              |
| `abstract.yml`       | Abstract (Markdown, indented under `abstract: \|`)             |
| `authors.yml`        | Authors and affiliations ([Quarto author schema](https://quarto.org/docs/journals/authors.html)) |
| `sections/_*.qmd`    | One file per section (introduction, methods, ...)              |
| `tables/_*.qmd`      | Tables as Markdown pipe tables, one file per table             |
| `images/`            | Figures                                                        |
| `references/*.bib`   | BibTeX references                                              |

Files starting with `_` are only included, never rendered on their own.

- **Include** a file with `{{< include /sections/_methods.qmd >}}`. Paths start with `/`
  (the project root), also for images: `![Caption](/images/figure.png){#fig-name}`.
- **Cite** with `[@key]`; **cross-reference** with `@fig-name`, `@tbl-name`, `@sec-name`,
  `@eq-name`.
- **Tables** written as Markdown work in both PDF and Word.
  <https://www.tablesgenerator.com/markdown_tables> converts Excel/CSV data.
- **Acknowledgements and funding** are written as `::: {.acknowledgements}` and
  `::: {.funding}` divs in `sections/_back-matter.qmd`. Sage gets its own `acks` /
  `funding` environments, other journals an unnumbered section
  (see `filters/back-matter.lua`).
- **Appendices**: include `sections/_appendices.qmd` in `article.qmd`.
- **Raw LaTeX** for one journal only:
  `::: {.content-visible when-profile="sage"}` ... `:::`.

## Journal settings

Each profile lives in `_quarto-<profile>.yml`. Things you will typically change there:

- `_quarto-elsevier.yml`: `journal:` name, `formatting` (preprint / review /
  doubleblind), `model` (1p / 3p / 5p). See the
  [extension options](https://github.com/quarto-journals/elsevier#options).
- `_quarto-elsevier-crc.yml`: `crc:` journal id, name, volume, running author,
  conference heading, copyright line.
- `_quarto-ieee.yml`, `_quarto-springer-nature.yml`, `_quarto-springer-svjour3.yml`,
  `_quarto-sage.yml`: `classoption` of the journal class (e.g. IEEE `journal`,
  sn-jnl `sn-mathphys-num`, svjour3 `twocolumn`); Sage also has `sage:` running
  head and volume year.
- `csl:` the citation style. Find a journal's style at <https://www.zotero.org/styles>
  and put the `.csl` file in `csl/`.

Shared settings are in `_quarto.yml`. Line numbers and double spacing are on for
all LaTeX profiles; turn them off with `linenumbers: false` / `doublespacing: false`.

Always check your journal's latest author guidelines. If the publisher updates its
LaTeX class, replace the `.cls` file in `_extensions/<journal>/`.

### How it works

- `_extensions/quarto-journals/elsevier/`: the official
  [Elsevier extension](https://github.com/quarto-journals/elsevier).
- `_extensions/elsevier-crc/`, `ieee/`, `springer-nature/`, `springer-svjour3/`,
  `sage/`: local extensions with the journal class and template partials that map
  `authors.yml` to each class's author and affiliation commands.
- `filters/manuscript-options.lua`: line numbers, double spacing, and a fix that
  makes CSL citations work with classes that load natbib.

### Adding a journal

1. Create an extension in `_extensions/<name>/` with an `_extension.yml`, the class
   file and `partials/title.tex` / `partials/before-body.tex` (copy one of the
   existing ones, e.g. `_extensions/sage/`).
2. Create `_quarto-<name>.yml` with `format: <name>-pdf:` and a `csl:`.
3. Add `<name>` to the profile list in `.github/workflows/render.yml`.

## GitHub Actions

*Actions → Render article → Run workflow*, pick a profile. The workflow renders only
that profile and uploads an artifact `<profile>-<commit>` with the PDF/DOCX and the
submission zip. When you fork the repository you can render your article on GitHub
without installing anything.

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
To render it on GitHub, also add `docx-<journal>` to the profile list in
`.github/workflows/render.yml`.

## Issues

Use GitHub issues for bugs, change requests and enhancements.
