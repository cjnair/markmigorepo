"""Google OAuth 2.0 authorization-code flow with PKCE and verified userinfo."""
import base64, hashlib, json, secrets, urllib.parse, urllib.request
from urllib.error import HTTPError
AUTH_URL="https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL="https://oauth2.googleapis.com/token"
USERINFO_URL="https://openidconnect.googleapis.com/v1/userinfo"
def pkce_pair():
    verifier=secrets.token_urlsafe(64)
    digest=hashlib.sha256(verifier.encode("ascii")).digest()
    challenge=base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier,challenge
def authorization_url(client_id,redirect_uri,state,challenge):
    params={"client_id":client_id,"redirect_uri":redirect_uri,"response_type":"code","scope":"openid email profile","state":state,"code_challenge":challenge,"code_challenge_method":"S256","access_type":"online","prompt":"select_account"}
    return AUTH_URL+"?"+urllib.parse.urlencode(params)
def _post_form(url,values):
    req=urllib.request.Request(url,data=urllib.parse.urlencode(values).encode("ascii"),headers={"Content-Type":"application/x-www-form-urlencoded"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=10) as response: return json.loads(response.read(65536))
    except (HTTPError,TimeoutError,OSError,ValueError) as exc:
        raise ValueError("Google sign-in could not be completed. Please try again.") from exc
def exchange_code(code,verifier,client_id,client_secret,redirect_uri):
    tokens=_post_form(TOKEN_URL,{"code":code,"client_id":client_id,"client_secret":client_secret,"redirect_uri":redirect_uri,"grant_type":"authorization_code","code_verifier":verifier})
    access_token=tokens.get("access_token")
    if not isinstance(access_token,str) or not access_token or len(access_token)>8192: raise ValueError("Google did not return a valid sign-in token.")
    req=urllib.request.Request(USERINFO_URL,headers={"Authorization":"Bearer "+access_token,"Accept":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=10) as response: profile=json.loads(response.read(65536))
    except (HTTPError,TimeoutError,OSError,ValueError) as exc:
        raise ValueError("Google account details could not be verified. Please try again.") from exc
    subject,email=profile.get("sub"),profile.get("email")
    if not isinstance(subject,str) or not subject or len(subject)>255 or not isinstance(email,str) or len(email)>254 or profile.get("email_verified") is not True:
        raise ValueError("Use a Google account with a verified email address.")
    return {"sub":subject,"email":email.strip().lower(),"name":str(profile.get("name") or "").strip()[:60] or email.split("@")[0][:60]}
