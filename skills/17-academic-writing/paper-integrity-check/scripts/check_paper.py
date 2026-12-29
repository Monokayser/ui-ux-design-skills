#!/usr/bin/env python3
"""paper-integrity-check: pre-submission integrity scan for academic manuscripts.

Checks (all offline unless a flag says otherwise):
  1. Hidden characters & hidden text  - zero-width/bidi/tag Unicode, homoglyphs,
                                         white/tiny/hidden docx runs, prompt-injection text
  2. Tortured phrases                 - paraphraser synonym swaps ("profound learning")
  3. AI-writing signals per paragraph - ZipPy compression score + LLM-phrase density
                                         + sentence-length burstiness
  4. References                       - numeric citation consistency; DOI/metadata
                                         verification via Crossref  (--verify-refs)
  5. Similarity                       - n-gram overlap against a local corpus of
                                         papers (--corpus DIR) + spot-check sentences
                                         for web search

Outputs <out>/report.json and <out>/report.html.

None of these signals proves AI use or plagiarism. They tell a human where to look.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import statistics
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE))
from extract_text import extract  # noqa: E402

# ---------------------------------------------------------------- 1. hidden chars
INVISIBLE = {
    "​": "ZERO WIDTH SPACE", "‌": "ZERO WIDTH NON-JOINER", "‍": "ZERO WIDTH JOINER",
    "‎": "LEFT-TO-RIGHT MARK", "‏": "RIGHT-TO-LEFT MARK", "⁠": "WORD JOINER",
    "⁡": "FUNCTION APPLICATION", "⁢": "INVISIBLE TIMES", "⁣": "INVISIBLE SEPARATOR",
    "⁤": "INVISIBLE PLUS", "﻿": "ZERO WIDTH NO-BREAK SPACE (BOM)", "­": "SOFT HYPHEN",
    "᠎": "MONGOLIAN VOWEL SEPARATOR", "‪": "LRE (bidi)", "‫": "RLE (bidi)",
    "‬": "PDF (bidi)", "‭": "LRO (bidi)", "‮": "RLO (bidi override)",
    "⁦": "LRI (bidi)", "⁧": "RLI (bidi)", "⁨": "FSI (bidi)", "⁩": "PDI (bidi)",
}
UNUSUAL_SPACES = {" ": "NO-BREAK SPACE", " ": "NARROW NO-BREAK SPACE", " ": "THIN SPACE",
                  " ": "HAIR SPACE", "　": "IDEOGRAPHIC SPACE"}
INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) (instructions|prompts)",
    r"(give|write) (a )?(positive|favou?rable) review",
    r"do not (highlight|mention) (any )?(negatives|weaknesses|limitations)",
    r"(as an? )?(llm|ai|language model)(,)? (reviewer|you must|please)",
    r"recommend (accept|acceptance)",
    r"you are (a|an) (helpful )?(assistant|reviewer)",
    r"system prompt",
]


def check_hidden(text: str, hidden_runs: list[dict]) -> dict:
    counts = Counter()
    samples = []
    for i, ch in enumerate(text):
        name = INVISIBLE.get(ch)
        if name is None and 0xE0000 <= ord(ch) <= 0xE007F:
            name = "UNICODE TAG CHARACTER (steganography)"
        if name:
            counts[name] += 1
            if len(samples) < 15:
                ctx = text[max(0, i - 30): i + 30].replace(ch, "█")
                samples.append({"char": f"U+{ord(ch):04X}", "name": name, "context": ctx})
    spaces = Counter(UNUSUAL_SPACES[c] for c in text if c in UNUSUAL_SPACES)

    # homoglyphs: Cyrillic/Greek letters inside otherwise Latin words
    homoglyphs = []
    for m in re.finditer(r"\b\w{3,}\b", text):
        w = m.group(0)
        scripts = set()
        for c in w:
            if c.isalpha():
                n = unicodedata.name(c, "")
                scripts.add("LATIN" if "LATIN" in n else "CYRILLIC" if "CYRILLIC" in n
                            else "GREEK" if "GREEK" in n else "OTHER")
        if "LATIN" in scripts and scripts & {"CYRILLIC", "GREEK"}:
            homoglyphs.append(w)

    injections, seen_spans = [], set()
    pool = [(r["text"], f"hidden run ({', '.join(r['reasons'])}, {r['where']})") for r in hidden_runs]
    pool.append((text, "document text"))
    for chunk, where in pool:
        found = [m for pat in INJECTION_PATTERNS for m in re.finditer(pat, chunk, flags=re.I)
                 if m.group(0).lower() not in seen_spans]
        if not found:  # nothing new (e.g. already reported from the hidden run)
            continue
        seen_spans.update(m.group(0).lower() for m in found)
        start = max(0, min(m.start() for m in found) - 60)
        end = min(len(chunk), max(m.end() for m in found) + 60)
        injections.append({"where": where, "phrases": sorted({m.group(0) for m in found}),
                           "match": chunk[start:end].strip()})
    severity = "high" if (injections or hidden_runs or counts.get("RLO (bidi override)")) else \
        "medium" if (counts or homoglyphs) else "ok"
    return {
        "severity": severity,
        "invisible_counts": dict(counts),
        "invisible_samples": samples,
        "unusual_spaces": dict(spaces),
        "homoglyph_words": sorted(set(homoglyphs))[:40],
        "docx_hidden_runs": hidden_runs,
        "possible_prompt_injection": injections[:20],
    }


# ---------------------------------------------------------------- 2. tortured phrases
def check_tortured(text: str) -> list[dict]:
    table = json.loads((DATA / "tortured_phrases.json").read_text(encoding="utf-8"))
    low = text.lower()
    hits = []
    for bad, good in table.items():
        if bad.startswith("_") or not good:
            continue
        for m in re.finditer(r"(?<![\w-])" + re.escape(bad) + r"(?![\w-])", low):
            hits.append({"found": text[m.start(): m.end()], "expected": good,
                         "context": text[max(0, m.start() - 70): m.end() + 70].replace("\n", " ")})
    return hits


# ---------------------------------------------------------------- 3. AI signals
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[])")


def sentences(p: str) -> list[str]:
    return [s for s in _SENT_SPLIT.split(p) if len(s.split()) >= 3]


def load_zippy():
    try:
        from zippy.zippy import Zippy, CompressionEngine  # pip install thinkst-zippy
        # Local fix: by default ZipPy reads its sample file with the Windows code page and
        # fails to load. Giving it the full path makes it read the file as UTF-8.
        from importlib.resources import files
        return Zippy(CompressionEngine.LZMA, prelude_file=str(files("zippy").joinpath("ai-generated.txt")))
    except Exception:
        return None


def ai_signals(paragraphs: list[str]) -> tuple[list[dict], dict]:
    lex = json.loads((DATA / "ai_phrases.json").read_text(encoding="utf-8"))
    words_set = set(lex["words"])
    phrases = lex["phrases"]
    zp = load_zippy()
    rows = []
    for idx, p in enumerate(paragraphs):
        wc = len(p.split())
        if wc < 40:  # headings, captions, short lines - too short to judge
            continue
        low = p.lower()
        tokens = re.findall(r"[a-z][a-z'-]+", low)
        w_hits = [t for t in tokens if t in words_set]
        p_hits = [ph for ph in phrases if ph in low]
        lex_density = 100.0 * (len(w_hits) + 2 * len(p_hits)) / max(wc, 1)

        sl = [len(s.split()) for s in sentences(p)]
        cv = statistics.pstdev(sl) / statistics.mean(sl) if len(sl) >= 4 else None

        z_label, z_conf = None, None
        if zp is not None and wc >= 60:
            try:
                res = zp.run_on_text_chunked(p)
                if res:
                    z_label, z_conf = res[0], float(res[1])
            except Exception:
                pass

        points, reasons = 0.0, []
        if z_label == "AI":
            add = 1.0 if z_conf < 0.03 else 2.0
            points += add
            reasons.append(f"ZipPy: AI-like compression (conf {z_conf:.3f})")
        if lex_density >= 4:
            points += 2
            reasons.append(f"high LLM-vocabulary density ({lex_density:.1f}/100 words)")
        elif lex_density >= 2:
            points += 1
            reasons.append(f"elevated LLM-vocabulary density ({lex_density:.1f}/100 words)")
        if cv is not None and cv < 0.30:
            points += 1
            reasons.append(f"uniform sentence lengths (burstiness CV {cv:.2f})")
        if "—" in p and p.count("—") >= 2:
            points += 0.5
            reasons.append(f"{p.count(chr(0x2014))} em-dashes")
        level = "high" if points >= 3.5 else "medium" if points >= 2 else "low"
        rows.append({
            "index": idx, "words": wc, "level": level, "points": round(points, 1),
            "reasons": reasons, "llm_words": sorted(set(w_hits)), "llm_phrases": p_hits,
            "zippy": {"label": z_label, "confidence": z_conf}, "sentence_cv": cv,
            "preview": p[:220] + ("..." if len(p) > 220 else ""),
        })
    total = sum(r["words"] for r in rows) or 1
    flagged = {lv: sum(r["words"] for r in rows if r["level"] == lv) for lv in ("high", "medium", "low")}
    summary = {
        "zippy_available": zp is not None,
        "paragraphs_scored": len(rows),
        "pct_words_high": round(100 * flagged["high"] / total, 1),
        "pct_words_medium": round(100 * flagged["medium"] / total, 1),
        "pct_words_low": round(100 * flagged["low"] / total, 1),
    }
    return rows, summary


# ---------------------------------------------------------------- 4. references
REF_HEAD = re.compile(r"^\s*(\d+\.?\s*)?(references|bibliography|literature cited|works cited)\s*$", re.I)
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>,;]+[^\s\"<>,;.)\]])", re.I)


def split_body_refs(paragraphs: list[str]) -> tuple[list[str], list[str]]:
    for i in range(len(paragraphs) - 1, -1, -1):
        p = paragraphs[i]
        if REF_HEAD.match(p.split("\n")[0][:60]) or REF_HEAD.match(p[:40]):
            rest = p[len(p.split("\n")[0]):].strip() if "\n" in p else ""
            refs_block = ([rest] if rest else []) + paragraphs[i + 1:]
            return paragraphs[:i], split_entries("\n\n".join(refs_block))
        m = re.match(r"^\s*(references|bibliography)\s+(\[1\]|1\.|\(1\))", p, re.I)
        if m:
            return paragraphs[:i], split_entries("\n\n".join([p[len(m.group(1)):]] + paragraphs[i + 1:]))
    return paragraphs, []


def split_entries(block: str) -> list[str]:
    block = block.strip()
    if not block:
        return []
    parts = re.split(r"\s*(?:^|\n|\s)(?=\[\d{1,3}\]\s)", block)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) <= 1:
        parts = re.split(r"\n(?=\s*\d{1,3}[.)]\s+[A-Z])", block)
        parts = [p.strip() for p in parts if p.strip()]
    if len(parts) <= 1:
        parts = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()]
    return [re.sub(r"\s+", " ", p) for p in parts if len(p) > 25]


def numeric_citation_check(body: str, n_refs: int) -> dict:
    cited = set()
    for m in re.finditer(r"\[(\d{1,3}(?:\s*[-–,]\s*\d{1,3})*)\]", body):
        for part in re.split(r"\s*,\s*", m.group(1)):
            if re.search(r"[-–]", part):
                a, b = [int(x) for x in re.split(r"\s*[-–]\s*", part)[:2]]
                if 0 < a <= b and b - a < 200:
                    cited.update(range(a, b + 1))
            elif part.strip().isdigit():
                cited.add(int(part))
    if not cited:
        return {"style": "non-numeric or none detected"}
    listed = set(range(1, n_refs + 1))
    return {
        "style": "numeric",
        "cited_count": len(cited),
        "cited_but_missing_from_list": sorted(c for c in cited if c > n_refs),
        "listed_but_never_cited": sorted(listed - cited) if n_refs else [],
    }


def _http_json(url: str, mailto: str | None, timeout: int = 20):
    ua = "paper-integrity-check/1.0 (+https://github.com/DrRahulKChoubey/paper-integrity-check)" + (f" mailto:{mailto}" if mailto else "")
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _norm(s: str) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", s.lower()))


def verify_refs(entries: list[str], mailto: str | None, limit: int) -> list[dict]:
    out = []
    for i, e in enumerate(entries[:limit], 1):
        row = {"n": i, "entry": e[:300], "doi": None, "status": "unchecked"}
        m = DOI_RE.search(e)
        try:
            if m:
                doi = m.group(1).rstrip(".")
                row["doi"] = doi
                try:
                    msg = _http_json("https://api.crossref.org/works/" + urllib.parse.quote(doi), mailto)["message"]
                    title = (msg.get("title") or [""])[0]
                    overlap = len(_norm(title) & _norm(e)) / max(len(_norm(title)), 1)
                    row.update(found_title=title, title_match=round(overlap, 2),
                               status="ok" if overlap >= 0.5 else "doi resolves to a DIFFERENT title")
                except urllib.error.HTTPError as he:
                    row["status"] = "DOI NOT FOUND in Crossref" if he.code == 404 else f"http {he.code}"
            else:
                q = urllib.parse.quote(e[:250])
                items = _http_json(f"https://api.crossref.org/works?rows=1&query.bibliographic={q}", mailto)["message"]["items"]
                if items:
                    title = (items[0].get("title") or [""])[0]
                    overlap = len(_norm(title) & _norm(e)) / max(len(_norm(title)), 1)
                    row.update(found_title=title, found_doi=items[0].get("DOI"), title_match=round(overlap, 2),
                               status="probable match" if overlap >= 0.6 else "NO CONVINCING MATCH - verify manually")
                else:
                    row["status"] = "NO MATCH - verify manually"
        except Exception as ex:  # network blocked, timeout...
            row["status"] = f"could not check ({type(ex).__name__})"
        out.append(row)
        time.sleep(0.15)
    return out


# ---------------------------------------------------------------- 5. similarity
def word_tokens(text: str) -> list[str]:
    # Local fix: keep letters, vowel signs and digits of every script (Bangla too), not only a-z.
    return "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in text.lower()).split()


def shingles(text: str, n: int) -> list[tuple]:
    toks = word_tokens(text)
    return [tuple(toks[i:i + n]) for i in range(max(0, len(toks) - n + 1))]


def corpus_similarity(body: str, corpus_dir: str, n: int = 8, self_path: str | None = None) -> dict:
    doc_sh = shingles(body, n)
    doc_set = set(doc_sh)
    if not doc_set:
        return {"ngram": n, "corpus_files": 0, "overall_pct": 0.0, "sources": []}  # Local fix: report needs these keys
    covered = set()
    sources = []
    files = [p for p in Path(corpus_dir).rglob("*")
             if p.suffix.lower() in {".pdf", ".docx", ".tex", ".txt", ".md"}
             and not (self_path and (p.resolve() == Path(self_path).resolve() or p.stem == Path(self_path).stem))]
    for f in files:
        try:
            src = extract(str(f)).text
        except Exception as ex:
            sources.append({"file": f.name, "error": str(ex)})
            continue
        common = doc_set & set(shingles(src, n))
        if not common:
            continue
        covered |= common
        # recover a few readable matched passages
        toks = word_tokens(body)
        flags = [False] * len(toks)
        for i in range(len(toks) - n + 1):
            if tuple(toks[i:i + n]) in common:
                for j in range(i, i + n):
                    flags[j] = True
        runs, start = [], None
        for i, fl in enumerate(flags + [False]):
            if fl and start is None:
                start = i
            elif not fl and start is not None:
                if i - start >= n + 4:
                    runs.append(" ".join(toks[start:i]))
                start = None
        sources.append({"file": f.name, "pct_of_manuscript": round(100 * len(common) / len(doc_set), 1),
                        "matched_passages": sorted(runs, key=len, reverse=True)[:5]})
    sources = sorted([s for s in sources if "pct_of_manuscript" in s],
                     key=lambda s: -s["pct_of_manuscript"]) + [s for s in sources if "error" in s]
    return {"ngram": n, "corpus_files": len(files),
            "overall_pct": round(100 * len(covered) / len(doc_set), 1), "sources": sources}


def spot_check_sentences(body_paras: list[str], k: int = 10) -> list[str]:
    cands = []
    for p in body_paras:
        for s in sentences(p):
            w = s.split()
            if not (18 <= len(w) <= 45):
                continue
            digits = sum(ch.isdigit() for ch in s) / len(s)
            if digits > 0.05 or "[ref]" in s or "[math]" in s:
                continue
            long_words = sum(len(x) >= 8 for x in w) / len(w)
            cands.append((long_words, s.strip()))
    cands.sort(reverse=True)
    picked, seen = [], set()
    for _, s in cands:
        key = s[:40]
        if key not in seen:
            picked.append(s)
            seen.add(key)
        if len(picked) >= k:
            break
    return picked


# ---------------------------------------------------------------- report
def esc(s) -> str:
    return html.escape(str(s))


def render_html(r: dict) -> str:
    lvl_col = {"high": "#d9485f", "medium": "#e8a33d", "low": "#3aa76d", "ok": "#3aa76d"}
    hid = r["hidden_text"]
    ai = r["ai_signals"]
    tort = r["tortured_phrases"]
    refs = r["references"]
    sim = r.get("similarity")

    def card(title, status, body):
        c = lvl_col.get(status, "#6b7280")
        return (f'<section class="card"><h2><span class="dot" style="background:{c}"></span>{esc(title)}'
                f'<span class="tag" style="border-color:{c};color:{c}">{esc(status)}</span></h2>{body}</section>')

    # hidden
    hb = ""
    if hid["possible_prompt_injection"]:
        hb += "<h3>Possible prompt-injection text</h3><ul>" + "".join(
            f"<li><b>{esc(x['where'])}</b>: <code>{esc(x['match'])}</code></li>" for x in hid["possible_prompt_injection"]) + "</ul>"
    if hid["docx_hidden_runs"]:
        hb += "<h3>Hidden / invisible-format text in Word file</h3><ul>" + "".join(
            f"<li>{esc(x['where'])} - {esc(', '.join(x['reasons']))}: <code>{esc(x['text'])}</code></li>" for x in hid["docx_hidden_runs"]) + "</ul>"
    if hid["invisible_counts"]:
        hb += "<h3>Invisible Unicode characters</h3><ul>" + "".join(
            f"<li>{esc(k)}: {v}</li>" for k, v in hid["invisible_counts"].items()) + "</ul>"
        hb += "<p class='muted'>Examples (&#9608; marks the character):</p><ul>" + "".join(
            f"<li><code>{esc(s['char'])}</code> ...{esc(s['context'])}...</li>" for s in hid["invisible_samples"][:6]) + "</ul>"
    if hid["homoglyph_words"]:
        hb += "<h3>Mixed-script words (homoglyphs)</h3><p>" + esc(", ".join(hid["homoglyph_words"])) + "</p>"
    if hid["unusual_spaces"]:
        hb += "<p class='muted'>Unusual spaces (usually harmless, from copy-paste): " + esc(
            ", ".join(f"{k} x{v}" for k, v in hid["unusual_spaces"].items())) + "</p>"
    hb = hb or "<p>No hidden characters, hidden text or injection phrases found.</p>"

    # tortured
    tb = ("<table><tr><th>Found</th><th>Standard term</th><th>Context</th></tr>" + "".join(
        f"<tr><td><b>{esc(t['found'])}</b></td><td>{esc(t['expected'])}</td><td class='ctx'>...{esc(t['context'])}...</td></tr>" for t in tort)
          + "</table>") if tort else "<p>No known tortured phrases found.</p>"
    t_status = "high" if len(tort) >= 3 else "medium" if tort else "ok"

    # ai
    s = ai["summary"]
    bar = (f"<div class='bar'><div style='width:{s['pct_words_high']}%;background:{lvl_col['high']}'></div>"
           f"<div style='width:{s['pct_words_medium']}%;background:{lvl_col['medium']}'></div>"
           f"<div style='width:{s['pct_words_low']}%;background:{lvl_col['low']}'></div></div>"
           f"<p><b>{s['pct_words_high']}%</b> of scored words in high-signal paragraphs, "
           f"<b>{s['pct_words_medium']}%</b> medium, {s['pct_words_low']}% low "
           f"({s['paragraphs_scored']} paragraphs of 40+ words scored; ZipPy "
           f"{'on' if s['zippy_available'] else 'NOT installed - lexical/burstiness signals only'}).</p>"
           "<p class='muted'>This is an indicator of where to look, not a probability that AI wrote the text. "
           "Formulaic technical prose (methods, standards, non-native English) can score high.</p>")
    rows = "".join(
        f"<tr><td>{p['index'] + 1}</td><td><span class='pill' style='background:{lvl_col[p['level']]}'>{p['level']}</span></td>"
        f"<td class='ctx'>{esc(p['preview'])}<br><span class='muted'>{esc('; '.join(p['reasons']) or 'no strong signals')}</span></td></tr>"
        for p in sorted(ai["paragraphs"], key=lambda x: -x["points"]) if p["level"] != "low")
    ab = bar + (("<table><tr><th>#</th><th>Level</th><th>Paragraph & reasons</th></tr>" + rows + "</table>") if rows
                else "<p>No paragraphs reached medium or high.</p>")
    a_status = "high" if s["pct_words_high"] >= 30 else "medium" if (s["pct_words_high"] + s["pct_words_medium"]) >= 25 else "low"

    # refs
    rb = f"<p>{refs['count']} reference entries detected.</p>"
    nc = refs["citation_consistency"]
    if nc.get("style") == "numeric":
        rb += (f"<p>Numeric citations: {nc['cited_count']} distinct numbers cited.</p>"
               + (f"<p><b>Cited but not in list:</b> {esc(nc['cited_but_missing_from_list'])}</p>" if nc["cited_but_missing_from_list"] else "")
               + (f"<p><b>Listed but never cited:</b> {esc(nc['listed_but_never_cited'])}</p>" if nc["listed_but_never_cited"] else ""))
    bad = []
    if refs.get("verification"):
        bad = [v for v in refs["verification"] if v["status"] not in ("ok", "probable match")]
        rb += "<table><tr><th>#</th><th>Status</th><th>Entry</th></tr>" + "".join(
            f"<tr><td>{v['n']}</td><td>{esc(v['status'])}</td><td class='ctx'>{esc(v['entry'])}"
            + (f"<br><span class='muted'>Crossref: {esc(v.get('found_title', ''))}</span>" if v.get("found_title") else "")
            + "</td></tr>" for v in refs["verification"]) + "</table>"
    else:
        rb += "<p class='muted'>Online verification not run (use --verify-refs).</p>"
    r_status = "high" if any("NOT FOUND" in v["status"] or "DIFFERENT" in v["status"] for v in bad) or nc.get("cited_but_missing_from_list") \
        else "medium" if bad or nc.get("listed_but_never_cited") else "ok"

    # similarity
    if sim:
        sb = f"<p>Overall overlap with local corpus ({sim['corpus_files']} files, {sim['ngram']}-word shingles): <b>{sim['overall_pct']}%</b></p>"
        sb += "<table><tr><th>Source</th><th>%</th><th>Longest matches</th></tr>" + "".join(
            f"<tr><td>{esc(x['file'])}</td><td>{x.get('pct_of_manuscript', 'err')}</td><td class='ctx'>"
            + "<br>".join(esc(m[:300]) for m in x.get("matched_passages", [])) + "</td></tr>" for x in sim["sources"][:15]) + "</table>"
        s_status = "high" if sim["overall_pct"] >= 25 else "medium" if sim["overall_pct"] >= 10 else "ok"
    else:
        sb, s_status = "<p class='muted'>No local corpus given (use --corpus DIR).</p>", "n/a"
    sb += "<h3>Sentences to spot-check on the web</h3><ol>" + "".join(
        f"<li>{esc(x)}</li>" for x in r["spot_check_sentences"]) + "</ol>"
    if r.get("web_spot_check"):
        sb += "<h3>Web spot-check results</h3><ul>" + "".join(
            f"<li>{esc(w.get('sentence', '')[:120])} - <b>{esc(w.get('result', ''))}</b></li>" for w in r["web_spot_check"]) + "</ul>"

    meta = r["meta"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Integrity Report</title>
<style>
:root{{--bg:#f7f7f5;--fg:#1d1d1b;--card:#fff;--muted:#6b6b66;--line:#e4e4df}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151614;--fg:#ececea;--card:#1f201e;--muted:#9a9a94;--line:#333430}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:960px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:18px;margin:0 0 10px;display:flex;align-items:center;gap:8px}}
h3{{font-size:14px;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin:14px 0}}
.dot{{width:10px;height:10px;border-radius:50%;display:inline-block}}
.tag{{margin-left:auto;font-size:12px;border:1px solid;border-radius:99px;padding:1px 10px}}
.pill{{color:#fff;border-radius:99px;padding:1px 8px;font-size:12px}}
.muted{{color:var(--muted);font-size:13px}} code{{font-size:12.5px;word-break:break-word}}
table{{width:100%;border-collapse:collapse;font-size:13.5px}} th,td{{text-align:left;padding:7px 6px;border-top:1px solid var(--line);vertical-align:top}}
.ctx{{max-width:620px;word-break:break-word}} .bar{{display:flex;height:12px;border-radius:6px;overflow:hidden;background:var(--line);margin:6px 0}}
.note{{border-left:3px solid #e8a33d;padding:8px 12px;background:var(--card);border-radius:6px}}
</style></head><body><main>
<h1>Paper Integrity Report</h1>
<p class="muted">{esc(meta['file'])} &middot; {meta['words']} words &middot; {meta['paragraphs']} paragraphs &middot; generated {esc(meta['generated'])}</p>
<p class="note">Signals for human review, not verdicts. No open-source tool reproduces Turnitin/iThenticate databases or can prove AI authorship.</p>
{card('Hidden characters & hidden text', hid['severity'], hb)}
{card('Tortured phrases', t_status, tb)}
{card('AI-writing signals', a_status, ab)}
{card('References', r_status, rb)}
{card('Similarity', s_status, sb)}
<p class="muted">paper-integrity-check &middot; ZipPy (thinkst/zippy, MIT) &middot; tortured-phrase method after Cabanac et al. 2021</p>
</main></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", default="integrity_report")
    ap.add_argument("--verify-refs", action="store_true", help="check DOIs/metadata on Crossref (needs internet)")
    ap.add_argument("--mailto", default=None, help="email for Crossref polite pool (optional)")
    ap.add_argument("--max-refs", type=int, default=150)
    ap.add_argument("--corpus", default=None, help="folder of papers to compare against")
    ap.add_argument("--ngram", type=int, default=8)
    a = ap.parse_args()

    ex = extract(a.file)
    body_paras, ref_entries = split_body_refs(ex.paragraphs)
    body = "\n\n".join(body_paras)
    print(f"[1/5] extracted {len(ex.text.split())} words, {len(ref_entries)} references")

    report = {"meta": {"file": Path(a.file).name, "kind": ex.kind, "words": len(ex.text.split()),
                       "paragraphs": len(ex.paragraphs), "warnings": ex.warnings,
                       "generated": time.strftime("%Y-%m-%d %H:%M")}}
    report["hidden_text"] = check_hidden(ex.text, ex.hidden_runs)
    print(f"[2/5] hidden text: {report['hidden_text']['severity']}")
    report["tortured_phrases"] = check_tortured(body)
    print(f"[3/5] tortured phrases: {len(report['tortured_phrases'])}")
    rows, summ = ai_signals(body_paras)
    report["ai_signals"] = {"summary": summ, "paragraphs": rows}
    print(f"[4/5] AI signals: {summ['pct_words_high']}% high, {summ['pct_words_medium']}% medium")
    report["references"] = {"count": len(ref_entries), "entries": ref_entries,
                            "citation_consistency": numeric_citation_check(body, len(ref_entries))}
    if a.verify_refs and ref_entries:
        report["references"]["verification"] = verify_refs(ref_entries, a.mailto, a.max_refs)
    report["similarity"] = corpus_similarity(body, a.corpus, a.ngram, a.file) if a.corpus else None
    report["spot_check_sentences"] = spot_check_sentences(body_paras)
    print("[5/5] references & similarity done")

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "report.html").write_text(render_html(report), encoding="utf-8")
    print(f"wrote {out / 'report.json'} and {out / 'report.html'}")


if __name__ == "__main__":
    # Local fix: Windows defaults to cp1252, which cannot print non-Latin text.
    sys.stdout.reconfigure(encoding="utf-8")
    main()
