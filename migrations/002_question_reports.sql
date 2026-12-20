CREATE TABLE IF NOT EXISTS question_reports(
 id TEXT PRIMARY KEY, attempt_id TEXT NOT NULL REFERENCES attempts(id),
 position INTEGER NOT NULL CHECK(position >= 0), question_id TEXT NOT NULL,
 question_version INTEGER NOT NULL, category TEXT NOT NULL, comment TEXT NOT NULL,
 created BIGINT NOT NULL, resolved BIGINT, resolved_by TEXT,
 UNIQUE(attempt_id,position));
CREATE INDEX IF NOT EXISTS reports_by_status ON question_reports(resolved,created);
