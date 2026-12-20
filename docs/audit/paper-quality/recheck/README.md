# MarkMigo quality recheck · 20 December 2026

The first review addressed 57 [original findings](../findings.csv) in 43 paper revisions. The subsequent [MCQ review](../../mcq-keys/README.md) corrected 88 bank questions, including 43 used in 38 papers. The catalog now has 195 papers and 277 version files, including historical revisions.

| Action | Placements |
|---|---:|
| Replace incomplete scan or missing context | 4 |
| Replace unclear wording | 34 |
| Separate equivalent or overlapping tasks | 5 |
| Omit a trailing writing-only scan from grammar | 9 |
| Limit the last page to the grammar portion, including at double zoom | 5 |

All replacements preserve type, marks and curriculum group. Three IT slots use another chapter in the same unit to avoid overlap, two in full 01 and one in practice 04. Maths Basic full 09 Q23 changed from medium to easy, retaining a two-mark HCF question in Real Numbers. Original scans and historical question records were preserved.

## Checks

- All 3,515 slots resolved across 195 distinct papers. No repeated ID within a paper, exact duplicate content under separate IDs, excluded originals or known conflicting pairs were found. Across tests, 575 of the 2,670 distinct question IDs recur.
- All 1,090 currently referenced image files were present, decodable and nonblank. Scan page sequences, grammar boundaries and expected dimensions were checked.
- All unchanged slots matched the baseline. Section validation, duration, access and marks passed. All 12 portal tests passed using temporary databases.
- The review targeted known defects, exact duplicates and likely overlaps. Additional paraphrases or answer-key errors may remain. The scan checks do not certify every line against its original PDF.

See the [change log](changes.csv), [per-paper results](papers.csv), [image inventory](images.csv) and [cross-paper reuse](reuse.csv). From the project root, run `python3 tools/audit_reviewed_papers.py` with Pillow installed to repeat the release checks. The portal itself still uses the Python standard library.
