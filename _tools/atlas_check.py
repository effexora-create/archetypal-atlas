"""Closing checks for a build or a merge of the atlas.

  python atlas_check.py "<Claude outputs>"

Checks every numbered part for
  - links between parts that point to a missing part or a missing heading,
  - a part over the size limit (120 KB),
  - long dashes (em or en) anywhere in a part.
Prints each problem and exits with 1 if there is any, 0 if the atlas is clean.
Heading anchors follow the GitHub rule the generator uses (lowercase, keep
letters, digits, spaces, hyphens and underscores, spaces to hyphens, a repeated
anchor gets -1, -2 ...).
"""

import os
import re
import sys
from urllib.parse import unquote

LIMIT = 120 * 1024
PART = re.compile(r"^\d+ - .*\.md$")
LINK = re.compile(
    r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]"
    r"\(((?:\d+%20-%20[^)\s#]*\.md)?(?:#[^)\s]*)?)\)"
)
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
INLINE_LINK = re.compile(r"\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\([^)]*\)")


def slug(text, seen):
    text = INLINE_LINK.sub(r"\1", text)
    text = re.sub(r"[*_`]", lambda m: "_" if m.group(0) == "_" else "", text)
    s = text.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    s = s.replace(" ", "-")
    n = seen.get(s, 0)
    seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"


def anchors(text):
    seen, out, fence = {}, set(), False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = HEADING.match(line)
        if m:
            out.add(slug(m.group(1), seen))
    return out


def main(folder):
    names = sorted(f for f in os.listdir(folder) if PART.match(f))
    texts = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in names}
    heads = {n: anchors(t) for n, t in texts.items()}
    problems = 0
    links = 0
    for n, t in texts.items():
        size = len(t.encode("utf-8"))
        if size > LIMIT:
            print(f"size    {n}: {size:,} bytes, over {LIMIT:,}")
            problems += 1
        for ch, label in (("—", "em dash"), ("–", "en dash")):
            k = t.count(ch)
            if k:
                print(f"dash    {n}: {k} {label}(es)")
                problems += 1
        for m in LINK.finditer(t):
            target = m.group(2)
            if not target:
                continue
            links += 1
            path, _, anchor = target.partition("#")
            dest = unquote(path) if path else n
            if dest not in texts:
                print(f"link    {n}: [{m.group(1)[:50]}] to a missing part {dest}")
                problems += 1
                continue
            if anchor and anchor not in heads[dest]:
                print(f"anchor  {n}: [{m.group(1)[:50]}] to {dest}#{anchor}, no such heading")
                problems += 1
    print(f"{len(names)} parts, {links} links checked, "
          + ("clean" if not problems else f"{problems} problem(s)"))
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
