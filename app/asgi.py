"""Run with uvicorn asgi:create_app --factory --app-dir app."""
from contextlib import asynccontextmanager
import os
import re
import smtplib
from email.message import EmailMessage
from email.utils import parseaddr
from pathlib import Path
import json
import secrets
from fastapi import FastAPI,Request
from fastapi.responses import FileResponse,JSONResponse
from starlette.concurrency import run_in_threadpool
from bank import FOLDERS
from database import transaction
from settings import Settings
from access import image_allowed, question_image
from store import now
from store import setup,expire,session,handle
from google_auth import authorization_url,exchange_code,pkce_pair

STATIC=Path(__file__).resolve().parent/'static'
MAX_BODY=32_000_000
CONTACT_LIMITS={}


def dispatch(config,key,token,action,data):
    with transaction(config.database) as db:
        expire(db)
        token,user=session(db,token)
        if not config.demo and not config.google_client_id and user['role'] not in ('guest','admin'):
            raise ValueError('Account access is disabled until Google sign-in is configured.')
        if action=='admin-login':
            if not config.admin_username or not config.admin_password:
                raise ValueError('Admin sign-in is not configured.')
            username=data.get('username','')
            password=data.get('password','')
            if (not isinstance(username,str) or not isinstance(password,str) or
                not secrets.compare_digest(username,config.admin_username) or
                not secrets.compare_digest(password,config.admin_password)):
                raise ValueError('Invalid admin username or password.')
            db.execute("INSERT INTO users(id,email,name,phone,role,google_sub) VALUES('admin','admin@local','Administrator','','admin',NULL) ON CONFLICT(id) DO UPDATE SET role='admin'")
            db.execute('UPDATE sessions SET uid=?,challenge=NULL,expires=? WHERE token=?',('admin',now()+3600,token))
            result={}
        else:
            result=handle(db,token,user,action,data,key,config.default_pro_access)
        if action in ('admin','verify','admin-login'):
            replacement=secrets.token_urlsafe(32)
            db.execute('UPDATE sessions SET token=? WHERE token=?',(replacement,token))
            token=replacement
        return result,token


def create_app(config=None):
    config=config or Settings.read()
    secure=config.origin.startswith('https://')
    key=secrets.token_urlsafe(16) if config.demo else None

    @asynccontextmanager
    async def lifespan(app):
        if config.database.startswith('/'):
            Path(config.database).parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        await run_in_threadpool(setup,config.database,config.demo)
        if key:
            print('Local demo admin code:',key,flush=True)
        yield

    app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)

    @app.middleware('http')
    async def headers(request,call_next):
        response=await call_next(request)
        response.headers['Cache-Control']='no-store'
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['Referrer-Policy']='no-referrer'
        response.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        return response

    @app.get('/auth/google')
    def google_start(request:Request):
        if not config.google_client_id or not config.google_client_secret: return JSONResponse({'error':'Google sign-in is not configured yet.'},503)
        state=secrets.token_urlsafe(32)
        verifier,challenge=pkce_pair()
        with transaction(config.database) as db:
            expire(db)
            token,user=session(db,request.cookies.get('mm_preview',''))
            db.execute('UPDATE sessions SET challenge=?,expires=? WHERE token=?',(json.dumps({'google_state':state,'google_verifier':verifier,'until':now()+600}),now()+600,token))
        response=JSONResponse({'url':authorization_url(config.google_client_id,config.origin+'/auth/google/callback',state,challenge)})
        response.set_cookie('mm_preview',token,max_age=600,secure=secure,httponly=True,samesite='lax')
        return response

    @app.get('/auth/google/callback')
    def google_callback(request:Request,code:str='',state:str='',error:str=''):
        from fastapi.responses import RedirectResponse
        failed=RedirectResponse('/?signin=failed',status_code=303)
        if error or not code or not state or not config.google_client_id or not config.google_client_secret: return failed
        token=request.cookies.get('mm_preview','')
        with transaction(config.database) as db:
            row=db.execute('SELECT * FROM sessions WHERE token=? AND expires>?',(token,now())).fetchone()
            try: challenge=json.loads(row['challenge'] or '{}') if row else {}
            except (TypeError,ValueError): challenge={}
            if not row or challenge.get('until',0)<=now() or not secrets.compare_digest(str(challenge.get('google_state','')),state): return RedirectResponse('/?signin=expired',status_code=303)
            verifier=challenge.get('google_verifier','')
            db.execute('UPDATE sessions SET challenge=NULL WHERE token=?',(token,))
        try: profile=exchange_code(code,verifier,config.google_client_id,config.google_client_secret,config.origin+'/auth/google/callback')
        except ValueError: return failed
        with transaction(config.database) as db:
            row=db.execute('SELECT * FROM sessions WHERE token=? AND expires>?',(token,now())).fetchone()
            if not row: return RedirectResponse('/?signin=expired',status_code=303)
            user=db.execute('SELECT * FROM users WHERE google_sub=?',(profile['sub'],)).fetchone()
            if user is None: user=db.execute('SELECT * FROM users WHERE lower(email)=?',(profile['email'],)).fetchone()
            if user is not None:
                if user['role'] in ('admin','suspended') or (user['google_sub'] and user['google_sub']!=profile['sub']): return failed
                if not user['google_sub']: db.execute('UPDATE users SET google_sub=? WHERE id=?',(profile['sub'],user['id']))
                uid=user['id']
            else:
                uid=secrets.token_hex(16)
                db.execute("INSERT INTO users(id,email,name,phone,role,google_sub) VALUES(?,?,?,'','student',?)",(uid,profile['email'],profile['name'],profile['sub']))
            if row['uid']!=uid: db.execute("UPDATE attempts SET uid=? WHERE uid=? AND EXISTS (SELECT 1 FROM users WHERE id=? AND role='guest')",(uid,row['uid'],row['uid']))
            replacement=secrets.token_urlsafe(32)
            db.execute('UPDATE sessions SET token=?,uid=?,challenge=NULL,expires=? WHERE token=?',(replacement,uid,now()+3600,token))
        response=RedirectResponse('/#home',status_code=303)
        response.set_cookie('mm_preview',replacement,max_age=3600,secure=secure,httponly=True,samesite='strict')
        return response
    @app.get('/health/live')
    def live():
        return {'status':'ok'}

    @app.get('/health/ready')
    def ready():
        try:
            with transaction(config.database) as db:
                if db.execute('SELECT id FROM papers LIMIT 1').fetchone():
                    return {'status':'ready'}
        except Exception:
            pass
        return JSONResponse({'status':'unavailable'},503)

    @app.post('/api/contact')
    async def contact(request:Request):
        if request.headers.get('origin')!=config.origin or request.headers.get('x-markmigo')!='1':
            return JSONResponse({'error':'Open MarkMigo in its own tab.'},403)
        client=request.client.host if request.client else 'unknown'
        current=now()
        recent=[stamp for stamp in CONTACT_LIMITS.get(client,[]) if current-stamp<3600]
        if len(recent)>=5:
            return JSONResponse({'error':'Please wait before sending another message.'},429)
        try:
            data=await request.json()
            if not isinstance(data,dict):
                raise ValueError()
            name=data.get('name','').strip()
            contact=data.get('contact','').strip()
            message=data.get('message','').strip()
            if not all(isinstance(v,str) for v in (name,contact,message)):
                raise ValueError()
            if not name or len(name)>100 or not contact or len(contact)>200 or not message or len(message)>5000:
                return JSONResponse({'error':'Complete all three fields. Keep the message under 5,000 characters.'},400)
            recipients=[v.strip() for v in os.getenv('CONTACT_US_TO','').split(',') if v.strip()]
            host=os.getenv('SMTP_HOST','').strip()
            username=os.getenv('SMTP_USERNAME','').strip()
            password=os.getenv('SMTP_PASSWORD','')
            sender=os.getenv('SMTP_FROM_EMAIL','markmigo@markmigo.mindmathz.in').strip()
            try: port=int(os.getenv('SMTP_PORT','587'))
            except ValueError: port=587
            use_tls=os.getenv('SMTP_USE_TLS','true').lower()=='true'
            if not recipients or not host or not sender or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',sender):
                return JSONResponse({'error':'Contact email is not configured yet. Please try again later.'},503)
            if any(parseaddr(x)[1]!=x or '@' not in x for x in recipients):
                return JSONResponse({'error':'Contact recipient configuration is invalid.'},503)
            mail=EmailMessage()
            mail['Subject']='MarkMigo – Contact Us'
            mail['From']=sender
            mail['To']=', '.join(recipients)
            reply=parseaddr(contact)[1]
            if reply==contact and '@' in contact and re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',contact):
                mail['Reply-To']=contact
            mail.set_content(f'MarkMigo contact form submission\n\nSender name: {name}\nSender contact: {contact}\n\nMessage:\n{message}\n')
            with smtplib.SMTP(host,port,timeout=15) as smtp:
                if use_tls: smtp.starttls()
                if username: smtp.login(username,password)
                smtp.send_message(mail)
        except (ValueError,TypeError):
            return JSONResponse({'error':'Please check the form details and try again.'},400)
        except Exception:
            return JSONResponse({'error':'We could not send your message right now. Please try again later.'},503)
        CONTACT_LIMITS[client]=recent+[current]
        return JSONResponse({'sent':True})

    @app.post('/api/{action}')
    async def api(action:str,request:Request):
        if request.headers.get('origin')!=config.origin or request.headers.get('x-markmigo')!='1':
            return JSONResponse({'error':'Open MarkMigo in its own tab.'},403)
        if not config.demo and action in ('request','verify','admin'):
            return JSONResponse({'error':'Account sign-in is disabled.'},403)
        body=bytearray()
        async for chunk in request.stream():
            if len(body)+len(chunk)>MAX_BODY:
                return JSONResponse({'error':'Please reduce the photo size.'},413)
            body.extend(chunk)
        try:
            data=json.loads(body)
            if not isinstance(data,dict):
                raise TypeError()
            result,token=await run_in_threadpool(dispatch,config,key,request.cookies.get('mm_preview',''),action,data)
        except (TypeError,KeyError,IndexError,AttributeError,json.JSONDecodeError,UnicodeError,RecursionError):
            return JSONResponse({'error':'Check your request and try again.'},400)
        except ValueError as err:
            return JSONResponse({'error':str(err) if config.demo else 'Check your request and try again.'},400)
        response=JSONResponse(result)
        if action=='logout':
            response.delete_cookie('mm_preview')
        else:
            response.set_cookie('mm_preview',token,max_age=86400,secure=secure,httponly=True,samesite='strict')
        return response

    @app.get('/{path:path}')
    def files(path:str,request:Request):
        if path in ('','admin','admin/'):
            return FileResponse(STATIC/'index.html')
        if path in ('ui.js','equations.js','style.css','art.svg','brand.svg','daylight.css','daylight.js','books.svg'):
            return FileResponse(STATIC/path)
        parts=path.split('/',2)
        if len(parts)==3 and parts[0]=='image' and parts[1] in FOLDERS:
            folder=FOLDERS[parts[1]]
            image=question_image(folder,parts[2])
            if (image.is_relative_to(folder/'images') and image.suffix.lower() in ('.webp','.jpg','.jpeg')
                    and image.is_file() and image_allowed(config.database,request.cookies.get('mm_preview',''),
                                                          parts[1],parts[2],now(),preview=not config.demo,
                                                          default_pro_access=config.default_pro_access)):
                return FileResponse(image,media_type='image/webp' if image.suffix=='.webp' else None)
        return JSONResponse({'error':'Not found'},404)

    return app
