CREATE TABLE IF NOT EXISTS users(
 id TEXT PRIMARY KEY, email TEXT UNIQUE, name TEXT, phone TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS sessions(
 token TEXT PRIMARY KEY, uid TEXT, expires BIGINT, challenge TEXT);
CREATE TABLE IF NOT EXISTS papers(
 id INTEGER PRIMARY KEY, title TEXT, code TEXT, mode TEXT, duration INTEGER,
 items TEXT, published INTEGER, trial INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS attempts(
 id TEXT PRIMARY KEY, uid TEXT, title TEXT, code TEXT, items TEXT,
 started BIGINT, deadline BIGINT, finished BIGINT, answers TEXT,
 grades TEXT, current INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS attempts_by_user ON attempts(uid,started);
CREATE INDEX IF NOT EXISTS active_deadlines ON attempts(deadline) WHERE finished IS NULL;
