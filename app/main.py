"""Start the local MarkMigo demo with python3 app/main.py."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, unquote
from pathlib import Path
import argparse
import json
import mimetypes
import os
import secrets
import threading
from access import image_allowed, question_image
from store import now
from bank import ROOT, FOLDERS
from store import connect, setup, expire, session, handle

STATIC = Path(__file__).resolve().parent/'static'
DB = ROOT/'student-data/markmigo.sqlite3'
ADMIN = secrets.token_urlsafe(10)


class Handler(BaseHTTPRequestHandler):
    def respond(self,status,body,mime='application/json',token=None):
        if mime=='application/json':
            body=json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Cache-Control','no-store')
        if token:
            self.send_header('Set-Cookie',f'mm={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=86400')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path=unquote(urlsplit(self.path).path)
        if path in ('/','/ui.js','/equations.js','/style.css','/art.svg','/brand.svg','/daylight.css','/daylight.js','/books.svg'):
            f=STATIC/(path[1:] or 'index.html')
        elif path.startswith('/image/'):
            _,_,code,rel=path.split('/',3) if path.count('/')>=3 else ('','','','')
            if code not in FOLDERS:
                return self.send_error(404)
            f=question_image(FOLDERS[code],rel)
            if not f.is_relative_to(FOLDERS[code]/'images') or f.suffix.lower() not in ('.webp','.jpg','.jpeg'):
                return self.send_error(404)
            cookie=SimpleCookie(self.headers.get('Cookie',''))
            if 'mm' not in cookie or not image_allowed(DB,cookie['mm'].value,code,rel,now()):
                return self.send_error(404)
        else:
            return self.send_error(404)
        if not f.is_file():
            return self.send_error(404)
        self.respond(200,f.read_bytes(),'image/webp' if f.suffix=='.webp' else mimetypes.guess_type(str(f))[0] or 'application/octet-stream')

    def do_POST(self):
        if not self.path.startswith('/api/') or self.headers.get('X-MarkMigo')!='1' or (
                self.headers.get('Origin') and self.headers['Origin']!='http://'+self.headers.get('Host','')):
            return self.respond(403,{'error':'Open MarkMigo in its own tab.'})
        db=connect(DB)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=32000000:
                return self.respond(400,{'error':'Please reduce the photo size.'})
            data=json.loads(self.rfile.read(length))
            cookie=SimpleCookie(self.headers.get('Cookie',''))
            with db:
                db.execute('BEGIN IMMEDIATE')
                expire(db)
                token,user=session(db,cookie['mm'].value if 'mm' in cookie else '')
                result=handle(db,token,user,self.path[5:],data,ADMIN)
            self.respond(200,result,token=token)
        except ValueError as e:
            self.respond(400,{'error':str(e) or 'Invalid request.'})
        except (TypeError,KeyError,IndexError,AttributeError):
            self.respond(400,{'error':'Check your selection and try again.'})
        finally:
            db.close()


def clock():
    db=connect(DB)
    while True:
        threading.Event().wait(5)
        with db:
            expire(db)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--host',default='127.0.0.1')
    args.add_argument('--port',default=8090,type=int)
    opt=args.parse_args()
    DB.parent.mkdir(exist_ok=True,mode=0o700)
    setup(DB)
    server=ThreadingHTTPServer((opt.host,opt.port),Handler)
    with os.fdopen(os.open(DB.parent/'admin-code.txt', os.O_WRONLY|os.O_CREAT|os.O_TRUNC, 0o600),'w') as f:
        print(ADMIN,file=f)
    threading.Thread(target=clock,daemon=True).start()
    print(f'Local demo http://{opt.host}:{opt.port}  •  Admin code: {ADMIN}',flush=True)
    server.serve_forever()
