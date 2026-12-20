CREATE TABLE access_events(
 id INTEGER PRIMARY KEY, uid TEXT NOT NULL, actor TEXT NOT NULL,
 action TEXT NOT NULL, created BIGINT NOT NULL, expires BIGINT, detail TEXT);
CREATE INDEX access_by_student ON access_events(uid,id);
ALTER TABLE attempts ADD COLUMN written_review INTEGER NOT NULL DEFAULT 1;
ALTER TABLE attempts ADD COLUMN pro_only INTEGER NOT NULL DEFAULT 0;
ALTER TABLE attempts ADD COLUMN submitted_at BIGINT NOT NULL DEFAULT 0;
CREATE INDEX attempts_results ON attempts(uid,finished,id);
