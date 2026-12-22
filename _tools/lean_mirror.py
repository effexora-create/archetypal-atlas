"""Lean copies of the atlas parts for the claude.ai project mirror.

The project's search cannot follow links, so the mirror holds each part with
the targets of its links between parts removed and the link words kept:
"[the Whale](121%20-%20Symbols%20-%20Animals%20Continued.md#the-whale)"
becomes "the Whale". Since v3.65 the copy is a card copy. In the parts of the
layers (10 to 139 and 150 to 159) every entry that has a card keeps its
heading, its kin line, its eleven fields if it is a ground, the paragraph that
says what it speaks in, and its card, and its body is left to the full part,
which the repository effexora-create/archetypal-atlas holds. Since v3.70 an
entry in the infinitive form of part 149 goes whole, body and card. Seeds, short
entries, tables, section openings, and the front matter and reference parts
stay whole. The folder keeps the full parts and stays the source of truth.

Commands (run from anywhere; paths may be relative):

  python lean_mirror.py build  "<Claude outputs>" "<Claude outputs>/_mirror"
      Writes a lean copy of every numbered part, removes lean copies whose
      part is gone, and writes MANIFEST.tsv (part, sha256 of the part,
      sha256 of the lean copy, links removed).

  python lean_mirror.py check  "<Claude outputs>" "<Claude outputs>/_mirror"
      Rebuilds every lean copy in memory and reports any copy that is
      missing, stale, or extra. Exit code 1 if anything is off.

  python lean_mirror.py changed "<Claude outputs>/_mirror"
      Lists the lean copies that differ from what was last uploaded to the
      project (by UPLOADED.tsv), the new ones among them, and the parts the
      project still holds that are gone from the folder. These are the
      documents to delete and upload. Run after build.

  python lean_mirror.py mark-uploaded "<Claude outputs>/_mirror" <part file> ...
  python lean_mirror.py mark-uploaded "<Claude outputs>/_mirror" --all
      Records in UPLOADED.tsv that these lean copies, as they stand now, are
      in the project. Run only after the project's list shows each of them
      once. --all records every lean copy and drops parts that are gone.

  python lean_mirror.py relink "<part before the merge>" "<part after the merge>" [out]
      For merging a pending text written from the lean mirror, which carries
      no link targets. Every line of the merged part that equals a line of
      the old part with its links removed gets the old line back, links and
      all. Lines of the old part that had links and stand in the merged part
      in neither form are listed, so their links can be put back by hand.
      Writes the result to [out] or prints it.
"""

import hashlib
import os
import re
import sys

# A link whose text may hold one level of brackets ("[I.1 Image schemas [E]]")
# and whose target is a numbered part, with or without an anchor, or an
# anchor in the same part.
LINK = re.compile(
    r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]"
    r"\(((?:\d+%20-%20[^)\s#]*\.md)?(?:#[^)\s]*)?)\)"
)
PART = re.compile(r"^\d+ - .*\.md$")


def strip_links(text):
    count = 0

    def repl(m):
        nonlocal count
        if not m.group(2):
            return m.group(0)
        count += 1
        return m.group(1)

    return LINK.sub(repl, text), count


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parts_in(src):
    return sorted(f for f in os.listdir(src) if PART.match(f))


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


REPO = "effexora-create/archetypal-atlas"
INFINITIVE = "**Absent when:**"   # the label only the infinitive form of part 149 has (since v3.70)


def cards(text, name):
    num = int(name.split(" ")[0])
    if not (10 <= num < 140 or 150 <= num < 160):
        return text
    segs = re.split(r"(?m)^(?=#{2,3} )", text)
    out = []
    for seg in segs:
        if not seg.startswith("### ") or "**Core principle:**" not in seg:
            out.append(seg)
            continue
        if INFINITIVE in seg:      # written in the infinitive form, so the body goes with the card
            out.append(seg)
            continue
        lines = seg.split("\n")
        head = [lines[0]]
        rest = "\n".join(lines[1:]).lstrip("\n")
        if rest.startswith("*"):
            kin, _, rest = rest.partition("\n")
            head += [kin]
        core = rest.index("**Core principle:**")
        body, card = rest[:core], rest[core:]
        keep = []
        f = body.find("#### The ground in eleven fields")
        if f >= 0:
            e = min((x for x in (body.find("#### The six fields", f), body.find("#### The card", f)) if x >= 0), default=-1)
            keep.append(body[f:e if e >= 0 else len(body)].strip())
        speech = [p for p in body.split("\n\n") if " speaks in " in p or " speak in " in p]
        if speech:
            keep.append(speech[0].strip())
        note = ("*The body of this entry stands in the full part, " + name + ", in the folder and in the repository " + REPO + ".*")
        out.append("\n".join(head) + "\n\n" + note + "\n\n" + ("\n\n".join(keep) + "\n\n" if keep else "") + card.rstrip("\n") + "\n\n")
    return "".join(out)


def lean_bytes(path):
    raw = read(path)
    text, n = strip_links(raw.decode("utf-8"))
    text = cards(text, os.path.basename(path))
    return raw, text.encode("utf-8"), n


def build(src, dst):
    os.makedirs(dst, exist_ok=True)
    names = parts_in(src)
    rows = []
    for name in names:
        raw, lean, n = lean_bytes(os.path.join(src, name))
        out = os.path.join(dst, name)
        if not os.path.exists(out) or read(out) != lean:
            with open(out, "wb") as fh:
                fh.write(lean)
        rows.append((name, sha(raw), sha(lean), n, len(raw), len(lean)))
    for old in parts_in(dst):
        if old not in names:
            os.replace(os.path.join(dst, old), os.path.join(dst, old + ".gone"))
    with open(os.path.join(dst, "MANIFEST.tsv"), "w", encoding="utf-8") as fh:
        fh.write("part\tsha256 part\tsha256 lean\tlinks removed\tbytes part\tbytes lean\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")
    before = sum(r[4] for r in rows)
    after = sum(r[5] for r in rows)
    links = sum(r[3] for r in rows)
    print(f"{len(rows)} lean copies, {links} links removed, "
          f"{before:,} -> {after:,} bytes ({(before - after) / before:.1%} less)")


def check(src, dst):
    bad = 0
    names = parts_in(src)
    for name in names:
        out = os.path.join(dst, name)
        _, lean, _ = lean_bytes(os.path.join(src, name))
        if not os.path.exists(out):
            print("missing", name)
            bad += 1
        elif read(out) != lean:
            print("stale  ", name)
            bad += 1
    for extra in parts_in(dst):
        if extra not in names:
            print("extra  ", extra)
            bad += 1
    print("lean mirror matches the parts" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


def read_uploaded(dst):
    path = os.path.join(dst, "UPLOADED.tsv")
    rows = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8").read().splitlines()[1:]:
            if "\t" in line:
                name, digest = line.split("\t")[:2]
                rows[name] = digest
    return rows


def write_uploaded(dst, rows):
    with open(os.path.join(dst, "UPLOADED.tsv"), "w", encoding="utf-8") as fh:
        fh.write("part\tsha256 lean as uploaded\n")
        for name in sorted(rows):
            fh.write(f"{name}\t{rows[name]}\n")


def changed(dst):
    up = read_uploaded(dst)
    lean = {n: sha(read(os.path.join(dst, n))) for n in parts_in(dst)}
    new = [n for n in lean if n not in up]
    diff = [n for n in lean if n in up and up[n] != lean[n]]
    gone = [n for n in up if n not in lean]
    for n in diff:
        print("changed\t" + n)
    for n in new:
        print("new\t" + n)
    for n in gone:
        print("gone\t" + n)
    print(f"# {len(diff)} changed, {len(new)} new, {len(gone)} gone, "
          f"{len(lean) - len(diff) - len(new)} as uploaded", file=sys.stderr)


def mark_uploaded(dst, names):
    up = read_uploaded(dst)
    lean = parts_in(dst)
    if names == ["--all"]:
        up = {}
        names = lean
    for n in names:
        if n not in lean:
            print("no lean copy named " + n, file=sys.stderr)
            sys.exit(1)
        up[n] = sha(read(os.path.join(dst, n)))
    write_uploaded(dst, up)
    print(f"{len(names)} marked as uploaded")


def relink(old_path, new_path, out_path=None):
    old_lines = read(old_path).decode("utf-8").splitlines()
    new_text = read(new_path).decode("utf-8")
    restore = {}
    for line in old_lines:
        lean, n = strip_links(line)
        if n and lean not in restore:
            restore[lean] = line
    out, used = [], set()
    for line in new_text.splitlines():
        if line in restore:
            out.append(restore[line])
            used.add(line)
        else:
            out.append(line)
    result = "\n".join(out) + ("\n" if new_text.endswith("\n") else "")
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(result)
    else:
        sys.stdout.write(result)
    new_lines = set(new_text.splitlines())
    lost = [restore[k] for k in restore
            if k not in used and k not in new_lines and restore[k] not in new_lines]
    print(f"\n# relink: {len(used)} line(s) got their links back, "
          f"{len(lost)} linked line(s) of the old part are not in the new text",
          file=sys.stderr)
    for line in lost:
        print("#   " + line[:200], file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 4 and sys.argv[1] == "check":
        sys.exit(check(sys.argv[2], sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == "changed":
        changed(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "mark-uploaded":
        mark_uploaded(sys.argv[2], sys.argv[3:])
    elif len(sys.argv) >= 4 and sys.argv[1] == "relink":
        relink(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        print(__doc__)
        sys.exit(2)
