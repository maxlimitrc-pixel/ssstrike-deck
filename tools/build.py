"""Run from package root with Python 3.10+. Internal converter called by refresh.py."""
import json,pathlib,collections,sys
P=pathlib.Path
ROOT=P(__file__).resolve().parents[1]
def convert(folder,build,target,revision):
 def read(file):
  return json.load(open(P(folder)/file,encoding='utf8'))
 ships=read('ships.json')
 items=read('ship-items.json')
 prices=collections.defaultdict(list)
 for line in read('prices.json')['data']:
  if line['price_buy']>0:prices[line['item_uuid']].append([line['price_buy'],line['terminal_name']])
 media=json.load(open(ROOT/'data/ships-media.json'))
 names={i.get('datamine_class'):i['name'] for i in json.load(open(ROOT/'data/ships.json'))['ships']}
 types=set('WeaponGun MissileLauncher Turret TurretBase WeaponMount Missile Bomb BombLauncher Shield PowerPlant Cooler Radar QuantumDrive JumpDrive LifeSupportGenerator FlightController WeaponMining MiningModifier SalvageHead SalvageModifier TractorBeam EMP QuantumInterdictionGenerator UtilityTurret ToolArm Module GroundVehicleMissileLauncher ExternalFuelTank WeaponDefensive'.split())
 def subset(d,*keys):return {k:d[k] for k in keys if k in d}
 def compact(**d):return {k:v for k,v in d.items() if v is not None and v!=[] and v!={}}
 def key(u):return u[:13] if u else None
 def port(n,stock=False):
  ts={x['Type']:x.get('SubTypes',[]) for x in n.get('CompatibleTypes',[]) if x['Type'] in types}
  t=n.get('Type','').split('.')[0]
  children=[v for x in n.get('Loadout',[]) if (v:=port(x,True))]
  if not (ts or t in types or children):return
  if not stock and not ts:return
  u=key(n.get('UUID'))
  if u and u not in catalog:
   catalog[u]=dict(name=n.get('Name') or n.get('ClassName') or t,t=t,z=n.get('InstalledSize'),fixed=True)
  return compact(label=n.get('HardpointName') or n.get('PortName'),lo=n.get('MinSize'),hi=n.get('MaxSize'),tags=n.get('PortTags'),allow=ts,edit=n.get('Editable') if stock else not n.get('Uneditable'),id=u,kids=children,role=n.get('TurretRole'))
 catalog={}
 for i in items:
  t=i['type']
  if t not in types:continue
  d=i['stdItem'];u=i['reference'];w=d.get('Weapon',{});g=w.get('Damage',{});m=d.get('Missile',{});sh=d.get('Shield',{});q=d.get('QuantumDrive',{});j=q.get('StandardJump',{});p=sorted(prices[u])
  states=d.get('ResourceNetwork',{}).get('States',[])
  on=next((x for x in states if x['Name']=='Online'),{})
  rates=on.get('Deltas',[])
  draw=sum(x.get('Rate',0) for x in rates if x.get('Resource')=='Power' and x['Type'] in ['Consumption','Conversion'])
  gen=sum(x.get('Rate',0) for x in rates if x.get('Resource')=='Power' and x['Type']=='Generation')
  cool=sum(x.get('GeneratedRate',0) for x in rates if x.get('GeneratedResource')=='Coolant')
  kids=[v for x in d.get('Ports',[]) if (v:=port(x))]
  name=i.get('name') or i['className']
  if 'PLACEHOLDER' in name:name=i['className']
  assert key(u) not in catalog
  desc=d.get('DescriptionData') or {};ammo=d.get('Ammunition') or {};em=d.get('Emission') or {}
  catalog[key(u)]=compact(kind=desc.get('Item Type'),cls=desc.get('Class'),letter=desc.get('Grade'),minPower=d.get('ResourceNetwork',{}).get('Usage',{}).get('Power',{}).get('Minimum'),em=em.get('Em',{}).get('Maximum'),ir=em.get('Ir'),dur=d.get('Durability',{}).get('Health'),dist=d.get('Distortion',{}).get('Maximum'),spread=w.get('Spread',{}).get('Minimum'),velocity=ammo.get('Speed'),pen=ammo.get('BulletPierceability',{}).get('MaxPenetrationThickness'),code=i['className'],name=name,t=t,sub=i.get('subType'),z=i.get('size'),need=d.get('RequiredTags'),maker=d.get('Manufacturer',{}).get('Name'),kg=d.get('Mass'),grade=d.get('Grade'),kids=kids,draw=draw or None,gen=gen or None,cool=cool or None,hp=sh.get('MaxShieldHealth'),regen=sh.get('MaxShieldRegen'),delay=sh.get('DownedDelay'),burst=g.get('Burst'),sustain=g.get('Sustained'),alpha=g.get('AlphaTotal'),damage=g.get('Dps'),range=w.get('EffectiveRange'),rpm=w.get('RateOfFire'),ammo=w.get('Capacity'),cap=w.get('Capacitor'),hit=m.get('DamageTotal'),reach=m.get('Distance'),speed=j.get('DriveSpeed'),rate=q.get('FuelRate'),price=p[0][0] if p else None,shops=p,rack=d.get('MissileRack'))
 out=[]
 for s in ships:
  code=s['ClassName'];name=names.get(code,s['Name'])
  if code=='ANVL_Hornet_F7A_Mk2':name='F7A Hornet Mk II'
  roots=[]
  stations={x['PortId']:[y['Kind'] for y in x.get('OperatingStations',[])] for x in s.get('MountingPositions',[])}
  for n in s['Loadout']:
   r=port(n,True)
   if not r:continue
   r['station']='/'.join(dict.fromkeys(stations.get(n.get('PortId'),[])))
   roots.append(r)
  out.append(dict(pools={k:v['Size'] for k,v in (s.get('PowerPools') or {}).items() if v.get('Size',-1)>0},id=code,name=name,maker=(s.get('Manufacturer') or {}).get('Name','Independent'),image=media['ships'].get(name,{}).get('img'),video=media['videos'].get(name),tags=s.get('PortTags',[]),ports=roots,flight=subset(s.get('FlightCharacteristics',{}).get('IFCS',{}),'ScmSpeed','MaxSpeed','BoostSpeedForward','BoostSpeedBackward'),**subset(s,'Career','Role','Size','Crew','Cargo','MassTotal','Health','Length','Width','Height','Agility','QuantumTravel','CrossSection','Insurance','Power','Cooling','ShieldHp','ShieldsTotal','IsVehicle','IsGravlev'),armor=subset(s.get('Armor',{}),'Health','DamageMultipliers','ResistanceMultipliers'),sig=subset(s.get('Emission',{}),'IrShields','IrQuantum','EmShields','EmQuantum'),fuel=subset(s.get('Propulsion',{}),'FuelCapacity','FuelUsage','FuelIntakeRate'),face=s.get('ShieldController',{}).get('FaceType')))
 out.sort(key=lambda x:x['name'])
 print(len(out),len(catalog),sum(1 for v in catalog.values() if v.get('price')))
 json.dump(dict(build=build,revision=revision,hulls=out,items=catalog),open(target,'w',encoding='utf8'),separators=(',',':'),allow_nan=False)
