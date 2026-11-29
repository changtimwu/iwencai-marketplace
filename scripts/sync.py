#!/usr/bin/env python3
"""
Sync 同花顺问财 SkillHub skills into this Claude Code plugin marketplace.

For every skill in the SkillHub catalog whose name matches --prefix
(default "hithink-"), download its zip and lay it out as a plugin:

  plugins/<slug>/.claude-plugin/plugin.json
  plugins/<slug>/skills/<slug>/{SKILL.md,scripts/,LICENSE.txt}

then regenerate .claude-plugin/marketplace.json.

Stdlib only.  Usage:
  python3 scripts/sync.py [--prefix hithink-] [--dry-run]
"""

import argparse
import hashlib
import io
import json
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_URL = "https://www.iwencai.com/gateway/market/api/v1/skills/square?current={page}&size=50"
DOWNLOAD_URL = "https://ms.10jqka.com.cn/gateway/market/api/v1/skills/square/download?name={slug}"
# The catalog endpoint rejects Python's default User-Agent with 403.
UA = {"User-Agent": "Mozilla/5.0 (compatible; iwencai-marketplace-sync)"}

MARKETPLACE_NAME = "iwencai"
OWNER = {"name": "changtimwu"}


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def catalog():
    records, page = [], 1
    while True:
        data = json.loads(get(CATALOG_URL.format(page=page)))["data"]
        records += data["records"]
        if page >= data["total_pages"]:
            return records
        page += 1


def category_of(slug):
    return "selector" if slug.endswith("-selector") else "query"


def extract(slug, blob, dest):
    """Unzip into dest, stripping the top-level <slug>/ folder. Rejects
    absolute paths and '..' so a malformed zip can't write outside dest."""
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for info in z.infolist():
            parts = Path(info.filename).parts
            if not parts or info.is_dir():
                continue
            if parts[0] == slug:
                parts = parts[1:]
            if not parts or Path(info.filename).is_absolute() or ".." in parts or "__MACOSX" in parts:
                continue
            target = dest.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(info))
    if not (dest / "SKILL.md").exists():
        raise RuntimeError(f"{slug}: zip has no SKILL.md")


def tree_hash(path):
    h = hashlib.sha256()
    for f in sorted(p for p in path.rglob("*") if p.is_file()):
        h.update(str(f.relative_to(path)).encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefix", default="hithink-", help='skill name prefix to include ("" = all)')
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    skills = sorted(
        (r for r in catalog() if r["name"].startswith(args.prefix) and r.get("is_public") == 1),
        key=lambda r: r["name"],
    )
    print(f"{len(skills)} skills match prefix {args.prefix!r}", file=sys.stderr)
    if args.dry_run:
        for s in skills:
            print(f"  {s['name']:34} {s['cn_name']}")
        return

    plugins_dir = ROOT / "plugins"
    plugins_dir.mkdir(exist_ok=True)
    entries, changed, failed = [], [], []
    for s in skills:
        slug = s["name"]
        plugin_dir = plugins_dir / slug
        skill_dir = plugin_dir / "skills" / slug
        try:
            blob = get(DOWNLOAD_URL.format(slug=urllib.parse.quote(slug)))
            tmp = plugin_dir.with_name(f".{slug}.tmp")
            shutil.rmtree(tmp, ignore_errors=True)
            extract(slug, blob, tmp)
        except Exception as e:  # keep the previous copy if a download fails
            print(f"  FAILED {slug}: {e}", file=sys.stderr)
            failed.append(slug)
            if not skill_dir.exists():
                continue
        else:
            before = tree_hash(skill_dir) if skill_dir.exists() else None
            if before != tree_hash(tmp):
                shutil.rmtree(skill_dir, ignore_errors=True)
                skill_dir.parent.mkdir(parents=True, exist_ok=True)
                tmp.rename(skill_dir)
                changed.append(slug)
            else:
                shutil.rmtree(tmp)

        desc = f"{s['cn_name']}：{s['description']}"
        manifest = {
            "name": slug,
            "description": desc,
            "author": {"name": "同花顺问财 (iWencai)", "url": "https://www.iwencai.com/skillhub"},
            "homepage": "https://www.iwencai.com/skillhub",
            "license": "MIT",
            "keywords": ["iwencai", "问财", "同花顺", category_of(slug)],
        }
        (plugin_dir / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (plugin_dir / ".claude-plugin" / "plugin.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        entries.append({
            "name": slug,
            "source": f"./plugins/{slug}",
            "description": desc,
            "category": category_of(slug),
            "keywords": manifest["keywords"],
        })

    # Drop plugins that disappeared from the catalog.
    keep = {e["name"] for e in entries}
    removed = [p.name for p in plugins_dir.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in keep]
    for name in removed:
        shutil.rmtree(plugins_dir / name)

    marketplace = {
        "name": MARKETPLACE_NAME,
        "owner": OWNER,
        "metadata": {
            "description": "同花顺问财 SkillHub skills (hithink series) packaged as Claude Code plugins. Requires IWENCAI_API_KEY.",
        },
        "plugins": entries,
    }
    (ROOT / ".claude-plugin").mkdir(exist_ok=True)
    (ROOT / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(marketplace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"plugins: {len(entries)}  changed: {len(changed)}  removed: {len(removed)}  failed: {len(failed)}", file=sys.stderr)
    for name in changed:
        print(f"  changed {name}", file=sys.stderr)
    for name in removed:
        print(f"  removed {name}", file=sys.stderr)
    if failed and len(failed) == len(skills):
        sys.exit(1)


if __name__ == "__main__":
    main()
