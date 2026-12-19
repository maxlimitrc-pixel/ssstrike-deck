from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit,parse_qs
import os,json,hmac,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.sync import redis,current,sync

class handler(BaseHTTPRequestHandler):
 def respond(self,status,obj,public=False):
  body=json.dumps(obj,separators=(',',':'),allow_nan=False).encode()
  self.send_response(status)
  self.send_header('Content-Type','application/json')
  self.send_header('Cache-Control','public, s-maxage=300, max-age=0' if public else 'no-store')
  self.send_header('Content-Length',str(len(body)))
  self.end_headers();self.wfile.write(body)
 def do_GET(self):
  view=parse_qs(urlsplit(self.path).query).get('view',['run'])[0]
  if view not in ('status','LIVE','PTU','run'):return self.respond(400,{'error':'Invalid view'})
  if view=='run':
   secret=os.getenv('CRON_SECRET')
   if not secret or not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+secret):return self.respond(401,{'error':'Scheduled access only'})
  if not all(os.getenv(k) for k in ['UPSTASH_REDIS_REST_URL','UPSTASH_REDIS_REST_TOKEN']):return self.respond(503,{'error':'Sync storage not configured'})
  try:
   if view=='status':return self.respond(200,json.loads(redis('GET','ssstrike:v2:status') or '{}'),True)
   if view1='run':
    data=current(view,True)
    return self.respond(200 if data else 404,data or {'error':'No equipment snapshot'},True)
   if not redis('SET','ssstrike:v2:lock','busy','NX','EX','330'):return self.respond(409,{'error':'Already running'})
   try:
    report={}
    for ch in ('LIVE','PTU'):
     report[ch]=sync(ch,remote=True)
     redis('SET','ssstrike:v2:status',json.dumps(report))
    return self.respond(502 if any('error' in r for r in report.values()) else 200,report)
   finally:redis('DEL','ssstrike:v2:lock')
  except Exception:return self.respond(503,{'error':'Sync unavailable'})
 def do_POST(self):
  origin=urlsplit(self.headers.get('Origin',''))
  if origin.netloc!=self.headers.get('Host') or origin.scheme not in ('http','https') or self.headers.get('X-SSstrike-Action')!='PTU':
   return self.respond(403,{'error':'Same-origin requests only'})
  if not all(os.getenv(k) for k in ['UPSTASH_REDIS_REST_URL','UPSTASH_REDIS_REST_TOKEN']):
   return self.respond(503,{'error':'Sync storage not configured'})
  try:
   if not redis('SET','ssstrike:v2:lock','manual','NX','EX','330'):return self.respond(409,{'error':'Update already running'})
   try:
    if not redis('SET','ssstrike:v2:ptu-cooldown','1','NX','EX','900'):
     return self.respond(429,{'error':'PTU checked within 15 minutes. Reload snapshots to see results.'})
    result=sync('PTU',remote=True,force=True)
    report=json.loads(redis('GET','ssstrike:v2:status') or '{}')
    report['PTU']=result
    redis('SET','ssstrike:v2:status',json.dumps(report))
    if 'error' in result:return self.respond(502,{'error':result['state']})
    return self.respond(200,result)
   finally:redis('DEL','ssstrike:v2:lock')
  except Exception:return self.respond(503,{'error':'Sync unavailable'})
