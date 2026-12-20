# Roadmap

## Current priority

Phase 1 of the [production plan](production-plan.html) is in progress. See the [setup and verification guide](phase-1.md). Item 17 adds student question reports during exams and review, with an admin resolution queue. The written review can proceed in parallel.

## Deferred written question review

- [ ] Review every descriptive question across all six subjects in batches, following the MCQ quality review process. Cover very short answers, short answers, long answers and case studies. Remove ambiguous questions from student use and update the [quality audit](audit/extraction/written-quality.csv) after each batch with decisions and reasons. Leave changes uncommitted.

Deferred on 20 December 2026. Resume from the [quality audit](audit/extraction/written-quality.csv), starting with the 1,213 records marked `machine-compared` at the time of deferral. See the [written bank report](written-2025-26.md) for subject counts and image locations.

- [ ] Use original question images wherever equations or diagrams appear. Check legibility and include all continuation images.
- [ ] Compare transcripts with the source images and correct errors wherever possible. Flag unresolved discrepancies.
- [ ] Keep differently worded questions even when they test the same concept. Link only identical repeats and preserve their paper references in the [identity log](audit/extraction/written-identity-review.csv).
- [ ] Exclude only incomplete, ambiguous or genuinely incorrect questions from the bank. Record the reason for each exclusion.
- [ ] Maintain a review status for each question in the master JSON and reconcile it with the quality audit after each batch.

## Before full board mocks

- Review difficulty and the distribution of eligible questions by chapter.
- Recheck the prepared paper rules and durations against the target session. Complete marking schemes and teacher evaluation. Preserve shared context, diagrams and marks for case studies.
