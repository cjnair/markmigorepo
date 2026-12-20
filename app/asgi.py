"""Run with uvicorn asgi:create_app --factory --app-dir app."""
from contextlib import asynccontextmanager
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

STATIC=Path(__file__).resolve().parent/'static'
MAX_BODY=32_000_000


def dispatch(config,key,token,action,data):
    with transaction(config.database) as db:
        expire(db)
        token,user=session(db,token)
        if not config.demo and user['role']!='guest':
            raise ValueError('Account access is disabled during the infrastructure preview.')
        result=handle(db,token,user,action,data,key)
        if action in ('admin','verify'):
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
        if path in ('','ui.js','equations.js','style.css','art.svg','brand.svg','daylight.css','daylight.js','books.svg'):
            return FileResponse(STATIC/(path or 'index.html'))
        parts=path.split('/',2)
        if len(parts)==3 and parts[0]=='image' and parts[1] in FOLDERS:
            folder=FOLDERS[parts[1]]
            image=question_image(folder,parts[2])
            if (image.is_relative_to(folder/'images') and image.suffix.lower() in ('.webp','.jpg','.jpeg')
                    and image.is_file() and image_allowed(config.database,request.cookies.get('mm_preview',''),
                                                          parts[1],parts[2],now(),preview=not config.demo)):
                return FileResponse(image,media_type='image/webp' if image.suffix=='.webp' else None)
        return JSONResponse({'error':'Not found'},404)

    return app
