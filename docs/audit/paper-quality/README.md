# MarkMigo paper quality review

**Historical baseline.** All 57 findings were addressed in the [reviewed release](recheck/README.md). The original evidence below is retained for comparison.

20 December 2026 · Local catalog · 195 current papers across six subjects

**Address four prompts first.** One scan ends early and three questions refer to missing source context. No paper files, master questions, images, exam settings or student records were changed.

| Subject | Papers | Question slots | Distinct IDs | Image files | Papers flagged |
|---|---:|---:|---:|---:|---:|
| Maths Standard 041 | 40 | 760 | 707 | 139 | 2 |
| Maths Basic 241 | 40 | 760 | 662 | 330 | 1 |
| Science 086 | 40 | 790 | 598 | 238 | 0 |
| Social Science 087 | 25 | 420 | 319 | 121 | 2 |
| English 184 | 25 | 195 | 191 | 210 | 17 |
| Information Technology 402 | 25 | 590 | 206 | 64 | 21 |
| **Total** | **195** | **3,515** | **2,683** | **1,102** | **43** |

## Priority fixes

| Paper | Question | Finding | Recommended action |
|---|---|---|---|
| Maths Basic full 09 | 23 | The scan stops at “or that of” in the library books problem. | Restore the last line from the original or substitute a complete question. |
| Social Science full 02 | 34 | The HDI comparison is absent and no year is specified. | Provide a dated table. |
| Social Science practice 06 | 1 | The prompt asks what an unspecified paper identifies about the English-language press. | Supply the source or ask the history question directly. |
| English quick 03 | 1 | The assertion and reason depend on an unseen electric vehicle passage. | Supply the passage or test the causal relationship directly. |

## Repetition

No repeated ID or exact duplicate task was detected within a paper. No two papers have the same set of IDs. Three pairs ask essentially the same thing within one test. I recommend separating them while retaining the variants in the bank.

| Paper | Pair | Evidence |
|---|---|---|
| Maths Standard full 01 | 1 and 6 | Same height-to-shadow ratio, same solar elevation. |
| Maths Standard full 07 | 5 and 14 | Same right triangle, lengths, target and choices. |
| IT practice 05 | 5(1) and 5(2) | Both ask students to identify loose clothing or jewellery as unsafe near machinery. |

Two further pairs overlap. Maths Standard full 07 Q10 and Q15 reverse the givens and answer, so one can give the other away. IT full 05 Q3(2) and Q3(5) both identify What-if Scenarios, once through an application.

Across different papers, 584 IDs appear more than once, accounting for 832 slots beyond their first use. Reuse is highest in IT. Similar questions with changed values or wording remain useful across papers. For example, the two Maths Standard “Find the mean and mode” questions supply different frequency tables. Reuse counts measure IDs and exclude paraphrases under separate IDs.

## Clarity and image checks

All 1,102 referenced files resolved under the correct subject image directory and decoded with visible contrast. I screened contact sheets and enlarged suspicious crops. One readable file contained the incomplete prompt above. Fourteen English grammar placements include a heading or note for the next writing section. Trim only the extra material and retain the final grammar tasks. Another 34 placements have wording concerns, mostly IT questions referring to an unspecified paper or software interface.

The 57 findings are counted by affected placement or pair, spread over 43 papers. The other 152 papers had no flags in these checks. A zero flag count does not certify correctness.

## Audit files

- [Findings and suggested fixes](findings.csv) includes on-screen numbers, master IDs, comparison IDs and image paths.
- [Per-paper checks](papers.csv) covers all 60 quick, 90 practice and 45 full papers. The superseded Maths Standard full 01 version is excluded.
- [Reused question IDs](reuse.csv) lists every location for repeated IDs.
- [Image inventory](images.csv) records dimensions, project-relative paths and file checksums.

## Scope and limits

Resolved each current JSON through the portal loader, checked unique sets, compared stems, unordered options, nested prompts, tables and image content, and screened similar wording within papers. Checked four distinct case-sensitive options and valid answer keys on standalone MCQs. Reviewed suspicious context references, abrupt endings and source-page order. The counts use response slots, so IT choices count separately and multipart English prompts count as blocks.

Clarity screening combined automated checks, thumbnail inspection and selected full-resolution checks. Some scan-only text is available through imperfect OCR. This review did not independently solve every question, verify every answer key, read every scanned line at full size, or compare every crop with the original PDF. A totally omitted diagram can evade file checks if the text gives no clue that it is needed.
