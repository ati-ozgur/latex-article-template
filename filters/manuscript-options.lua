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

  if enabled(meta, "doublespacing") then
    quarto.doc.include_text("in-header", "\\usepackage{setspace}\n\\doublespacing")
  end

  if enabled(meta, "linenumbers") then
    -- \AtBeginDocument works even when a journal template replaces the before-body partial
    quarto.doc.include_text("in-header", "\\usepackage{lineno}\n\\AtBeginDocument{\\linenumbers}")
  end

  return meta
end
