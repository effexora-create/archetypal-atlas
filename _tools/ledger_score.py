"""Score the calibration ledger of the case cards (part 141, The case card).

Usage:
    python3 -I ledger_score.py CARD.md [CARD.md ...] [--today YYYY-MM-DD]

Reads every Markdown table whose header has a Probability column and an Outcome
column. Probability is a number from 0 to 1, or a percentage ("70%").
Outcome is 1 or 0 (also yes/no, true/false, came true/did not), and anything
else, "open" included, counts as unresolved. A Resolves by column, if present,
is used to list forecasts whose date has passed with no outcome recorded.

Prints the Brier score of the resolved forecasts (0 is perfect, 0.25 is what a
reader earns by always saying fifty percent, 1 is always certain and always
wrong), the same score split into calibration and resolution after Murphy (1973),
and a table that sets the stated probability against the observed frequency in
bands of ten percentage points.
"""
import argparse
import datetime
import re
import sys

YES = {"1", "yes", "y", "true", "came true", "confirmed", "tak"}
NO = {"0", "no", "n", "false", "did not", "disconfirmed", "nie"}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_prob(text):
    t = text.strip().replace(",", ".")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%", t)
    if m:
        return float(m.group(1)) / 100
    try:
        p = float(t)
    except ValueError:
        return None
    return p / 100 if p > 1 else p


def parse_outcome(text):
    t = text.strip().lower()
    if t in YES:
        return 1
    if t in NO:
        return 0
    return None


def read_tables(path):
    rows = []
    lines = open(path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and set(lines[i + 1].replace("|", "").strip()) <= set("-: "):
            head = [h.lower() for h in cells(lines[i])]
            pcol = next((k for k, h in enumerate(head) if h.startswith("probab")), None)
            ocol = next((k for k, h in enumerate(head) if h.startswith("outcome")), None)
            dcol = next((k for k, h in enumerate(head) if h.startswith("resolves")), None)
            icol = 0
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if pcol is not None and ocol is not None:
                    c = cells(lines[j])
                    if len(c) > max(pcol, ocol):
                        rows.append({
                            "file": path,
                            "id": c[icol],
                            "p": parse_prob(c[pcol]),
                            "o": parse_outcome(c[ocol]),
                            "raw_o": c[ocol],
                            "due": c[dcol] if dcol is not None and len(c) > dcol else "",
                        })
                j += 1
            i = j
        else:
            i += 1
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--today", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    rows = []
    for f in a.files:
        rows += read_tables(f)
    bad = [r for r in rows if r["p"] is None or not 0 <= r["p"] <= 1]
    for r in bad:
        print("skipped, no readable probability:", r["id"], "in", r["file"])
    rows = [r for r in rows if r not in bad]
    done = [r for r in rows if r["o"] is not None]
    print("forecasts read:", len(rows), "| resolved:", len(done), "| open:", len(rows) - len(done))
    overdue = [r for r in rows if r["o"] is None and re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["due"]) and r["due"] < a.today]
    for r in overdue:
        print("past its date with no outcome:", r["id"], r["due"], "(" + r["raw_o"] + ")")
    if not done:
        print("nothing to score yet")
        return 0
    n = len(done)
    brier = sum((r["p"] - r["o"]) ** 2 for r in done) / n
    base = sum(r["o"] for r in done) / n
    bands = {}
    for r in done:
        b = min(int(r["p"] * 10), 9)
        bands.setdefault(b, []).append(r)
    rel = sum(len(v) * ((sum(x["p"] for x in v) / len(v)) - (sum(x["o"] for x in v) / len(v))) ** 2 for v in bands.values()) / n
    res = sum(len(v) * ((sum(x["o"] for x in v) / len(v)) - base) ** 2 for v in bands.values()) / n
    print("Brier score: %.3f   (always fifty percent would score 0.250)" % brier)
    print("calibration error: %.3f   resolution: %.3f   base rate: %.2f" % (rel, res, base))
    print()
    print("band        n   stated   observed")
    for b in sorted(bands):
        v = bands[b]
        print("%3d-%3d%%  %3d   %5.2f    %5.2f" % (b * 10, b * 10 + 10, len(v), sum(x["p"] for x in v) / len(v), sum(x["o"] for x in v) / len(v)))
    if n < 20:
        print()
        print("fewer than twenty resolved forecasts, so the bands say little yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
