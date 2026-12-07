#!/usr/bin/env python3
"""Archetypal Atlas - entry audit.

Measures how far the body of an entry has drifted from lived experience into
history and catalogue, for the daily review and for any build that rewrites or
writes entries (part 149, The craft of a body). It needs nothing but Python and
the parts, so it runs in any session that has the folder or the repository.

It counts what can be counted. It cannot tell whether a paragraph is true to an
archetype or whether a reader will find themselves in it, and a good score
proves neither. Use it to choose what to read closely and to find the
sentences a revision should look at first.

Usage (from "Claude outputs" or the repository root)
  python3 -I _tools/entry_audit.py rank [--top 40] [--part N ...] [--min-words 600]
      Ranks the entries of the layer parts by how much of their body is carried
      by dates, citations and names and how little by a person's life.
  python3 -I _tools/entry_audit.py check FILE [FILE ...]
      Audits each entry in a markdown file (a part, a pending document, a draft)
      or, if the file has no entry heading, the whole text as one body, and
      lists the sentences to look at.

What is measured in a body (the text between the kin line and the card or the
eleven fields), each per 1,000 words
  dates     years and centuries named
  cites     parentheses that hold a year, the citation habit of the atlas
  names     capitalised words inside a sentence, a rough count of the people,
            places, books and traditions the body names
  life      words of the body, the senses, the home, work, kin and the day
  people    a person, someone, you, a woman, a child and the like
  speech    first-person words, the inner voice of the one who lives it
  explain   sentences that tell the reader what the archetype means instead of
            showing it (The archetype ..., In a life ..., A reader can ...)
  lists     sentences with five or more commas, the catalogue habit
  evenness  the spread of sentence lengths, low when every sentence runs alike
The history load is dates + 2 x cites + names / 3, the presence is life +
2 x people + speech, and the drift is the load divided by the presence.
"""
import math
import os
import re
import statistics
import sys

YEAR = re.compile(r"\b(?:1[0-9]{3}|20[0-2][0-9])s?\b|\b\d{1,2}(?:st|nd|rd|th)[- ]century\b|\b(?:BCE|BC|CE|AD)\b", re.I)
CITE = re.compile(r"\([^()\n]*\b(?:1[0-9]{3}|20[0-2][0-9])\b[^()\n]*\)")
WORD = re.compile(r"[A-Za-zÀ-ÿĀ-žḀ-ỿ][A-Za-zÀ-ÿĀ-žḀ-ỿ'’-]*")
SENT_SPLIT = re.compile(r"(?<=[.!?])[\"”’*)]*\s+(?=[\"“*(]*[A-ZĀ-ŽÀ-Þ0-9])")
EXPLAIN = re.compile(
    r"^(?:\*?)(?:The archetype|This archetype|In a life|In a reading|A reader|The reader|"
    r"The practical|The lesson|The point|This is why|What this means|The figure teaches|"
    r"The entry|Read inward|Read as)\b")

LIFE = set("""
hand hands finger fingers palm palms wrist arm arms shoulder shoulders neck throat jaw mouth lips tongue teeth
face cheek cheeks eye eyes eyelids brow forehead ear ears head hair skin chest breast breasts ribs heart lungs
breath breathe breathes breathing breathless stomach belly gut back spine hips legs leg knee knees feet foot
toes heel blood pulse sweat sweating tears tear crying cry cries weep weeps wept laugh laughs laughed laughter
tired tiredness exhausted sleep sleeps slept sleepless asleep awake wake wakes woke dream dreams dreamt
hungry hunger thirst thirsty ache aches aching pain sore itch shiver shivers tremble trembles numb dizzy
cold warm warmth heat hot chill smell smells scent taste tastes bitter sweet salt touch touches touched
hold holds held hug hugs kiss kisses stroke
kitchen bed beds bedroom bathroom table tables door doors window windows stairs room rooms house home flat
garden balcony car bus train tram street streets shop supermarket office desk computer laptop screen phone
phones message messages text texts email inbox call calls calendar clock alarm keys coat shoes bag
coffee tea bread soup dinner breakfast lunch meal meals plate cup glass kettle fridge sink dishes laundry
job work works worked boss colleague colleagues meeting meetings deadline salary money rent bill bills debt
school class classroom teacher exam homework hospital doctor nurse clinic pharmacy waiting
mother mothers mum mom father fathers dad parent parents child children kid kids son sons daughter daughters
baby babies brother brothers sister sisters grandmother grandmothers grandfather grandfathers grandma grandpa
aunt uncle cousin wife husband partner partners lover lovers boyfriend girlfriend friend friends neighbour
neighbours neighbor neighbors stranger strangers family families couple marriage divorce wedding funeral
morning mornings evening evenings night nights midnight noon afternoon weekend weekends sunday monday
birthday birthdays holiday holidays winter summer autumn spring rain
afraid fear fears ashamed shame angry anger lonely loneliness alone relief longing jealous jealousy
embarrassed guilty guilt calm restless anxious anxiety panic hope hopeful grief grieving miss misses missed
love loves loved loving hate hates tender tenderness proud pride bored boredom
""".split())

PEOPLE = re.compile(
    r"\b(?:you|your|yours|yourself|a person|the person|someone|somebody|anyone|people|"
    r"a woman|a man|a girl|a boy|a child|a mother|a father|an old|a young|a friend|"
    r"she|he|her|him|they|them)\b", re.I)
FIRST = re.compile(r"\b(?:I|I'm|I’ve|I've|I'll|I’d|I'd|me|my|mine|myself)\b")
STOP_CAPS = {"I", "I'm", "I've", "I'll", "I'd", "I’m", "I’ve", "God", "OK"}

PART_RE = re.compile(r"^(\d+) - .*\.md$")


def layer_part(num):
    return 10 <= num <= 139 or 150 <= num <= 159


def entries(text):
    """Yield (name, body) for each ### entry that has a card or eleven fields."""
    lines = text.split("\n")
    heads = [i for i, l in enumerate(lines) if l.startswith("### ")]
    heads.append(len(lines))
    for a, b in zip(heads, heads[1:]):
        seg = lines[a:b]
        name = seg[0][4:].strip()
        stop = None
        for j, l in enumerate(seg):
            if l.startswith("**Core principle:**") or l.startswith("#### The ground in eleven fields") \
                    or l.startswith("#### The six fields"):
                stop = j
                break
        if stop is None:
            continue
        start = 1
        while start < stop and (not seg[start].strip() or seg[start].startswith("*")
                                and seg[start].rstrip().endswith("*") and start <= 2):
            start += 1
        yield name, "\n".join(seg[start:stop])


def sentences(body):
    out = []
    for para in re.split(r"\n\s*\n", body):
        para = para.strip()
        if not para or para.startswith("#") or para.startswith("|") or para.startswith("---"):
            continue
        para = re.sub(r"\s+", " ", para)
        out.extend(s.strip() for s in SENT_SPLIT.split(para) if s.strip())
    return out


TAG = re.compile(r"\[[A-Z][A-Za-z/ ]{0,12}\]")


def proper_names(sent, own):
    words = WORD.findall(TAG.sub(" ", sent))
    found = []
    for k, w in enumerate(words):
        if k == 0:
            continue
        if w[0].isupper() and w not in STOP_CAPS and w.lower() not in own:
            found.append(w)
    return found


def measure(name, body):
    sents = sentences(body)
    words = WORD.findall(body)
    n = max(1, len(words))
    own = {w.lower() for w in WORD.findall(name)}
    per = 1000.0 / n
    dates = len(YEAR.findall(body))
    cites = len(CITE.findall(body))
    names = sum(len(proper_names(s, own)) for s in sents)
    life = sum(1 for w in words if w.lower() in LIFE)
    people = len(PEOPLE.findall(body))
    speech = len(FIRST.findall(body))
    explain = [s for s in sents if EXPLAIN.match(s)]
    lists = [s for s in sents if s.count(",") >= 5]
    lens = [len(WORD.findall(s)) for s in sents] or [0]
    mean = statistics.mean(lens)
    sd = statistics.pstdev(lens) if len(lens) > 1 else 0.0
    m = {
        "words": len(words),
        "dates": dates * per, "cites": cites * per, "names": names * per,
        "life": life * per, "people": people * per, "speech": speech * per,
        "explain": len(explain), "lists": len(lists),
        "sent_mean": mean, "evenness": (sd / mean) if mean else 0.0,
        "_explain": explain, "_lists": lists, "_sents": sents, "_own": own,
    }
    m["load"] = m["dates"] + 2 * m["cites"] + m["names"] / 3
    m["presence"] = m["life"] + 2 * m["people"] + m["speech"]
    m["drift"] = m["load"] / max(1.0, m["presence"])
    return m


def part_files(root):
    out = []
    for f in sorted(os.listdir(root)):
        mm = PART_RE.match(f)
        if mm and layer_part(int(mm.group(1))):
            out.append((int(mm.group(1)), f))
    return sorted(out)


def rank(args):
    top, parts, minw, root = 40, set(), 600, "."
    i = 0
    while i < len(args):
        if args[i] == "--top":
            top = int(args[i + 1]); i += 2
        elif args[i] == "--part":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                parts.add(int(args[i])); i += 1
        elif args[i] == "--min-words":
            minw = int(args[i + 1]); i += 2
        else:
            root = args[i]; i += 1
    rows = []
    for num, f in part_files(root):
        if parts and num not in parts:
            continue
        text = open(os.path.join(root, f), encoding="utf-8").read()
        for name, body in entries(text):
            m = measure(name, body)
            if m["words"] >= minw:
                rows.append((m["drift"], num, name, m))
    rows.sort(key=lambda r: -r[0])
    allm = [r[3] for r in rows]
    if allm:
        print("Entries measured: %d. Median per 1,000 words: dates %.1f, cites %.1f, names %.1f, "
              "life %.1f, people %.1f, drift %.2f" % (
                  len(allm), med(allm, "dates"), med(allm, "cites"), med(allm, "names"),
                  med(allm, "life"), med(allm, "people"), med(allm, "drift")))
    print("drift  part  words  dates cites names  life people speech  explain lists  entry")
    for drift, num, name, m in rows[:top]:
        print("%5.2f  %4d  %5d  %5.1f %5.1f %5.1f %5.1f %6.1f %6.1f  %7d %5d  %s" % (
            drift, num, m["words"], m["dates"], m["cites"], m["names"], m["life"],
            m["people"], m["speech"], m["explain"], m["lists"], name))


def med(ms, k):
    return statistics.median(m[k] for m in ms)


def check(files):
    for f in files:
        text = open(f, encoding="utf-8").read()
        found = list(entries(text))
        if not found:
            body = re.sub(r"^#\s.*$", "", text, flags=re.M)
            found = [(os.path.splitext(os.path.basename(f))[0], body)]
        for name, body in found:
            m = measure(name, body)
            print("== %s  (%s)" % (name, os.path.basename(f)))
            print("words %d | per 1,000 words: dates %.1f, cites %.1f, names %.1f | life %.1f, people %.1f, "
                  "speech %.1f | drift %.2f | sentence mean %.1f words, evenness %.2f" % (
                      m["words"], m["dates"], m["cites"], m["names"], m["life"], m["people"],
                      m["speech"], m["drift"], m["sent_mean"], m["evenness"]))
            flagged = []
            for s in m["_sents"]:
                why = []
                if YEAR.search(s):
                    why.append("date")
                if CITE.search(s):
                    why.append("citation")
                if EXPLAIN.match(s):
                    why.append("explains")
                if s.count(",") >= 5:
                    why.append("list")
                if len(WORD.findall(s)) > 45:
                    why.append("long")
                if why:
                    flagged.append((why, s))
            names = {}
            for s in m["_sents"]:
                for w in proper_names(s, m["_own"]):
                    names[w] = names.get(w, 0) + 1
            if names:
                print("names inside sentences: " + ", ".join(
                    "%s%s" % (w, "" if c == 1 else " x%d" % c) for w, c in sorted(names.items(), key=lambda x: -x[1])))
            for why, s in flagged:
                print("  [%s] %s" % (", ".join(why), s if len(s) < 260 else s[:257] + "..."))
            print()


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("rank", "check"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "rank":
        rank(sys.argv[2:])
    else:
        if len(sys.argv) < 3:
            print("check needs a file")
            sys.exit(1)
        check(sys.argv[2:])


if __name__ == "__main__":
    main()
