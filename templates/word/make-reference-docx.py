#!/usr/bin/env python3
"""Regenerate templates/word/reference.docx from Pandoc's default reference document.

Manuscript styling applied:
  - Times New Roman 12 pt, black headings
  - double spacing for body text and abstract
    (tables, tight lists, captions, references stay single spaced)
  - A4 page, 2.54 cm margins, continuous line numbers

Usage (from the repository root):
  python3 templates/word/make-reference-docx.py

You can also simply open reference.docx in Word, change the styles and save it.
See README.md, "Customizing Word output".
"""

import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

OUT = Path(__file__).with_name("reference.docx")
FONT = 'w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"'

DOUBLE = '<w:spacing w:before="0" w:after="160" w:line="480" w:lineRule="auto" />'
SINGLE_COMPACT = '<w:spacing w:before="36" w:after="36" w:line="240" w:lineRule="auto" />'

# A4, 1 inch margins, continuous line numbering. Remove <w:lnNumType .../> to drop line numbers.
SECTPR = (
    "<w:sectPr>"
    '<w:pgSz w:w="11906" w:h="16838" />'
    '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
    'w:header="720" w:footer="720" w:gutter="0" />'
    '<w:lnNumType w:countBy="1" w:restart="continuous" />'
    "</w:sectPr>"
)

HEADING_SIZES = {"Title": 32, "Heading1": 28, "Heading2": 26, "Heading3": 24}


def style_block(styles: str, style_id: str) -> re.Match:
    m = re.search(r'<w:style [^>]*w:styleId="%s"[^>]*>.*?</w:style>' % style_id, styles, re.S)
    if not m:
        raise SystemExit(f"style {style_id} not found")
    return m


def edit_style(styles: str, style_id: str, fn) -> str:
    m = style_block(styles, style_id)
    return styles[: m.start()] + fn(m.group(0)) + styles[m.end():]


def set_spacing(spacing: str):
    def fn(block: str) -> str:
        if "<w:spacing" in block:
            return re.sub(r"<w:spacing [^>]*/>", spacing, block, count=1)
        if "<w:pPr />" in block:
            return block.replace("<w:pPr />", f"<w:pPr>{spacing}</w:pPr>")
        if "<w:pPr>" in block:
            return block.replace("<w:pPr>", f"<w:pPr>{spacing}", 1)
        return block.replace("</w:style>", f"<w:pPr>{spacing}</w:pPr></w:style>")
    return fn


def heading(size: int):
    def fn(block: str) -> str:
        block = re.sub(r"<w:color [^>]*/>", "", block)  # black instead of theme blue
        block = re.sub(r"<w:sz w:val=\"\d+\" />", f'<w:sz w:val="{size}" />', block)
        block = re.sub(r"<w:szCs w:val=\"\d+\" />", f'<w:szCs w:val="{size}" />', block)
        if "<w:b />" not in block and "<w:b/>" not in block:
            block = block.replace("<w:rPr>", "<w:rPr><w:b />", 1)
        return block
    return fn


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        default = Path(tmp) / "default.docx"
        subprocess.run(
            ["quarto", "pandoc", "-o", str(default), "--print-default-data-file", "reference.docx"],
            check=True,
        )
        with zipfile.ZipFile(default) as zin:
            files = {name: zin.read(name) for name in zin.namelist()}

    styles = files["word/styles.xml"].decode("utf-8")
    # fonts: replace theme fonts everywhere with Times New Roman
    styles = re.sub(r"<w:rFonts [^>]*/>", f"<w:rFonts {FONT} />", styles)
    for sid, size in HEADING_SIZES.items():
        styles = edit_style(styles, sid, heading(size))
    styles = edit_style(styles, "BodyText", set_spacing(DOUBLE))
    styles = edit_style(styles, "Abstract", set_spacing(DOUBLE))
    styles = edit_style(styles, "Abstract", lambda b: b.replace('w:val="20"', 'w:val="24"'))
    styles = edit_style(styles, "Compact", set_spacing(SINGLE_COMPACT))
    files["word/styles.xml"] = styles.encode("utf-8")

    document = files["word/document.xml"].decode("utf-8")
    document = re.sub(r"<w:sectPr.*?</w:sectPr>", "", document, flags=re.S)
    document = document.replace("</w:body>", SECTPR + "</w:body>")
    files["word/document.xml"] = document.encode("utf-8")

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
