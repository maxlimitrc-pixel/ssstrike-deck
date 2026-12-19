import argparse,json,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.sync import sync,DATA
a=argparse.ArgumentParser()
a.add_argument('--ptu',help='directory with PTU ships.json and ship-items.json')
a.add_argument('--build',help='PTU build label')
a.add_argument('--force',action='store_true')
args=a.parse_args()
if args.ptu and not args.build:a.error('Supply --build')
result={ch:sync(ch,force=args.force,local=(args.build,args.ptu) if args.ptu else None) for ch in (['PTU'] if args.ptu else ['LIVE','PTU'])}
print(json.dumps(result,indent=2))
if not args.ptu:(DATA/'sync-status.json').write_text(json.dumps(result))
if any('error' in x for x in result.values()):sys.exit(1)
