# Written question banks for 2025 and 2026

The counts below use the primary source year and count each printed question block once. A block may contain a passage, subparts or alternatives. Retained counts can still include similar prompts. The banks are staged for review and are excluded from live mocks.

| Subject and bank | 2026 papers | 2025 papers | 2026 records | 2025 records | Retained | Paper audit |
|---|---:|---:|---:|---:|---:|---|
| [Maths Standard 041](written-041.md) | 23 | 23 | 237 | 233 | 470 | [CSV](audit/extraction/written-041.csv) |
| [Science 086](written-086.md) | 23 | 23 | 271 | 272 | 543 | [CSV](audit/extraction/written-086.csv) |
| [Maths Basic 241](../data/cbse/class-10/mathematics-basic-241/) | 14 | 23 | 156 | 249 | 405 | [CSV](audit/extraction/written-241.csv) |
| [Social Science 087](../data/cbse/class-10/social-science-087/) | 7 | 7 | 126 | 119 | 245 | [CSV](audit/extraction/written-087.csv) |
| [English 184](../data/cbse/class-10/english-184/) | 7 | 7 | 77 | 77 | 154 | [CSV](audit/extraction/written-184.csv) |
| [Information Technology 402](../data/cbse/class-10/information-technology-402/) | 2 | 2 | 32 | 32 | 64 | [CSV](audit/extraction/written-402.csv) |
| **Total** | **76** | **85** | **899** | **982** | **1,881** | |

## Selection and scoring

- Maths Basic covers Q21–38. Nine 2026 files for series 430/1, 430/2 and 430/3 matched the SHA-256 digests of the corresponding 2025 PDFs. The audit links each copy to its 2025 source. The 37 distinct PDFs yield 666 printed slots. The original 111 links and 150 further matches leave 405 records, including 122 very short, 140 short, 98 long and 45 case studies. The 150 new links retain the original crops in `additionalSources[].sourceImages`.
- Social Science and English use set 1 from each available paper series, including the second board and compartment sessions. Each subject has 28 other PDFs outside this selection.
- Social Science retains 56 very short, 70 short, 56 long, 42 case-study and 21 map questions. A map is attached as the final image of its question. The two 2026 map prompts share the paper’s outline map. Keep map answers together when reconstructing a paper.
- English stores the 11 printed blocks per paper. Reading, grammar and extracts include mixed response types. Preserve the passage and alternatives. Q8 requires four of five answers and Q9 requires two of three. Marks apply to the entire block. Avoid counting embedded MCQs again.
- IT retains all 16 options from Q6–21 per paper. Use three of Q6–10, four of Q11–16 and three of Q17–21. The resulting written section is worth 26 marks. Summing every available option would overstate the score.

## Display and remaining checks

For the four newly extracted subjects, read `master-descriptive.json` and, where present, `master-case-study.json`. Display `images` or `context.images` in stored order, resolving paths from the subject folder. Use zoom for diagrams. Draft transcripts support search. Use the source images for display, especially for mathematical notation, diagrams and mixed questions. See the [Science transcript audit](audit/extraction/transcription-086.csv).

## Review policy

Keep reworded questions and variants with changed values, diagrams, choices, marks or subparts. Link identical questions to one record while preserving source references. Ignore pagination and question numbering. The [identity log](audit/extraction/written-identity-review.csv) tracks 150 new Maths Basic links and four Science variants restored in this pass. Historical links may still need inspection.

The [quality audit](audit/extraction/written-quality.csv) covers all six subjects. Chapter, group and topic were checked against the local catalog. A primary tag does not cover every alternative. English assignments remain provisional. Difficulty estimates use marks and task demands and have not been calibrated against student scores.

The 470 Maths Standard records keep their existing active flag. The other 1,411 stay inactive. Of those, 198 transcripts were visually checked and 1,213 were machine-compared. Filter by flags to locate possible errors. Check notation, continuation images, wording, part marks, mixed-topic tags and syllabus eligibility before release. No student mock settings changed.

Run from the MarkMigo folder with Python 3.

```sh
python3 tools/validate-written-041.py
python3 tools/validate-written-086.py
python3 tools/validate-written-banks.py
python3 tools/validate-question-bank.py
```
