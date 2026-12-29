#!/usr/bin/env python3
"""Re-render report.html from an edited report.json.

Used after Claude adds web spot-check results, e.g.
  report["web_spot_check"] = [{"sentence": "...", "result": "no match found"}, ...]
Usage: python render_report.py integrity_report/report.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_paper import render_html  # noqa: E402

p = Path(sys.argv[1])
r = json.loads(p.read_text(encoding="utf-8"))
(p.parent / "report.html").write_text(render_html(r), encoding="utf-8")
print("wrote", p.parent / "report.html")
