#!/usr/bin/env python3
"""Extract text + paragraphs from .docx, .pdf, .tex, .md, .txt.

Also returns docx-specific "hidden text" findings (white font, tiny font,
w:vanish hidden runs) because those are where prompt-injection text hides.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Extracted:
    path: str
    kind: str
    text: str
    paragraphs: list[str]
    hidden_runs: list[dict] = field(default_factory=list)  # docx only
    warnings: list[str] = field(default_factory=list)


def _split_paragraphs(text: str) -> list[str]:
    parts = re.split(r"\n\s*\n", text)
    out = []
    for p in parts:
        p = re.sub(r"[ \t]*\n[ \t]*", " ", p).strip()
        if p:
            out.append(p)
    return out


def _from_docx(path: Path) -> Extracted:
    import docx  # python-docx
    from docx.shared import Pt

    d = docx.Document(str(path))
    paras, hidden = [], []

    def scan_paragraph(p, where):
        txt = p.text.strip()
        if txt:
            paras.append(txt)
        for r in p.runs:
            if not r.text.strip():
                continue
            reasons = []
            f = r.font
            try:
                if f.color is not None and f.color.type is not None and f.color.rgb is not None:
                    if str(f.color.rgb).upper() in {"FFFFFF", "FEFEFE", "FDFDFD"}:
                        reasons.append("white font colour")
            except Exception:
                pass
            if f.size is not None and f.size < Pt(2):
                reasons.append(f"tiny font ({f.size.pt:.1f} pt)")
            rpr = r._element.rPr
            if rpr is not None and rpr.find(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}vanish"
            ) is not None:
                reasons.append("hidden (w:vanish) run")
            if f.hidden:
                reasons.append("hidden attribute")
            if reasons:
                hidden.append({"where": where, "reasons": sorted(set(reasons)), "text": r.text[:300]})

    for i, p in enumerate(d.paragraphs):
        scan_paragraph(p, f"paragraph {i + 1}")
    for ti, t in enumerate(d.tables):
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    scan_paragraph(p, f"table {ti + 1}")
    text = "\n\n".join(paras)
    return Extracted(str(path), "docx", text, _merge_short(paras), hidden)


def _merge_short(paras: list[str]) -> list[str]:
    """Headings and single lines stay separate; nothing fancy."""
    return [p for p in paras if p.strip()]


def _from_pdf(path: Path) -> Extracted:
    warnings = []
    text = ""
    try:
        import pdfplumber  # better layout handling if present

        with pdfplumber.open(str(path)) as pdf:
            text = "\n\n".join((pg.extract_text() or "") for pg in pdf.pages)
    except Exception:
        from pypdf import PdfReader

        r = PdfReader(str(path))
        text = "\n\n".join((pg.extract_text() or "") for pg in r.pages)
    if len(text.strip()) < 200:
        warnings.append("Very little text extracted - PDF may be scanned. OCR it first.")
    # de-hyphenate line breaks: "manu-\nfacturing" -> "manufacturing"
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    # PDF text has single newlines inside paragraphs; paragraph breaks are blank lines
    # or lines ending with a full stop followed by a capital.
    text = re.sub(r"([.!?])\n(?=[A-Z])", r"\1\n\n", text)
    return Extracted(str(path), "pdf", text, _split_paragraphs(text), [], warnings)


_TEX_DROP_ENVS = r"(equation\*?|align\*?|figure\*?|table\*?|tabular|lstlisting|verbatim|tikzpicture|thebibliography_keep)"


def _from_tex(path: Path) -> Extracted:
    raw = path.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?<!\\)%.*", "", raw)  # comments
    t = re.sub(r"\\begin\{" + _TEX_DROP_ENVS + r"\}.*?\\end\{\1\}", " ", t, flags=re.S)
    t = re.sub(r"\$\$.*?\$\$|\$[^$]*\$", " [math] ", t, flags=re.S)
    t = re.sub(r"\\(cite[tp]?|ref|eqref|label)\{[^}]*\}", " [ref] ", t)
    t = re.sub(r"\\(section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}", r"\n\n\2\n\n", t)
    t = re.sub(r"\\bibitem(\[[^\]]*\])?\{[^}]*\}", "\n\n", t)
    t = re.sub(r"\\(textbf|textit|emph|underline)\{([^}]*)\}", r"\2", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"[ \t]+", " ", t)
    return Extracted(str(path), "tex", t, _split_paragraphs(t))


def extract(path_str: str) -> Extracted:
    path = Path(path_str)
    ext = path.suffix.lower()
    if ext == ".docx":
        return _from_docx(path)
    if ext == ".pdf":
        return _from_pdf(path)
    if ext == ".tex":
        return _from_tex(path)
    if ext in {".txt", ".md", ".markdown", ".rtf"}:
        t = path.read_text(encoding="utf-8", errors="replace")
        return Extracted(str(path), "text", t, _split_paragraphs(t))
    raise SystemExit(f"Unsupported file type: {ext} (use .docx, .pdf, .tex, .txt, .md)")


if __name__ == "__main__":
    e = extract(sys.argv[1])
    print(f"{e.kind}: {len(e.text.split())} words, {len(e.paragraphs)} paragraphs")
    for w in e.warnings:
        print("WARNING:", w)
