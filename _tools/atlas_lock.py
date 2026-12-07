"""A lock on the atlas folder, so that two sessions never write the parts at once.

  python atlas_lock.py status
  python atlas_lock.py acquire "<who>"     exit 1 if another session holds it
  python atlas_lock.py release "<who>"

The lock is the file _tools/LOCK. It is overwritten, never deleted, because
sessions on Cezary's computer may not delete files. A lock older than six hours
counts as abandoned and can be taken. Every session that writes the parts (a
build, the nightly merge) takes the lock first and releases it at the end, also
when it stops early.
"""

import datetime as dt
import os
import sys

LOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOCK")
STALE = dt.timedelta(hours=6)


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def read():
    try:
        parts = open(LOCK, encoding="utf-8").read().strip().split("\t")
    except FileNotFoundError:
        return None
    if len(parts) < 3 or parts[0] != "busy":
        return None
    return parts[1], dt.datetime.fromisoformat(parts[2])


def write(text):
    with open(LOCK, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")


def main(cmd, who=""):
    held = read()
    if cmd == "status":
        print("free" if not held else f"held by {held[0]} since {held[1].isoformat()}")
        return 0
    if cmd == "acquire":
        if held and held[0] != who and now() - held[1] < STALE:
            print(f"busy - held by {held[0]} since {held[1].isoformat()}")
            return 1
        write(f"busy\t{who}\t{now().isoformat()}")
        print(f"acquired by {who}" + (f" (took over from {held[0]})" if held and held[0] != who else ""))
        return 0
    if cmd == "release":
        if held and held[0] != who:
            print(f"not released - held by {held[0]}, not {who}")
            return 1
        write(f"free\t{who}\t{now().isoformat()}")
        print("released")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "", sys.argv[2] if len(sys.argv) > 2 else ""))
