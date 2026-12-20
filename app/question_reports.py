"""Reports refer to immutable attempt snapshots, never to client-supplied question IDs."""
import json
import secrets

CATEGORIES=('Unclear wording','Incorrect question','Incorrect answer or explanation',
            'Missing or unclear image','Other')


def submit(db,row,uid,data,now):
    i=data.get('position')
    category=data.get('category')
    comment=data.get('comment','')
    items=json.loads(row['items'])
    if row['uid']!=uid or type(i) is not int or not 0<=i<len(items):
        raise ValueError('Invalid question.')
    if category not in CATEGORIES or not isinstance(comment,str) or len(comment)>1000:
        raise ValueError('Select a reason and use at most 1,000 characters.')
    if category=='Other' and not comment.strip():
        raise ValueError('Please describe the issue.')
    q=items[i]
    cursor=db.execute("""INSERT INTO question_reports
        (id,attempt_id,position,question_id,question_version,category,comment,created)
        VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(attempt_id,position) DO NOTHING""",
        (secrets.token_hex(16),row['id'],i,q['id'],q['version'],category,comment.strip(),now))
    return {'duplicate':cursor.rowcount==0}


def queue(db):
    return [dict(r) for r in db.execute("""SELECT r.id,r.position,r.question_id,r.question_version,
            r.category,r.comment,r.created,r.resolved,a.title,a.code
            FROM question_reports r JOIN attempts a ON a.id=r.attempt_id
            ORDER BY CASE WHEN r.resolved IS NULL THEN 0 ELSE 1 END,r.created DESC""")]


def manage(db,uid,path,key,now):
    if path=='report-question':
        r=db.execute("""SELECT a.items,a.code,r.position FROM question_reports r
                       JOIN attempts a ON a.id=r.attempt_id WHERE r.id=?""",(key,)).fetchone()
        if r:
            return dict(code=r['code'],question=json.loads(r['items'])[r['position']])
    elif db.execute('UPDATE question_reports SET resolved=?,resolved_by=? WHERE id=? AND resolved IS NULL',
                    (now,uid,key)).rowcount:
        return {}
    raise ValueError('Report unavailable or already resolved.')
