#!/usr/bin/env python3
"""
update_data.py — Reads all MILESTONE, ROADMAP, SPECS, and BUG front matter
in this SPECS folder and rewrites data.js for the dashboard.

Usage:
    python3 update_data.py
    python3 update_data.py --dry-run   # print data.js to stdout, don't write
"""

import re
import json
import sys
from datetime import date
from pathlib import Path

SPECS_DIR = Path(__file__).parent


# ── YAML front matter parser (no deps) ──────────────────────────────────────

def parse_front_matter(text: str) -> tuple[dict, str]:
    """Return (front_matter_dict, body) from a markdown file string."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm_text = text[3:end].strip()
    body = text[end + 4:].strip()
    return _parse_yaml_simple(fm_text), body


def _parse_yaml_simple(text: str) -> dict:
    """Minimal YAML parser — handles strings, lists, and nested list-of-dicts."""
    result: dict = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        # top-level key: value
        m = re.match(r'^(\w[\w\-]*)\s*:\s*(.*)', line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val == "" or val is None:
            # look ahead for list items
            items = []
            i += 1
            while i < len(lines):
                item_line = lines[i]
                # list item at top level: "  - value"
                lm = re.match(r'^\s{0,2}-\s+(.*)', item_line)
                if lm:
                    item_val = lm.group(1).strip()
                    # check if it's a nested dict start
                    dm = re.match(r'^(\w[\w\-]*)\s*:\s*(.*)', item_val)
                    if dm:
                        # collect nested dict
                        nested = {dm.group(1): _coerce(dm.group(2).strip())}
                        i += 1
                        while i < len(lines):
                            nl = lines[i]
                            nm = re.match(r'^\s{4,}(\w[\w\-]*)\s*:\s*(.*)', nl)
                            if nm:
                                nested[nm.group(1)] = _coerce(nm.group(2).strip())
                                i += 1
                            else:
                                break
                        items.append(nested)
                    else:
                        items.append(_coerce(item_val))
                        i += 1
                elif re.match(r'^\w', item_line):
                    break  # next top-level key
                else:
                    i += 1
            result[key] = items
        else:
            result[key] = _coerce(val)
            i += 1
    return result


def _coerce(val: str):
    if val in ("true", "True"):
        return True
    if val in ("false", "False"):
        return False
    if re.match(r'^\d+$', val):
        return int(val)
    # strip surrounding quotes
    if (val.startswith('"') and val.endswith('"')) or \
       (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    return val


# ── File readers ─────────────────────────────────────────────────────────────

def read_milestones() -> list[dict]:
    milestones = []
    for f in sorted(SPECS_DIR.glob("MILESTONE-*.md")):
        fm, _ = parse_front_matter(f.read_text())
        if not fm:
            continue
        milestones.append({
            "id": str(fm.get("milestone", f.stem.split("-")[1])),
            "name": fm.get("name", f.stem),
            "date": str(fm.get("date", "TBD")),
            "status": fm.get("status", "planned"),
            "roadmaps": fm.get("roadmaps", []),
        })
    return milestones


def read_roadmaps() -> list[dict]:
    roadmaps = []
    for f in sorted(SPECS_DIR.glob("ROADMAP-[0-9]*.md")):
        if "BUGS" in f.stem:
            continue
        fm, body = parse_front_matter(f.read_text())
        if not fm:
            continue

        # title: first # heading from body
        title_m = re.search(r'^#\s+(.+)', body, re.MULTILINE)
        title = title_m.group(1).strip() if title_m else f.stem

        phases = []
        for p in fm.get("phases", []):
            phases.append({
                "phase": p.get("phase", 0),
                "ref": p.get("ref", ""),
                "for": p.get("for", "claude-code"),
                "scope": p.get("scope", ""),
                "status": p.get("status", "not-started"),
            })

        completed = sum(1 for p in phases if p["status"] == "complete")
        total = len(phases)
        pct = round(completed / total * 100) if total else 0
        next_phase = next(
            ({"phase": p["phase"], "scope": p["scope"]}
             for p in phases if p["status"] != "complete"),
            None
        )

        roadmaps.append({
            "id": str(fm.get("roadmap", f.stem.split("-")[1])),
            "title": title,
            "milestone": fm.get("milestone", ""),
            "status": fm.get("status", "draft"),
            "date": str(fm.get("date", "")),
            "phases": phases,
            "totalPhases": total,
            "completedPhases": completed,
            "progressPct": pct,
            "nextPhase": next_phase,
        })
    return roadmaps


def read_bugs() -> list[dict]:
    bugs = []
    for f in sorted(SPECS_DIR.glob("BUG-*.md")):
        fm, body = parse_front_matter(f.read_text())
        if not fm:
            continue
        title_m = re.search(r'^#\s+(.+)', body, re.MULTILINE)
        title = title_m.group(1).strip() if title_m else f.stem
        bugs.append({
            "file": f.name,
            "title": title,
            "discovered": str(fm.get("discovered", "")),
            "roadmap": fm.get("roadmap", "none"),
            "milestone": fm.get("milestone", "none"),
            "status": fm.get("status", "unconfirmed"),
            "severity": fm.get("severity", "low"),
            "scope": fm.get("scope", ""),
        })
    return bugs


def count_specs() -> int:
    return len(list(SPECS_DIR.glob("SPECS-*-P*.md")))


# ── Derive milestone progress from roadmap data ───────────────────────────────

def enrich_milestones(milestones: list[dict], roadmaps: list[dict]) -> list[dict]:
    roadmap_map = {f"ROADMAP-{r['id']}.md": r for r in roadmaps}
    for m in milestones:
        total = sum(
            roadmap_map[r]["totalPhases"]
            for r in m["roadmaps"] if r in roadmap_map
        )
        completed = sum(
            roadmap_map[r]["completedPhases"]
            for r in m["roadmaps"] if r in roadmap_map
        )
        m["totalPhases"] = total
        m["completedPhases"] = completed
        m["progressPct"] = round(completed / total * 100) if total else 0
    return milestones


# ── Build dashboardData ───────────────────────────────────────────────────────

def build_data() -> dict:
    milestones = read_milestones()
    roadmaps = read_roadmaps()
    bugs = read_bugs()
    milestones = enrich_milestones(milestones, roadmaps)

    open_bugs = [b for b in bugs if b["status"] != "fixed"]
    critical_bugs = [b for b in open_bugs if b["severity"] == "critical"]

    # infer project name from first milestone or folder
    project_name = milestones[0]["name"].split(" — ")[0] if milestones else SPECS_DIR.parent.name

    return {
        "meta": {
            "title": f"{project_name} — Specs Dashboard",
            "generated": str(date.today()),
            "totalMilestones": len(milestones),
            "totalRoadmaps": len(roadmaps),
            "totalSpecs": count_specs(),
            "openBugs": len(open_bugs),
            "criticalBugs": len(critical_bugs),
        },
        "milestones": milestones,
        "roadmaps": roadmaps,
        "bugs": bugs,
    }


# ── Write data.js ─────────────────────────────────────────────────────────────

def to_js(data: dict) -> str:
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    return f"const dashboardData = {json_str};\n"


def main():
    dry_run = "--dry-run" in sys.argv
    data = build_data()
    js = to_js(data)

    if dry_run:
        print(js)
    else:
        out = SPECS_DIR / "data.js"
        out.write_text(js)
        print(f"✓ data.js updated ({len(data['milestones'])} milestones, "
              f"{len(data['roadmaps'])} roadmaps, "
              f"{len(data['bugs'])} bugs)")


if __name__ == "__main__":
    main()
