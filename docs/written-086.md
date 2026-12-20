# Science (086) written bank

The [paper audit](audit/extraction/written-086.csv) covers 23 papers per year including accessible sets, the 2026 second board exam and the 2025 compartment exam. All 874 printed slots are accounted for. The bank retains 543 records and links 331 repeat occurrences through `additionalSources`. Counts below use the primary source year. Internal choices count once.

| Year | Very short | Short | Long | Case studies | Retained | Linked repeats |
|---|---:|---:|---:|---:|---:|---:|
| 2026 | 103 | 100 | 41 | 27 | 271 | 166 |
| 2025 | 96 | 109 | 39 | 28 | 272 | 165 |
| Total | 199 | 209 | 80 | 55 | 543 | 331 |

## Display and review

- The [descriptive bank](../data/cbse/class-10/science-086/master-descriptive.json) uses `images`. The [case bank](../data/cbse/class-10/science-086/master-case-study.json) uses `context.images`. Resolve paths relative to the Science folder. Show every image in array order with zoom. The complete English prompt, any diagrams, data tables and OR choices are in these images.
- For `promptFormat = source-images`, display the images in order. The `summary` field is for search. The `question` or `context.text` field is a draft English transcript. Some prompts have been rephrased for clarity. Tables, equations and diagrams may still require the original image.
- The [transcription audit](audit/extraction/transcription-086.csv) tracks all 543 records. Four restored variants have no agreement score. For the original 539, a second OCR pass over each crop was compared with the page extraction, ignoring spaces and punctuation. The agreement score measures similarity before corrections. It cannot establish correctness. There are 60 visually checked records and 483 machine-compared records. Checks included low-agreement text, numerical values, scientific notation, formulae and diagrams. The review flags identify 214 possible visual dependencies and three wording concerns, with overlap.
- Each paper has six two-mark questions, seven three-mark questions, three five-mark questions and three four-mark cases. In 2025 use Q21–39. In 2026 use Q10–16, Q25–29 and Q33–39. In 2026 main 31/2/2, Q15 is the five-mark question and Q16 is the case.
- Case parts follow printed order. For 2026 main 31/3/1 Q15, choose one complete four-mark branch and answer all its subparts. For 2026 accessible main Q15 and 2025 main 31/3/1 Q38, the choice comes first. Verify provisional part marks before scoring.
- The primary chapter and topic describe the main task. Other parts or alternatives can cover additional topics. Keep reworded variants. Link only identical questions after comparing the diagrams and alternatives.
- Keep these records inactive until the draft transcripts, tags and syllabus eligibility have been verified. Difficulty is estimated. Answers and marking rubrics remain pending. Check the wording on silicon and catenation in 2026 main 31/1/1 Q29, the lens scenarios in the same paper Q33, and the distinction between enzymes and bile in second board 31/7/2 Q12.

## Primary chapter counts

| Group | Chapter | Records |
|---|---|---:|
| Physics | Light – Reflection and Refraction | 59 |
| Physics | The Human Eye and the Colourful World | 38 |
| Physics | Electricity | 54 |
| Physics | Magnetic Effects of Electric Current | 46 |
| Biology | Life Processes | 57 |
| Biology | Control and Coordination | 39 |
| Biology | How do Organisms Reproduce? | 34 |
| Biology | Heredity | 34 |
| Chemistry | Chemical Reactions and Equations | 43 |
| Chemistry | Acids, Bases and Salts | 39 |
| Chemistry | Metals and Non-metals | 42 |
| Chemistry | Carbon and its Compounds | 25 |
| Environment | Our Environment | 33 |

Run `python3 tools/validate-written-086.py` from MarkMigo to check paper totals, source links, chapter and topic membership, case marks and image references. These checks do not establish that every image is legible or every editorial judgement is correct.
