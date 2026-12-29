"""Resolve current access from an append-only admin log. All times are UTC seconds."""
import json
from pathlib import Path
from contextlib import closing
from database import Postgres, connect

PLANS=json.loads(Path(__file__).with_name('access_plans.json').read_text())
DAY=86400


def plans(db):
    row=db.execute("SELECT detail FROM access_events WHERE action='limits' ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return PLANS
    return {**PLANS,'free':{**PLANS['free'],**json.loads(row['detail'])}}


def profile(db,user,now,default_pro_access=False):
    if user['role']!='student':
        return dict(plan='pro' if user['role']=='admin' else 'guest')
    row=db.execute("""SELECT action,created,expires FROM access_events WHERE uid=?
        AND action IN ('grant','trial','extend','disable','complimentary') ORDER BY id DESC LIMIT 1""",
        (user['id'],)).fetchone()
    if default_pro_access:
        return dict(plan='pro',status='default-pro')
    if not row:
        return dict(plan='free',status='free')
    active=row['action']!='disable' and row['expires']>now
    return dict(plan='pro' if active else 'free',expires=row['expires'],
                status=row['action'] if active else 'expired' if row['expires'] else 'disabled')


def change(db,actor,data,now):
    action=data['action']
    uid=data.get('user')
    expiry=detail=None
    if action=='limits':
        values={k:data[k] for k in ('quick','mixed')}
        if any(type(v)!=int or not PLANS['guest'][k]<=v<=100 for k,v in values.items()):
            raise ValueError('Check the Free paper limits.')
        uid='*'
        detail=json.dumps(values)
    else:
        lock=' FOR UPDATE' if isinstance(db,Postgres) else ''
        u=db.execute('SELECT * FROM users WHERE id=?'+lock,(uid,)).fetchone()
        if not u or u['role'] not in ('student','suspended'):
            raise ValueError('Choose an active student.')
        current=profile(db,u,now)
        if action==('restore' if u['role']=='suspended' else 'suspend'):
            db.execute('UPDATE users SET role=? WHERE id=?',('student' if action=='restore' else 'suspended',uid))
        elif u['role']=='suspended':
            raise ValueError('Restore the account first.')
        elif action=='trial':
            if current['status']!='free':
                raise ValueError('Trials are for first-time Pro students only.')
            expiry=now+7*DAY
        elif action in ('extend','grant','complimentary'):
            if (action=='extend')!=(current['plan']=='pro'):
                raise ValueError('Refresh the student list and check the current plan.')
            expiry=data.get('expires')
            if type(expiry)!=int or not max(now,current.get('expires') or 0)<expiry<=now+3650*DAY:
                raise ValueError('Choose a later expiry date within ten years.')
        elif action!='disable' or current['plan']!='pro':
            raise ValueError('Invalid access change.')
    db.execute('INSERT INTO access_events(uid,actor,action,created,expires,detail) VALUES(?,?,?,?,?,?)',
               (uid,actor,action,now,expiry,detail))


def catalog(db,limits):
    counts={}
    for p in db.execute('SELECT * FROM papers WHERE published=1 ORDER BY trial DESC,id'):
        key=p['code'],p['mode']
        counts[key]=counts.get(key,0)+1
        cap=limits[p['mode']]
        yield p,cap is None or counts[key]<=cap


def recent(db,uid,limits):
    # Guests can review only the current submission, without a history list.
    if limits['history'] is None:
        return None
    return {r['id'] for r in db.execute("""SELECT id FROM attempts WHERE uid=? AND finished IS NOT NULL
        ORDER BY finished DESC,submitted_at DESC,started DESC,id DESC LIMIT ?""",(uid,max(1,limits['history'])))}


def bookmarks(db,uid,limits):
    sql="""SELECT b.attempt_id,b.position,a.title,a.code,a.started FROM bookmarks b
        JOIN attempts a ON a.id=b.attempt_id WHERE a.uid=? AND a.finished IS NOT NULL
        ORDER BY b.created DESC,b.attempt_id,b.position"""
    if limits['saved'] is not None:
        sql+=' LIMIT '+str(limits['saved'])
    return [dict(r) for r in db.execute(sql,(uid,))]


def question_image(folder,relative):
    """Old attempt snapshots still request the original PNG URL."""
    path=folder/relative
    if path.suffix=='.png':
        path=path.with_suffix('.webp')
    return path.resolve()


def image_allowed(target,token,code,path,now,preview=False,default_pro_access=False):
    """Check exact image references, including nested case questions and OR choices."""
    def references(q):
        return (any(im.get('path')==path for im in q.get('images',[])) or
                bool(q.get('context') and references(q['context'])) or
                any(references(p) for key in ('parts','alternatives') for p in q.get(key,[])))
    with closing(connect(target)) as db:
        user=db.execute("""SELECT u.* FROM users u JOIN sessions s ON u.id=s.uid
            WHERE s.token=? AND s.expires>?""",(token,now)).fetchone()
        if not user or user['role']=='suspended' or (preview and user['role']!='guest'):
            return False
        if user['role']=='admin':
            return True
        uid=user['id']
        level=profile(db,user,now,default_pro_access)['plan']
        limits=plans(db)[level]
        visible=recent(db,uid,limits)
        saved={(b['attempt_id'],b['position']) for b in bookmarks(db,uid,limits)} if level=='free' else set()
        for r in db.execute("""SELECT id,items,finished,pro_only FROM attempts
                WHERE uid=? AND code=? ORDER BY started DESC""",(uid,code)):
            if not r['finished'] and r['pro_only'] and level!='pro':
                continue
            if path not in r['items']:
                continue
            full=visible is None or not r['finished'] or r['id'] in visible
            if any((full or (r['id'],i) in saved) and references(q)
                   for i,q in enumerate(json.loads(r['items']))):
                return True
    return False
