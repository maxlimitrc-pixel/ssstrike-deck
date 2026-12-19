"""Offline endpoint checks with an in-memory stand-in for the Redis REST service."""
import sys,os,runpy,threading,json,urllib.request,urllib.error
from pathlib import Path
from http.server import HTTPServer
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import tools.sync as s
store={}
def cache(op,key,*args):
 if op=='GET':return store.get(key)
 if op=='DEL':return store.pop(key,None)
 if op=='SET':
  if 'NX' in args and key in store:return None
  store[key]=args[0];return 'OK'
s.redis=cache
d=s.current('LIVE',False)
s.validate(d,'LIVE')
s.put('LIVE',d,True)
assert s.current('LIVE',True)==d
try:s.validate(d,'PTU')
except ValueError:pass
else:raise AssertionError('wrong channel allowed')
for h in d['hulls']:
 for r in h['ports']:r.pop('kids',None)
try:s.validate(d,'LIVE')
except ValueError:pass
else:raise AssertionError('missing payloads allowed')
s.discover=lambda ch: None if ch=='PTU' else (d['build'],d['revision'],'',{})
s.fetch=lambda *a:b''
os.environ.update(UPSTASH_REDIS_REST_URL='mock',UPSTASH_REDIS_REST_TOKEN='mock',CRON_SECRET='test-only')
handler=runpy.run_path(str(root/'api/fit-sync.py'))['handler']
server=HTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
def call(path,auth=False):
 req=urllib.request.Request('http://127.0.0.1:'+str(server.server_port)+'/api/fit-sync'+path,headers={'Authorization':'Bearer test-only'} if auth else {})
 try:
  with urllib.request.urlopen(req) as r:return r.status,json.load(r)
 except urllib.error.HTTPError as e:return e.code,{}
assert call('')[0]==401
assert call('',True)[0]==200
assert call('?view=LIVE')[1]['build']==d['build']
assert call('?view=PTU')[0]==404
assert call('?view=status')[1]['LIVE']['guns']>1300
server.shutdown()
print('Endpoint authorization, channel checks, cache round-trip and payload rejection passed')
