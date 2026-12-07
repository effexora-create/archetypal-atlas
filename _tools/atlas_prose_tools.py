#!/usr/bin/env python3
"""Archetypal Atlas - prose and variant instruments.

Two instruments for archetypal writing, used with the archetypal-prose skill.

  lens      measures how grounded a text is in the senses and the body, how much
            of it is catalog labels, nominalized abstraction and stock vocabulary,
            and how even its sentences run. A smoke detector for prose that has
            drifted into abstraction or classification. It does not measure insight.
  variants  finds a motif across traditions: Thompson's Motif-Index (with the
            cultures it lists), Berezkin's analytical catalogue (English motif
            definitions), and Ashliman's folktexts (tale, provenance, short window).

Usage
  python3 -I atlas_prose_tools.py setup                 # download data, about 40 MB, once per session
  python3 -I atlas_prose_tools.py lens FILE [FILE...]   # markdown or plain text, English
  python3 -I atlas_prose_tools.py variants TERM [--n 8] # TERM is a word or a regex

Data (downloaded by setup into ~/.cache/atlas-tools, never into the Atlas folder)
  Lancaster Sensorimotor Norms, Lynott et al. 2020, Behavior Research Methods 52, OSF 7emr6.
  Thompson's Motif-Index as CSV, Katja Mellmann 2020, CC BY 4.0, OSF xeb67 / GitHub.
  Ashliman's folktexts via the trilogy repository (J. Hagedorn), CC BY-NC-SA 4.0 - study use.
  Berezkin and Duvakin, World mythology and folklore, analytical catalogue, ruthenia.ru.
Berezkin's and Ashliman's texts are copyrighted: look up, paraphrase, quote briefly.
"""
import csv
import html
import math
import os
import re
import statistics
import sys
import urllib.request

CACHE = os.path.expanduser("~/.cache/atlas-tools")
SOURCES = {
    "lancaster.csv": "https://osf.io/download/48wsc/",
    "tmi.csv": "https://raw.githubusercontent.com/KatjaMellmann/TMI_as_CSV/main/tmi.csv",
    "aft.csv": "https://raw.githubusercontent.com/j-hagedorn/trilogy/master/data/aft.csv",
    "berezkin_eng.html": "https://www.ruthenia.ru/folklore/berezkin/eng.html",
}
csv.field_size_limit(10 ** 9)


def path(name):
    return os.path.join(CACHE, name)


def need(name):
    if not os.path.exists(path(name)):
        sys.exit(f"missing {name}: run  python3 -I {sys.argv[0]} setup")
    return path(name)


def setup():
    os.makedirs(CACHE, exist_ok=True)
    for name, url in SOURCES.items():
        if os.path.exists(path(name)) and os.path.getsize(path(name)) > 1000:
            print(f"ok      {name}")
            continue
        print(f"fetch   {name}  <- {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (atlas-tools)"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r, open(path(name), "wb") as f:
                f.write(r.read())
        except Exception as e:  # some hosts refuse Python's client; curl usually passes
            import subprocess
            print(f"        urllib failed ({e}), trying curl")
            subprocess.run(["curl", "-sSL", "--max-time", "300", "-A", "Mozilla/5.0", "-o", path(name), url], check=True)
        print(f"        {os.path.getsize(path(name)):,} bytes")


# ---------------------------------------------------------------- lens

STOP = set("""a an the and or but if then than that this these those there here of to in on at by for
with from into onto upon over under about as is are was were be been being am do does did done have has had
having it its it's he him his she her hers they them their theirs we us our ours you your yours i me my mine
not no nor so too very can could would should will shall may might must also only just even still yet
which who whom whose what when where why how all any both each every few more most other some such own same
one two three first second again once while because until after before between through during without within
own s t""".split())

STOCK = set("""energy energies journey journeys transformation transformative transformational growth potential
empower empowering empowerment embrace embracing authentic authenticity alignment align aligned unlock unlocking
profound profoundly powerful deeply truly essence vibration vibrations frequency frequencies manifest manifesting
holistic resonate resonates resonating inner-work tapestry realm realms navigate navigating sacred-space
""".split())

LABEL_RE = re.compile(r"\((?:[^()]*?\b(?:[IVX]+\.\d+|part \d+|class \d+|seed|framework [\d.]+)\b[^()]*)\)")
TAG_RE = re.compile(r"\[(?:E|C|M|P|S)(?:/[ECMPS])?\]")
NOMINAL_RE = re.compile(r"\b\w{3,}(?:tion|sion|ment|ness|ity|ance|ence|ism|ality|ivity)s?\b", re.I)
CLASSIFY_RE = re.compile(
    r"\b(?:is|are|was|were)\s+(?:the|a|an|one of the)\s+(?:\w+\s+){0,3}?(?:archetype|figure|face|form|principle|expression|"
    r"version|instance|member|kin|class|card|pole|shadow|fullness)\b"
    r"|\b(?:represents?|embod(?:y|ies)|symboli[sz]es?|stands? for|belongs? (?:to|with)|is (?:an? )?(?:form|face|"
    r"expression|version|instance|member) of)\b", re.I)
SENSES = ["Visual", "Auditory", "Haptic", "Gustatory", "Olfactory", "Interoceptive"]


def load_norms():
    norms = {}
    with open(need("lancaster.csv"), encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            w = r["Word"].lower()
            try:
                norms[w] = (
                    float(r["Minkowski3.perceptual"]),
                    float(r["Max_strength.perceptual"]),
                    r["Dominant.perceptual"],
                    float(r["Interoceptive.mean"]),
                    r["Dominant.action"],
                )
            except ValueError:
                pass
    return norms


def lookup_w(w, norms):
    x = lookup(w, norms)
    return (w, x) if x else None


def lookup(w, norms):
    if w in norms:
        return norms[w]
    for suf, rep in (("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"), ("ly", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            base = w[: -len(suf)] + rep
            if base in norms:
                return norms[base]
    return None


def paragraphs(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    out = []
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if not b or b.startswith("|") or b.startswith(">") or re.match(r"^#+\s", b):
            continue
        b = re.sub(r"[*_`]", "", b)
        if len(b.split()) >= 25:
            out.append(b)
    return out


FIELD_LABELS = re.compile(r"\b(?:Lines of transformation|Task of integration|Core principle|Shadow pole|Dynamics & mechanics)\b", re.I)


def measure(par, norms):
    par_stock = FIELD_LABELS.sub(" ", par)
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", par)
    n = len(words)
    content = [w.lower() for w in words if w.lower() not in STOP and len(w) > 2]
    pairs = [lookup_w(w, norms) for w in content]
    pairs = [p for p in pairs if p]
    found = [x for _, x in pairs]
    sents = [s for s in re.split(r"(?<=[.!?])\s+", par) if len(s.split()) >= 3]
    lens = [len(s.split()) for s in sents]
    m = {
        "words": n,
        "coverage": len(found) / max(1, len(content)),
        "perc": statistics.mean(x[0] for x in found) if found else 0.0,
        "grounded": sum(1 for x in found if x[1] >= 3.5) / max(1, len(found)),
        "abstract": sum(1 for x in found if x[1] < 2.0) / max(1, len(found)),
        "intero": sum(1 for x in found if x[3] >= 2.5) / max(1, len(found)),
        "labels": 100 * (len(LABEL_RE.findall(par)) + len(TAG_RE.findall(par))) / max(1, n),
        "nominal": 100 * len(NOMINAL_RE.findall(par)) / max(1, n),
        "stock": sorted({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]*", par_stock) if w.lower() in STOCK}),
        "copula": sum(1 for s in sents if CLASSIFY_RE.search(s)) / max(1, len(sents)),
        "sent_cv": (statistics.pstdev(lens) / statistics.mean(lens)) if len(lens) >= 3 else float("nan"),
        "modal": {},
        "head": 0.0,
    }
    strong = [x for x in found if x[1] >= 2.5]
    for x in strong:
        m["modal"][x[2]] = m["modal"].get(x[2], 0) + 1
    tot = sum(m["modal"].values()) or 1
    m["modal"] = {k: v / tot for k, v in sorted(m["modal"].items(), key=lambda kv: -kv[1])}
    m["head"] = sum(1 for x in found if x[4] == "Head") / max(1, len(found))
    m["sense_words"] = {}
    for w, x in pairs:
        if x[1] >= 2.5 and x[2] != "Visual":
            m["sense_words"].setdefault(x[2], []).append(w)
    m["abstract_words"] = [w for w, x in pairs if x[1] < 2.0]
    m["first"] = " ".join(par.split()[:9])
    return m


def lens(files):
    norms = load_norms()
    for fn in files:
        text = open(fn, encoding="utf-8", errors="replace").read()
        pars = paragraphs(text)
        if not pars:
            print(f"{fn}: no prose paragraphs of 25+ words")
            continue
        ms = [measure(p, norms) for p in pars]
        rows = "--rows" in sys.argv
        print(f"\n=== {fn}  ({len(pars)} paragraphs)")
        if rows:
            print(" #  words  grnd%  abst%  intr%  lab/100  nom/100  class%  sentCV  opening")
            for i, m in enumerate(ms, 1):
                cv = "  -  " if math.isnan(m["sent_cv"]) else f"{m['sent_cv']:.2f}"
                print(f"{i:2d} {m['words']:6d}  {m['grounded']:5.0%}  {m['abstract']:5.0%}  {m['intero']:5.0%}"
                      f"  {m['labels']:7.1f}  {m['nominal']:7.1f}  {m['copula']:6.0%}  {cv:>6}  {m['first'][:48]}")
        W = sum(m["words"] for m in ms)
        def wavg(k):
            return sum(m[k] * m["words"] for m in ms) / W
        senses, swords = {}, {}
        for m in ms:
            for k, v in m["modal"].items():
                senses[k] = senses.get(k, 0) + v * m["words"]
            for k, ws in m["sense_words"].items():
                for w in ws:
                    swords.setdefault(k, {}).setdefault(w, 0)
                    swords[k][w] += 1
        st = sum(senses.values()) or 1
        absw = {}
        for m in ms:
            for w in m["abstract_words"]:
                absw[w] = absw.get(w, 0) + 1
        print(f"   {W} words | grounded {wavg('grounded'):.0%} | abstract {wavg('abstract'):.0%}"
              f" | labels {wavg('labels'):.1f}/100w | nominalizations {wavg('nominal'):.1f}/100w"
              f" | classifying sentences {wavg('copula'):.0%} | interoceptive {wavg('intero'):.0%}")
        nonvis = 1 - senses.get("Visual", 0) / st
        print(f"   non-visual share of sensory words {nonvis:.0%}")
        for k in ["Haptic", "Auditory", "Interoceptive", "Olfactory", "Gustatory"]:
            ws = sorted(swords.get(k, {}).items(), key=lambda kv: -kv[1])[:8]
            print(f"     {k:13s} " + (", ".join(w for w, _ in ws) if ws else "(none)"))
        print("   most frequent abstract words: " + ", ".join(w for w, _ in sorted(absw.items(), key=lambda kv: -kv[1])[:12]))
        flags = []
        thin = [i for i, m in enumerate(ms) if m["grounded"] < 0.35]
        if thin:
            flags.append("thin paragraphs (under 35% grounded words): " + "; ".join(f"#{i + 1} '{ms[i]['first'][:40]}'" for i in thin[:8]))
        heavy = [i for i, m in enumerate(ms) if m["labels"] >= 3.0]
        if heavy:
            flags.append("catalog-heavy (3+ labels per 100 words): " + "; ".join(f"#{i + 1} '{ms[i]['first'][:40]}'" for i in heavy[:8]))
        cls = [i for i, m in enumerate(ms) if m["copula"] >= 0.5 and m["words"] >= 40]
        if cls:
            flags.append("half or more sentences classify ('X is the Y', 'represents', 'belongs with'): " + "; ".join(f"#{i + 1}" for i in cls[:10]))
        uniform = [i + 1 for i, m in enumerate(ms) if not math.isnan(m["sent_cv"]) and m["sent_cv"] < 0.30]
        if uniform:
            flags.append("even sentence lengths (CV < 0.30): " + ", ".join(f"#{i}" for i in uniform[:12]))
        stock = sorted({w for m in ms for w in m["stock"]})
        if stock:
            flags.append("stock vocabulary: " + ", ".join(stock))
        print("   flags:" + ("\n     - " + "\n     - ".join(flags) if flags else " none"))


# ---------------------------------------------------------------- variants

def cultures(bib):
    out = []
    for chunk in re.split(r"[;–-]\s", bib or ""):
        m = re.match(r"\s*\**\s*([A-Z][^:]{1,40}):", chunk)
        if m:
            c = re.sub(r"\s+", " ", m.group(1)).strip(" *")
            if c not in out:
                out.append(c)
    return out


def berezkin_entries():
    raw = open(need("berezkin_eng.html"), "rb").read().decode("cp1251", errors="replace")
    txt = html.unescape(re.sub(r"<[^>]+>", "\n", raw))
    lines = [re.sub(r"\s+", " ", l).strip() for l in txt.split("\n")]
    lines = [l for l in lines if l]
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"^([a-n]\d+[a-z0-9]*)\.\s*(.*)$", lines[i])
        if m:
            title = m.group(2)
            body = lines[i + 1] if i + 1 < len(lines) and not re.match(r"^[a-n]\d+[a-z0-9]*\.", lines[i + 1]) else ""
            out.append((m.group(1), title, body))
            i += 2 if body else 1
        else:
            i += 1
    return out


def variants(term, n):
    rx = re.compile(term if any(c in term for c in "\\[]()|?*+^$") else r"\b" + re.escape(term), re.I)
    with open(need("tmi.csv"), encoding="utf-8") as f:
        tmi = [r for r in csv.DictReader(f) if rx.search(r["MOTIF"])]
    print(f"\n=== Thompson Motif-Index: {len(tmi)} motifs")
    for r in tmi[:n]:
        cs = cultures(r["bibliographies"])
        print(f"  {r['MOTIF'][:150]}")
        if cs:
            print(f"      cultures: {', '.join(cs[:10])}{' ...' if len(cs) > 10 else ''}")
    ber = [e for e in berezkin_entries() if rx.search(e[1]) or rx.search(e[2])]
    print(f"\n=== Berezkin catalogue: {len(ber)} motifs (distribution by tradition: ruthenia.ru/folklore/berezkin)")
    for code, title, body in ber[:n]:
        print(f"  {code}. {title[:110]}")
        if body:
            print(f"      {body[:200]}")
    with open(need("aft.csv"), encoding="utf-8") as f:
        tales = [r for r in csv.DictReader(f) if rx.search(r["text"]) or rx.search(r["tale_title"])]
    print(f"\n=== Ashliman folktexts: {len(tales)} tales")
    for r in tales[:n]:
        t = re.sub(r"\s+", " ", r["text"])
        mm = rx.search(t)
        win = ""
        if mm:
            words = t[: mm.start()].split()[-10:] + t[mm.start():].split()[:12]
            win = " ".join(words)
        print(f"  {r['tale_title'][:70]}  [{r['provenance']}]  ATU {r['atu_id']}")
        if win:
            print(f"      ...{win}...")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == "setup":
        setup()
    elif cmd == "lens":
        lens([a for a in sys.argv[2:] if not a.startswith("--")])
    elif cmd == "variants":
        args = sys.argv[2:]
        n = 8
        if "--n" in args:
            k = args.index("--n")
            n = int(args[k + 1])
            args = args[:k] + args[k + 2:]
        variants(" ".join(args), n)
    else:
        sys.exit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
