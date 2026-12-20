CREATE TABLE IF NOT EXISTS study_plans(
 uid TEXT PRIMARY KEY REFERENCES users(id), goal INTEGER NOT NULL CHECK(goal BETWEEN 1 AND 7),
 days TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bookmarks(
 attempt_id TEXT NOT NULL REFERENCES attempts(id), position INTEGER NOT NULL CHECK(position >= 0),
 created BIGINT NOT NULL, PRIMARY KEY(attempt_id,position));
