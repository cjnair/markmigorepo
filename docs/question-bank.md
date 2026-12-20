# Question bank

Each [subject master](../data/cbse/class-10/) is an array of MCQs described by the [JSON Schema](../data/schemas/mcq.schema.json). Use the stable question ID across imports. Preserve leading zeros in subject codes. Resolve each image relative to the directory containing its master. The filename combines the question ID and a two-digit image number.

Options use A through D. The answer holds the correct letter. A practice mark describes scoring in this bank. Difficulty is unset until reviewed. Use the source paper ID, year, sitting, question number and pages for traceability. The original practice file path lives in the migration manifest.

Keep the [classification logs](audit/classification/) in sync with each master by ID. The Python validator checks the bank and its relationships directly. The schema is also available to external importers. Validation checks answer keys against available choices, without assessing the academic correctness of solutions.
