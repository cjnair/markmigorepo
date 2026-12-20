import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bank import generate, SUBJECTS, FOLDERS
import papers
from store import connect, setup, session, handle, expire, now


class Portal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=TemporaryDirectory()
        path=Path(cls.temp.name)/'test.db'
        setup(path)
        cls.db=connect(path)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.temp.cleanup()

    def setUp(self):
        # Publishing in a test must never create files in the real bank.
        files=TemporaryDirectory()
        self.addCleanup(files.cleanup)
        roots={code:Path(files.name)/folder.name for code,folder in FOLDERS.items()}
        for code,folder in FOLDERS.items():
            shutil.copytree(folder/'papers',roots[code]/'papers')
        isolation=patch.object(papers,'FOLDERS',roots)
        isolation.start()
        self.addCleanup(isolation.stop)
        self.token,self.user=session(self.db,'')
        self.admin={'role':'admin','id':'admin'}

    def tearDown(self):
        self.db.rollback()

    def call(self,path,actor=None,**data):
        return handle(self.db,self.token,actor or self.user,path,data,'test-only')

    def test_guest_papers_and_privacy(self):
        papers=self.call('state')['papers']
        self.assertEqual(len(papers),18)
        for c in SUBJECTS:
            self.assertEqual(sum(p['code']==c for p in papers),3)
        with self.assertRaises(ValueError):
            self.call('start',paper=11)
        with self.assertRaises(ValueError):
            self.call('preview',id=1)
        aid=self.call('start',paper=1)['id']
        draft=self.call('open',id=aid)
        self.assertNotIn('"answer"',json.dumps(draft))
        self.assertNotIn('explanation',json.dumps(draft))
        _,other=session(self.db,'')
        with self.assertRaises(ValueError):
            self.call('open',other,id=aid)
        self.call('save',id=aid,current=1,changes={'0':{'text':'B','flag':True}})
        self.assertEqual(self.call('open',id=aid)['answers']['0']['text'],'B')
        with patch('store.now',return_value=now()+901):
            expire(self.db)
        final=self.call('submit',id=aid,current=0,changes={'0':{'text':'A'}})
        self.assertEqual(final['finished'],draft['deadline'])
        self.assertEqual(final['answers']['0']['text'],'B')
        self.assertIn('explanation',final['items'][0])
        self.assertNotIn('explanation',final['items'][2])
        self.assertFalse(self.call('state')['history'])
        with self.assertRaises(ValueError):
            self.call('bookmark',id=aid,position=0,save=True)

    def test_admin_limits_and_suspension(self):
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        with self.assertRaises(ValueError):
            self.call('access',self.admin,action='limits',quick=2,mixed=1)
        self.call('access',self.admin,action='limits',quick=4,mixed=1)
        self.assertEqual(len(self.call('state')['papers']),30)
        self.call('access',self.admin,action='complimentary',user='demo',expires=now()+3600)
        self.call('access',self.admin,action='suspend',user='demo')
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        with self.assertRaises(ValueError):
            self.call('start',paper=1)
        self.call('access',self.admin,action='restore',user='demo')
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        self.assertEqual(self.call('state')['access']['plan'],'pro')

    def test_study_plan_and_saved_questions(self):
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        self.call('access',self.admin,user='demo',action='trial')
        _,other=session(self.db,'')
        days=['041','086','','087','184','','']
        self.call('plan',goal=4,days=days)
        self.assertEqual(self.call('state')['plan'],dict(goal=4,days=days))
        self.assertEqual(self.call('state',other)['plan']['days'],['']*7)
        for goal,schedule in [(0,days),(8,days),(True,days),(4,[]),(4,['bad']*7)]:
            with self.assertRaises(ValueError):
                self.call('plan',goal=goal,days=schedule)
        aid=self.call('start',paper=1)['id']
        with self.assertRaises(ValueError):
            self.call('bookmark',id=aid,position=0,save=True)
        self.call('submit',id=aid,current=0,changes={'0':dict(text='A')})
        for _ in range(2):
            self.call('bookmark',id=aid,position=0,save=True)
        self.assertEqual([(b['attempt_id'],b['position']) for b in self.call('state')['bookmarks']],[(aid,0)])
        self.assertFalse(self.call('state',other)['bookmarks'])
        for actor in (other,self.admin):
            with self.assertRaises(ValueError):
                self.call('bookmark',actor,id=aid,position=0,save=False)
        self.call('bookmark',id=aid,position=0,save=False)
        self.assertFalse(self.call('state')['bookmarks'])

    def test_question_reports(self):
        aid=self.call('start',paper=1)['id']
        self.call('save',id=aid,current=0,changes={'0':{'text':'B','flag':True}})
        before=self.call('open',id=aid)
        data=dict(id=aid,position=0,category='Unclear wording',comment='Please check the units.')
        _,other=session(self.db,'')
        for invalid in (dict(position=-1),dict(position=True),dict(position=999),
                        dict(category='Other',comment=' '),dict(comment='X'*1001)):
            with self.assertRaises(ValueError):
                self.call('report',**dict(data,**invalid))
        with self.assertRaises(ValueError):
            self.call('report',other,**data)
        self.assertFalse(self.call('report',**data)['duplicate'])
        self.assertTrue(self.call('report',**data)['duplicate'])
        after=self.call('open',id=aid)
        for field in ('answers','deadline','current','finished'):
            self.assertEqual(after[field],before[field])
        self.assertNotIn('reports',self.call('state'))
        record=self.call('state',self.admin)['reports'][0]
        self.assertNotIn('answers',record)
        key=record['id']
        for action in ('report-question','resolve-report'):
            with self.assertRaises(ValueError):
                self.call(action,id=key)
        item=self.call('report-question',self.admin,id=key)['question']
        self.assertEqual((item['id'],item['version']),(record['question_id'],record['question_version']))
        self.call('resolve-report',self.admin,id=key)
        self.assertTrue(self.call('state',self.admin)['reports'][0]['resolved'])
        result=self.call('submit',id=aid,current=0,changes={})
        self.call('report',**dict(data,position=1,category='Incorrect answer or explanation'))
        self.assertEqual(result['score'],self.call('open',id=aid)['score'])

    def test_reviewed_versions(self):
        from bank import QUALITY, EXCLUDED
        changes=QUALITY['corrections']
        self.assertEqual((len(changes),sum(map(len,changes.values()))),(43,57))
        for row in self.db.execute('SELECT * FROM papers'):
            items=papers.resolve(row)
            ids={q['id'] for q in items}
            self.assertFalse(ids & EXCLUDED)
            self.assertFalse(any(set(pair)<=ids for pair in QUALITY['separate']))
            key=row['paper_key']
            base=papers.RELEASE['papers'].get(key,row['revision'])
            prior,_=papers.load(papers.location(row['code'],row['mode'],key,base))
            if key in papers.RELEASE['papers']:
                self.assertEqual(papers.digest(papers.mcq_revision(prior)),row['file_hash'])
            if key in changes:
                self.assertTrue(set(changes[key].values())<=ids)
                previous,_=papers.load(papers.location(row['code'],row['mode'],key,base-1))
                self.assertEqual(papers.corrected(previous),prior)

    def test_mcq_upgrade(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'upgrade.db'
            setup(path)
            db=connect(path)
            self.addCleanup(db.close)
            with db:
                expected={}
                for row in db.execute('SELECT * FROM papers').fetchall():
                    key=row['paper_key']
                    if key not in papers.RELEASE['papers']:
                        continue
                    base=papers.RELEASE['papers'][key]
                    previous,_=papers.load(papers.location(row['code'],row['mode'],key,base))
                    expected[key]=(row['revision'],row['file_hash'],0)
                    db.execute('UPDATE papers SET published=0,revision=?,file_hash=? WHERE id=?',
                               (base,papers.digest(previous),row['id']))
                self.assertEqual(len(expected),38)
                draft_key=next(iter(expected))
                draft=json.dumps(papers.resolve(db.execute('SELECT * FROM papers WHERE paper_key=?',(draft_key,)).fetchone()))
                db.execute('UPDATE papers SET items=? WHERE paper_key=?',(draft,draft_key))
                papers.sync(db)
                papers.sync(db)
                self.assertEqual(db.execute('SELECT items FROM papers WHERE paper_key=?',(draft_key,)).fetchone()[0],draft)
                self.assertEqual(expected,{r[0]:tuple(r)[1:] for r in db.execute(
                    'SELECT paper_key,revision,file_hash,published FROM papers WHERE published=0')})

    def test_prepared_catalog(self):
        from collections import Counter
        catalog=self.call('state',self.admin)['papers']
        self.assertEqual(len(catalog),195)
        for code in SUBJECTS:
            full=10 if code in ('041','241','086') else 5
            rows=[p for p in catalog if p['code']==code]
            self.assertEqual(Counter(p['mode'] for p in rows),dict(board=full,mixed=2*full,quick=10))
            for p in rows:
                if p['mode']=='quick':
                    continue
                expected=((50,120) if code=='402' else (80,180)) if p['mode']=='board' else (25 if code=='402' else 30,60)
                self.assertEqual((p['total'],p['duration']),expected)
        aid=self.call('start',self.admin,paper=166)['id']
        exam=self.call('open',self.admin,id=aid)
        self.assertEqual(len(exam['items']),11)
        for q in exam['items']:
            self.assertTrue(q['images'])
            self.assertNotIn('question',q)
            self.assertNotIn('answer',q)

    def test_it_optional_responses(self):
        aid=self.call('start',self.admin,paper=181)['id']
        exam=self.call('open',self.admin,id=aid)
        self.assertEqual((exam['count'],exam['required'],exam['total']),(46,34,50))
        changes={str(i):dict(text=q['options'][0]['key']) for i,q in enumerate(exam['items'][:5])}
        with self.assertRaises(ValueError):
            self.call('save',self.admin,id=aid,current=0,changes=changes)
        del changes['0']
        changes['34']=dict(text='Written response')
        result=self.call('submit',self.admin,id=aid,current=34,changes=changes)
        self.assertEqual(result['pending'],2)
        self.assertEqual(sum(q.get('skipped',False) for q in result['items']),12)
        self.assertEqual(sum(v[1] for v in result['stats'].values()),48)
        self.assertTrue(result['items'][0]['skipped'])

    def test_registration_and_manual_grading(self):
        pin=self.call('request',email='test@example.test',name='Test')['localCode']
        self.call('verify',pin=pin)
        self.token,self.user=session(self.db,self.token)
        self.assertEqual(self.user['role'],'student')
        self.assertEqual(self.call('state')['access']['plan'],'free')
        with self.assertRaises(ValueError):
            self.call('access',user=self.user['id'],action='trial')
        self.call('access',self.admin,user=self.user['id'],action='grant',expires=now()+86400)
        self.assertEqual(self.call('state')['access']['plan'],'pro')
        aid=self.call('start',paper=11)['id']
        exam=self.call('submit',id=aid,current=6,changes={'6':{'text':'My solution'}})
        self.assertEqual(exam['pending'],2)
        grades={'6':{'marks':1.5,'feedback':'Almost there'}}
        with self.assertRaises(ValueError):
            self.call('mark',id=aid,grades=grades)
        result=self.call('mark',self.admin,id=aid,grades=grades)
        self.assertEqual((result['pending'],result['score']),(0,1.5))

    def test_plan_boundaries(self):
        guest=self.call('state')
        self.assertTrue(guest['locked'])
        for p in guest['locked']:
            self.assertNotIn('items',p)
        with self.assertRaises(ValueError):
            self.call('plan',goal=3,days=['']*7)
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        state=self.call('state')
        for code in SUBJECTS:
            for mode,n in [('quick',5),('mixed',3),('board',0)]:
                self.assertEqual(sum(p['code']==code and p['mode']==mode for p in state['papers']),n)
        board=next(p['id'] for p in state['locked'] if p['mode']=='board')
        for path,data in [('access',dict(user='demo',action='trial')),('start',dict(paper=board)),
                          ('start',dict(code='041',mode='quick'))]:
            with self.assertRaises(ValueError):
                self.call(path,**data)
        aid=self.call('start',paper=11)['id']
        result=self.call('submit',id=aid,current=6,changes={'6':dict(text='Practice')})
        self.assertTrue(result['items'][6]['practiceOnly'])
        self.assertEqual((result['pending'],result['total']),(0,6))
        with self.assertRaises(ValueError):
            self.call('mark',self.admin,id=aid,grades={})
        self.call('access',self.admin,user='demo',action='trial')
        ongoing=self.call('start',paper=board)['id']
        with patch('store.now',return_value=now()+8*86400):
            self.assertEqual(self.call('state')['access']['status'],'expired')
            with self.assertRaises(ValueError):
                self.call('open',id=ongoing)
        self.call('access',self.admin,user='demo',action='extend',expires=now()+10*86400)
        self.call('access',self.admin,user='demo',action='disable')
        self.assertEqual(self.call('state')['access']['plan'],'free')
        self.assertEqual(len(self.call('state',self.admin)['events']),3)
        with self.assertRaises(ValueError):
            self.call('access',self.admin,user='demo',action='trial')

    def test_free_history_and_saved_limit(self):
        self.user=dict(self.db.execute("SELECT * FROM users WHERE id='demo'").fetchone())
        ids=[]
        for i in range(4):
            aid=self.call('start',paper=1)['id']
            ids.append(aid)
            self.call('submit',id=aid,current=0,changes={})
            if not i:
                for pos in range(10):
                    self.call('bookmark',id=aid,position=pos,save=True)
        self.assertEqual(len(self.call('state')['history']),3)
        with self.assertRaises(ValueError):
            self.call('open',id=ids[0])
        with self.assertRaises(ValueError):
            self.call('bookmark',id=ids[-1],position=0,save=True)
        self.assertIn('item',self.call('saved-question',id=ids[0],position=0))
        self.call('access',self.admin,user='demo',action='trial')
        self.assertEqual(len(self.call('state')['history']),4)

    def test_equation_only_answer(self):
        aid=self.call('start',self.admin,paper=11)['id']
        lines=[['x=', ['frac', ['', ['root', ['25']], ''], ['', ['pow',['3'],['2']], '']], '']]
        def submit(k,equations):
            return self.call('submit',self.admin,id=aid,current=6,
                             changes={k:{'text':'','equations':equations}})
        with self.assertRaises(ValueError):
            submit('0',lines)
        with self.assertRaises(ValueError):
            submit('6',[['',['frac',['2']],'']])
        result=submit('6',lines)
        self.assertEqual(result['pending'],2)
        self.assertEqual(result['done'],1)
        self.assertEqual(self.call('open',self.admin,id=aid)['answers']['6']['equations'],lines)

    def test_notebook_resume_and_submit(self):
        aid=self.call('start',self.admin,paper=11)['id']
        steps=[['Substitute the values'],['x = ',['frac',['5'],['3']],''],['Check']]
        response=dict(text='',equations=steps,editLine=2,finalLine=1)
        self.call('save',self.admin,id=aid,current=6,changes={'6':response})
        saved=self.call('open',self.admin,id=aid)['answers']['6']
        for key,value in response.items():
            self.assertEqual(saved[key],value)
        with self.assertRaises(ValueError):
            self.call('save',self.admin,id=aid,current=6,changes={'6':dict(response,finalLine=9)})
        result=self.call('submit',self.admin,id=aid,current=6,changes={})
        self.assertEqual(result['answers']['6'],saved)
        self.assertEqual(result['pending'],2)

    def test_generation(self):
        for mode,count,marks in [('mixed',14,30),('board',38,80)]:
            items=generate('041',mode)
            self.assertEqual(len(set(q['id'] for q in items)),count)
            self.assertEqual(sum(q['marks'] for q in items),marks)
        a=generate('041','quick',['math/probability'])
        b=generate('041','quick',['math/probability'],[q['id'] for q in a])
        self.assertFalse({q['id'] for q in a}&{q['id'] for q in b})
        with self.assertRaises(ValueError):
            generate('086','mixed')

    def test_publishing(self):
        p=self.call('create',self.admin,title='New paper',code='041',mode='quick')['id']
        before=self.call('preview',self.admin,id=p)['items'][0]
        after=self.call('replace',self.admin,id=p,index=0)['items'][0]
        self.assertNotEqual(before['id'],after['id'])
        self.assertEqual(before['chapter'],after['chapter'])
        self.call('publish',self.admin,id=p)
        row=self.db.execute('SELECT * FROM papers WHERE id=?',(p,)).fetchone()
        self.assertIsNone(row['items'])
        self.assertEqual(papers.resolve(row)[0],after)
        with self.assertRaises(ValueError):
            self.call('replace',self.admin,id=p,index=0)

    def test_versioned_paper_and_history(self):
        original=self.call('preview',self.admin,id=1)['items']
        aid=self.call('start',paper=1)['id']
        self.call('publish',self.admin,id=1)
        papers.sync(self.db)
        with self.assertRaises(ValueError):
            self.call('start',paper=1)
        modified=self.call('replace',self.admin,id=1,index=0)['items']
        self.call('publish',self.admin,id=1)
        papers.sync(self.db)
        row=self.db.execute('SELECT * FROM papers WHERE id=1').fetchone()
        self.assertEqual(row['revision'],2)
        self.assertEqual(papers.resolve(row),modified)
        self.assertEqual(papers.load(papers.location('041','quick',row['paper_key'],1))[1],original)
        saved=self.db.execute('SELECT items FROM attempts WHERE id=?',(aid,)).fetchone()
        self.assertEqual(json.loads(saved[0]),original)

    def test_bad_reference_and_idempotent_import(self):
        papers.sync(self.db)
        papers.sync(self.db)
        self.assertEqual(self.db.execute('SELECT count(*) FROM papers WHERE id<=71 AND items IS NULL').fetchone()[0],71)
        path=papers.FOLDERS['041']/'papers/quick/set-001.json'
        doc=json.loads(path.read_text())
        doc['sections'][0]['questions'][0]['version']+=1
        path.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):
            papers.sync(self.db)
