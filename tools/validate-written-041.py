"""Check English Maths Standard written questions against the source inventory."""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/cbse/class-10/mathematics-standard-041"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok, label):
    if not ok:
        raise ValueError(label)


catalog = read(ROOT / "docs/audit/classification/041.json")["chapters"]
ids = {q["id"] for q in read(BASE / "master-mcq.json")}
images = set()
texts = set()
papers = defaultdict(dict)
with (ROOT / "docs/audit/extraction/written-041.csv").open(encoding="utf-8", newline="") as f:
    inventory = list(csv.DictReader(f))
reviewed = {r["paperId"]: r for r in inventory if r["writtenStatus"] == "reviewed"}
with (ROOT / "docs/audit/extraction/written-041-exceptions.csv").open(encoding="utf-8", newline="") as f:
    log = list(csv.DictReader(f))
    exceptions = {(r["paperId"], int(r["number"])): r for r in log}
    check(len(log) == len(exceptions), "Duplicate exception")
linked = set()
linked_items = {}
for (pid, n), row in exceptions.items():
    check(pid in reviewed and 21 <= n <= 38 and row["detail"]
          and row["action"] in {"excluded", "linked", "primary-excluded"}, pid)
check(len(set(r["paperId"] for r in inventory)) == len(inventory), "Duplicate paper")


def content(item):
    body = item.get("context", item)
    return (body.get("text", body.get("question")), json.dumps(body["tables"], sort_keys=True),
            tuple(content(a) for a in item.get("alternatives", [])),
            tuple(content(p) for p in item.get("parts", [])))


def validate(item, uid, marks, pages):
    check(item["id"] == uid and uid not in ids, uid)
    ids.add(uid)
    chapter = catalog[item["chapter"]]
    check(item["topic"] in chapter["topics"] and item["curriculumGroup"] == chapter["group"], uid)
    check(item["marks"] == marks and item["answerStatus"] == "pending", uid)
    if marks == 4:
        check(item["containerType"] == "CASE_STUDY" and len(item["parts"]) in (2, 3), uid)
        body = item["context"]
        check(body["text"].strip(), uid)
        check(sorted(p["marks"] for p in item["parts"]) in ([1, 1, 2], [2, 2]), uid)
        check(sum("alternatives" in p for p in item["parts"]) == len(item["parts"]) - 2, uid)
        for index, part in enumerate(item["parts"]):
            validate(part, uid + ("-i", "-ii", "-iii")[index], part["marks"], pages)
            check(part["marks"] == 2 or "alternatives" not in part, part["id"])
    else:
        body = item
        check(item["type"] == {1:"OBJECTIVE", 2:"VSA", 3:"SA", 5:"LA"}[marks], uid)
        check(item["question"].strip(), uid)
    for table in body["tables"]:
        check(table["rows"] and all(len(r) == len(table["columns"]) for r in table["rows"]), uid)
    for img in body["images"]:
        path = BASE / img["path"]
        check(path.parent == BASE / "images/written" and path.name.startswith(uid + "-"), uid)
        check(path.read_bytes()[8:16] == b"WEBPVP8L" and img["page"] in pages
              and img["alt"].strip() and path not in images, path)
        images.add(path)
    if "alternatives" in item:
        check(len(item["alternatives"]) == 1 and marks != 4, uid)
        validate(item["alternatives"][0], uid + "-or", marks, pages)


for name in ("descriptive", "case-study"):
    for q in read(BASE / f"master-{name}.json"):
        source = q["source"]
        pid, n = source["paperId"], source["questionNumber"]
        row = reviewed[pid]
        check(q["subject"] == "041" and source["sourcePdf"] == row["sourcePdf"]
              and str(source["year"]) == row["year"] and source["pages"], pid)
        check(21 <= n <= 38 and n not in papers[pid] and (n >= 36) == (name == "case-study"), pid)
        section, marks = ("B", 2) if n <= 25 else ("C", 3) if n <= 31 else ("D", 5) if n <= 35 else ("E", 4)
        check(source["section"] == section, q["id"])
        validate(q, f"{pid}-q{n:03}", marks, source["pages"])
        for other in q.get("additionalSources", []):
            key = (other["paperId"], other["questionNumber"])
            check(key not in linked and exceptions[key]["action"] == "linked"
                  and int(exceptions[key]["page"]) in other["pages"]
                  and other["sourcePdf"] == reviewed[key[0]]["sourcePdf"], key)
            linked.add(key)
            check(other["appliesTo"] in {"whole-question", "primary-only"}
                  and (other["appliesTo"] != "primary-only" or "alternatives" in q)
                  and section == ("B" if key[1] <= 25 else "C" if key[1] <= 31 else "D" if key[1] <= 35 else "E")
                  and other["section"] == section and str(other["year"]) == reviewed[key[0]]["year"]
                  and 21 <= key[1] <= 38, key)
            linked_items[key] = (q, other)
        if exceptions.get((pid, n), {}).get("action") == "primary-excluded":
            check("alternatives" not in q and source["adaptationNote"], q["id"])
        text = content(q)
        check(text not in texts, q["id"])
        texts.add(text)
        papers[pid][n] = q

for pid in reviewed:
    papers.setdefault(pid, {})
check(set(papers) == set(reviewed), "Source coverage")
check(linked == {k for k, r in exceptions.items() if r["action"] == "linked"}, "Linked sources")
for pid, questions in papers.items():
    omitted = {n for (paper, n), r in exceptions.items()
               if paper == pid and r["action"] in {"linked", "excluded"}}
    check(set(questions) == set(range(21, 39)) - omitted, pid)
    items = list(questions.values())
    repeats_count = sum(p == pid for p, n in linked)
    check([len(items), repeats_count, len(omitted) - repeats_count] ==
          [int(reviewed[pid][f]) for f in ("retained", "linked", "excluded")], pid)
    choices_total = 0
    usable_choices = 0
    for section, field, choices in zip("BCDE", ("VSA", "SA", "LA", "cases"), (2, 2, 2, 3)):
        subset = [q for q in items if q["source"]["section"] == section]
        check(len(subset) == int(reviewed[pid][field]), pid)
        count = sum("alternatives" in part for q in subset for part in q.get("parts", [q]))
        repeats = [(q, src) for (p, n), (q, src) in linked_items.items()
                   if p == pid and src["section"] == section and src["appliesTo"] == "whole-question"]
        repeated_choices = sum("alternatives" in part for q, src in repeats
                               for part in q.get("parts", [q]))
        check(count + repeated_choices <= choices, (pid, section, count, repeated_choices))
        usable_choices += count + repeated_choices
        choices_total += count
    check(usable_choices == int(reviewed[pid]["usableChoices"]), pid)
    total = sum(q["marks"] for q in items)
    check(total == int(reviewed[pid]["marks"]) and choices_total == int(reviewed[pid]["alternatives"]), pid)
    print(pid, len(items), "records,", total, "marks,", choices_total, "internal choices")
print(sum(map(len, papers.values())), "unique records")
print(len(reviewed), "papers,", len(linked), "linked repeats,",
      sum(r["action"] == "excluded" for r in log), "excluded occurrences")
check(images == set((BASE / "images/written").glob("*.webp")), "Image inventory")
print(len(images), "images verified")
