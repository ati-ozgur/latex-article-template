-- Back-matter sections written once as fenced divs:
--
--   ::: {.acknowledgements}
--   We thank ...
--   :::
--
--   ::: {.funding}
--   This work was supported by ...
--   :::
--
-- Sage (sagej.cls) gets its own environments (\begin{acks}, \begin{funding}),
-- which add the heading themselves. Every other profile (LaTeX or Word) gets an
-- unnumbered section heading followed by the text.

local sections = {
  acknowledgements = { title = "Acknowledgements", sage = "acks" },
  funding = { title = "Funding", sage = "funding" },
}

local documentclass = ""

local function meta(m)
  if m.documentclass then
    documentclass = pandoc.utils.stringify(m.documentclass)
  end
end

local function div(el)
  for class, spec in pairs(sections) do
    if el.classes:includes(class) then
      if quarto.doc.is_format("latex") and documentclass == "sagej" then
        local blocks = pandoc.List({ pandoc.RawBlock("latex", "\\begin{" .. spec.sage .. "}") })
        blocks:extend(el.content)
        blocks:insert(pandoc.RawBlock("latex", "\\end{" .. spec.sage .. "}"))
        return blocks
      end
      local blocks = pandoc.List({
        pandoc.Header(1, spec.title, pandoc.Attr("sec-" .. class, { "unnumbered" })),
      })
      blocks:extend(el.content)
      return blocks
    end
  end
end

return {
  { Meta = meta },
  { Div = div },
}
