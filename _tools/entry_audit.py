#!/usr/bin/env python3
"""Archetypal Atlas - entry audit.

Finds the entries that stand furthest from the infinitive form of part 149, and
in a draft the sentences to look at first. Needs nothing but Python and the
parts, so it runs in any session that has the folder or the repository.

An entry can miss the archetype in two directions, and both of them give it
circumstances before a reading does. The FLOOD hands it to dead people, years,
titles, and places. The SCENE hands it to an invented person, an I, a you, a
named character with a kitchen. Until v3.69 this tool counted the first as a
fault and the second as a virtue, so every rewrite ran from one into the other.
Since v3.70 it counts both, and the card as well.

It counts what can be counted. A low score does not mean that an entry says
anything, and the four questions of part 149 have to be asked by a reader.

Usage (from "Claude outputs" or the repository root)
  python3 -I _tools/entry_audit.py rank [--by all|flood|scene|card] [--top 40]
                                        [--part N ...] [--min-words 200]
      Ranks the entries of the layer parts, worst first.
  python3 -I _tools/entry_audit.py check FILE [FILE ...]
      Audits each entry in a markdown file (a part, a draft) and lists the
      sentences to look at.
  python3 -I _tools/entry_audit.py worklist [--top 60]
      Prints the ranking as the lines of the waiting list in part 149.

What is measured, per 1,000 words of the body (the text between the kin line and
the card or the eleven fields, without the paragraph that says what the entry
speaks in)
  flood     years and centuries + 2 x parentheses with a year + capitalised
            words inside sentences / 3
  scene     I, me, my, we, our + you, your + a person of the story who says,
            tells, asks, writes + a name that keeps coming back
  row       sentences of the first paragraph that each open on another person,
            the opening line-up
and in the card
  stock     phrases that stand in hundreds of cards (The inflated face, The
            deflated face, Integration asks, and the flip comes when ...)
  dates     years left in Dynamics & mechanics, which belong under Sources
  echo      share of the card's rarer words that the body has used already
  labels    which of Seats, Course, Absent when, Sources are missing
"""
import os
import re
import statistics
import sys
from collections import Counter

WORD = re.compile(r"[A-Za-zÀ-ÿĀ-žḀ-ỿ][A-Za-zÀ-ÿĀ-žḀ-ỿ'’-]*")
YEAR = re.compile(
    r"\b(?:1[0-9]{3}|20[0-2][0-9])s?\b|\b\d{1,2}(?:st|nd|rd|th)[- ]century\b|"
    r"\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|"
    r"thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|"
    r"twenty-first) century\b|\b(?:BCE|BC|CE|AD)\b", re.I)
CITE = re.compile(r"\([^()\n]*\b(?:1[0-9]{3}|20[0-2][0-9])\b[^()\n]*\)")
FIRST = re.compile(r"\b(?:I|I'm|I’m|I've|I’ve|I'll|I’ll|I'd|I’d|me|my|mine|myself|we|we're|our|us|ours|ourselves)\b")
SECOND = re.compile(r"\b(?:you|your|yours|yourself|you're|you've|you'll|you'd)\b", re.I)
SAID = re.compile(r"\b(?:he|she|they|[A-Z][a-z]+) (?:said|says|told|asked|asks|tells|wrote|writes|texts|texted)\b")
SENT = re.compile(r"(?<=[.!?])[\"”’*)]*\s+(?=[\"“*(]*[A-ZĀ-ŽÀ-Þ0-9])")
LINK = re.compile(r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\([^)]*\)")
TAG = re.compile(r"\[[A-Z][A-Za-z/, ]{0,40}\]")
PERSON_OPEN = re.compile(
    r"^(?:A|An|The|One|Two|Three|On|In|At|Every|Someone|Somebody)\b[^.]{0,60}\b(?:woman|man|girl|boy|"
    r"child|mother|father|nurse|teacher|student|widow|widower|couple|friend|neighbour|farmer|engineer|"
    r"clerk|toddler|baby|infant|son|daughter|grandmother|grandfather|team|manager|boss|patient|"
    r"therapist|driver|worker|person|dancer|teenager|surgeon|seamstress|priest|soldier|year-old)\b", re.I)
CONTRAST = re.compile(r"\b(?:not just|not only|not merely|not simply|isn't just|is not just|rather than)\b", re.I)
STOCK = [
    "The inflated face", "The deflated face", "Integration asks", "is the principle of",
    "The bipolarity runs between", "and the flip comes when", "The mechanism is", "The image schemas are",
    "It appears in", "read in the atlas as the question", "In a life it is the question"]
LABELS = ["Seats", "Course", "Absent when", "Sources"]
PART_RE = re.compile(r"^(\d+) - .*\.md$")
NOT_NAMES = {"I", "I'm", "I've", "I'll", "I'd", "I’m", "I’ve", "God", "OK"}


def layer_part(num):
    return 10 <= num <= 139 or 150 <= num <= 159


def split_entries(text):
    """Yield (name, lines) for each entry under a ### heading."""
    cur = None
    for line in text.split("\n"):
        if line.startswith("### ") or line.startswith("## ") or line.startswith("---"):
            if cur:
                yield cur
            cur = None
        if line.startswith("### "):
            cur = (line[4:].strip(), [])
        elif cur is not None:
            cur[1].append(line)
    if cur:
        yield cur


def halves(lines):
    """Body paragraphs without the kin line and the speech paragraph, and the card."""
    t = LINK.sub(r"\1", "\n".join(lines))
    k = t.find("**Core principle:**")
    if k < 0:
        return None
    body, card = t[:k], t[k:]
    g = body.find("#### The ground in eleven fields")
    if g >= 0:
        body = body[:g]
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    if paras and paras[0].startswith("*"):
        paras = paras[1:]
    paras = [p for p in paras if " speaks in " not in p and " speak in " not in p
             and not p.startswith("|") and not p.startswith("---")]
    return paras, card


def sentences(paras):
    out = []
    for p in paras:
        if p.startswith("#"):
            continue
        out += [s.strip() for s in SENT.split(re.sub(r"\s+", " ", p)) if s.strip()]
    return out


def names_in(sent, own):
    ws = WORD.findall(TAG.sub(" ", sent))
    return [w for w in ws[1:] if w[0].isupper() and w not in NOT_NAMES and w.lower() not in own]


def field(card, label):
    m = re.search(r"\*\*" + re.escape(label) + r":\*\*(.*?)(?=\n\*\*[A-Z][^*\n]{2,40}:\*\*|\Z)", card, re.S)
    return m.group(1).strip() if m else None


def measure(name, lines):
    h = halves(lines)
    if h is None:
        return None
    paras, card = h
    sents = sentences(paras)
    prose = " ".join(sents)
    n = len(WORD.findall(prose))
    if n == 0:
        return None
    per = 1000.0 / n
    quiet = re.sub(r"[\"“][^\"”]{0,300}[\"”]", " ", prose)
    own = {w.lower() for w in WORD.findall(name)}
    caps = Counter(w for s in sents for w in names_in(s, own))
    dates, cites = len(YEAR.findall(prose)), len(CITE.findall(prose))
    first, second, said = len(FIRST.findall(quiet)), len(SECOND.findall(quiet)), len(SAID.findall(prose))
    back = caps.most_common(1)[0][1] if caps and dates * per < 2 else 0
    flood = (dates + 2 * cites + sum(caps.values()) / 3) * per
    scene = (first + second + said + (back if back >= 4 else 0)) * per
    opening = [p for p in paras if not p.startswith("#")][:1]
    row = sum(1 for s in SENT.split(re.sub(r"\s+", " ", opening[0])) if PERSON_OPEN.match(s)) if opening else 0
    dm = field(card, "Dynamics & mechanics") or ""
    rare = {w.lower() for w in WORD.findall(card) if len(w) > 5}
    used = {w.lower() for w in WORD.findall(prose)}
    return {
        "words": n, "flood": flood, "scene": scene, "row": row,
        "stock": sum(card.count(s) for s in STOCK), "dmdates": len(YEAR.findall(dm)),
        "dm": len(WORD.findall(dm)), "card": len(WORD.findall(card)),
        "echo": len(rare & used) / max(1, len(rare)),
        "missing": [l for l in LABELS if field(card, l) is None],
        "_sents": sents, "_own": own, "_caps": caps, "_cardtext": card, "_paras": paras,
    }


def distance(m, by):
    card = 3 * m["stock"] + 2 * m["dmdates"]
    if by == "flood":
        return m["flood"]
    if by == "scene":
        return m["scene"]
    if by == "card":
        return card
    return m["flood"] + 0.6 * m["scene"] + (6 if m["row"] >= 2 else 0) + 0.3 * card


def fault(m):
    if m["scene"] >= 12 and m["scene"] * 0.6 >= m["flood"]:
        return "scene"
    if m["flood"] >= 18:
        return "flood"
    if m["row"] >= 2:
        return "line-up"
    return "card" if m["stock"] >= 4 else "-"


def collect(root, parts, minw):
    out = []
    for f in sorted(os.listdir(root)):
        mm = PART_RE.match(f)
        if not mm or not layer_part(int(mm.group(1))):
            continue
        num = int(mm.group(1))
        if parts and num not in parts:
            continue
        for name, lines in split_entries(open(os.path.join(root, f), encoding="utf-8").read()):
            m = measure(name, lines)
            if m and m["words"] >= minw:
                out.append((num, name, m))
    return out


def options(args):
    o = {"by": "all", "top": 40, "parts": set(), "minw": 200, "root": "."}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--by":
            o["by"] = args[i + 1]; i += 2
        elif a == "--top":
            o["top"] = int(args[i + 1]); i += 2
        elif a == "--min-words":
            o["minw"] = int(args[i + 1]); i += 2
        elif a == "--part":
            i += 1
            while i < len(args) and args[i].isdigit():
                o["parts"].add(int(args[i])); i += 1
        else:
            o["root"] = a; i += 1
    return o


def rank(args):
    o = options(args)
    rows = collect(o["root"], o["parts"], o["minw"])
    rows.sort(key=lambda r: -distance(r[2], o["by"]))
    if rows:
        med = lambda k: statistics.median(r[2][k] for r in rows)
        print("Entries measured: %d. Medians: flood %.1f, scene %.1f, stock %.0f, years in the mechanics %.0f, "
              "card %.0f words" % (len(rows), med("flood"), med("scene"), med("stock"), med("dmdates"), med("card")))
        print("In the infinitive form (all four labels there): %d" % sum(1 for r in rows if not r[2]["missing"]))
    print("total  flood scene row stock years echo  part  words  fault    entry")
    for num, name, m in rows[:o["top"]]:
        print("%5.0f  %5.1f %5.1f %3d %5d %5d %3.0f%%  %4d  %5d  %-7s  %s" % (
            distance(m, "all"), m["flood"], m["scene"], m["row"], m["stock"], m["dmdates"], 100 * m["echo"],
            num, m["words"], fault(m), name))


def worklist(args):
    o = options(args)
    rows = collect(o["root"], o["parts"], o["minw"])
    rows.sort(key=lambda r: -distance(r[2], "all"))
    groups = {}
    for num, name, m in rows[:o["top"]]:
        groups.setdefault(fault(m), []).append("%s (part %d)" % (name, num))
    for k in ("scene", "flood", "line-up", "card"):
        if groups.get(k):
            print("- %s - %s" % (k, ", ".join(groups[k])))


def flags(s, own):
    why = []
    if YEAR.search(s):
        why.append("date")
    if FIRST.search(re.sub(r"[\"“][^\"”]*[\"”]", " ", s)):
        why.append("I or we")
    if SECOND.search(s):
        why.append("you")
    if CONTRAST.search(s):
        why.append("contrast")
    if len(names_in(s, own)) >= 3:
        why.append("names")
    if s.count(",") >= 6:
        why.append("list")
    if ":" in s or ";" in s:
        why.append("colon or semicolon")
    if "—" in s or "–" in s:
        why.append("long dash")
    return why


def check(files):
    for f in files:
        found = 0
        for name, lines in split_entries(open(f, encoding="utf-8").read()):
            m = measure(name, lines)
            if not m:
                continue
            found += 1
            print("== %s  (%s)" % (name, os.path.basename(f)))
            print("body %d words, card %d (mechanics %d) | flood %.1f, scene %.1f, line-up %d | card: stock %d, "
                  "years in the mechanics %d, echo %.0f%%%s" % (
                      m["words"], m["card"], m["dm"], m["flood"], m["scene"], m["row"], m["stock"], m["dmdates"],
                      100 * m["echo"], ", missing " + ", ".join(m["missing"]) if m["missing"] else ""))
            for s in m["_sents"]:
                why = flags(s, m["_own"])
                if why:
                    print("  [%s] %s" % (", ".join(why), s if len(s) < 220 else s[:217] + "..."))
        if not found:
            print("no entry with a card in " + f)


def main():
    cmds = {"rank": rank, "check": check, "worklist": worklist}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    cmds[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
