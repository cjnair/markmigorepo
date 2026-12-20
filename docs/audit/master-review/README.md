# MarkMigo MCQ review

Original review before cleanup · 20 December 2026 · CBSE Class 10 · 3,394 records · 334 papers

## Cleanup completed

The [cleanup log](cleanup.csv) records eight English removals, five Maths fixes and 66 duplicate removals across 61 groups. Both reordered pairs are included. Each group retains one question globally, prioritising eligible items, newer years, main sittings and then longer explanations. Shared Maths questions now live in one course only. The log preserves the other course’s original ID and the retained ID. The remaining bank has 3,320 questions. The CSV findings below describe the original snapshot.

## Missing information

The existing validator passed. All six masters have unique IDs, nonblank prompts, four distinct labelled choices, an answer pointing to an available choice, an explanation, a chapter, topic, group and syllabus decision. Every paper reference includes year, sitting, paper code, question number and pages. All 213 referenced PNGs decoded and matched their migration checksums. These checks do not establish that every answer is academically correct or every needed diagram was originally captured.

[Context and display issues](context-and-display.csv) lists 13 records by question ID, with prompts, choices and keys.

- Review seven English reading items before using them alone. They ask about details or advice from an absent passage. Four particularly depend on the text (hiking, artificial glaciers, Tutankhamun and the gold discovery). Some answers can be inferred from the choices. Attach the relevant extract or rewrite each prompt to supply the evidence. These flags are editorial and separate from syllabus eligibility.
- Five Maths questions show literal backslash-n characters. Convert them to line breaks. One English prompt asks about an underlined word but uses Markdown bold markers. Quote the target word directly.
- All 3,394 difficulty values are null. Leave difficulty filtering disabled until reviewed. All optional formats lists are empty. The text contains both “assertion” and “reason” in 298 prompts. Review these for tagging. Image presence alone does not prove the figure is essential.
- Twenty Basic Maths records use a marking scheme instead of a question PDF. Seventeen IT records have a verification note instead of an answer-key URL. These are provenance limitations, not missing answers. Empty syllabus reasons are expected for eligible records. The 1,589 records linked to duplicate drafts preserve extraction history and do not count as duplicate master records.

## Duplicate questions

The exhaustive comparison used exact prompt text, choice text and image file hashes, ignoring IDs and source labels. No pair had identical text, ordered choices and images. Ignoring choice order yielded two pairs, both across Maths Basic and Standard. The selected answer text agrees in each pair.

[Identical prompts](same-stems.csv) covers all eight repeated stems (17 records, 3,385 distinct prompts). Two pairs have reordered choices, four pairs have different choices, one pair uses different graphs and one trio asks which probability is impossible with different correct values. A prompt alone is unsafe as a deduplication key.

[Repeated tasks](repeated-tasks.csv) groups 127 records into 61 candidate families, including the two reordered pairs. These counts overlap the identical prompts report. There are 56 pairs and five trios. The scope column identifies the subject or a shared Maths task. Use the full ID to join to the master. Import subject codes as text to retain leading zeros.

| Subject scope | Candidate groups within scope |
|---|---:|
| Maths Standard | 12 |
| Maths Basic | 12 |
| Science | 7 |
| Social Science | 2 |
| English | 2 |
| IT | 1 |
| Shared across Maths Standard and Basic | 25 |
| **Total** | **61** |

The similarity screen compared token overlap and character sequences within chapters, and checked matching stems or option sets across chapters. It allowed comparisons across the two Maths courses. For paraphrases it screened out changed number sequences and illustrated items. The review considered the actual task and correct answer, including variable renaming. This is a conservative candidate list. Paraphrases with low wording overlap, different diagrams or reordered numbers may be missed.
