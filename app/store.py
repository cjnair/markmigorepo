"""Portal operations. Each attempt stores its own private paper snapshot."""
import json
import access
import secrets
from database import connect, transaction, migrate, Postgres
import question_reports
import time
import papers as registry
import blueprints as bp
from bank import EXCLUDED
from bank import BANK, CHAPTERS, GROUPS, SUBJECTS, DURATIONS, generate

def now():
    return int(time.time())


def create_paper(db,title,code,mode,items,published=0,trial=0):
    sql='INSERT INTO papers(title,code,mode,duration,items,published,trial) VALUES(?,?,?,?,?,?,?)'
    args=(title,code,mode,DURATIONS[mode],json.dumps(items),published,trial)
    if isinstance(db,Postgres):
        return db.execute(sql+' RETURNING id',args).fetchone()['id']
    return db.execute(sql,args).lastrowid


def setup(path,demo=True):
    with transaction(path) as db:
        migrate(db)
        registry.sync(db)
        if isinstance(db,Postgres):
            db.execute("SELECT setval(pg_get_serial_sequence('papers','id'), (SELECT MAX(id) FROM papers))")
        if demo:
            db.execute("INSERT INTO users(id,email,name,phone,role,google_sub) VALUES('demo','student@example.test','Isha Nair','','student',NULL) ON CONFLICT DO NOTHING")
            db.execute("UPDATE users SET name='Isha Nair' WHERE id='demo' AND email='student@example.test' AND name IN ('Ananya','Ananya Rao')")


def require(ok,message='Access denied.'):
    if not ok:
        raise ValueError(message)


def expire(db):
    db.execute('UPDATE attempts SET finished=deadline WHERE finished IS NULL AND deadline<=?',(now(),))


def session(db,token):
    lock=' FOR UPDATE' if isinstance(db,Postgres) else ''
    r=db.execute('SELECT * FROM sessions WHERE token=? AND expires>?'+lock,(token,now())).fetchone()
    if not r:
        token=secrets.token_urlsafe(32)
        uid=secrets.token_hex(16)
        db.execute("INSERT INTO users(id,email,name,phone,role,google_sub) VALUES(?,NULL,'Guest','','guest',NULL)",(uid,))
        db.execute("INSERT INTO sessions VALUES(?,?,?,NULL)",(token,uid,now()+86400))
    else:
        uid=r['uid']
    user=db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    db.execute('UPDATE sessions SET expires=? WHERE token=?',(now()+(86400 if user['role']=='guest' else 3600),token))
    return token,user


def chapters(code):
    return {q['chapter']:CHAPTERS[q['chapter']] for q in BANK.values()
            if q['subject']==code and q.get('type')=='MCQ' and q['id'] not in EXCLUDED}


CATALOG = {code:dict(name=name,chapters=chapters(code),
                     count=sum(q['subject']==code and q.get('type')=='MCQ' and q['id'] not in EXCLUDED for q in BANK.values()),
                     groups=[g for g in GROUPS if code in g['subjects']])
           for code,name in SUBJECTS.items()}


def equation_content(lines):
    """Each row alternates plain text and typed structures with nested rows."""
    def walk(row, depth):
        require(depth<=10 and isinstance(row,list) and len(row)%2==1)
        filled=False
        for i,part in enumerate(row):
            if i%2==0:
                require(isinstance(part,str))
                filled |= bool(part.strip())
            else:
                require(isinstance(part,list) and part and part[0] in ('frac','root','cube','pow','sub'))
                require(len(part)==(2 if part[0] in ('root','cube') else 3))
                for arg in part[1:]:
                    filled |= walk(arg,depth+1)
        return filled
    require(isinstance(lines,list) and len(lines)<=512 and
            len(json.dumps(lines,ensure_ascii=False,separators=(',',':')))<=60000)
    return any([walk(line,0) for line in lines])


def has_response(answer):
    return bool(answer.get('text','').strip() or answer.get('photos') or equation_content(answer.get('equations',[])))


def grade(q,answer,review):
    if 'options' in q:
        return q['marks'] if answer.get('text')==q['answer'] else 0
    if not has_response(answer):
        return 0
    return review.get('marks')


def exclusions(items,answers):
    """Count attempts first, then blank slots to the quota. Ignore remaining alternatives."""
    groups={}
    skip=set()
    for i,q in enumerate(items):
        slot=q.get('examSlot',{})
        if 'limit' in slot:
            groups.setdefault((slot['label'],slot['limit']),[]).append(i)
    for (label,limit),indices in groups.items():
        written=[i for i in indices if has_response(answers.get(str(i),{}))]
        require(len(written)<=limit,f'{label} allows {limit} responses. Clear another answer first.')
        blank=[i for i in indices if i not in written]
        skip.update(blank[limit-len(written):])
    return skip


def report(row,detail=False,limits=None):
    items,answers,grades=[json.loads(row[k]) for k in ('items','answers','grades')]
    result={k:row[k] for k in ('id','title','code','started','deadline','finished','current')}
    skip=exclusions(items,answers)
    result.update(total=bp.total(items),count=len(items),required=len(items)-len(skip),score=0,pending=0,stats={},
                  done=sum(has_response(a) for a in answers.values()))
    if detail:
        result.update(items=[],answers=answers,serverTime=now())
    result['mcqOnly']=not row['written_review']
    if result['mcqOnly'] and row['finished']:
        result['total']=sum(q['marks'] for i,q in enumerate(items) if 'options' in q and i not in skip)
    for i,q in enumerate(items):
        key=str(i)
        public={k:q[k] for k in ('chapter','question','images','tables','context','options','marks','parts',
                                'alternatives','type','containerType','instructions','examSlot') if k in q}
        if q.get('promptFormat')=='source-images':
            public={k:q[k] for k in ('chapter','marks','type','containerType','promptFormat','examSlot') if k in q}
            public['images']=bp.content(q)['images']
        if row['finished'] and i in skip:
            public['skipped']=True
        elif row['finished'] and result['mcqOnly'] and 'options' not in q:
            public['practiceOnly']=True
        elif row['finished']:
            review=grades.get(key,{})
            value=grade(q,answers.get(key,{}),review)
            public.update(earned=value,feedback=review.get('feedback',''),answer=q.get('answer'),explanation=q.get('explanation'))
            if limits and limits['explanations'] is not None and i>=limits['explanations']:
                public.pop('explanation',None)
            if value is None:
                result['pending']+=q['marks']
            else:
                result['score']+=value
                stat=result['stats'].setdefault(q['chapter'],[0,0])
                stat[0]+=value
                stat[1]+=q['marks']
        if detail:
            result['items'].append(public)
    if limits and limits['history'] is not None:
        result['stats']={}
    return result


def attempt(db,aid,user):
    lock=' FOR UPDATE' if isinstance(db,Postgres) else ''
    r=db.execute('SELECT * FROM attempts WHERE id=?'+lock,(aid,)).fetchone()
    require(r and (r['uid']==user['id'] or (user['role']=='admin' and r['finished'])))
    return r


def paper_summary(p):
    items=registry.resolve(p)
    return dict(id=p['id'],title=p['title'],code=p['code'],mode=p['mode'],duration=p['duration'],
                count=len(items),required=len(items)-len(exclusions(items,{})),total=bp.total(items),
                published=p['published'],trial=p['trial'])


def handle(db,token,user,path,data,admin_key,default_pro_access=False):
    uid,role=user['id'],user['role']
    admin=role=='admin'
    if path=='logout':
        db.execute('DELETE FROM sessions WHERE token=?',(token,))
        return {}
    if path=='profile':
        require(role=='student','Only registered students can view a profile.')
        return dict(name=user['name'] or '',email=user['email'] or '',phone=user['phone'] or '',
                    class_grade=user['class_grade'] or '',school_name=user['school_name'] or '',
                    guardian_name=user['guardian_name'] or '',guardian_phone=user['guardian_phone'] or '')
    if path=='update-profile':
        require(role=='student','Only registered students can update a profile.')
        name=data.get('name')
        phone=data.get('phone','')
        class_grade=data.get('class_grade','')
        school_name=data.get('school_name','')
        guardian_name=data.get('guardian_name','')
        guardian_phone=data.get('guardian_phone','')
        require(isinstance(name,str) and 1<=len(name.strip())<=60,'Enter a name between 1 and 60 characters.')
        require(isinstance(phone,str) and len(phone.strip())<=24 and
                all(ch.isdigit() or ch in '+- ()' for ch in phone.strip()),
                'Enter a valid phone number or leave it blank.')
        require(isinstance(class_grade,str) and len(class_grade.strip())<=30,'Class / Grade must be 30 characters or fewer.')
        require(isinstance(school_name,str) and len(school_name.strip())<=120,'School name must be 120 characters or fewer.')
        require(isinstance(guardian_name,str) and len(guardian_name.strip())<=60,'Parent / Guardian name must be 60 characters or fewer.')
        require(isinstance(guardian_phone,str) and len(guardian_phone.strip())<=24 and
                all(ch.isdigit() or ch in '+- ()' for ch in guardian_phone.strip()),
                'Enter a valid parent / guardian contact number or leave it blank.')
        db.execute('UPDATE users SET name=?,phone=?,class_grade=?,school_name=?,guardian_name=?,guardian_phone=? WHERE id=?',
                   (name.strip(),phone.strip(),class_grade.strip(),school_name.strip(),guardian_name.strip(),guardian_phone.strip(),uid))
        return dict(name=name.strip(),email=user['email'] or '',phone=phone.strip(),
                    class_grade=class_grade.strip(),school_name=school_name.strip(),
                    guardian_name=guardian_name.strip(),guardian_phone=guardian_phone.strip())
    if role=='suspended':
        require(path=='state','Account suspended.')
        return dict(user=dict(user),suspended=True)
    if path=='access':
        require(admin)
        access.change(db,uid,data,now())
        return {}
    profile=access.profile(db,user,now(),default_pro_access)
    pro=profile['plan']=='pro'
    plans=access.plans(db)
    limits=plans[profile['plan']]
    code=data.get('code')
    if path=='report':
        return question_reports.submit(db,attempt(db,data['id'],user),uid,data,now())
    if path in ('report-question','resolve-report'):
        require(admin)
        return question_reports.manage(db,uid,path,data['id'],now())
    if path=='plan':
        require(pro,'Study plans require Pro.')
        goal,days=data.get('goal'),data.get('days')
        require(type(goal) is int and 1<=goal<=7 and isinstance(days,list) and len(days)==7
                and all(isinstance(c,str) and (not c or c in SUBJECTS) for c in days),'Check your study plan.')
        db.execute("""INSERT INTO study_plans(uid,goal,days) VALUES(?,?,?)
                   ON CONFLICT(uid) DO UPDATE SET goal=excluded.goal,days=excluded.days""",
                   (uid,goal,json.dumps(days)))
        return {}
    if path=='bookmark':
        require(limits['saved']!=0,'Register to save questions.')
        row=attempt(db,data['id'],user)
        pos=data.get('position')
        require(row['uid']==uid and row['finished'] and type(pos) is int
                and 0<=pos<len(json.loads(row['items'])) and type(data.get('save')) is bool)
        if data['save']:
            if limits['saved'] is not None:
                if isinstance(db,Postgres):
                    db.execute('SELECT id FROM users WHERE id=? FOR UPDATE',(uid,))
                require(row['id'] in access.recent(db,uid,limits))
                n=db.execute("""SELECT count(*) AS n FROM bookmarks b JOIN attempts a ON a.id=b.attempt_id
                    WHERE a.uid=? AND NOT (a.id=? AND b.position=?)""",(uid,row['id'],pos)).fetchone()['n']
                require(n<limits['saved'],'Free saved question limit reached. Remove one or upgrade to Pro.')
            db.execute('INSERT INTO bookmarks VALUES(?,?,?) ON CONFLICT DO NOTHING',(row['id'],pos,now()))
        else:
            db.execute('DELETE FROM bookmarks WHERE attempt_id=? AND position=?',(row['id'],pos))
        return {}
    if path=='state':
        papers,locked=[],[]
        if admin:
            papers=[paper_summary(p) for p in db.execute('SELECT * FROM papers ORDER BY id')]
        else:
            free_ids={p['id'] for p,ok in access.catalog(db,plans['free']) if ok}
            for p,ok in access.catalog(db,limits):
                summary=paper_summary(p)
                if ok:
                    papers.append(summary)
                else:
                    locked.append(dict(summary,requires='free' if p['id'] in free_ids else 'pro'))
        history=[]
        if limits['history']!=0:
            sql='SELECT * FROM attempts WHERE uid=? AND finished IS NOT NULL ORDER BY finished DESC,submitted_at DESC,started DESC,id DESC'
            if not pro:
                sql+=' LIMIT '+str(limits['history'])
            history=[report(r,limits=limits) for r in db.execute(sql,(uid,))]
        active=db.execute('SELECT * FROM attempts WHERE uid=? AND finished IS NULL ORDER BY started DESC',(uid,))
        history=[report(r,limits=limits) for r in active if pro or not r['pro_only']]+history
        out=dict(user=dict(user),subjects=CATALOG,papers=papers,history=history,
                 demoLogin=admin_key is not None,reportCategories=question_reports.CATEGORIES)
        out.update(access=profile,limits=limits,freeLimits=plans['free'],locked=locked)
        plan=db.execute('SELECT goal,days FROM study_plans WHERE uid=?',(uid,)).fetchone() if pro else None
        out['plan']=dict(goal=plan['goal'],days=json.loads(plan['days'])) if plan else dict(goal=5,days=['']*7)
        out['bookmarks']=access.bookmarks(db,uid,limits)
        if admin:
            out['reports']=question_reports.queue(db)
            out['users']=[dict(u,access=access.profile(db,u,now(),default_pro_access)) for u in db.execute("SELECT * FROM users WHERE role IN ('student','suspended') ORDER BY name")]
            out['events']=[dict(e) for e in db.execute('SELECT e.*,u.name,u.email FROM access_events e LEFT JOIN users u ON u.id=e.uid ORDER BY e.id DESC')]
            out['queue']=[dict(report(r),name=r['name']) for r in db.execute(
                'SELECT a.*,u.name FROM attempts a JOIN users u ON u.id=a.uid WHERE finished IS NOT NULL AND written_review=1 ORDER BY finished DESC')]
            out['adminAttempts']=[dict(report(r),name=r['name'],email=r['email'],uid=r['uid'],role=r['role']) for r in db.execute(
                "SELECT a.*,u.name,u.email,u.role FROM attempts a JOIN users u ON u.id=a.uid WHERE u.role IN ('student','suspended') ORDER BY COALESCE(a.finished,a.started) DESC")]
        return out
    if path=='request':
        require(admin_key is not None)
        email=data['email'].strip().lower()
        require('@' in email and len(email)<255 and email!='admin@local','Enter a valid student email.')
        account=db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        require(account or data.get('name','').strip(),'Register first to create a student profile.')
        otp=f'{secrets.randbelow(1000000):06}'
        challenge=dict(email=email,otp=otp,until=now()+600,name=data.get('name','')[:60].strip(),phone=data.get('phone','')[:24])
        db.execute('UPDATE sessions SET challenge=? WHERE token=?',(json.dumps(challenge),token))
        return dict(localCode=otp)
    if path in ('verify','admin'):
        require(admin_key is not None)
        if path=='admin':
            require(secrets.compare_digest(data['pin'],admin_key),'Check the admin code in the server terminal.')
            db.execute("INSERT INTO users(id,email,name,phone,role,google_sub) VALUES('admin','admin@local','Admin','','admin',NULL) ON CONFLICT DO NOTHING")
            new='admin'
        else:
            ch=json.loads(db.execute('SELECT challenge FROM sessions WHERE token=?',(token,)).fetchone()['challenge'] or '{}')
            require(ch.get('until',0)>now() and ch['otp']==data['pin'],'Invalid or expired code.')
            db.execute("INSERT INTO users(id,email,name,phone,role) VALUES(?,?,?,?,'student') ON CONFLICT DO NOTHING",
                       (secrets.token_hex(16),ch['email'],ch['name'],ch['phone']))
            new=db.execute('SELECT id FROM users WHERE email=?',(ch['email'],)).fetchone()['id']
            if role=='guest':
                db.execute('UPDATE attempts SET uid=? WHERE uid=?',(new,uid))
        db.execute('UPDATE sessions SET uid=?,challenge=NULL,expires=? WHERE token=?',(new,now()+3600,token))
        return {}
    if path=='publish':
        require(admin)
        registry.toggle(db,data['id'])
        return {}
    if path=='preview':
        require(admin)
        paper=db.execute('SELECT * FROM papers WHERE id=?',(data['id'],)).fetchone()
        require(paper,'Unknown paper')
        return dict(items=registry.resolve(paper))
    if path=='replace':
        require(admin)
        paper=db.execute('SELECT * FROM papers WHERE id=?',(data['id'],)).fetchone()
        require(paper and not paper['published'],'Unpublish before changing a paper.')
        items=registry.resolve(paper)
        index=int(data['index'])
        require(0<=index<len(items))
        original=items[index]
        used={q['id'] for q in items}
        code,mode=paper['code'],paper['mode']
        slot=bp.slots(code,mode)[index] if 'examSlot' in original else None
        candidates=bp.pool(code) if slot else BANK
        options=[q for q in candidates.values() if q['subject']==code
                 and (not slot or (bp.matches(q,slot,code,mode) and q['curriculumGroup']==original['curriculumGroup']
                      and (bp.kind(q)!='MAP' or q['source']['paperId']==original['source']['paperId'])))
                 and q['chapter']==original['chapter'] and q['marks']==original['marks']
                 and q.get('type')==original.get('type') and q['id'] not in used
                 and bp.allowed(q,used)]
        require(options,'No other eligible question of this type in the same chapter.')
        items[index]=secrets.choice(options)
        if slot:
            items=bp.annotate(code,mode,items)
        db.execute('UPDATE papers SET items=? WHERE id=?',(json.dumps(items),paper['id']))
        return dict(items=items)
    if path in ('start','create'):
        restricted=True
        if path=='start' and data.get('paper'):
            p=db.execute('SELECT * FROM papers WHERE id=?',(data['paper'],)).fetchone()
            require(p and p['published'])
            restricted=not any(ok and item['id']==p['id'] for item,ok in access.catalog(db,plans['free']))
            require(pro or any(ok and item['id']==p['id'] for item,ok in access.catalog(db,limits)),
                    'This test is locked on your current plan.')
            title,code,minutes,items=p['title'],p['code'],p['duration'],registry.resolve(p)
        else:
            require(pro and code in SUBJECTS)
            mode=data['mode']
            require(mode in DURATIONS)
            chapters_selected=data.get('chapters',[])
            require(set(chapters_selected)<=set(CATALOG[code]['chapters']))
            history=[]
            wrong=set() if data.get('mistakes') else None
            for r in db.execute('SELECT * FROM attempts WHERE uid=? AND code=? ORDER BY started',(uid,code)):
                responses=json.loads(r['answers'])
                previous=json.loads(r['items'])
                skip=exclusions(previous,responses)
                for i,q in enumerate(previous):
                    if i in skip:
                        continue
                    history.append(q['id'])
                    if wrong is not None and r['finished'] and 'options' in q:
                        if grade(q,responses.get(str(i),{}),{}):
                            wrong.discard(q['id'])
                        else:
                            wrong.add(q['id'])
            if path=='create':
                require(admin)
                for p in db.execute('SELECT * FROM papers WHERE code=?',(code,)):
                    history.extend(q['id'] for q in registry.resolve(p))
            require(wrong is None or wrong,'No missed MCQs yet. Try a quick test first.')
            items=generate(code,mode,chapters_selected,history,wrong)
            minutes=DURATIONS[mode]
            title='Mistake review' if wrong is not None else ('Chapter practice' if chapters_selected else 'Mixed practice')
            if path=='create':
                require(data['title'].strip(),'Enter a paper title.')
                return dict(id=create_paper(db,data['title'].strip()[:80],code,mode,items))
        aid=secrets.token_hex(12)
        start=now()
        db.execute("""INSERT INTO attempts(id,uid,title,code,items,started,deadline,answers,grades,current,written_review,pro_only)
                      VALUES(?,?,?,?,?,?,?,'{}','{}',0,?,?)""",
                   (aid,uid,title,code,json.dumps(items),start,start+60*minutes,int(pro),int(restricted)))
        return dict(id=aid)
    r=attempt(db,data['id'],user)
    if not pro:
        if r['finished']:
            if path=='saved-question':
                pos=data['position']
                saved=access.bookmarks(db,uid,limits)
                require(type(pos)==int and any(b['attempt_id']==r['id'] and b['position']==pos for b in saved))
                review=report(r,True,limits)
                return dict(item=review['items'][pos],code=r['code'])
            require(r['id'] in access.recent(db,uid,limits),'This result is outside your plan history.')
        else:
            require(not r['pro_only'],'Renew Pro to resume this test.')
    if path=='mark':
        require(admin and r['finished'] and r['written_review'])
        grades=json.loads(r['grades'])
        for k,v in data['grades'].items():
            q=json.loads(r['items'])[int(k)]
            require('options' not in q and 0<=float(v['marks'])<=q['marks'],'Check the marks for each answer.')
            grades[k]=dict(marks=float(v['marks']),feedback=v['feedback'][:2000])
        db.execute('UPDATE attempts SET grades=? WHERE id=?',(json.dumps(grades),r['id']))
    elif path in ('save','submit') and not r['finished']:
        require(uid==r['uid'])
        items=json.loads(r['items'])
        answers=json.loads(r['answers'])
        i=int(data['current'])
        require(0<=i<len(items))
        for k,a in data['changes'].items():
            require(k in {str(n) for n in range(len(items))})
            q=items[int(k)]
            equations=a.get('equations',answers.get(k,{}).get('equations',[]))
            equation_content(equations)
            positions={field:a.get(field,-1) for field in ('editLine','finalLine')}
            require(all(type(v) is int and -1<=v<len(equations) for v in positions.values()))
            if 'options' in q:
                require(not equations)
                require(a['text'] in ['']+[o['key'] for o in q['options']])
            photos=a.get('photos',[])
            require(pro or not photos or photos==answers.get(k,{}).get('photos'),'Attachments require Pro.')
            require(len(photos)<=4 and all(pic.startswith('data:image/jpeg;base64,') and len(pic)<1800000 for pic in photos),
                    'Use up to four smaller photos per question.')
            require(len(a['text'])<=20000)
            answers[k]=dict(text=a['text'],equations=equations,photos=photos,flag=bool(a.get('flag')),
                            seconds=int(a.get('seconds',0)),**positions)
        exclusions(items,answers)
        db.execute('UPDATE attempts SET answers=?,current=?,finished=?,submitted_at=? WHERE id=?',
                   (json.dumps(answers),i,now() if path=='submit' else None,time.time_ns(),r['id']))
        if path=='save':
            return dict(saved=True)
    else:
        require(path in ('open','save','submit'))
    return report(attempt(db,r['id'],user),True,limits)
