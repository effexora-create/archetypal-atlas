import re, os, glob, datetime
from urllib.parse import quote
# Regenerates the whole of "03 - Table of Contents.md" and the counts in the header of "00 - Index and Map.md".
# Since v3.70 it names the eleven entries of that build by kind and keeps the bracket of Ex nihilo (word, thought, dream) out of the variants.
# Since v3.67 it reads part 19 (the social motives and the trigrams, I.3 and I.4, moved from part 17, which keeps the affective systems of I.2 and is renamed for them).
# Since v3.64 it reads parts 30 to 38 (III.1 keeps part 30, the alchemical operations (III.2) take a new part 31 with the Nigredo, the Cauda Pavonis, and the Albedo before the Rubedo, the ego-Self axis cycle (III.3) a new part 32, and the old parts 31 to 35 and 37 moved up to 33 to 38), part 44 (the creative process, IV.3, split from 43), part 118 (the eras and the sixty-four situations, VII.9 and VII.10, split from 117), and parts 127 and 128 (the plants of VIII.6 over 126 and 127 and the surreal moved to 128), reads the members of III.2 in part 31, III.5 in part 34, III.6 in part 35, III.7 in part 37, and VII.9 in part 118, takes Ceres out of the asteroid goddesses and the Nigredo, the Albedo, and the Rubedo out of the colour stages, now that they stand in full, and names the twenty new entries of v3.64 by kind.
# Since v3.63 it reads part 35 (the constraint arc, III.5, moved from part 31 to a new part 32, and the narrative arcs and the journey templates moved up to parts 33 to 35), reads the members of III.5 in part 32, and names NEAR-FAR, SURFACE, the Lost Messiah, the Workaholic, the Rainbow, the Constitutive Constraint, the Rubedo, the Rebis, and the Precocious Child by kind.
# Since v3.62 it reads part 13 (MERGING and SPLITTING), part 156 (the inner instrument, I.6, split from 155), part 24 (the houses, II.5), part 62 (V.4, split from 63, so the members of the personal sets are read there), part 74 (the Savior (Rescuer), the Wizard, and the seeds of V.9), parts 113 to 117 (VII.4 in 113, VII.5 over 114 and 115, VII.6 in 116, VII.7 to VII.10 in 117), and parts 123, 126, and 127 (VIII.2 in 123, the plants of VIII.6 in 126, and the surreal in 127), and names the new entries of v3.62 by kind.
# Since v3.61 part 04, the A-Z of entries, is retired and no longer written. The A-Z list is still built here for the count of indexed entries. Parts 05 and 06 are retired too, and the front matter names part 144.
# Since v3.45 the table of contents lists each written archetype once, at its full entry (see written() below).
# Since v3.47 it reads part 65 (inner-system roles, part three).
# Since v3.48 the parts of Layers III to VI are renumbered so that every section reads in order with its parts back to back (part 00 keeps the table of old and new numbers), and the table of contents groups the short entries and members of a section by the framework they come from and lists a row of a fixed table only where no full entry carries its name.
# Since v3.50 a short entry written as a bold line takes its kind from NAMEKIND when it has one (the Lots, Yama-uba), and SUB lists the members of the short entries made from seeds in that build, the ego states of TA, the selves of Voice Dialogue, Propp's spheres, the family roles, the asteroid goddesses, the further centaurs, and the Lots.
# Since v3.57 it reads part 18 (Layer I spread over parts 10, 11, and 12 and the subtle body moved up to 13-18, and part 31 took the adaptive cycle and the constraint arc), and names the five schemas, LUST, and the two phases of the front loop by kind.
# Since v3.56 it reads part 17 (the I.5 parts moved up one number again when the affective systems, the social motives, and the trigrams left part 10 for a new part 11, Affects and Motives), and names PANIC/GRIEF, VERTICALITY, the Nurturing Generative Adult, and the Lost Child by kind.
# Since v3.55 it names the Akan Soul Names by kind, a reading system built as a table, as the merge notes of that entry asked.
# Since v3.53 it reads part 16 (the I.5 parts moved up one number when the opening of the subtle body left part 10 for a new part 11), names the Monad, the Torus, the Clavicle Centre, BALANCE, PLAY, Self-protection, and Disease avoidance by kind, and drops the PLAY row of the affective systems now that PLAY is written in full.
# Since v3.51 it reads part 23 (Ophiuchus, Aquarius, Orion, and the seeds of II.4) and part 125 (the surreal, after the animals of the night took part 122 and the plants, the made things, and the surreal moved up one number), names the Plasma Body, the Protector-Controller, Orion, and the two maps of V.5 by kind, and lists the ego states and the selves of Voice Dialogue as the members of their full entries.
# Since v3.60 it reads parts 12, 14, and 15 for Layer I, with I.1 over parts 10 to 12 and I.2 to I.4 in 14 and 15, the subtle body and the inner instrument (I.5 and I.6) in parts 150 to 155, read after part 15, part 66 for the Rational Mind and the Aware Ego, and part 105 for Pioneer species and Keystone species, names COUNTERFORCE, ATTRACTION, FULL-EMPTY, the Rational Mind, and the Aware Ego by kind, takes the Rational Mind and the Aware Ego out of the members of Voice Dialogue, and names parts 05 to 07 and 143 among the front matter, part 08 gone.
# Since v3.59 it reads part 83 (the Volant and the seeds of V.11), after Layer I was repacked over parts 10 to 19 to take DIVERSION, CENTER-PERIPHERY, and PART-WHOLE, and names those three, Revolt and Remember, the Traps, the Metanoia, and the Volant by kind.
# Since v3.58 it reads parts 34 and 126, after the adaptive cycle and the constraint arc took part 31 and the parts of III.6 and III.7 moved up to 32 to 34, and the made things kept part 124 while patterns and the image took 125 and the surreal 126, and names SEEKING, RAGE, CARE, BLOCKAGE, Release (Ω), and Reorganization (α) by kind.
# Since v3.52 the table of contents names part 08, the third part of the lines of transformation, among the front matter.
# Since v3.49 it reads part 15 (the Lata'if and the seeds of I.5) and part 69 (V.8), and the table of contents names the concept finder of part 07 among the front matter.
# Since v3.41 the parts are numbered by layer blocks past 99 (Layer I from 10, V from 50 to 99, VI from 100, VII from 110, VIII from 120, the reference parts from 140), parts 05 and 06 hold the lines of transformation (06 since v3.44, where new lines go), and a ground of Layer VII kept to its fields, with no card of its own, is listed as a seed with a link to its fields.
# Run from anywhere with python3. Members named inside family paragraphs are listed in SUB below.
# Links to entries use GitHub-style heading anchors, which VS Code, Typora, GitHub, and most Markdown viewers follow.
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = ["10","11","12","13","14","16","17","18","19","150","151","152","153","154","155","156","157","20","21","22","23","24","25","30","31","32","33","34","35","36","37","38","40","41","43","44","50","51","52","60","61","62","63","64","65","66","67","68","69","70","71","72","73","74","75","80","81","82","83","84","100","101","102","104","105","106","107","111","112","113","114","115","116","117","118","119","120","121","122","123","124","125","126","127","128"]   # reading order, as the navigation runs
AZ_PARTS = PARTS   # the I Ching situations (VII.10) stay out of the A-Z, indexed by number in part 118
SEEDKIND = {"I.5":"subtle-body seed","II.4":"constellation seed","II.5":"house seed"}
HEADKIND = {"V.3":"feminine figure"}
NAMEKIND = {"The Vibrational Medicine":"subtle model of healing","Ex nihilo (word, thought, dream)":"cosmogonic mode","The Dream":"cosmogonic mode","The Logos and Word":"creator face","The Dog Breeder":"figure of the cast","The Ninja":"figure of the cast","The High":"collective era","Kuan Yin":"feminine figure","The Wild Woman":"feminine figure","☰ Qian":"trigram","Projectio":"alchemical stage","MASS-COUNT":"image schema in full","OBJECT":"image schema in full","COLLECTION":"image schema in full","The Kama-Manas":"inner faculty","The Antahkarana":"inner faculty","The Citrinitas":"alchemical stage","The Double":"figure of the second self","The Amaranth":"plant symbol","The Wrists":"subtle center","The Golden Age (a personal peak)":"ground of a life","Taurus":"zodiacal constellation","The Herbalist":"figure of subtle practice","SUPERIMPOSITION":"image schema in full","PROCESS":"image schema in full","The Nigredo":"alchemical stage","The Cauda Pavonis":"alchemical stage","The Albedo":"alchemical stage","The Jnani":"figure of subtle practice","The Djinn":"figure of subtle practice","The Hara":"subtle center","The Ibis":"animal symbol","The Puma":"animal symbol","Wallas's four stages":"creative process","The Wild Card":"made thing","The Teacher and the Student":"figure of the cast","Ceres":"dwarf planet","Aries":"zodiacal constellation","The Cannabis":"plant symbol","The Peyote":"plant symbol","The Inner Teenager":"inner-system role","The White Hole":"pattern","Green Tara":"feminine figure","NEAR-FAR":"image schema in full","SURFACE":"image schema in full","The Lost Messiah":"figure of the cast","The Workaholic":"figure of the cast","The Rainbow":"weather","The Constitutive Constraint":"constraint arc stage","The Rubedo":"alchemical stage","The Rebis":"figure of transformation","The Precocious Child":"face of the Child","LINK":"image schema in full","MERGING and SPLITTING":"image schema in full","CONTAINER":"image schema in full","The Three Channels":"subtle channels","The Shiva":"cosmogonic stillness","The Karma":"clock of the deed","The 2nd House":"astrological house","The 10th House":"astrological house","The Sixteen Figures":"reading system","The Necromancer":"figure of subtle practice","The Psychopomp":"figure of subtle practice","The Wizard":"figure of the cast","The Savior (Rescuer)":"figure of the cast","COUNTERFORCE":"image schema in full","ATTRACTION":"image schema in full","FULL-EMPTY":"image schema in full","The Rational Mind":"Voice Dialogue self","The Aware Ego":"Voice Dialogue process","DIVERSION":"image schema in full","CENTER-PERIPHERY":"image schema in full","PART-WHOLE":"image schema in full","Revolt and Remember":"adaptive cycle links","The Traps":"adaptive cycle traps","The Metanoia":"turning of the mind","The Volant":"figure of the flying spirit","The Twenty Day-Signs":"reading system","SEEKING":"affective system in full","RAGE":"affective system in full","CARE":"affective system in full","BLOCKAGE":"image schema in full","Release (Ω)":"adaptive cycle phase","Reorganization (α)":"adaptive cycle phase","RESTRAINT REMOVAL":"image schema in full","ENABLEMENT":"image schema in full","COMPULSION":"image schema in full","CYCLE":"image schema in full","PATH":"image schema in full","LUST":"affective system in full","Exploitation (r)":"adaptive cycle phase","Conservation (K)":"adaptive cycle phase","PANIC/GRIEF":"affective system in full","VERTICALITY":"image schema in full","The Nurturing Generative Adult":"Plotkin facet","The Lost Child":"family role","The Atman":"inner self","The Eco-soulcentric Stages":"developmental wheel","The Shakti":"cosmogonic power","The Ancestor":"figure of the lineage","The Adult":"inner-system role","The Inner Critic":"Plotkin subpersonality","The Inner Flatterer":"Plotkin subpersonality","The Pseudo-Warrior":"Plotkin subpersonality","The Demanding Parent":"schema mode","The Natural Predator of the Psyche (Bluebeard)":"Estés figure","The Uroboros":"figure of the round","The Twin Flame":"figure of the pair","The Allotment":"figure of the lot","The Animal":"figure of the body","The Surrealist":"creator face","The Neo-Surrealist":"creator face","The Void":"cosmogonic ground","The Aurora":"weather","The Eclipse":"weather","The Liminoid":"chosen threshold","The Dark Night of the Soul":"journey template","The Dreamwave":"contemporary archetype","The Overdrive":"contemporary archetype","The Ego-Self Axis Cycle":"process","Rebirth":"process","Kuṇḍalinī":"subtle power","Kishōtenketsu":"narrative shape","The Lunar Nodes":"lunar points","Lunar Nodes":"lunar points","Lilith":"lunar point","The Saṃskāra":"inner trace and rite","The Artisan in the Wild Orchard":"Plotkin stage","The Thespian at the Oasis":"Plotkin stage","The Wanderer in the Cocoon":"Plotkin stage","The Angry Child":"schema mode","The Healthy Adult":"schema mode","The Blisshead":"Plotkin subpersonality","The Life/Death/Life Nature (Skeleton Woman)":"feminine figure and cycle","FEAR":"affective system in full","The Wounded Child":"inner-system role","The Overcompensator":"schema mode","The Night":"time-of-day ground","The Enabling Constraint":"constraint arc stage","The Inner Child":"complex of the Child","The Detached Protector":"schema mode","The Addicted Lover":"Moore-Gillette shadow pole","The Impotent Lover":"Moore-Gillette shadow pole","The Lata'if":"map of subtle centers","Communitas":"bond of passage","The Lots":"calculated points","Yama-uba":"feminine figure","The Plasma Body":"subtle body","The Protector-Controller":"Voice Dialogue self","The ego states of Transactional Analysis":"inner-system map","The primary selves of Voice Dialogue":"inner-system map","Orion":"constellation off the Sun's road","The Monad":"cosmogonic ground","The Torus":"pattern","The Clavicle Centre":"subtle center","BALANCE":"image schema in full","PLAY":"affective system in full","Self-protection":"social motive in full","Disease avoidance":"social motive in full","The Akan Soul Names":"reading system"}
TABLE_KIND = {"I.1":"image schema","I.2":"affective system","I.3":"social motive","I.4":"trigram","VII.8":"weather","VII.10":"I Ching situation"}
SECTION_RE = re.compile(r"^## ((?:[IVX]+|R)\.\d+) ")

def slugify(text, seen):
    s = text.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    s = s.replace(" ", "-")
    n = seen.get(s, 0)
    seen[s] = n + 1
    return s if n == 0 else "%s-%d" % (s, n)

def part_file(num):
    return glob.glob(os.path.join(A, num + " - *.md"))[0]

records = []    # (name, sid, num, base, kind, etype, anchor)
sections = {}   # num -> list of (sid, title, anchor)
titles = {}
FIELD_SECTIONS = ("VII.3", "VII.4", "VII.5", "VII.6")
def field_seeds(fn):
    # headings of Layer VII grounds kept to their fields, with no core principle of their own
    lines = open(fn, encoding="utf-8").read().split("\n")
    out = set(); cur = None
    for i, ln in enumerate(lines + ["### END"]):
        if ln.startswith("### ") or ln.startswith("## "):
            if cur is not None and "**Core principle:**" not in "\n".join(lines[cur:i]):
                out.add(cur)
            cur = i if ln.startswith("### ") else None
    return out

for num in PARTS:
    fn = part_file(num)
    base = os.path.basename(fn)
    fseeds = field_seeds(fn)
    seen = {}
    sid = None; sec_anchor = None; header_seen = False; kind_hdr = None
    sections[num] = []
    for li, ln in enumerate(open(fn, encoding="utf-8")):
        ln = ln.rstrip("\n")
        h = re.match(r"^(#{1,6}) (.+)$", ln)
        anchor = slugify(h.group(2), seen) if h else None
        if h and len(h.group(1)) == 1 and num not in titles:
            titles[num] = h.group(2).strip()
        m = SECTION_RE.match(ln)
        if m:
            sid = m.group(1); sec_anchor = anchor; header_seen = False
            sections[num].append((sid, ln[3:].strip(), anchor)); continue
        if ln.startswith("## "):
            sid = None; continue
        if sid is None: continue
        m = re.match(r"^### (.+)$", ln)
        if m:
            nm = m.group(1).strip()
            if sid in FIELD_SECTIONS and li in fseeds:
                records.append((nm, sid, num, base, "ground seed", "seed", anchor)); continue
            records.append((nm, sid, num, base, NAMEKIND.get(nm, HEADKIND.get(sid)), "entry", anchor)); continue
        m = re.match(r"^\*\*([^*]+)\*\*\s*(\[[^\]]*\]|\([^)]*\))?\s*-\s", ln)
        if m:
            is_seed = (m.group(2) or "").strip() == "(seed)"
            sk = SEEDKIND.get(sid, "seed") if is_seed else NAMEKIND.get(m.group(1).strip().rstrip("."))
            records.append((m.group(1).strip().rstrip("."), sid, num, base, sk, "seed" if is_seed else "short", sec_anchor)); continue
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if set(cells[0]) <= set("-"): continue
            if not header_seen or cells[0] in ("Schema","System","Motive","Trigram","Season","Phase","Time","Weather","#"):
                header_seen = True; kind_hdr = cells[0]; continue
            name = cells[0]
            kind = TABLE_KIND.get(sid)
            if sid == "VII.7":
                kind = {"Season":"Frye season","Phase":"Wu Xing phase","Time":"time of day"}.get(kind_hdr)
            if sid == "VII.10" and len(cells) > 1:
                name = cells[0] + " " + cells[1]
            if kind is None: continue
            records.append((name, sid, num, base, kind, "row", sec_anchor))
        else:
            header_seen = False

SUB = [
 ("60", "V.2", "mature masculine", ["King and Sovereign"]),
 ("60", "V.2", "Moore-Gillette shadow pole", ["Tyrant","Weakling","Sadist","Masochist","Detached Manipulator","Denying Innocent One"]),
 ("60", "V.2", "Moore-Gillette boyhood form", ["High Chair Tyrant","Weakling Prince","Precocious Child","Know-it-all Trickster","Oedipal Child","Mama's Boy","Grandstander Bully","Coward"]),
 ("60", "V.3", "Toni Wolff form", ["Mother (Wolff)","Hetaira","Amazon","Medial woman"]),
 ("60", "V.3", "Bolen goddess", ["Artemis","Athena","Hestia","Hera","Demeter","Persephone","Aphrodite","Hecate","Metis","Baubo","Uzume","Sekhmet","Kuan Yin"]),
 ("60", "V.3", "Bolen god", ["Zeus","Poseidon","Hades","Apollo","Hermes","Ares","Hephaestus","Dionysus"]),
 ("60", "V.3", "Estés", ["Wild Woman","La Loba"]),
 ("60", "V.3", "Woodman", ["Virgin","Crone","Dark Goddess"]),
 ("62", "V.4", "Myss survival archetype", ["Child (Myss)","Victim (Myss)","Prostitute","Saboteur"]),
 ("62", "V.4", "Myss family", ["Caregiver (Myss)","Artist/Creative","Fashionista","Intellectual","Rebel","Queen/Executive","Advocate","Visionary","Athlete","Spiritual Seeker"]),
 ("62", "V.4", "Pearson archetype", ["Innocent (Idealist)","Orphan (Realist)","Warrior (Pearson)","Caregiver (Pearson)","Seeker","Lover (Pearson)","Destroyer (Revolutionary)","Creator (Pearson)","Ruler","Magician (Pearson)","Sage (Pearson)","Jester (Fool)"]),
 ("62", "V.4", "McAdams imago", ["Warrior (imago)","Traveler","Sage (imago)","Maker (imago)","Lover (imago)","Caregiver (imago)","Friend","Ritualist","Healer","Teacher","Survivor","Escapist"]),
 ("62", "V.4", "Hillman", ["Daimon (the acorn)"]),
 ("63", "V.5", "IFS part", ["Exiles","Managers","Firefighters","Self (IFS)"]),
 ("63", "V.5", "schema mode", ["Vulnerable Child","Impulsive Child","Happy Child","Compliant Surrenderer","Punitive Parent"]),
 ("63", "V.5", "Plotkin facet", ["Nurturing Generative Adult","Innocent/Sage","Wild Indigenous One","Muse-Beloved"]),
 ("63", "V.5", "Plotkin subpersonality", ["Loyal Soldier","Rescuer (Plotkin)","Conformist","Outcast","Addict","Guru (Plotkin)"]),
 ("67", "V.6", "Drama Triangle and TED", ["Victim (Karpman)","Persecutor","Rescuer (Karpman)","Creator (Emerald)","Challenger","Coach"]),
 ("67", "V.6", "Vogler mask", ["Herald","Mentor","Threshold Guardian","Shapeshifter","Ally","Shadow (Vogler)","Trickster (Vogler)"]),
 ("67", "V.6", "teaching field", ["Guru and Devotee","Master and Apprentice","Midwife and Birthing One","Mirror"]),
 ("67", "V.6", "Propp sphere", ["Villain","Donor","Helper (Propp)","Princess (sought-for person)","Dispatcher","False hero"]),
 ("67", "V.6", "family role", ["Dependent","Chief Enabler","Family Hero","Scapegoat","Lost Child","Mascot"]),
 ("63", "V.5", "TA ego state", ["Parent (TA)","Child (TA)"]),
 ("63", "V.5", "Voice Dialogue self", ["Pusher","Pleaser","Critic (Voice Dialogue)","Perfectionist","Responsible Parent","Vulnerable Child (Voice Dialogue)"]),
 ("20", "II.2", "asteroid goddess", ["Pallas","Juno"]),
 ("20", "II.2", "centaur", ["Pholus","Nessus"]),
 ("20", "II.2", "lot", ["Lot of Fortune","Lot of Spirit"]),
 ("34", "III.5", "constraint arc stage", ["Constitutive constraint","Governing constraint","Renegotiation"]),
 ("35", "III.6", "emotional arc", ["Rags to riches","Riches to rags","Man in a hole","Icarus","Cinderella","Oedipus"]),
 ("35", "III.6", "Booker plot", ["Overcoming the Monster","Rags to Riches (Booker)","The Quest","Voyage and Return","Comedy","Tragedy","Rebirth (Booker)"]),
 ("37", "III.7", "Plotkin stage", ["Innocent in the Nest","Explorer in the Garden","Soul Apprentice at the Wellspring","Master in the Grove of Elders","Sage in the Mountain Cave"]),
 ("118", "VII.7", "moon phase", ["New moon","Waxing moon","Full moon","Waning moon","Dark moon"]),
 ("120", "VIII.1", "Hornet image", ["Autumn hornet"]),
 ("51", "V.1", "face of the Child", ["Divine Child"]),
 ("50", "V.1", "alchemical Androgyne", ["Rebis"]),
 ("119", "VII.9", "collective era", ["Golden, Silver, Bronze, Heroic, and Iron ages","Yugas","High (turning)","Awakening (turning)","Unraveling (turning)"]),
]
for num, sid, kind, names in SUB:
    base = os.path.basename(part_file(num))
    anc = next((a for s_, t_, a in sections[num] if s_ == sid), None)
    for n in names:
        records.append((n, sid, num, base, kind, "member", anc))

def key(n):
    n = re.sub(r"^[☰☷☳☵☶☴☲☱]\s*", "", n)
    n = re.sub(r"^(The|A|An)\s+", "", n)
    return n.lower()
SK = {"I.6":"inner faculty","VI.5":"digital archetype","II.1":"planetary principle","III.1":"rite of passage","III.2":"alchemical operation","III.3":"ego-Self phase","III.4":"adaptive cycle","III.6":"narrative family","III.7":"journey template","III.8":"tarot sequence","III.9":"clock of a life","IV.1":"cosmogonic mode","IV.2":"creator face","IV.3":"creative process","V.1":"Jungian figure","V.2":"Moore-Gillette figure","V.3":"family","V.4":"family","V.5":"family","V.6":"family","VI.1":"cultural complex","VI.2":"systems archetype","VI.3":"ecological role","VII.3":"landscape","VII.4":"passage","VII.5":"social ground","VII.6":"event ground","VII.7":"family","VII.9":"collective era","II.2":"small body","V.7":"primordial drive or carrier","V.8":"figure of transformation","VIII.1":"animal symbol","VIII.2":"fungus or living process","VIII.3":"made thing","VIII.4":"pattern","VIII.5":"the image itself","VI.4":"collective spirit","V.11":"figure of subtle practice","II.3":"element","II.4":"zodiacal constellation","I.5":"subtle center","V.9":"classical reading figure","VIII.6":"plant symbol","VIII.7":"surreal image"}
records = [(n, s_, nm, b, k if k else SK.get(s_), et, an) for (n, s_, nm, b, k, et, an) in records]
DISP = re.compile(r"\s*\((Myss|Pearson|imago|Wolff|IFS|Plotkin|Karpman|Emerald|Vogler|Booker|turning|TA|Voice Dialogue|Propp)\)$")

# ---- the A-Z in part 04
az = sorted([r for r in records if r[2] in AZ_PARTS and r[1] != "VII.10"], key=lambda e: key(e[0]))
out = []; cur = None
for name, sid, num, base, kind, et, an in az:
    k = key(name)[0].upper()
    if not k.isalpha(): k = "#"
    if k != cur:
        out += ["", "### " + k, ""]; cur = k
    if kind == "ground seed": kind = SK.get(sid, "ground") + " seed"
    label = DISP.sub("", name) + (" · " + kind if kind else "")
    out.append("- %s · %s · [part %s](%s)" % (label, sid, num, quote(base)))
azt = "\n".join(out).strip() + "\n"
today = datetime.date.today().isoformat()
idx = os.path.join(A, "00 - Index and Map.md")
t = open(idx, encoding="utf-8").read()
words = 0; nparts = 0
for f in sorted(glob.glob(os.path.join(A, "[0-9]* - *.md"))):
    nparts += 1
    if not os.path.basename(f)[:3] in ("03 ",):   # the generated table of contents is not counted in the words
        words += len(open(f, encoding="utf-8").read().split())
for g in ("03 - Table of Contents.md",):
    if not os.path.exists(os.path.join(A, g)): nparts += 1
_U = ["","one","two","three","four","five","six","seven","eight","nine"]
_T = {2:"twenty",3:"thirty",4:"forty",5:"fifty",6:"sixty",7:"seventy",8:"eighty",9:"ninety"}
NUM = {t*10+u: _T[t] + ("-" + _U[u] if u else "") for t in range(2, 10) for u in range(10)}   # twenty to ninety-nine
t = re.sub(r"About [\d,]+ words across [\w-]+ parts, \d+ indexed entries",
           "About %s words across %s parts, %d indexed entries" % (format(int(round(words, -3)), ","), NUM.get(nparts, str(nparts)), len(az)), t)
open(idx, "w", encoding="utf-8").write(t)
print("counts written to part 00 -", len(az), "indexed entries,", nparts, "parts,", words, "words")

# ---- the table of contents, part 03
def link(text, base, anchor):
    return "[%s](%s%s)" % (text, quote(base), ("#" + anchor) if anchor else "")
# Since v3.45 the table of contents lists a name only at its full entry. A short entry or family member whose name, with or
# without a leading article or a qualifier in brackets, matches the name of a full entry anywhere in the atlas is left out of
# the lists of part 03. Table rows (the fixed tables of schemas, systems, motives, trigrams, seasons, and weather) and seeds
# stay listed, since a row belongs to a complete table and a seed holds the place of a different entry still to be built.
# The A-Z of part 04 keeps every name with its kind.
def variants(n, alts=True):
    n = DISP.sub("", n).strip()
    b = key(n)
    out = {b}
    m = re.match(r"^(.*?)\s*\(([^)]*)\)$", b)
    if m:
        out.add(m.group(1).strip())
        if alts:
            for a in re.split(r",|/| or ", m.group(2)):
                a = key(a.strip())
                if a: out.add(a)
    return out
# A bracket that qualifies a name rather than giving it a second name is kept out of the variants (since v3.47).
QUALIFIED = {"The World Parents (separation)", "Ex nihilo (word, thought, dream)"}
FULL = set()
for r in records:
    if r[5] == "entry": FULL |= variants(r[0], alts=r[0] not in QUALIFIED)
# Since v3.48 a row of a fixed table is also left out where a full entry carries its name (FEAR, the Night, the Wind of the weather table),
# matched on its plain name only, so that a bracket in a row (a trigram's image) does not count. A row that names a different thing
# sharing a word keeps its place - PLAY of the affective systems beside Play (lila), and the Five Phases beside the elements, shown as phases.
KEEP = set()   # PLAY of the affective systems kept its row beside Play (lila) until v3.53, when it was written in full
DISTINCT_KINDS = {"Wu Xing phase"}
def written(r):
    if r[5] == "row":
        if (r[1], r[0]) in KEEP or r[4] in DISTINCT_KINDS: return False
        return bool(variants(r[0], alts=False) & FULL)
    return r[5] in ("short", "member") and bool(variants(r[0]) & FULL)
GROUP = {"image schema":"Image schemas","affective system":"Affective systems","social motive":"Social motives","trigram":"Trigrams",
 "weather":"Weather","I Ching situation":"I Ching situations","Frye season":"Seasons","Wu Xing phase":"Five Phases","time of day":"Times of day",
 "mature masculine":"The mature masculine","Moore-Gillette shadow pole":"Shadow poles of Moore and Gillette","Moore-Gillette boyhood form":"Boyhood forms of Moore and Gillette",
 "Toni Wolff form":"Toni Wolff's forms","Bolen goddess":"Bolen's goddesses","Bolen god":"Bolen's gods","Estés":"Estés","Woodman":"Woodman",
 "Myss survival archetype":"Myss's survival archetypes","Myss family":"Myss's families","Pearson archetype":"Pearson's archetypes","McAdams imago":"McAdams's imagoes","Hillman":"Hillman",
 "IFS part":"Parts of IFS","schema mode":"Schema modes","Plotkin facet":"Plotkin's facets","Plotkin subpersonality":"Plotkin's subpersonalities",
 "Drama Triangle and TED":"The Drama Triangle and TED","Vogler mask":"Vogler's masks","teaching field":"Teaching fields",
 "alchemical color stage":"Colour stages","constraint arc stage":"Stages of the arc","emotional arc":"Emotional arcs","Booker plot":"Booker's plots","Plotkin stage":"Plotkin's stages",
 "moon phase":"Phases of the moon","Hornet image":"Images of the Hornet","face of the Child":"Faces of the Child","complex of the Child":"Complexes of the Child",
 "alchemical Androgyne":"The alchemical Androgyne","collective era":"Collective eras","TA ego state":"Ego states of Transactional Analysis","Voice Dialogue self":"Selves of Voice Dialogue","Propp sphere":"Propp's spheres of action","family role":"Family roles","asteroid goddess":"Asteroid goddesses","centaur":"Further centaurs","lot":"Lots"}
def shown(r):
    n = DISP.sub("", r[0])
    return n + " phase" if r[4] in DISTINCT_KINDS else n
n_entry = sum(1 for r in records if r[5] == "entry")
n_short = sum(1 for r in records if r[5] in ("short", "row", "member") and not written(r))
n_seed = sum(1 for r in records if r[5] == "seed")
nav = ("> Archetypal Atlas · part 03 · [Index](00%20-%20Index%20and%20Map.md) · previous [02 Reading Tools and Method](02%20-%20Reading%20Tools%20and%20Method.md)"
       " · next [07 Concept Finder](07%20-%20Concept%20Finder.md)")
L = ["# Table of Contents", "", nav, ">",
     "> Generated from the parts by `_tools/generate_az_index.py`. Last generated %s. Regenerate it after every addition (part 149)." % today,
     "", "*Every archetype in the atlas in one list, part by part and section by section, with each section in its own place and the parts of a section one after another. A name in bold opens its full entry. Under the full entries, the short entries of a section come first, and then the members of its families and the rows of its fixed tables, grouped by the framework or table they come from, each linked to the section where it is described. Seeds are listed in italics, as places held for entries still to be built, and a ground of Layer VII kept to its eleven fields is a seed with a link to its fields. A name written in full somewhere in the atlas is listed only there, in bold, so that each written archetype appears once, and a table row that names a different thing sharing a word keeps its place, PLAY among the affective systems beside Play (līlā), and the Five Phases, shown as phases, beside the elements.*",
     "", "%d entries under a heading of their own, %d short entries, family members, and table rows, and %d seeds." % (n_entry, n_short, n_seed), "",
     "Front and back matter - [00 Index and Map](00%20-%20Index%20and%20Map.md) · [01 Working Framework](01%20-%20Working%20Framework.md) · [02 Reading Tools and Method](02%20-%20Reading%20Tools%20and%20Method.md) · [07 Concept Finder](07%20-%20Concept%20Finder.md) · [110 Backgrounds - Theory and Method](110%20-%20Layer%20VII%20-%20Backgrounds%20-%20Theory%20and%20Method.md) · [140 Equivalence Index](140%20-%20Equivalence%20Index.md) · [141 Worked Readings](141%20-%20Worked%20Readings.md) · [142 Corpus Cross-Reference](142%20-%20Corpus%20Cross-Reference.md) · [143 Corpus Cross-Reference, Continued](143%20-%20Corpus%20Cross-Reference%20Continued.md) · [144 Worked Readings, Continued](144%20-%20Worked%20Readings%20Continued.md) · [149 Maintenance and Build Queue](149%20-%20Maintenance%20and%20Build%20Queue.md)",
     "", "---", ""]
for num in PARTS:
    base = os.path.basename(part_file(num))
    L += ["## " + link("%s %s" % (num, titles.get(num, base[5:-3])), base, None), ""]
    for sid, title, anc in sections[num]:
        L += ["### " + link(title, base, anc), ""]
        recs = [r for r in records if r[2] == num and r[1] == sid]
        full = [r for r in recs if r[5] == "entry"]
        short = [r for r in recs if r[5] in ("short", "row", "member") and not written(r)]
        seeds = [r for r in recs if r[5] == "seed"]
        done = set()
        for r in full:
            L.append("- **" + link(r[0], base, r[6]) + "**"); done.add(key(r[0]))
        if full: L.append("")
        groups = []
        for r in short:
            g = "Short entries" if r[5] == "short" else GROUP.get(r[4], (r[4] or "Members")[:1].upper() + (r[4] or "Members")[1:])
            if g not in [x[0] for x in groups]: groups.append((g, []))
            k = key(shown(r))
            if k in done: continue
            done.add(k); [x for x in groups if x[0] == g][0][1].append(r)
        for g, rs in groups:
            if rs: L += [g + " - " + " · ".join(link(shown(r), base, r[6]) for r in rs), ""]
        if seeds:
            L += ["Seeds - " + " · ".join(("*%s*" % link(r[0], base, r[6])) if r[4] == "ground seed" else ("*%s*" % r[0]) for r in seeds), ""]
    L += ["---", ""]
L += [nav, ">", ""]
open(os.path.join(A, "03 - Table of Contents.md"), "w", encoding="utf-8").write("\n".join(L))
print("Table of contents written:", n_entry, "entries,", n_short, "short,", n_seed, "seeds")
