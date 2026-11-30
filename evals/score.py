#!/usr/bin/env python3
"""Deterministic eval scorer for spluft-research-skill (no LLM, no network).

Usage:
    python3 score.py TASK.json --report PATH [--scratchpad PATH] [--rundir DIR]
                          [--dump-judge-prompt OUT.md]

Deterministic part: gold coverage (any_of substring on the report text, casefold;
or any evidence_url present), anti-pattern hits (regex), length metrics, and -
when --rundir is given - scripts/ledger_lint.py --json embedded verbatim.
Semantic axes are NOT scored here: --dump-judge-prompt writes the packet for the
strong-model judge per rubric.md. Exit: 0 clean, 1 something missed/hit.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONC_RES = r"##\s*(Выводы|Conclusions|Executive summary|Резюме)\b"


def section(text, header_re):
    m = re.search(header_re, text)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task")
    ap.add_argument("--report", required=True)
    ap.add_argument("--scratchpad")
    ap.add_argument("--rundir")
    ap.add_argument("--dump-judge-prompt")
    a = ap.parse_args()

    task = json.load(open(a.task, encoding="utf-8"))
    report = open(a.report, encoding="utf-8").read()
    scratch = open(a.scratchpad, encoding="utf-8").read() if a.scratchpad else ""
    hay = (report + "\n" + scratch).casefold()

    gold_out, matched = [], 0
    for g in task["gold"]:
        hit_sub = next((s for s in g.get("any_of", []) if s.casefold() in hay), None)
        hit_url = next((u for u in g.get("urls", []) if u in report + scratch), None)
        ok = bool(hit_sub or hit_url)
        matched += ok
        gold_out.append({"id": g["id"], "claim": g["claim"], "matched": ok,
                         "via": hit_sub or hit_url})
    anti = [p for p in task.get("anti", []) if re.search(p, report, re.I)]

    words = len(report.split())
    conc_words = len(section(report, CONC_RES).split())
    lint = None
    if a.rundir:
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "ledger_lint.py"),
                            a.rundir, "--json"], capture_output=True, text=True)
        lines = [ln for ln in r.stdout.splitlines() if ln.startswith("{")]
        lint = json.loads(lines[-1]) if lines else {"raw": r.stdout, "exit": r.returncode}

    coverage = matched / len(task["gold"])
    clean = coverage == 1.0 and not anti and (lint is None or lint.get("exit", 0) == 0)
    out = {"task": task["id"], "split": task["split"],
           "time_sensitive": task.get("time_sensitive", False),
           "coverage": round(coverage, 3), "gold": gold_out, "anti_hits": anti,
           "report_words": words, "exec_summary_words": conc_words,
           "length_ok": 1500 <= words <= 5000 and conc_words <= 300,
           "lint": lint, "deterministic_clean": clean}
    print(json.dumps(out, ensure_ascii=False, indent=1))

    if a.dump_judge_prompt:
        with open(a.dump_judge_prompt, "w", encoding="utf-8") as f:
            f.write("# Judge packet\n\nScore per ../rubric.md, output JSON, aggregate = min(axis).\n\n")
            f.write(f"## Task\n```json\n{json.dumps(task, ensure_ascii=False, indent=1)}\n```\n\n")
            f.write(f"## Deterministic score\n```json\n{json.dumps(out, ensure_ascii=False, indent=1)}\n```\n\n")
            f.write(f"## report.md\n\n{report}\n")
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
