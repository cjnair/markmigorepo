"""Check the 2025 and 2026 written banks and audit links. Run without -O."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
audit = root / "docs/audit/extraction"


def read_rows(name):
    with (audit / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def check(code, paper_count):
    bank, = (root / "data/cbse/class-10").glob(f"*-{code}")
    rows = read_rows(f"written-{code}.csv")
    lookup = {r["paperId"]: r for r in rows}
    assert len(rows) == len(lookup) == paper_count
    chapters = json.loads((root / f"docs/audit/classification/{code}.json").read_text())["chapters"]
    ids, paths = set(), set()
    seen = defaultdict(dict)
    retained = Counter()
    for name in ("descriptive", "case-study"):
        path = bank / f"master-{name}.json"
        if code in ("184", "402") and name == "case-study":
            continue
        for q in json.loads(path.read_text()):
            uid = q["id"]
            src = q["source"]
            assert uid == f"{src['paperId']}-q{src['questionNumber']:03}" and uid not in ids, uid
            ids.add(uid)
            assert q["subject"] == code and q["language"] == "en", uid
            chapter = chapters[q["chapter"]]
            assert chapter["group"] == q["curriculumGroup"] and q["topic"] in chapter["topics"], uid
            assert q["difficulty"] in ("easy", "medium", "hard") and q["difficultyBasis"], uid
            content = q.get("context", q)
            assert content.get("text", content.get("question", "")).strip(), uid
            assert content["images"] and [im["page"] for im in content["images"]] == src["pages"], uid
            if q.get("type") == "MAP":
                assert content["images"][-1]["role"] == "map", uid
            for im in content["images"]:
                image = bank / im["path"]
                assert image.name.startswith(uid + "-") and image not in paths, image
                with image.open("rb") as stream:
                    assert stream.read(16)[8:16] == b"WEBPVP8L", image
                paths.add(image)
            retained[src["paperId"]] += 1
            for s in [src] + q["additionalSources"]:
                pid, n = s["paperId"], s["questionNumber"]
                row = lookup[pid]
                assert row["sourcePdf"] == s["sourcePdf"] and int(row["year"]) == s["year"], uid
                assert n not in seen[pid] and s["pages"], (pid, n)
                if "sourceImages" in s:
                    assert [im["page"] for im in s["sourceImages"]] == s["pages"], uid
                    for im in s["sourceImages"]:
                        image = bank / im["path"]
                        assert image.name.startswith(f"{pid}-q{n:03}-") and image not in paths, image
                        with image.open("rb") as stream:
                            assert stream.read(16)[8:16] == b"WEBPVP8L", image
                        paths.add(image)
                seen[pid][n] = q
    assert paths == set((bank / "images/written").glob("*.webp"))
    for pid, r in lookup.items():
        if r["writtenStatus"] != "extracted":
            assert pid not in seen and not int(r["slots"]), pid
            if r["writtenStatus"] == "source-copy":
                assert r["sourceCopyOf"] in seen
            else:
                assert r["writtenStatus"] == "outside-major-set-scope" and code in ("087", "184")
            continue
        slots = seen[pid]
        assert len(slots) == int(r["slots"]) == retained[pid] + int(r["linked"]), pid
        assert retained[pid] == int(r["retained"])
        if code == "087" and r["year"] == "2026":
            assert len(slots) == 18 and sum(q.get("type") == "MAP" for q in slots.values()) == 2
        else:
            expected = {"241": (21, 39), "087": (21, 38), "184": (1, 12), "402": (6, 22)}
            assert set(slots) == set(range(*expected[code])), pid
        if code == "402":
            marks = 0
            for start, end, required in [(6, 11, 3), (11, 17, 4), (17, 22, 3)]:
                for n in range(start, end):
                    assert slots[n]["selection"]["required"] == required
                    assert slots[n]["marks"] == (2 if n < 17 else 4)
                marks += required * slots[start]["marks"]
        else:
            marks = sum(q["marks"] for q in slots.values())
        assert marks == int(r["requiredMarks"]) == {"402": 26, "184": 80}.get(code, 60), pid
    print(code, len(seen), "papers,", len(ids), "records,", len(paths), "images")


for identifier, count in [("241", 46), ("087", 42), ("184", 42), ("402", 4)]:
    check(identifier, count)
