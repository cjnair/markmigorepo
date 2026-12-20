# MarkMigo Class 10 mock catalog · 2026–27

Each subject also has ten 15-minute quick tests. Signed-in students can open practice and full papers from the subject page. Guest access remains three quick tests per subject.

| Subject | Practice sets | Full mocks | Full format | Distinct IDs / slots across practice and full | Most uses of one ID |
|---|---:|---:|---|---:|---:|
| Maths Standard 041 | 20 | 10 | 38 questions, 80 marks, 180 min | 657 / 660 | 2 |
| Maths Basic 241 | 20 | 10 | 38 questions, 80 marks, 180 min | 607 / 660 | 2 |
| Science 086 | 20 | 10 | 39 questions, 80 marks, 180 min | 547 / 690 | 5 |
| Social Science 087 | 10 | 5 | 38 questions, 80 marks, 180 min | 258 / 320 | 3 |
| English 184 | 10 | 5 | 11 multipart questions, 80 marks, 180 min | 91 / 95 | 2 |
| Information Technology 402 | 10 | 5 | 21 numbered questions, 50 marks, 120 min | 206 / 490 | 4 |

## How the sets work

The [CBSE academic sample index](https://cbseacademic.nic.in/SQP_CLASSX_2026-27.html) is the reference for full mocks. These are assembled practice materials. No two sets within a subject share the entire same selection. Individual questions recur, especially where the bank has few eligible case studies or choice groups. Difficulty and competency balance have not been independently calibrated.

- Maths uses sections A through E, including two assertion–reason items, internal alternatives and three cases. Unit totals are 6, 20, 6, 15, 12, 10 and 11 in the order in the [configuration](../../data/config/cbse/class-10/mock-patterns.json). See the [Standard marking scheme](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/MathsStandard-MS.pdf), [Basic sample mirror](https://images.assettype.com/edexlive/2026-10-29/nonijgjk/CBSE_10th_Maths_Basic_Sample_QP_2027.pdf) and [Delhi education department material](https://edustud.nic.in/edu/SupportMaterial202627/10/Class10_2026_2027_Maths_Hindi_Medium.pdf#page=16).
- [Science](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/Science-SQP.pdf) allocates 30 marks to Biology including environment, 25 to Chemistry and 25 to Physics.
- [Social Science](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/SocialScience-SQP.pdf) has four 20-mark sections. Both map questions use the same source paper. Students can attach a completed map.
- [English](https://cbseacademic.nic.in/web_material/SQP/ClassX_2026_27/EnglishL-SQP.pdf) uses 20 marks for reading, 20 for grammar and writing, and 40 for literature. Students label the parts within each response. Teachers mark complete blocks, including embedded objective items.
- The [CBSE skills index](https://cbseacademic.nic.in/skill-education-sqp.html) linked to the [2025–26 IT blueprint](https://cbseacademic.nic.in/web_material/Curriculum26/SQP_MS_X/402_Information_Tech_SQP.pdf) when checked. The [2026–27 curriculum](https://cbseacademic.nic.in/web_material/Curriculum27/sec/402-IT-X.pdf) retains 50 theory marks. Recheck the blueprint when CBSE replaces the linked file. Students answer 4 of 6 in Q1, 5 of 6 in each of Q2–5, then 3 of 5, 4 of 6 and 3 of 5 written questions. The app counts 34 responses across 46 slots. Unused choices do not reduce scores.

One-hour sets are MarkMigo adaptations worth 30 marks, or 25 for IT. Maths retains the supplied practice format. English practice focuses on reading, grammar and extracts. Use a full mock for extended writing.

## Validation and remaining review

The original 71 files remain intact. There are 124 new catalog entries and a second version of Maths Standard full mock 01. Existing attempts retain their own snapshots. Run `python3 tools/paper_catalog.py validate` from the project folder to check all 196 files, including the older version.

The prepared mocks draw on selected 2025 and 2026 English-language written scans where reviewed text is unavailable. Eligibility checks include subject, year, source pages, image presence, marks and section matching. The original review flags remain in the masters. All 890 referenced scan paths in the five scan-based subjects decoded successfully. Visual checks sampled the scans. Full manual review of cropping, wording, chapter labels and syllabus fit is outstanding. Use on-screen numbering in place of original printed numbers. The server grades standalone MCQs automatically. The administrator reviews written answers.
