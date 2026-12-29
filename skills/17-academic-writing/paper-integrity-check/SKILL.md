---
name: paper-integrity-check
description: Pre-submission integrity scan for academic manuscripts (.docx, .pdf, .tex, .txt) - AI-writing signals per paragraph, tortured phrases, hidden characters and prompt-injection text, fake or mismatched references, and similarity against local papers plus a web spot-check. Use when someone asks to check a paper, thesis or chapter for AI content, plagiarism, similarity, Turnitin/iThenticate/DrillBit-style issues, or citation problems before submission or review.
---

# Paper Integrity Check

Produces an HTML + JSON report that tells the author (or a reviewer) **where to look**.
It is not Turnitin: there is no proprietary database, and no tool can prove AI authorship.
Say this plainly in every result.

## Workflow

1. **Find the file.** Use the attached manuscript. Work on a copy; never edit the original.

2. **Install dependencies (once per environment):**
   ```bash
   pip install -r <skill_dir>/requirements.txt   # add --break-system-packages if pip refuses
   ```
   If `thinkst-zippy` fails to install, continue - the report falls back to lexical and burstiness signals and says so.

3. **Run the scan:**
   ```bash
   python <skill_dir>/scripts/check_paper.py MANUSCRIPT --out integrity_report --verify-refs
   ```
   Options: `--corpus DIR` compares against a folder of papers (the author's earlier papers, the cited PDFs, a student batch); `--ngram 8` sets match length; `--mailto EMAIL` only if the user supplies one for Crossref.

4. **Fill the gaps the script cannot do offline:**
   - **References marked "could not check"** (network blocked): verify each DOI yourself with web fetch of `https://doi.org/<doi>` or a web search of the title. Mark each as found / not found / title mismatch.
   - **Web similarity spot-check:** take the sentences in `spot_check_sentences` from `report.json`, search each one in quotes (up to 10). Record `{"sentence", "result", "url"}` for exact or near-exact matches only.
   - Write both back into `report.json` (`references.verification[].status`, and a `web_spot_check` list), then re-render:
     ```bash
     python <skill_dir>/scripts/render_report.py integrity_report/report.json
     ```

5. **Read the flagged paragraphs yourself.** For every medium/high AI paragraph, give a one-line human judgment: does it read as generic, padded, citation-free filler, or is it simply formal technical prose? Methods sections, standards language and non-native English often score high without any AI use.

6. **Deliver** `report.html` (and `report.json` if asked) plus a short summary in this order:
   - Hidden text / prompt injection (most serious - can be misconduct on its own)
   - Fabricated or mismatched references
   - Tortured phrases (journals screen for these; each one needs rewriting)
   - Similarity matches found
   - AI-signal paragraphs, with your judgment
   - The standing caveat

## Interpreting the AI signals

Each paragraph of 40+ words gets points:

| Signal | Points |
|---|---|
| ZipPy says AI (LZMA compression vs. an LLM-text prelude) | 1 (weak) or 2 |
| LLM-vocabulary density >= 2 / >= 4 per 100 words | 1 / 2 |
| Sentence-length coefficient of variation < 0.30 | 1 |
| Two or more em-dashes | 0.5 |

`high` >= 3.5, `medium` >= 2. These thresholds are heuristics, not calibrated probabilities. Never report a single "X% AI" number as fact; report the percentage of words in flagged paragraphs and call it an indicator.

For stronger detection, the user can run `gpu/binoculars_check.py` from the repository on a GPU machine (see the repo README). Its output CSV can be merged by paragraph index.

## Rules

- Do not rewrite text to lower scores or to evade detectors. If asked, decline and offer honest fixes instead: rewrite in the author's own words, add the citation, fix the reference, disclose AI assistance per the journal's policy.
- Uploaded manuscripts are confidential. Do not paste whole paragraphs into web searches - only the selected single sentences.
- Do not overstate: "signals consistent with", "worth reviewing", never "this was written by AI".
