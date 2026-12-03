#!/usr/bin/env python3
"""Offline comparison of two authorized course registry/audit JSON files.

Accepts track/module summaries with either numeric question counts or question
arrays. Does not import JS, output question text, invent data or patch websites.
"""
import argparse
import json
from pathlib import Path
import re

def read(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d.get("tracks"), list) or not isinstance(d.get("modules"), dict):
        raise ValueError("expected tracks array and modules object")
    if d.get("errors"):
        raise ValueError("audit contains load errors; resolve them before comparing")
    return d

def count(m, key):
    v = m.get(key)
    if isinstance(v, list):
        return len(v)
    return v if isinstance(v, int) and not isinstance(v, bool) else None

def stable(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"))

def question_delta(a, b):
    if not isinstance(a, list) or not isinstance(b, list):
        return None
    seen = {}
    for q in b:
        if isinstance(q, dict) and all(k in q for k in ("q", "o", "a")):
            seen.setdefault(stable(q["q"]), set()).add(stable([q["o"], q["a"]]))
    added = set()
    conflicts = set()
    for q in a:
        if not isinstance(q, dict) or not all(k in q for k in ("q", "o", "a")):
            continue
        k, v = stable(q["q"]), stable([q["o"], q["a"]])
        if k not in seen:
            added.add(k)
        elif v not in seen[k]:
            conflicts.add(k)
    return {"missing_prompt_count": len(added), "conflicting_prompt_count": len(conflicts)}

def compare(o, b):
    ot = {t["id"]: t for t in o["tracks"]}
    bt = {t["id"]: t for t in b["tracks"]}
    om, bm = o["modules"], b["modules"]
    missing = sorted(om.keys() - bm.keys())
    links, labs, changes, counts, questions = [], [], [], [], []
    seeds = set()
    for tid, track in ot.items():
        old = set(bt.get(tid, {}).get("modules", []))
        links.extend({"track": tid, "module": mid} for mid in track.get("modules", []) if mid not in old)
    for mid, m in om.items():
        before = bm.get(mid, {})
        old_labs = {l["id"]: l for l in before.get("labs", [])}
        for lab in m.get("labs", []):
            lid = lab["id"]
            if lid not in old_labs:
                labs.append({"module": mid, "lab": lid})
            else:
                diff = {k: {"original": lab[k], "baseline": old_labs[lid][k]}
                        for k in ("devices", "tasks", "checks")
                        if k in lab and k in old_labs[lid] and lab[k] != old_labs[lid][k]}
                if diff:
                    changes.append({"module": mid, "lab": lid, "differences": diff})
        row = {}
        for k in ("lessons", "questions", "rawQuestions"):
            x, y = count(m, k), count(before, k)
            if x is not None and x != y:
                row[k] = {"original": x, "baseline": y}
        if row:
            counts.append({"module": mid, "differences": row})
        delta = question_delta(m.get("questions"), before.get("questions"))
        if delta and any(delta.values()):
            questions.append({"module": mid, **delta})
        chunk = m.get("chunk")
        if isinstance(chunk, str) and re.fullmatch(r"[A-Za-z0-9_.-]+\.(?:js|mjs)", chunk):
            if mid not in bm or row or delta and any(delta.values()) or before.get("chunk") != chunk:
                seeds.add(chunk)
    return {"original_tracks": len(ot), "baseline_tracks": len(bt),
            "original_modules": len(om), "baseline_modules": len(bm),
            "missing_tracks": sorted(ot.keys() - bt.keys()), "missing_modules": missing,
            "missing_links": links, "missing_labs": labs, "lab_count_differences": changes,
            "module_count_differences": counts, "question_differences_when_arrays_available": questions,
            "candidate_original_chunks": sorted(seeds),
            "limitations": ["Count differences do not prove a feature is missing or broken.",
                            "Different chunk names may be different builds, not missing assets.",
                            "No question content or migration patches are exported."]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("baseline", type=Path)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    try:
        report = compare(read(args.original), read(args.baseline))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "audit-comparison.json").write_text(json.dumps(report, indent=2) + "\n")
        (args.out / "candidate-chunks.txt").write_text("\n".join(report["candidate_original_chunks"]) + "\n")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        p.exit(2, "Audit comparison failed: %s\n" % exc)
    print("Compared %d original and %d baseline modules; %d candidate chunks." %
          (report["original_modules"], report["baseline_modules"], len(report["candidate_original_chunks"])))

if __name__ == "__main__":
    main()
