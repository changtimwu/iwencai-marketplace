#!/usr/bin/env python3
"""
Install every skill in this marketplace into WorkBuddy desktop in one go.

WorkBuddy has no third-party marketplace, and its "Upload Skill" menu takes one
folder at a time. What Upload actually does is copy the skill folder to
~/.workbuddy-ai/skills/<name>/ and add a _user_meta.json. This script does the
same for every plugins/*/skills/*/ folder.

Usage (restart WorkBuddy afterwards):
  python3 scripts/install-workbuddy.py              # install missing skills only
  python3 scripts/install-workbuddy.py --update     # also overwrite installed ones
  python3 scripts/install-workbuddy.py --dry-run
  python3 scripts/install-workbuddy.py --src ~/.claude/plugins/marketplaces/iwencai
"""

import argparse
import json
import shutil
import time
from pathlib import Path

DEFAULT_SRC = Path(__file__).resolve().parent.parent
DEST = Path.home() / ".workbuddy-ai" / "skills"
META = "_user_meta.json"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC, help="marketplace root (contains plugins/)")
    ap.add_argument("--dest", type=Path, default=DEST)
    ap.add_argument("--update", action="store_true", help="overwrite skills that are already installed")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    skills = sorted(p.parent for p in args.src.expanduser().glob("plugins/*/skills/*/SKILL.md"))
    if not skills:
        raise SystemExit(f"no skills found under {args.src}/plugins/*/skills/*/")
    if not args.dest.parent.exists():
        raise SystemExit(f"{args.dest.parent} not found - is WorkBuddy installed and launched once?")

    installed = updated = skipped = 0
    for src in skills:
        name, target = src.name, args.dest / src.name
        exists = target.exists()
        if exists and not args.update:
            print(f"  skip     {name} (already installed)")
            skipped += 1
            continue
        print(f"  {'update' if exists else 'install':8} {name}")
        if args.dry_run:
            continue
        meta = None
        if exists:  # keep WorkBuddy's original install record
            try:
                meta = json.loads((target / META).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
            shutil.rmtree(target)
        shutil.copytree(src, target, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__"))
        meta = meta or {"name": name, "installedAt": int(time.time() * 1000), "source": "userImport"}
        (target / META).write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        updated += exists
        installed += not exists

    print(f"\ninstalled {installed}, updated {updated}, skipped {skipped} -> {args.dest}")
    if installed or updated:
        print("Quit and reopen WorkBuddy to load the skills.")


if __name__ == "__main__":
    main()
