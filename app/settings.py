"""Settings supplied by the process environment. Never log the database URL."""
from dataclasses import dataclass,field
from pathlib import Path
from urllib.parse import urlsplit
import os

@dataclass(frozen=True)
class Settings:
    environment:str
    origin:str
    database:str=field(repr=False)
    demo:bool=False
    google_client_id:str=''
    google_client_secret:str=field(default='',repr=False)
    admin_username:str=field(default='',repr=False)
    admin_password:str=field(default='',repr=False)
    default_pro_access:bool=False

    @classmethod
    def read(cls,env=None):
        values=os.environ if env is None else env
        mode=values.get('APP_ENV','local')
        if mode not in ('local','staging','production'):
            raise ValueError('Invalid APP_ENV')
        local=mode=='local'
        origin=values.get('APP_URL','http://127.0.0.1:8090' if local else '').rstrip('/')
        url=urlsplit(origin)
        if (not url.hostname or url.username is not None or url.path or url.query or url.fragment
            or url.scheme not in ('https','http') or (not local and url.scheme!='https')):
            raise ValueError('Set APP_URL to the exact portal origin, using HTTPS outside local mode.')
        demo=values.get('ENABLE_DEMO_LOGIN','false').lower()
        if demo not in ('true','false') or (demo=='true' and
             (not local or url.hostname not in ('localhost','127.0.0.1','::1'))):
            raise ValueError('Demo login is restricted to local development.')
        db=values.get('DATABASE_URL','')
        if not db and local:
            db=str(Path(__file__).resolve().parents[1]/'student-data/phase1.sqlite3')
        if db.startswith(('postgres://','postgresql://')):
            parts=urlsplit(db)
            if not parts.hostname or not parts.path.strip('/'):
                raise ValueError('Missing PostgreSQL host or database')
        elif not local or not Path(db).is_absolute():
            raise ValueError('Use PostgreSQL outside local mode or an absolute local SQLite path.')
        client_id=values.get('GOOGLE_CLIENT_ID','').strip()
        client_secret=values.get('GOOGLE_CLIENT_SECRET','').strip()
        if bool(client_id)!=bool(client_secret):
            raise ValueError('Set both GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET to enable Google sign-in.')
        admin_username=values.get('ADMIN_USERNAME','').strip()
        admin_password=values.get('ADMIN_PASSWORD','')
        if bool(admin_username)!=bool(admin_password):
            raise ValueError('Set both ADMIN_USERNAME and ADMIN_PASSWORD to enable admin sign-in.')
        pro_access=values.get('DEFAULT_PRO_ACCESS','false').lower()
        if pro_access not in ('true','false'):
            raise ValueError('DEFAULT_PRO_ACCESS must be true or false.')
        return cls(mode,origin,db,demo=='true',client_id,client_secret,
                   admin_username,admin_password,pro_access=='true')
