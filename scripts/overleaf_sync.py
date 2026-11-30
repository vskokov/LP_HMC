#!/usr/bin/env python3
"""Sync paper/ with the Overleaf project (git), merging, never overwriting.

The Overleaf clone lives next to the repo (default ~/Binder/LP_HMC_overleaf, credentials in
~/.config/lp_hmc/overleaf-credentials, read by git's store helper).  Overleaf keeps the paper
files at its root; here they live in paper/.

  pull   git pull in the clone, then three-way merge every text file (main.tex, refs.bib):
         base = the Overleaf version at the last sync, ours = paper/<f>, theirs = Overleaf
         HEAD.  Conflicts are left marked in paper/<f> and reported (exit 1).
  push   refuses unless the clone is at the last-synced commit after a fresh pull (i.e. the
         collaborators' edits are merged); copies the source files (main.tex, refs.bib,
         figures/*.{pdf,png}) into the clone, commits with -m MESSAGE and pushes.
  status what changed on Overleaf since the last sync (diff of main.tex).

The last-synced Overleaf commit is kept in <clone>/.git/lp_hmc_lastsync.
Usage: python3 scripts/overleaf_sync.py pull | push -m "msg" | status
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
CLONE = Path.home() / "Binder" / "LP_HMC_overleaf"
TEXT = ("main.tex", "refs.bib")
STATE = CLONE / ".git" / "lp_hmc_lastsync"


def git(*args: str, capture: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(CLONE), *args], capture_output=capture, text=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr}")
    return r.stdout.strip() if capture else ""


def last_sync() -> str:
    if not STATE.is_file():
        sys.exit(f"no {STATE}: record the base first (echo <overleaf commit> > {STATE})")
    return STATE.read_text().strip()


def pull() -> int:
    git("pull", "-q", "--ff-only")
    base_c, head = last_sync(), git("rev-parse", "HEAD")
    if base_c == head:
        print("Overleaf unchanged since the last sync")
        return 0
    conflicts = 0
    with tempfile.TemporaryDirectory() as tmp:
        for f in TEXT:
            b, t = Path(tmp) / f"base_{f}", Path(tmp) / f"theirs_{f}"
            b.write_text(git("show", f"{base_c}:{f}") + "\n")
            t.write_text(git("show", f"{head}:{f}") + "\n")
            ours = PAPER / f
            r = subprocess.run(["git", "merge-file", "-L", "ours (repo)", "-L", "base", "-L", "overleaf",
                                str(ours), str(b), str(t)], capture_output=True, text=True)
            if r.returncode < 0 or r.returncode > 127:
                sys.exit(f"merge-file failed on {f}: {r.stderr}")
            print(f"{f}: {'merged' if r.returncode == 0 else f'{r.returncode} CONFLICT(S), marked in paper/{f}'}")
            conflicts += r.returncode
    STATE.write_text(head + "\n")
    return 1 if conflicts else 0


def push(message: str) -> int:
    git("fetch", "-q")
    if git("rev-parse", "HEAD") != git("rev-parse", "@{u}"):
        sys.exit("Overleaf has new commits: run `pull` first")
    if git("rev-parse", "HEAD") != last_sync():
        sys.exit("clone moved since the last sync: run `pull` first")
    for f in TEXT:
        text = (PAPER / f).read_text()
        if "<<<<<<<" in text or ">>>>>>>" in text:
            sys.exit(f"unresolved conflict markers in paper/{f}")
        shutil.copy2(PAPER / f, CLONE / f)
    (CLONE / "figures").mkdir(exist_ok=True)
    for fig in sorted((PAPER / "figures").glob("*")):
        if fig.suffix in (".pdf", ".png"):
            shutil.copy2(fig, CLONE / "figures" / fig.name)
    git("add", "-A", "main.tex", "refs.bib", "figures")
    if not git("status", "--porcelain"):
        print("nothing to push")
        return 0
    git("commit", "-q", "-m", message)
    git("push", "-q")
    STATE.write_text(git("rev-parse", "HEAD") + "\n")
    print("pushed", git("log", "-1", "--oneline"))
    return 0


def status() -> int:
    git("fetch", "-q")
    base_c, up = last_sync(), git("rev-parse", "@{u}")
    if base_c == up:
        print("Overleaf unchanged since the last sync")
    else:
        print(git("diff", "--stat", base_c, up))
        print(git("diff", base_c, up, "--", "main.tex"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pull")
    p = sub.add_parser("push"); p.add_argument("-m", "--message", required=True)
    sub.add_parser("status")
    a = ap.parse_args()
    return {"pull": pull, "status": status}.get(a.cmd, lambda: push(a.message))()


if __name__ == "__main__":
    raise SystemExit(main())
