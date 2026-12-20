"""Reconcile Science written records, image files and paper audit."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
bank = root / "data/cbse/class-10/science-086"
chapters = json.loads((root / "docs/audit/classification/086.json").read_text())["chapters"]
with (root / "docs/audit/extraction/written-086.csv").open() as stream:
    rows = list(csv.DictReader(stream))
audit = {r["paperId"]: r for r in rows}
assert len(audit) == len(rows) == 46
seen = defaultdict(dict)
counts = defaultdict(Counter)
ids, paths = set(), set()
with (root / "docs/audit/extraction/transcription-086.csv").open() as stream:
    transcripts = {r["id"]: r for r in csv.DictReader(stream)}
for name in ("descriptive", "case-study"):
    for q in json.loads((bank / f"master-{name}.json").read_text()):
        uid = q["id"]
        assert uid not in ids and q["subject"] == "086" and q["language"] == "en", uid
        ids.add(uid)
        assert q["textRole"] == "transcript" and q["summary"].strip(), uid
        assert transcripts[uid]["status"] == q["transcriptStatus"], uid
        assert transcripts[uid]["flags"] == "|".join(q["reviewFlags"]), uid
        chapter = chapters[q["chapter"]]
        assert q["topic"] in chapter["topics"] and q["curriculumGroup"] == chapter["group"], uid
        s = q["source"]
        assert uid == f"{s['paperId']}-q{s['questionNumber']:03}", uid
        if name == "case-study":
            assert q["containerType"] == "CASE_STUDY" and q["context"]["text"], uid
            assert sum(p["marks"] for p in q["parts"]) == 4, uid
            assert sum(p["hasInternalChoice"] for p in q["parts"]) == 1, uid
            kind, images = "cases", q["context"]["images"]
        else:
            assert q["question"].strip(), uid
            kind, images = q["type"], q["images"]
        assert q["marks"] == dict(VSA=2, SA=3, LA=5, cases=4)[kind], uid
        assert images and [im["page"] for im in images] == s["pages"], uid
        for im in images:
            path = bank / im["path"]
            assert path not in paths and path.name.startswith(uid + "-"), path
            with path.open("rb") as stream:
                assert stream.read(16)[8:16] == b"WEBPVP8L", path
            paths.add(path)
        for index, source in enumerate([s] + q["additionalSources"]):
            pid, n = source["paperId"], source["questionNumber"]
            row = audit[pid]
            assert source["pages"] and source["sourcePdf"] == row["sourcePdf"], uid
            assert source["year"] == int(row["year"]) and source["paperCode"] == row["paperCode"], uid
            assert n not in seen[pid], (pid, n)
            seen[pid][n] = uid
            counts[pid][kind] += 1
            counts[pid]["marks"] += q["marks"]
            counts[pid]["linked" if index else "retained"] += 1

for pid, row in audit.items():
    expected = set(range(21, 40)) if row["year"] == "2025" else (
        set(range(10, 17)) | set(range(25, 30)) | set(range(33, 40)))
    assert set(seen[pid]) == expected, pid
    for field, total in dict(VSA=6, SA=7, LA=3, cases=3, marks=60).items():
        assert counts[pid][field] == int(row[field]) == total, (pid, field)
    for field in ("linked", "retained"):
        assert counts[pid][field] == int(row[field]), (pid, field)
assert paths == set((bank / "images/written").glob("*.webp")) and ids == set(transcripts)
print(f"Science 086 verified {len(ids)} records, {len(paths)} images, "
      f"{sum(map(len, seen.values()))} slots across {len(audit)} papers.")
