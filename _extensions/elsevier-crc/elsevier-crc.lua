-- Adds Elsevier CRC (ecrc.sty) support on top of the quarto-journals/elsevier format.
-- Reads the `crc:` metadata block and writes the ecrc commands into the preamble.

local function str(v)
  if v == nil then return nil end
  local s = pandoc.utils.stringify(v)
  if s == "" then return nil end
  return s
end

function Meta(meta)
  if not quarto.doc.is_format("latex") then
    return meta
  end

  -- files needed by ecrc.sty (copied next to the generated .tex)
  quarto.doc.add_format_resource("ecrc.sty")
  quarto.doc.add_format_resource("elsevier-logo-3p.pdf")
  quarto.doc.add_format_resource("SDlogo-3p.pdf")

  local crc = meta["crc"] or {}
  local lines = {
    -- ecrc.sty sets natbib's \bibsep; define it when natbib is off (nonatbib + citeproc)
    "\\ifdefined\\bibsep\\else\\newskip\\bibsep\\fi",
    "\\usepackage{ecrc}",
  }
  local function add(cmd, value)
    if value ~= nil then
      table.insert(lines, "\\" .. cmd .. "{" .. value .. "}")
    end
  end

  add("jid", str(crc["jid"]))
  add("jnltitlelogo", str(crc["journal-logo-text"]))
  add("journalname", str(crc["journal-name"]))
  add("volume", str(crc["volume"]) or "00")
  add("firstpage", str(crc["first-page"]) or "1")
  table.insert(lines, "\\runauth{" .. (str(crc["running-author"]) or "") .. "}")
  add("dochead", str(crc["dochead"]))

  local year = str(crc["copyright-year"])
  local text = str(crc["copyright-text"])
  if year ~= nil and text ~= nil then
    table.insert(lines, "\\CopyrightLine{" .. year .. "}{" .. text .. "}")
  end

  quarto.doc.include_text("in-header", table.concat(lines, "\n"))
  return meta
end
