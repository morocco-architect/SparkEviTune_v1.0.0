#!/usr/bin/env python3
"""Create SHA-256 inventory from *committed Git blobs*, without writing to repository.

Example (after committing all changes):
python3 scripts/create_round2_commit_manifest.py --revision HEAD \
  --output /tmp/round2-commit-SHA256SUMS.txt

This inventories committed files, not untracked/unstaged working-tree data.
The new output lives outside the repository and is not a replacement for
historic manifests or a retroactively modified release tag.
"""
from __future__ import annotations
import argparse
import hashlib
import subprocess
from pathlib import Path


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args])


def run(revision: str, output: Path):
    repo = Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve()
    output = output.resolve()
    if output == repo or repo in output.parents:
        raise SystemExit("Refusing to write inventory inside the checkout; use /tmp")
    commit = git("rev-parse", f"{revision}^{{commit}}").decode().strip()
    paths = [p for p in git("ls-tree", "-r", "--name-only", "-z", commit).split(b"\0") if p]
    lines = [f"# SHA-256 manifest of committed Git blob contents", f"# Commit: {commit}",
             "# Not a statement about untracked files or external experimental archives"]
    count = 0
    for raw in sorted(paths):
        path = raw.decode("utf-8", errors="surrogateescape")
        # Git blob contents in a specific commit; do not inspect working tree.
        blob = git("show", f"{commit}:{path}")
        lines.append(f"{hashlib.sha256(blob).hexdigest()}  ./{path}")
        count += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise SystemExit(f"Output exists; will not overwrite: {output}")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {count} Git-blob digests for commit {commit} to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.revision, args.output)
