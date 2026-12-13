#!/usr/bin/env python3
"""Report accidental development-tool attribution before pushing.

Scans tracked files and, optionally, the messages of commits that are about
to be pushed. It only reports; it never modifies anything.

Usage:
    python scripts/provenance_audit.py                 # tracked files
    python scripts/provenance_audit.py --range origin/main..HEAD   # + commit messages

Exit code 1 when suspicious matches are found, 0 otherwise.

To run it automatically before every push:
    git config core.hooksPath .githooks

Vendor patterns are stored ROT13-encoded so that this file does not report
itself. Ordinary programming terms (database cursors, CSS cursor properties,
pagination cursors, OpenAI-compatible API clients) are not reported.
Add project-specific exceptions, one regular expression per line, to
.provenance-allow in the repository root.
"""
import argparse
import codecs
import os
import re
import subprocess
import sys

_ENCODED = [
    r"pynhqr",                      # vendor A product name
    r"naguebcvp",                   # vendor A company
    r"pungtcg",                     # vendor B chat product
    r"pung\.bcranv\.pbz",           # vendor B chat domain
    r"phefbe\.pbz",                 # vendor C domain
    r"phefbentrag",                 # vendor C agent e-mail user
    r"phefbe\[obg\]",               # vendor C bot account
    r"znqr-jvgu:\f*phefbe",        # vendor C commit trailer
    r"phefbe[ _]?(nv|ntrag|pybhq|ohtobg|onpxtebhaq|fhzznel|vqr)\o",
    r"\.phefbe(/|ehyrf|vtaber)",    # vendor C config folder / files
    r"\.pynhqr/",                   # vendor A config folder
    r"\o(va|vagb|sbe|jvgu) Phefbe\o",
]
VENDOR = re.compile("|".join(codecs.decode(p, "rot13") for p in _ENCODED), re.I)

SKIP_DIRS = re.compile(r"(^|/)(\.venv|venv|node_modules|site-packages|site_libs|dist|build|vendor)/")
SELF = "scripts/provenance_audit.py"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def load_allow(root):
    path = os.path.join(root, ".provenance-allow")
    if not os.path.exists(path):
        return None
    pats = [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    return re.compile("|".join(pats)) if pats else None


def is_ignore_entry(path, line):
    """Ignore-file entries that keep local tool folders out of Git are expected."""
    return os.path.basename(path).endswith("ignore") and not line.lstrip().startswith("#")


def scan_files(root, allow):
    hits = []
    for path in git("ls-files").splitlines():
        if path == SELF or SKIP_DIRS.search(path):
            continue
        if VENDOR.search(path):
            hits.append((path, 0, "(file name)"))
        try:
            with open(os.path.join(root, path), "rb") as fh:
                data = fh.read()
        except OSError:
            continue
        if b"\0" in data[:8000]:
            continue
        for no, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            if VENDOR.search(line) and not is_ignore_entry(path, line):
                if allow and allow.search(line):
                    continue
                hits.append((path, no, line.strip()[:160]))
    return hits


def scan_messages(rng, allow):
    hits = []
    out = git("log", "--format=%H%x1f%B%x1e", rng)
    for rec in out.split("\x1e"):
        if "\x1f" not in rec:
            continue
        sha, msg = rec.strip().split("\x1f", 1)
        for line in msg.splitlines():
            if VENDOR.search(line) and not (allow and allow.search(line)):
                hits.append((f"commit {sha[:10]}", 0, line.strip()[:160]))
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--range", help="commit range whose messages to check, e.g. origin/main..HEAD")
    a = ap.parse_args()
    root = git("rev-parse", "--show-toplevel").strip()
    os.chdir(root)
    allow = load_allow(root)
    hits = scan_files(root, allow)
    if a.range:
        hits += scan_messages(a.range, allow)
    for where, no, text in hits:
        print(f"{where}:{no}: {text}" if no else f"{where}: {text}")
    if hits:
        print(f"\n{len(hits)} suspicious match(es). Review them before pushing.", file=sys.stderr)
        return 1
    print("No development-tool attribution found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
