"""Part 07 of the atlas, the concept finder, generated from the data file and the entries.

  python build_finder.py "<Claude outputs>"

Reads `_data/concept finder.tsv` (kind, concept, where) and the parts.

  kind tool      - a method or a tool of the atlas, its where cell kept as written
  kind entry     - the name an entry goes by in plain words, then its images after
                   " - ", and the entry as SID|name|part (items joined by " ; ")
  kind situation - a situation of a life, and the pattern it is found by

Writes part 07 -

  Theory, method, and tools - the tool rows,
  A to Z - one alphabet of the plain names of the entries, the names of people,
      places, and tales that recur in the rows of two or more entries, and the
      situations, each with up to five entries in which it is most central, found
      in the sentence that says where an entry shows itself and in its purposes
      of appearance,
  What a client says - up to four phrases from the paragraph in which an entry
      speaks, layer by layer.

A new concept or situation is added to the data file and the part regenerated,
never written by hand (part 149, rule 8). Since v3.60.
"""

import csv, os, re, sys, datetime, unicodedata
from urllib.parse import quote

CAP_SITUATION = 5
CAP_PHRASES = 4
LAYERS = [("I", "Layer I - Substrate"), ("II", "Layer II - Principles"), ("III", "Layer III - Processes"),
          ("IV", "Layer IV - Creation"), ("V", "Layer V - Figures"), ("VI", "Layer VI - Collective and Systemic"),
          ("VII", "Layer VII - Backgrounds"), ("VIII", "Layer VIII - Symbols")]
INLINE = re.compile(r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\([^)]*\)")
# names that are not names of people, places, or tales
NOT_NAMES = {"I", "The", "A", "An", "In", "On", "Of", "And", "It", "He", "She", "We", "They", "You", "God", "Lord",
             "BCE", "CE", "January", "February", "March", "April", "May", "June", "July", "August", "September",
             "October", "November", "December", "Indian", "Chinese", "Finnish", "Polish", "English", "Greek",
             "Latin", "Japanese", "German", "French", "Russian", "Hebrew", "Arabic", "Sanskrit", "Virgin", "Ring",
             "Moody", "Pharaoh", "Christ"}
ALIASES = {"Vishnu": "Viṣṇu"}
SPEECHY = re.compile(r"\b(I|I'm|I've|I'll|I'd|me|my|mine|we|we're|we've|us|our|you|you're|your|it's|it was|they|they're|"
                     r"he|she|his|her|don't|can't|won't|didn't|nobody|everyone|everything|nothing|what|why|how|who)\b", re.I)
SUMMARY = re.compile(r"^(?:the (?:language|languages|words|sentences|grammar|voice|tongue|register|vocabulary)\b|"
                     r"sentences\b|shoulds\b|compliments\b|questions\b|a (?:language|voice|vocabulary)\b|images\b|"
                     r"two voices\b|silence\b|riddles\b|metaphors\b|commands\b|promises\b|warnings\b|plain\b|short sentences\b)", re.I)
SHOWS = re.compile(r"^(?:It|They|She|He) (?:shows?|show themselves|shows herself|shows himself|gathers?|comes?|appears?)\b")


PARTFILE, SECFILE = {}, {}   # part number -> file name, (section, file) -> anchor of the section heading in that file


def slug(text, seen):
    text = INLINE.sub(r"\1", text)
    text = re.sub(r"[*_`]", lambda m: "_" if m.group(0) == "_" else "", text)
    s = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    n = seen.get(s, 0); seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"


def norm(s):
    s = re.sub(r"\*", "", s).strip()
    s = re.sub(r"^(the|a|an)\s+", "", s, flags=re.I)
    return s.lower()


def fold(s):
    s = norm(s).replace("ł", "l").replace("Ł", "L")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"^[^a-z0-9]+", "", s.lower())


def order(num):
    n = int(num)
    return n if n < 150 else 19 + (n - 149) / 10.0     # the second block of Layer I reads after part 15


def parse(folder):
    parts = sorted((f for f in os.listdir(folder) if re.match(r"^\d+ - .*\.md$", f)), key=lambda f: order(f.split(" ")[0]))
    sections, entries, eorder = {}, {}, []
    PARTFILE.update({f.split(" ")[0]: f for f in parts})
    for f in parts:
        num = f.split(" ")[0]
        if not 10 <= int(num) < 140 and not 150 <= int(num) < 160: continue
        seen, sid, fence, cur = {}, None, False, None
        for line in open(os.path.join(folder, f), encoding="utf-8").read().split("\n"):
            if line.startswith("```"): fence = not fence
            if fence: continue
            h = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            anc = slug(h.group(2), seen) if h else None
            m = re.match(r"^## ((?:[IVX]+)\.\d+) (.*)$", line)
            if m:
                sid, cur = m.group(1), None
                SECFILE.setdefault((sid, f), anc)
                if sid not in sections:
                    title = re.sub(r"\s*\[[^\]]*\]\s*$", "", m.group(2)).strip()
                    title = re.sub(r",? (continued|part \w+)$", "", title)
                    sections[sid] = (title, f, anc)
                continue
            if line.startswith("## ") or line.startswith("> Archetypal Atlas"):
                sid, cur = None, None; continue
            if sid is None: continue
            m = re.match(r"^### (.+)$", line)
            if m:
                key = (sid, norm(m.group(1)))
                if key not in entries:
                    entries[key] = {"name": m.group(1).strip(), "file": f, "anchor": anc, "sid": sid, "lines": []}
                    eorder.append(key)
                cur = entries[key]; continue
            if cur is not None: cur["lines"].append(line)
    for k in eorder:
        entries[k]["text"] = "\n".join(entries[k]["lines"])
    return sections, entries, eorder


def link_entry(e):
    n = re.sub(r"^The ", "the ", e["name"])
    return f"[{n}]({quote(e['file'])}#{e['anchor']}) ({e['sid']})"


def name_entry(e):
    """An entry named as the kin lines name it, without a link."""
    n = re.sub(r"^The ", "the ", e["name"])
    return f"{n} ({e['sid']})"


def resolve(item, sections, entries):
    sid, nm, _ = (item.split("|") + ["", ""])[:3]
    if not nm:
        if sid in sections:
            t, f, a = sections[sid]
            return f"[{sid} {t}]({quote(f)}#{a})", None
        raise SystemExit(f"no section {sid}")
    n0 = norm(nm)
    cands = [k for k in entries if k == (sid, n0)] or \
            [k for k in entries if k[0] == sid and re.sub(r"\s*\([^)]*\)$", "", k[1]) == n0] or \
            [k for k in entries if k[1] == n0]
    if not cands:
        # a seed, a card, or a passage of a section - the section in the part the row names
        f = PARTFILE.get(_)
        if f and (sid, f) in SECFILE:
            return f"[{nm}]({quote(f)}#{SECFILE[(sid, f)]}) ({sid})", None
        if sid in sections:
            t, f, a = sections[sid]
            return f"[{nm}]({quote(f)}#{a}) ({sid})", None
        raise SystemExit(f"no entry for {item}")
    return link_entry(entries[cands[0]]), cands[0]


def speech_para(text):
    cands = [p for p in text.split("\n\n") if " speaks in " in p]
    for p in cands:
        if re.search(r"\b(?:It|They) (?:shows?|show themselves|gathers?|comes?)\b", p) or "The reader asks" in p:
            return p.replace("\n", " ")
    return cands[0].replace("\n", " ") if cands else None


def phrases(text):
    p = speech_para(text)
    if not p: return []
    after = p.split(" speaks in ", 1)[1]
    after = re.sub(r"^sentences such as\s+", "", after)
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z\"“])", after)
    body = sents[1] if SUMMARY.match(sents[0].strip()) and len(sents) > 1 else sents[0]
    if SHOWS.match(body) or body.startswith("In an image") or body.startswith("The reader asks"):
        return []
    quoted = re.findall(r"[\"“]([^\"”]+)[\"”]", body)
    if len(quoted) >= 2:
        items = quoted
    else:
        body = re.sub(r"[.!?]$", "", body.strip())
        body = re.split(r",? and in (?:the|a|an) |, and, ", body)[0]
        items = re.split(r",\s+(?:and\s+)?", body)
    out = []
    for it in items:
        it = it.strip().strip("\"“”").rstrip(",.").strip()
        if not it or it == "and" or len(it) > 70: continue
        if re.match(r"^(in the asker|the asker|in an asker|in a client)", it, re.I): continue
        out.append(it[0].lower() + it[1:] if not re.match(r"^I\b|^I'", it) else it)
    if sum(1 for x in out if SPEECHY.search(x)) < max(2, len(out) // 2):
        return []
    return out[:CAP_PHRASES]


def where_it_shows(text, purposes=True):
    """The sentence that says where an entry shows itself, and its purposes of appearance."""
    out = []
    p = speech_para(text)
    if p:
        after = p.split(" speaks in ", 1)[1]
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", after):
            if SHOWS.match(s): out.append(s); break
    m = re.search(r"\*\*Purposes of appearance:\*\*\s*(.+)", text) if purposes else None
    if m: out.append(m.group(1))
    return " ".join(out)


def main(folder):
    sections, entries, eorder = parse(folder)
    rows = list(csv.DictReader(open(os.path.join(folder, "_data", "concept finder.tsv"), encoding="utf-8"), delimiter="\t"))
    tools = [r for r in rows if r["kind"] == "tool"]
    erows = [r for r in rows if r["kind"] == "entry"]
    srows = [r for r in rows if r["kind"] == "situation"]
    enames = {norm(e["name"]) for e in entries.values()}
    enames |= {re.sub(r"\s*\([^)]*\)$", "", n) for n in list(enames)}

    az = []          # (sort key, line)
    concept_of = {}  # entry key -> concept row text, for the situations
    named = set()
    for r in erows:
        head, sep, rest = r["concept"].partition(" - ")
        key = head if sep else r["concept"]
        links, keys = zip(*(resolve(it.strip(), sections, entries) for it in r["where"].split(" ; ")))
        for k in keys:
            if k: concept_of[k] = concept_of.get(k, "") + " " + r["concept"]; named.add(k)
        az.append((fold(key), f"- {key} → " + ", ".join(links)))

    # names of people, places, and tales that recur in the rows of two or more entries
    NAME = re.compile(r"(?<![\w])((?:[A-ZÀ-ÖØ-ÞĀ-ŽŁŚŻŹĆŃĘĄ][\w’'\.-]*)(?:\s+(?:of|the|and|de|von|van|la|le|du|del|di|da|al|el)"
                      r"\s+[A-ZÀ-ÖØ-ÞĀ-ŽŁŚŻŹĆŃĘĄ][\w’'\.-]*|\s+[A-ZÀ-ÖØ-ÞĀ-ŽŁŚŻŹĆŃĘĄ][\w’'\.-]*)*)")
    occ = {}
    for r in erows:
        head, sep, rest = r["concept"].partition(" - ")
        if not sep: continue
        first = r["where"].split(" ; ")[0].strip()
        _, k = resolve(first, sections, entries)
        for m in NAME.finditer(rest.replace("*", "")):
            n = re.sub(r"[’']s$", "", m.group(1).rstrip(".").strip())
            n = ALIASES.get(n, n)
            if n in NOT_NAMES or len(n) < 3 or norm(n) in enames: continue
            if k: occ.setdefault(n, []).append(k) if k not in occ.get(n, []) else None
    for n, ks in occ.items():
        if len(ks) >= 2:
            az.append((fold(n), f"- {n} → " + ", ".join(link_entry(entries[k]) for k in sorted(ks, key=eorder.index))))

    # situations - an entry scores when the situation is in its name or plain name (6), early in its purposes of
    # appearance (4) or later in them (2), in the sentence that says where it shows itself (2 a match), or among its
    # images (1 a match, at most 2), and the entries that score at least 4 are kept, the highest first
    purposes = {k: (re.search(r"\*\*Purposes of appearance:\*\*\s*(.+)", entries[k]["text"]) or [None, ""])[1] for k in eorder}
    shows = {k: where_it_shows(entries[k]["text"], purposes=False) for k in eorder}
    nsit = 0
    for r in srows:
        pat = re.compile(r["where"], re.I)
        scored = []
        for k in eorder:
            head = concept_of.get(k, "").split(" - ")[0]
            s = 6 if pat.search(entries[k]["name"]) or pat.search(head) else 0
            m = pat.search(purposes[k])
            if m: s += 4 if m.start() < 160 else 2
            s += 2 * len(pat.findall(shows[k])) + min(2, len(pat.findall(concept_of.get(k, ""))))
            if s >= 4: scored.append((-s, eorder.index(k), k))
        scored.sort()
        top = [k for *_, k in scored[:CAP_SITUATION]]
        if not top: continue
        nsit += 1
        az.append((fold(r["concept"]), f"- *{r['concept']}* → " + ", ".join(name_entry(entries[k]) for k in top)))

    az.sort(key=lambda x: (x[0], x[1]))
    letters = []
    cur = None
    for key, line in az:
        L = key[:1].upper() if key[:1].isalpha() else "#"
        if L != cur:
            letters += ["", f"**{L}**", ""]
            cur = L
        letters.append(line)

    # what a client says
    said = []
    nsaid = 0
    for lid, ltitle in LAYERS:
        block = []
        for k in eorder:
            if k[0].split(".")[0] != lid: continue
            ph = phrases(entries[k]["text"])
            if ph:
                block.append(f"- *{' · '.join(ph)}* → {link_entry(entries[k])}")
                nsaid += 1
        if block:
            said += ["", f"### {ltitle}", ""] + block

    today = datetime.date.today().isoformat()
    nav = ("> Archetypal Atlas · part 07 · [Index](00%20-%20Index%20and%20Map.md) · previous [03 Table of Contents]"
           "(03%20-%20Table%20of%20Contents.md) · next [08 Concept Finder, Continued](08%20-%20Concept%20Finder%20Continued.md)")
    nav8 = ("> Archetypal Atlas · part 08 · [Index](00%20-%20Index%20and%20Map.md) · previous [07 Concept Finder]"
            "(07%20-%20Concept%20Finder.md) · next [10 Layer I - Substrate](10%20-%20Layer%20I%20-%20Substrate.md)")
    out = ["# Concept Finder", "", nav, ">",
           f"> Generated from `_data/concept finder.tsv` and the entries by `_tools/build_finder.py`. Last generated {today}. "
           "Evidence tags [E] [C] [M] [P] [S] are explained in the [Index](00%20-%20Index%20and%20Map.md).", "",
           "*Front matter - a key to the atlas in plain words. The methods and tools come first, then one alphabet of the names the "
           "entries go by, the people, places, and tales that recur across them, and the situations of a life, and last the phrases "
           "a client uses, layer by layer. Every key points to its entry.*", "", "---", "",
           "## How to use", "",
           "Three doors lead in. A reader who has a word for what is happening - anger, a threshold, the obstacle - looks it up in the "
           f"alphabet, where the plain names of {len(named)} entries and the names of people, places, and tales that recur across "
           f"them stand with {nsit} situations of a life, the situations in italics. A reader who has only the client's sentence looks "
           f"under What a client says, in [part 08](08%20-%20Concept%20Finder%20Continued.md), where {nsaid} entries are keyed by the phrases they speak in, or searches the part for a word of "
           "the sentence. A reader who wants a method or a tool begins with the list below. A situation names the entries in which it "
           "is most central, the strongest first and at most five, found in their purposes of appearance and in the sentence that "
           "says where each shows itself, so it gives a first guess for a reading, to be tested in the session. The entries a "
           "situation names are opened from [part 03](03%20-%20Table%20of%20Contents.md), the table of contents, and the lines from one "
           "entry to another stand on the card of each entry, under Lines of transformation.", "",
           "## Theory, method, and tools", ""]
    out += [f"- {r['concept']} → {r['where']}" for r in tools]
    out += ["", "## A to Z"] + letters
    out += ["", "*What a client says, the phrases the entries speak in, continues in [part 08](08%20-%20Concept%20Finder%20Continued.md).*"]
    out += ["", "---", "", nav, ">", ""]
    text = "\n".join(out)
    open(os.path.join(folder, "07 - Concept Finder.md"), "w", encoding="utf-8").write(text)
    out8 = ["# Concept Finder, Continued", "", nav8, ">",
            f"> Generated from the entries by `_tools/build_finder.py`. Last generated {today}. "
            "Evidence tags [E] [C] [M] [P] [S] are explained in the [Index](00%20-%20Index%20and%20Map.md).", "",
            "*Front matter - the second half of the concept finder, the phrases a client uses, layer by layer, each pointing to the "
            "entry that speaks in it. The methods, the alphabet, and the situations of a life stand in [part 07](07%20-%20Concept%20Finder.md).*",
            "", "---", "", "## What a client says", "",
            "The phrases come from the paragraph of each entry that says what the archetype speaks in, at most four of them, so the "
            "entry itself holds the rest and the asker in whom the speech shows."] + said + ["", "---", "", nav8, ">", ""]
    text8 = "\n".join(out8)
    open(os.path.join(folder, "08 - Concept Finder Continued.md"), "w", encoding="utf-8").write(text8)
    text = text + text8
    vis = len(INLINE.sub(r"\1", text).encode())
    print(f"part 07 written - {len(tools)} tools, {len(az)} keys ({len(erows)} concepts, {nsit} situations), "
          f"{nsaid} entries by phrase, {len(text.encode()):,} bytes, {vis:,} without link targets")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    main(sys.argv[1])
