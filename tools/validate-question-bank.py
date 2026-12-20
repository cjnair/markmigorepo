"""Validate MarkMigo with Python 3.9+ and refresh offline summaries on request."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "data/config/cbse/class-10"
DATA = ROOT / "data/cbse/class-10"
AUDIT = ROOT / "docs/audit"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def report(rows):
    counts = Counter(q["syllabusStatus"] for q in rows)
    return {"total": len(rows), "images": sum(len(q["images"]) for q in rows),
            "eligible": counts["eligible"], "practice-only": counts["practice-only"],
            "needs-review": counts["needs-review"]}


def split(rows, key):
    buckets = {}
    for q in rows:
        buckets.setdefault(key(q), []).append(q)
    return {k: report(v) for k, v in sorted(buckets.items())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Refresh coverage JSON and planner data")
    args = parser.parse_args()
    subjects = read(CONFIG / "subjects.json")
    books = read(CONFIG / "chapters.json")
    groups = read(CONFIG / "groups.json")
    syllabus = read(CONFIG / "syllabus/2026-27.json")
    migration = read(AUDIT / "migration.json")
    summary = {"session": syllabus["session"], "subjects": {}}
    counts, paths, all_rows, ids = {}, set(), [], set()
    signatures = set()
    with (AUDIT / "extraction/review-audit.csv").open(encoding="utf-8", newline="") as f:
        papers = {r["paper_id"]: int(r["scored_questions"]) for r in csv.DictReader(f)
                  if r["practice_status"] == "active"}
    require(len({g["id"] for g in groups}) == len(groups), "Duplicate group ID")
    require(len({s["code"] for s in subjects}) == len(subjects), "Duplicate subject")
    require({s["folder"] for s in subjects if s["enabled"]} ==
            {p.parent.name for p in DATA.glob("*/master-mcq.json")}, "Subject folders")
    for group in groups:
        require(group["chapters"] and group["subjects"], group["name"])
        require(set(group["subjects"]) <= {s["code"] for s in subjects}, group["name"])
    for s in subjects:
        code = s["code"]
        chapters = {b + "/" + ch["id"] for b in s["books"] for ch in books[b]["chapters"]}
        for group in groups:
            if code in group["subjects"]:
                require(set(group["chapters"]) <= chapters, group["name"])
        if not s["enabled"]:
            continue
        folder = DATA / s["folder"]
        rows = read(folder / "master-mcq.json")
        catalog = read(AUDIT / "classification" / (code + ".json"))
        require(catalog["session"] == syllabus["session"] == syllabus["subjects"][code]["session"], code)
        with (AUDIT / "classification" / (code + ".csv")).open(encoding="utf-8", newline="") as f:
            decisions = list(csv.DictReader(f))
        by_id = {r["id"]: r for r in decisions}
        require(len(by_id) == len(decisions) == len(rows), code + " decision count")
        for q in rows:
            uid = q["id"]
            require(uid and uid not in ids and uid in by_id, uid)
            ids.add(uid)
            require(q["subject"] == code and q["class"] == 10 and q["board"] == "CBSE"
                    and q["type"] == "MCQ" and q["active"] is True, uid)
            require(q["question"].strip() and q["explanation"].strip(), uid)
            require("\\n" not in q["question"], uid + " literal newline escape")
            require([o["key"] for o in q["options"]] == list("ABCD")
                    and q["answer"] in list("ABCD"), uid)
            choices = {o["text"].strip() for o in q["options"]}
            require(len(choices) == 4 and "" not in choices, uid)
            require(q["chapter"] in chapters, uid)
            mapping = catalog["chapters"][q["chapter"]]
            require(q["topic"] in mapping["topics"] and q["curriculumGroup"] == mapping["group"], uid)
            require(q["syllabusSession"] == syllabus["session"] and q["syllabusStatus"]
                    in {"eligible", "practice-only", "needs-review"}, uid)
            require(q["syllabusStatus"] == "eligible" or (q["syllabusReason"] or "").strip(), uid)
            require(all((q[k] or "") == v for k, v in by_id[uid].items()), uid + " audit mismatch")
            image_hashes = []
            for i, img in enumerate(q["images"], 1):
                require(img["path"] == f"images/{uid}-{i:02}.webp" and img["alt"].strip(), uid)
                path = folder / img["path"]
                name = path.relative_to(ROOT).as_posix()
                require(path.resolve().is_relative_to(folder.resolve()) and path.is_file(), name)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                require(digest == migration["images"][name]["sha256"], name)
                image_hashes.append(digest)
                paths.add(name)
            signature = (q["question"].strip(), tuple(sorted(choices)), tuple(image_hashes))
            require(signature not in signatures, uid + " duplicate question and options")
            signatures.add(signature)
        all_rows.extend(rows)
        stats = summary["subjects"][code] = report(rows)
        for field in ("chapter", "curriculumGroup", "topic"):
            stats[field] = split(rows, lambda q: q[field])
        stats["year"] = split(rows, lambda q: str(q["source"]["year"]))
        counts[code] = {k: v["eligible"] for k, v in stats["chapter"].items()}
    for q in read(CONFIG / "mcq-revisions.json")["originals"].values():
        for img in q["images"]:
            path = next(DATA.glob("*-" + q["subject"])) / img["path"]
            name = path.relative_to(ROOT).as_posix()
            require(hashlib.sha256(path.read_bytes()).hexdigest() == migration["images"][name]["sha256"], name)
            paths.add(name)
    require(paths == set(migration["images"]) ==
            {p.relative_to(ROOT).as_posix() for p in DATA.glob("*/images/*.webp")}, "Image inventory")
    # The extraction audit records original totals, including later removals.
    accounting = Counter(q["source"]["paperId"] for q in all_rows)
    changed = set()
    survivors = {}
    with (AUDIT / "master-review/cleanup.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            uid = row["id"]
            require(uid not in changed and row["paperId"] in papers, uid)
            changed.add(uid)
            if row["action"] == "fix":
                require(uid in ids, uid)
                continue
            require(row["action"] == "remove" and uid not in ids, uid)
            accounting[row["paperId"]] += 1
            if row["group"]:
                kept = row["retainedId"]
                require(kept in ids and survivors.setdefault(row["group"], kept) == kept, uid)
    require(accounting == papers, "Paper audit mismatch")
    summary["totals"] = report(all_rows)
    planner = ROOT / "docs/group-planner.html"
    html = planner.read_text(encoding="utf-8")
    start = html.index("const d=") + len("const d=")
    _, length = json.JSONDecoder().raw_decode(html[start:])
    payload = dict(version=1, session=syllabus["session"], notes=syllabus["notes"],
                   subjects=subjects, books=books, groups=groups, counts=counts,
                   types=read(CONFIG / "question-types.json"), sources=syllabus["sources"])
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    outputs = {planner: html[:start] + data + html[start + length:],
               AUDIT / "coverage/coverage.json": json.dumps(summary, indent=2, ensure_ascii=False) + "\n"}
    for path, content in outputs.items():
        if args.refresh and (not path.exists() or path.read_text(encoding="utf-8") != content):
            path.write_text(content, encoding="utf-8")
        else:
            require(path.exists() and path.read_text(encoding="utf-8") == content,
                    f"Run with --refresh to update {path.name}")
    print("Validated", len({q["source"]["paperId"] for q in all_rows}), "papers", summary["totals"])


if __name__ == "__main__":
    main()
