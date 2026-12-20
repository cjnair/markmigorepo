# MarkMigo

Use the [deployment plan and pilot checklist](docs/deployment-plan.html) to prepare the first 10–20 student accounts, verify the hosted application and decide when to launch.

### Question image storage

The bank uses lossless WebP for 2,144 question images. Conversion preserved all decoded RGBA pixels and reduced image storage from 169.76 MB to 62.94 MB. Keep the original PNG archive outside the deployment. Runtime servers serve WebP directly without an image conversion dependency.

Master JSON and historical question definitions reference WebP. Published paper hashes retain the original logical PNG spelling for image paths so the registry and earlier paper versions stay valid. Old attempts still request their original URLs. The server checks access against the exact saved reference and serves the corresponding WebP file. The [current paper image audit](docs/audit/paper-quality/recheck/images.csv) records file hashes for images in published papers.

CBSE Class 10 · 2026–27 · Local exam portal and private question bank

Open the [interactive production plan](docs/production-plan.html) for the eight phases and launch checklist. See the [Phase 1 setup guide](docs/phase-1.md) for the separate FastAPI and PostgreSQL preview. The local demo below remains available.

### Pilot access plans

| Access | Per subject | Review and learning |
|---|---|---|
| Guest | 3 quick tests | Current score, correct options and first two explanations |
| Free after verification | 5 quick tests and 3 practice sets | MCQ scores, written practice, last 3 results, 10 saved questions, basic progress |
| Pro | All published tests, full mocks, custom chapter and mistake practice | Manual written review, full history, chapter progress, study plan and unlimited bookmarks |

Limits count distinct published papers. Retakes are allowed. The server orders each format by guest designation first and then registry ID. Locked cards show metadata only. The defaults live in [access_plans.json](app/access_plans.json). A null limit means unlimited. Free paper limits can be changed under **Administration → Students → Free tests per subject**.

Use **Administration → Students → Manage** for a first-time seven-day trial, dated Pro grant, complimentary access, extension, revocation, suspension or restoration. Dated access runs through the selected day in India. Trials run for 168 hours. Expiry is checked on each request. Refresh the student page after changes. Access history records the administrator, action, time and expiry or changed limits. The pilot has no checkout or automatic billing.

Verification activates Free access immediately. Only an administrator can grant Pro or a trial. Migration 005 activates pending registrations and preserves previous rejections as suspended accounts. Migration 004 preserves prior attempts and grades. Each new attempt keeps the grading policy it started with. Free written responses stay available for self-review and never enter the teacher queue. After a downgrade, earlier results and bookmarks beyond Free limits remain stored. Renewing restores visibility. A Pro-only test requires active Pro access to resume, and its timer continues during a lapse.

### Daylight dashboard

Registered students can choose **Themes** in the sidebar to switch between Daylight (default), Apex (motorsport), Bloom (music and flowers) and Orbit (space). The preference stays in this browser for the selected account. Guests use Daylight. [Compare desktop and phone screenshots](docs/themes/index.html).

Use the sidebar or the mobile menu to switch between subjects, mock tests, study plan, progress, results and saved questions. The dashboard resumes the latest unfinished attempt. Progress lists all unfinished attempts. The exam timer continues after you leave the exam screen.

Study plan saves a repeating subject schedule and a target of one to seven study days per week. A submitted test with at least one response counts toward the goal on its completion day, using the browser’s local calendar. The default target is five days. In Results, choose **Save question** to revisit that attempt’s exact question and feedback. Guest access is session-based. The sample student is Isha Nair.

### Reporting a question

Choose **Report question** during a test or answer review. Pick a reason and optionally describe the issue. The timer continues and marks stay unchanged. Each question can be reported once per attempt. In **Administration → Question reports**, review the exact question version and mark the report resolved. Report resolution leaves the bank and past results intact.

## Start the portal

From the MarkMigo folder on a Mac with Python 3.9 or newer, run

```sh
python3 app/main.py
```

Open [MarkMigo](http://127.0.0.1:8090). Stop the server with Control+C. Python's standard library and SQLite are sufficient. The app runs independently of the old project.

- **Guest** — Try a free test for any subject. Each subject has three free quick sets.
- **Student** — Select Sign in → Use sample student and enter the displayed demo code. Choose Maths Standard → Practice set 01 for a 60-minute mixed paper. To test immediate Free access, register with a fictional email address instead.
- **Admin** — In a separate private browser window choose Admin sign in in the sidebar. Use the temporary code printed at startup or stored in `student-data/admin-code.txt`. It changes each time you start the server. Manage Pro access, generate a draft, preview and replace questions, publish or grade submitted work. Refresh the student page to see changes.
- **Phone** — For a trusted private Wi-Fi network only, restart with `python3 app/main.py --host 0.0.0.0` and visit your Mac's local IP address on port 8090. Use synthetic test profiles only.

This development server displays login codes locally and uses plain HTTP. Anyone with access can sign in as a sample or registered student using their email. Keep it off the public internet. Do not enter real student details or upload personal information. SQLite stores private paper snapshots, answers and uploaded pages in the ignored `student-data/` folder. Clear browser site data after shared-device testing. Use the same browser to resume unsynced edits. Only responses received by the server before expiry count.

### Writing maths answers

Choose **Expand answer** for a side panel or a full-screen notebook on a phone. Write a sentence, an equation or both in the input at the bottom. Select a symbol and use Tab or **Next box** to move through fractions and roots. Press Enter or **Add line** to place the step on the page.

Tap a completed line to edit it. The three dots beside each step let you insert above or below, duplicate, delete or highlight the final answer. Use the two arrows to undo or redo. The last draft is saved with the answer even if you submit before pressing Enter. **Done** closes the panel without submitting. The same notebook in **Rough work** stays private to the tab and is excluded from grading.

### Pre-generated papers

The [quality recheck](docs/audit/paper-quality/recheck/README.md) records 43 revised sets and 152 unchanged sets. Earlier versions remain available for saved attempts. The [selection rules](data/config/cbse/class-10/paper-quality.json) exclude unsuitable originals and separate five overlapping pairs within individual tests.

The published paper definitions live under each [subject folder](data/cbse/class-10/) in `papers/quick/`, `papers/practice/` or `papers/full/`. See [Maths Standard practice set 01](data/cbse/class-10/mathematics-standard-041/papers/practice/set-001.json), the [paper schema](data/schemas/paper.schema.json) and [templates](data/config/cbse/class-10/paper-templates.json).

Each JSON file stores ordered question IDs and versions, section marks, duration, access level, a stable numeric registry ID and a checksum of the resolved master records. Keep these files private. The server checks IDs, versions, content hashes and paper layouts. The [subject patterns](data/config/cbse/class-10/mock-patterns.json) permit selected source scans for prepared papers while their transcripts await review. The student view withholds answer keys during the test.

- On startup the app validates and registers files by ID. Repeated imports preserve existing publication settings. A fresh database treats available paper files as published, so retain SQLite to reproduce unpublished settings and drafts.
- SQLite stores the paper registry and unpublished working drafts. Publishing a new admin draft creates an `admin-*.json` file in the subject folder. Unpublishing, replacing a question and publishing again creates a new version such as `set-001-v002.json`. Simply toggling visibility keeps the version unchanged.
- Starting a paper saves a separate snapshot in the attempt. Dynamic tests use the master bank at runtime and save only their attempt snapshots. They never generate paper files.
- Keep deployed JSON files and SQLite together when backing up. Do not edit published files in place. The [MCQ revision archive](data/config/cbse/class-10/mcq-revisions.json) retains the earlier 88 records and the baseline versions of 38 revised papers. Keep this file with the masters and templates. See the [answer audit](docs/audit/mcq-keys/README.md). Run `python3 tools/generate_mocks.py --mcq-only` to verify these revisions. Add `--write` to restore missing files from this release.

Check all paper references without updating the database, or run the same registration as startup, from this folder.

```sh
python3 tools/paper_catalog.py validate
python3 tools/paper_catalog.py import
```

For the original database only, `python3 tools/paper_catalog.py export-legacy --db PATH` exports the original 71 numbered sets. The exporter refuses conflicting files. The first import checks every legacy paper before clearing its duplicated question payload in a transaction. Keep a private SQLite backup before migrating a different installation.

### Test coverage and scope

The [mock catalog audit](docs/audit/mock-papers-2026-27.md) lists 60 quick tests, 90 one-hour practice sets and 45 full mocks. All six subjects have prepared papers. Chapter-based generation still uses the active bank. Custom mixed and full generation is available for Maths Standard only. Run `python3 tools/generate_mocks.py` to check reproducibility. Add `--write` to install missing generated versions alongside the original 71 files.

Written reviews currently use the admin account. Source-image questions remain outside the dynamic bank. Production authentication, external email, a dedicated teacher role, AI marking, standalone printable exam PDFs and student notifications remain future work. Run `python3 -m unittest discover -s app -v` for isolated application tests.

## Question bank

[Open the group planner](docs/group-planner.html) · [Chapter coverage](docs/audit/coverage/coverage.md) · [Question format](docs/question-bank.md)

Open the HTML file locally in a browser. Select a subject and a preset or choose individual chapters. The counter shows eligible MCQs. **Save group JSON** downloads the selection without answers or question text.

The six [subject folders](data/cbse/class-10/) contain 3,320 MCQs from 334 papers, with 209 current images and four historical images. Hindi B is available for curriculum planning only.

## Project folders

- [app](app/) contains the standalone Python server, generator, local database logic, browser interface and tests.

- [data](data/) contains [subject banks and images](data/cbse/class-10/), [curriculum configuration](data/config/cbse/class-10/) and [JSON schemas](data/schemas/).
- [docs](docs/) contains the [group planner](docs/group-planner.html), [roadmap](docs/roadmap.md), subject notes and [audit reports](docs/audit/).
- [tools](tools/) contains validation scripts. Run them from the MarkMigo root.

## Board exam eligibility

Use active, reviewed questions with `syllabusSession` equal to `2026-27` and `syllabusStatus` equal to `eligible` for board mocks. That gives 3,148 questions. Reserve 172 practice-only questions for optional revision. These classifications are editorial decisions. The planner saves chapter IDs and leaves filtering to the future test generator.

## Validation

Run from this folder with Python 3.9 or newer. No external packages are required.

```sh
python3 tools/validate-question-bank.py
```

After approved data changes, reconcile the audits and run the same command with `--refresh` to regenerate [coverage JSON](docs/audit/coverage/coverage.json) and the planner’s embedded configuration. The extraction audit and migration manifest preserve the original counts.

## Project guide

See the [roadmap and deferred written question review](docs/roadmap.md#deferred-written-question-review) for the outstanding checklist and where to resume.

- [ ] Some chapters have too few case studies for repeated practice without reusing questions. Review coverage by subject and chapter, then source and verify more case studies where needed.

See [Maths Standard chapter coverage](docs/chapter-coverage-041.md) for gaps by question type. The [2025–26 written bank report](docs/written-2025-26.md) links the subject banks, selection rules and paper audits. The [Science written bank](docs/written-086.md) includes draft transcripts. Show the source images for complete prompts. The [written quality audit](docs/audit/extraction/written-quality.csv) covers 1,881 records. The [identity log](docs/audit/extraction/written-identity-review.csv) lists newly linked repeats and restored variants. Written data is separate from the MCQ planner.

The [Maths Standard written bank](docs/written-041.md) covers all 46 available 2026 and 2025 papers. It contains 416 descriptive questions and 54 case studies. Run `python3 tools/validate-written-041.py` to reconcile the masters, images and [paper audit](docs/audit/extraction/written-041.csv). Written answers and rubrics are pending.

See the [cleanup log](docs/audit/master-review/cleanup.csv) for all 74 removals and five corrected questions.

- [Project overview](docs/project-overview.md) explains what was copied.
- [Curriculum](docs/curriculum.md) covers subjects, groups and syllabus sources.
- [Roadmap](docs/roadmap.md) lists future work.
- [Migration manifest](docs/audit/migration.json) records original filenames and checksums.
- [Extraction audit](docs/audit/extraction/review-audit.csv) includes historical paper decisions.
- [Second review](docs/audit/mcq-second-review.md) documents the 53 resolved flags.

Keep this project private. The JSON files contain correct answers and explanations. A future website should serve only the fields students need during a test.
