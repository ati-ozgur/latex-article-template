-- Manuscript options shared by all LaTeX journal profiles.
--   linenumbers: true   -> continuous line numbers (lineno package)
--   doublespacing: true -> double line spacing (setspace package)
-- Word output gets these from templates/word/reference.docx instead.

local function enabled(meta, key)
  local v = meta[key]
  if v == nil then return false end
  if type(v) == "boolean" then return v end
  return pandoc.utils.stringify(v) == "true"
end

function Meta(meta)
  if not quarto.doc.is_format("latex") then
    return meta
  end

  -- Many journal classes (elsarticle, sn-jnl, sagej, ...) load natbib, whose \cite
  -- garbles Pandoc's citeproc (CSL) citations. When natbib is loaded:
  --  * make Quarto's \citeproc a plain hyperlink to the reference entry (no \cite)
  --  * hide natbib's own bibliography labels (CSL already prints the numbers)
  --  * disable natbib's "Bibliography not compatible with author-year citations"
  --    check, which fires in author-year modes (sn-basic, sageh) for CSL bibliographies
  quarto.doc.include_text("in-header", [[
\makeatletter
\@ifpackageloaded{natbib}{\renewcommand\NAT@force@numbers{}}{}
\AtBeginDocument{\@ifpackageloaded{natbib}{\ifdefined\citeproc
  \RenewDocumentCommand\citeproc{mm}{\hyperlink{cite.#1}{#2}}%
  \renewcommand\bibnumfmt[1]{}\fi}{}}
\makeatother]])

  if enabled(meta, "doublespacing") then
    quarto.doc.include_text("in-header", "\\usepackage{setspace}\n\\doublespacing")
  end

  if enabled(meta, "linenumbers") then
    -- \AtBeginDocument works even when a journal template replaces the before-body partial
    quarto.doc.include_text("in-header", "\\usepackage{lineno}\n\\AtBeginDocument{\\linenumbers}")
  end

  return meta
end
