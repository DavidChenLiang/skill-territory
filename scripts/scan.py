#!/usr/bin/env python3
"""
Extract skill metadata and surface candidate territory clusters.

Read-only. Never writes back to any SKILL.md.

Usage:
    python3 scan.py /path/to/skills-dir
    python3 scan.py /path/to/skills-dir --json

Output: one block per candidate cluster, showing which skills share which
trigger nouns, plus per-skill delivery-form hints. The clustering here is
deliberately crude (shared keyword counting) -- it exists to narrow the
field so the agent can make the real call. Do not treat cluster output as
a verdict.
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict

# Trigger nouns typed by *what the user gets back*, not by topic.
# This is the axis that actually separates competing skills.
FORM_HINTS = {
    "svg": ["svg", "vector"],
    "png": ["png", "raster", "screenshot", "export"],
    "drawio_source": [".drawio", "drawio", "editable source", "xml source"],
    "excalidraw_source": ["excalidraw", ".excalidraw"],
    "html": ["html", "standalone", "interactive", "explorable", "webpage"],
    "inline": ["inline", "widget", "preview panel", "renders inline"],
    "docx": ["docx", "word", "doc "],
    "xlsx": ["xlsx", "excel", "spreadsheet", "workbook"],
    "pptx": ["pptx", "powerpoint", "slide", "deck"],
    "pdf": ["pdf"],
}

# Coarse intent verbs. Skills sharing a verb AND a noun overlap.
VERBS = [
    "create", "generate", "draw", "design", "build", "edit", "modify",
    "validate", "diagnose", "debug", "test", "publish", "export", "convert",
    "analyze", "review", "optimize", "install", "search", "sync",
]

NOUNS = [
    "diagram", "flowchart", "architecture", "sequence", "workflow",
    "schema", "chart", "graph", "image", "photo", "firmware", "device",
    "document", "report", "spreadsheet", "slide", "presentation",
    "attendance", "leave", "holiday", "recipe", "skill", "memory",
    "bundle", "package", "release",
]

# Words so common they create false clusters. A shared generic noun is weak
# evidence: passport-build/device-test/publisher share "firmware" but are
# pipeline stages; self-improving shares "skill" but does agent introspection.
GENERIC_NOUNS = {"skill", "workflow", "image", "document", "report", "memory", "device"}

FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def read_frontmatter(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError):
        return None
    m = FRONTMATTER.match(text)
    if not m:
        return None
    block = m.group(1)
    meta = {}
    key = None
    buf = []
    for line in block.split("\n"):
        if re.match(r"^[a-zA-Z_-]+:", line):
            if key:
                meta[key] = " ".join(buf).strip()
            key = line.split(":", 1)[0].strip()
            buf = [line.split(":", 1)[1].strip()]
        elif key and line.strip():
            buf.append(line.strip())
    if key:
        meta[key] = " ".join(buf).strip()
    for k in list(meta):
        meta[k] = meta[k].strip().strip('"').strip("'").strip(">-").strip()
    return meta


def collect(root):
    skills = []
    for entry in sorted(os.listdir(root)):
        d = os.path.join(root, entry)
        if not os.path.isdir(d):
            continue
        md = os.path.join(d, "SKILL.md")
        if not os.path.isfile(md):
            md = os.path.join(d, "skill.md")
            if not os.path.isfile(md):
                continue
        # nested skills (agents inside a skill package) get skipped by default
        meta = read_frontmatter(md)
        if not meta:
            continue
        desc = meta.get("description", "")
        skills.append({
            "dir": entry,
            "path": md,
            "name": meta.get("name", entry),
            "description": desc,
            "len": len(desc),
        })
    return skills


def cluster(skills):
    verb_sets = {}
    noun_sets = {}
    forms = {}
    for s in skills:
        text = (s["description"] + " " + s["name"]).lower()
        verb_sets[s["dir"]] = {v for v in VERBS if v in text}
        noun_sets[s["dir"]] = {n for n in NOUNS if n in text}
        forms[s["dir"]] = sorted(
            f for f, hints in FORM_HINTS.items() if any(h in text for h in hints)
        )

    groups = defaultdict(list)
    dirs = [s["dir"] for s in skills]
    for i, a in enumerate(dirs):
        for b in dirs[i + 1:]:
            shared_nouns = noun_sets[a] & noun_sets[b]
            shared_verbs = verb_sets[a] & verb_sets[b]
            if shared_nouns and shared_verbs:
                key = "/".join(sorted(shared_nouns))
                groups[key].append((a, b, sorted(shared_verbs)))
    return groups, forms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.root):
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 1

    skills = collect(args.root)
    if not skills:
        print(f"no SKILL.md found under {args.root}", file=sys.stderr)
        return 1

    groups, forms = cluster(skills)

    if args.json:
        print(json.dumps({
            "root": args.root,
            "skills": skills,
            "forms": forms,
            "pairs": {k: v for k, v in groups.items()},
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"scanned {len(skills)} skills under {args.root}\n")

    print("== delivery-form hints (this is the axis that separates rivals) ==")
    for s in skills:
        f = forms[s["dir"]] or ["(none detected)"]
        print(f"  {s['dir']:<32} {'|'.join(f)}")

    print("\n== candidate overlap pairs (shared noun + shared verb) ==")
    entries = []
    for key, pairs in groups.items():
        dirs = sorted({d for p in pairs for d in p[:2]})
        if len(dirs) < 2:
            continue
        nouns = set(key.split("/"))
        generic = nouns <= GENERIC_NOUNS
        entries.append((generic, -len(dirs), key, dirs))

    # high-confidence clusters first; generic-word clusters last
    entries.sort()

    for generic, _, key, dirs in entries:
        tag = "LOW  通用词，多半是误聚" if generic else "HIGH"
        print(f"\n  [{tag}]  [{key}]  {len(dirs)} skills")
        for d in dirs:
            print(f"    - {d}")

    print("\nNOTE: pairs above are keyword co-occurrence, not a verdict.")
    print("      LOW  clusters usually need manual splitting by pipeline stage.")
    print("      HIGH clusters can ALSO be pipeline stages (e.g. passport-build /")
    print("      device-test / publisher share 'firmware' but never compete).")
    print("      Confirm with boundary axes before writing any dispatcher.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
