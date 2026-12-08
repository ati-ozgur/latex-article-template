#!/usr/bin/env python3
"""Quarto post-render script: build a submission bundle for the rendered profile.

After `quarto render --profile <p>` this creates

  _output/<p>/submission/          everything needed to compile / submit
  _output/<p>/<p>-submission.zip   the same folder, zipped

PDF profiles bundle: article.tex (kept by keep-tex), the journal class and its
companion files (.clo/.sty/logos from the class's extension folder), local style
packages used by the .tex (e.g. ecrc.sty), the images referenced by
\\includegraphics, the .bib files, and the rendered PDF.
Word profiles bundle the rendered .docx.

Run by Quarto (see `post-render` in _quarto.yml); it reads the QUARTO_PROJECT_* variables.
"""

import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

RESOURCE_SUFFIXES = {".cls", ".clo", ".sty", ".pdf", ".eps", ".png", ".jpg"}


def find_in_extensions(root: Path, filename: str) -> Path | None:
    for path in sorted((root / "_extensions").rglob(filename)):
        return path
    return None


def extension_resources(directory: Path) -> list[Path]:
    """TeX resources shipped next to a class/style file (not in subfolders, e.g. bib/)."""
    return [p for p in sorted(directory.iterdir()) if p.is_file() and p.suffix in RESOURCE_SUFFIXES]


def latex_files_needed(root: Path, tex: str) -> list[tuple[Path, str]]:
    """Return (source, relative destination) pairs for files the .tex needs."""
    needed: list[tuple[Path, str]] = []

    m = re.search(r"\\documentclass\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex, re.S)
    if m:
        cls = find_in_extensions(root, m.group(1).strip() + ".cls")
        if cls:
            needed += [(p, p.name) for p in extension_resources(cls.parent)]
        else:
            print(f"  note: {m.group(1)}.cls not in _extensions, assuming TeX Live provides it")

    for group in re.findall(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex):
        for name in (n.strip() for n in group.split(",")):
            sty = find_in_extensions(root, name + ".sty")
            if sty:
                needed += [(p, p.name) for p in extension_resources(sty.parent)]

    for img in re.findall(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", tex):
        rel = img.strip().removeprefix("./")
        src = root / rel
        if src.exists():
            needed.append((src, rel))
        else:
            print(f"  warning: image not found: {rel}")

    for bib in sorted((root / "references").glob("*.bib")):
        needed.append((bib, f"references/{bib.name}"))

    return needed


def main() -> int:
    root = Path(os.environ.get("QUARTO_PROJECT_DIR", ".")).resolve()
    out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", root / "_output")).resolve()
    outputs = [root / f for f in os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "").splitlines() if f]
    profile = out_dir.name

    if not outputs:
        print("bundle-submission: no output files, nothing to bundle")
        return 0

    bundle = out_dir / "submission"
    if bundle.exists():
        shutil.rmtree(bundle)
    bundle.mkdir(parents=True)

    files: list[tuple[Path, str]] = [(o, o.name) for o in outputs if o.suffix in {".pdf", ".docx"}]

    pdfs = [o for o in outputs if o.suffix == ".pdf"]
    for pdf in pdfs:
        tex_path = root / (pdf.stem + ".tex")  # keep-tex writes next to the input file
        if not tex_path.exists():
            print(f"bundle-submission: {tex_path.name} not found (is keep-tex: true set?)")
            return 1
        tex = tex_path.read_text(encoding="utf-8")
        files.append((tex_path, tex_path.name))
        files += latex_files_needed(root, tex)

    seen = set()
    for src, rel in files:
        if rel in seen:
            continue
        seen.add(rel)
        dest = bundle / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    zip_path = out_dir / f"{profile}-submission.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(bundle.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(bundle))

    print(f"bundle-submission: {len(seen)} files -> {zip_path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
