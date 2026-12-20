# Maths Standard written bank

See [chapter coverage](chapter-coverage-041.md) for the breakdown by year, question format and eligible MCQs.

All 46 available 2026 and 2025 Maths Standard papers have been processed, including accessible, second board and compartment sets. The [paper log](audit/extraction/written-041.csv) accounts for all 828 printed question slots from Q21 through Q38. There are 470 distinct retained records, 353 linked repeats and five excluded occurrences. The table assigns each question to the year of its primary source. Cross-year repeats are discoverable through `additionalSources`.

| Year | VSA | SA | LA | Cases | Required marks | OR alternatives | Figures |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026 | 74 | 77 | 59 | 27 | 782 | 96 | 65 |
| 2025 | 67 | 77 | 62 | 27 | 783 | 88 | 51 |
| Total | 141 | 154 | 121 | 54 | 1,565 | 184 | 116 |

Use the [descriptive bank](../data/cbse/class-10/mathematics-standard-041/master-descriptive.json) for questions 21–35. The [case bank](../data/cbse/class-10/mathematics-standard-041/master-case-study.json) keeps questions 36–38 with their context. The 54 cases contain 160 required parts. Follow stored order and count an OR choice once. Most cases have two one-mark parts and one two-mark choice. The 2026 accessible main Q38 and second board Q37 have two two-mark parts instead. One-mark OBJECTIVE parts require a written response. Part marks inferred from a printed total are flagged in the source notes.

The [exception log](audit/extraction/written-041-exceptions.csv) records linked occurrences, exclusions and invalid options. The five exclusions cover three appearances of the same inconsistent tangent problem, one inconsistent kite setup and one unsupported parallelogram ratio. For some trigonometry questions only the valid option is retained. A linked source marked `primary-only` uses only the first prompt. Questions with different OR choices or mark values can remain distinct. Avoid combining records linked by `relatedQuestionIds` in one mock.

In the paper log, `retained + linked + excluded` equals 18 per paper. The marks and alternatives columns count retained material only. The `usableChoices` count includes valid choices in linked records too. A paper with zero retained cases can have all three linked to earlier sets. Use the source references to reconstruct coverage. Do not treat the pooled mark total as an exam blueprint.

Children inherit their parent’s paper, instructions, eligibility and subject. Resolve image paths relative to the subject folder. Each source page number identifies an English PDF page. Question wording is adapted. The 2025 lighthouse alternative gives a separate AC measurement, so the prompt isolates the relevant triangle. The two brooch questions use different units and different tasks. Preserve both.

Chapter, topic and eligibility are editorial mappings to the [2026–27 Maths syllabus](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf). Difficulty is estimated. Answer keys, scoring rubrics and timing estimates remain pending. The MCQ coverage report and planner count only MCQs.

Run `python3 tools/validate-written-041.py` from MarkMigo to check the two masters against the log. The checks cover structure, identical prompts with matching tables and choices, topic membership, image references and source accounting. They do not prove mathematical correctness or detect every paraphrase. Review coverage before moving to Science.
