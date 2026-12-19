"""Shared by the CLI and Vercel. Only operator-configured feeds may supply records."""
import base64,collections,concurrent.futures,datetime,gzip,hashlib,json,os,pathlib,re,tempfile,urllib.request,time
from .build import convert,ROOT
P=pathlib.Path
DATA=ROOT/'data'
def read(path):return json.loads(path.read_bytes())
def fetch(url,limit=100_000_000,body=None,token=None):
 if not url.startswith('https://'):raise ValueError('HTTPS required')
 headers={'User-Agent':'SSstrike-Calculator/2','Accept-Encoding':'identity'}
 if token:headers.update(Authorization='Bearer '+token,**{'Content-Type':'application/json'})
 with urllib.request.urlopen(urllib.request.Request(url,data=body,headers=headers),timeout=55) as r:
  b=r.read(limit+1)
  if len(b)>limit:raise ValueError('Size limit')
  return b
def redis(*args):
 v=json.loads(fetch(os.environ['UPSTASH_REDIS_REST_URL'],5_000_000,json.dumps(args).encode(),os.environ['UPSTASH_REDIS_REST_TOKEN']))
 if 'error' in v:raise ValueError('Storage error')
 return v['result']
def path(ch):return DATA/('fittings.json' if ch=='LIVE' else 'fittings-ptu.json')
def current(ch,remote):
 if remote:
  encoded=redis('GET','ssstrike:v2:'+ch)
  if encoded:return json.loads(gzip.decompress(base64.b64decode(encoded)))
 return read(path(ch)) if path(ch).exists() else None
def put(ch,obj,remote):
 if remote:
  data=base64.b64encode(gzip.compress(json.dumps(obj,separators=(',',':'),allow_nan=False).encode())).decode()
  redis('SET','ssstrike:v2:'+ch,data)
 else:
  dest=path(ch)
  with tempfile.NamedTemporaryFile(dir=DATA,delete=False) as f:
   f.write(json.dumps(obj,separators=(',',':'),allow_nan=False).encode())
  os.replace(f.name,dest)
def checkbuild(ch,b):
 if not re.fullmatch(r'\d+\.\d+\.\d+-'+ch+r'\.\d+',b):raise ValueError('Wrong build channel')
def validate(d,ch):
 checkbuild(ch,d['build'])
 hulls=d['hulls'];items=d['items']
 if len(hulls)<299 or len({h['id'] for h in hulls})!=len(hulls) or len(items)<1600:raise ValueError('Incomplete catalogue')
 stats=collections.Counter()
 def visit(rows,depth=0):
  for r in rows:
   if r.get('id'):
    c=items[r['id']];t=c['t'];stats[t]+=1
    if t=='WeaponGun' and depth:
     stats['nested']+=1
     if c.get('burst') is not None:stats['rated']+=1
    if t in ('Turret','TurretBase') and c.get('sub')!='GunTurret' and r.get('kids'):stats['turretTrees']+=1
   visit(r.get('kids',[]),depth+1)
 for h in hulls:
  if not re.fullmatch('[a-zA-Z0-9_.-]+',h['id']):raise ValueError('Invalid hull ID')
  visit(h['ports'])
 if stats['nested']<1300 or stats['rated']<0.95*stats['nested'] or stats['turretTrees']<200 or stats['Missile']<2000:raise ValueError('Missing weapons, turret payloads, stats or missiles')
 for code in ['ANVL_Hornet_F7A_Mk2','AEGS_Hammerhead_GS']:
  h=next(x for x in hulls if x['id']==code)
  if not any(r.get('kids') and items.get(r.get('id'),{}).get('t') in ('Turret','TurretBase') and items[r['id']].get('sub')!='GunTurret' for r in h['ports']):raise ValueError('Missing flagship turret')
 return dict(hulls=len(hulls),guns=stats['WeaponGun'],turretTrees=stats['turretTrees'],missiles=stats['Missile'])
def discover(ch):
 if ch=='LIVE':
  c=json.loads(fetch('https://api.github.com/repos/StarCitizenWiki/scunpacked-data/commits/master',5_000_000))
  rev=c['sha']
  if not re.fullmatch('[0-9a-f]{40}',rev):raise ValueError('Bad revision')
  return c['commit']['message'].splitlines()[0].strip(),rev,'https://raw.githubusercontent.com/StarCitizenWiki/scunpacked-data/'+rev+'/',{}
 url=os.getenv('SSSTRIKE_PTU_MANIFEST')
 if url:
  m=json.loads(fetch(url,32768))
  if not all(re.fullmatch('[0-9a-f]{64}',m['sha256'][f]) for f in ['ships.json','ship-items.json']):raise ValueError('Missing hashes')
  return m['build'],hashlib.sha256(json.dumps(m['sha256'],sort_keys=True).encode()).hexdigest(),m['base'].rstrip('/')+'/',m['sha256']
 branches=json.loads(fetch('https://api.github.com/repos/StarCitizenWiki/scunpacked-data/branches?per_page=100',2_000_000))
 candidates=[x for x in branches if re.fullmatch(r'\d+\.\d+\.\d+-PTU\.\d+',x['name'])]
 if candidates:
  x=max(candidates,key=lambda i:int(i['name'].split('.')[-1]));rev=x['commit']['sha']
  if not re.fullmatch('[0-9a-f]{40}',rev):raise ValueError('Bad revision')
  return x['name'],rev,'https://raw.githubusercontent.com/StarCitizenWiki/scunpacked-data/'+rev+'/',{}
 return None
def sync(ch,remote=False,force=False,local=None):
 info={'checked':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
 try:
  old=current(ch,remote)
  if old:info.update(installed=old['build'],**validate(old,ch))
  if ch=='PTU' and not local:
   try:
    codes=re.findall(rb'\d+\.\d+\.\d+-PTU\.\d+',fetch('https://pprgaming.com/star-citizen/current-patch/',2_000_000))
    if codes:info['reported']=max(codes,key=lambda x:int(x.split(b'.')[-1])).decode()
   except Exception:pass
  source=(local[0],'local',None,{}) if local else discover(ch)
  if not source:return dict(info,state='No PTU equipment feed available')
  build,rev,base,hashes=source
  checkbuild(ch,build);info['available']=build
  if old and int(build.split('.')[-1])<int(old['build'].split('.')[-1]):raise ValueError('Older build')
  if old and not local and not force and (build,rev)==(old['build'],old.get('revision')):return dict(info,state='Up to date with feed')
  with tempfile.TemporaryDirectory() as tmp:
   w=P(tmp)
   def download(f):
    b=(P(local[1])/f).read_bytes() if local else fetch(base+f)
    if hashes and hashlib.sha256(b).hexdigest()!=hashes[f]:raise ValueError('Checksum mismatch')
    (w/f).write_bytes(b)
   with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(download,['ships.json','ship-items.json']))
   (w/'prices.json').write_bytes(fetch('https://api.uexcorp.space/2.0/items_prices_all') if ch=='LIVE' else b'{"data":[]}')
   convert(w,build,w/'out',rev)
   result=read(w/'out');counts=validate(result,ch)
   if ch=='LIVE' and sum(bool(c.get('price')) for c in result['items'].values())<200:raise ValueError('No price feed')
   if ch=='PTU':
    live=current('LIVE',remote)
    if result['hulls']==live['hulls'] and all({k:v for k,v in c.items() if k not in ('price','shops')}==result['items'].get(i) for i,c in live['items'].items()):raise ValueError('Identical to LIVE')
   put(ch,result,remote)
   info.update(installed=build,state='Updated',**counts)
 except Exception as e:
  info.update(state='Update failed. Previous data retained',error=type(e).__name__)
  if not remote:print(ch,type(e).__name__,str(e)[:150])
 return info
