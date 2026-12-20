import os
from pathlib import Path
import tempfile
import unittest
from settings import Settings
from database import transaction
from store import setup,session,handle


class Infrastructure(unittest.TestCase):
    def test_config(self):
        for env in ({'APP_ENV':'prod'}, {'APP_ENV':'production'},
                    {'APP_ENV':'production','APP_URL':'https://example.org','DATABASE_URL':'/tmp/file'},
                    {'APP_URL':'http://example.org','ENABLE_DEMO_LOGIN':'true'}):
            with self.assertRaises(ValueError):
                Settings.read(env)
        config=Settings.read({'APP_ENV':'staging','APP_URL':'https://example.org',
                              'DATABASE_URL':'postgresql://user:private@db/test'})
        self.assertFalse(config.demo)
        self.assertNotIn('private',repr(config))

    def exercise(self,target):
        setup(target,demo=False)
        with transaction(target) as db:
            self.assertFalse(db.execute("SELECT id FROM users WHERE id='demo'").fetchone())
            token,user=session(db,'')
            for action in ('request','verify','admin'):
                with self.assertRaises(ValueError):
                    handle(db,token,user,action,{},None)
            aid=handle(db,token,user,'start',{'paper':1},None)['id']
            handle(db,token,user,'report',dict(id=aid,position=0,category='Incorrect question'),None)
        setup(target,demo=False)
        with transaction(target) as db:
            self.assertEqual(db.execute('SELECT count(*) AS n FROM schema_migrations').fetchone()['n'],5)
            self.assertTrue(db.execute('SELECT id FROM question_reports WHERE attempt_id=?',(aid,)).fetchone())

    def test_sqlite(self):
        with tempfile.TemporaryDirectory() as folder:
            self.exercise(Path(folder)/'test.db')

    @unittest.skipUnless(os.getenv('MARKMIGO_TEST_POSTGRES'),'Set a disposable PostgreSQL test URL')
    def test_postgres(self):
        target=os.environ['MARKMIGO_TEST_POSTGRES']
        self.assertTrue(target.startswith('postgresql://') and target.endswith('/markmigo_test'))
        self.exercise(target)

    def test_fastapi(self):
        try:
            import fastapi
        except ImportError:
            self.skipTest('Install requirements-test.txt')
        from fastapi.testclient import TestClient
        from asgi import create_app
        with tempfile.TemporaryDirectory() as folder:
            config=Settings.read({'DATABASE_URL':str(Path(folder)/'test.db')})
            with TestClient(create_app(config)) as client:
                headers={'Origin':config.origin,'X-MarkMigo':'1'}
                self.assertEqual(client.get('/health/ready').status_code,200)
                self.assertEqual(client.get('/').status_code,200)
                self.assertEqual(client.get('/data/master-mcq.json').status_code,404)
                self.assertEqual(client.post('/api/state',json={}).status_code,403)
                self.assertEqual(client.post('/api/admin',headers=headers,json={}).status_code,403)
                state=client.post('/api/state',headers=headers,json={}).json()
                self.assertFalse(state['demoLogin'])
                self.assertEqual(len(state['papers']),18)
                aid=client.post('/api/start',headers=headers,json={'paper':1}).json()['id']
                r=client.post('/api/report',headers=headers,json=dict(id=aid,position=0,category='Incorrect question'))
                self.assertEqual(r.json(),{'duplicate':False})
                image=None
                for paper in state['papers']:
                    aid=client.post('/api/start',headers=headers,json={'paper':paper['id']}).json()['id']
                    questions=client.post('/api/open',headers=headers,json={'id':aid}).json()['items']
                    image=next((im for q in questions for im in q.get('images',[])),None)
                    if image:
                        break
                self.assertIsNotNone(image)
                url='/image/'+paper['code']+'/'+image['path']
                self.assertTrue(url.endswith('.webp'))
                response=client.get(url)
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.headers['content-type'],'image/webp')
                self.assertEqual(response.content[8:12],b'WEBP')
                with transaction(config.database) as db:
                    row=db.execute('SELECT items FROM attempts WHERE id=?',(aid,)).fetchone()
                    db.execute('UPDATE attempts SET items=? WHERE id=?',(row['items'].replace('.webp','.png'),aid))
                legacy=url.replace('.webp','.png')
                self.assertEqual(client.get(legacy).content,response.content)
                client.cookies.clear()
                self.assertEqual(client.get(legacy).status_code,404)
                self.assertEqual(client.get(url).status_code,404)
