const fs=require('fs'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const db=JSON.parse(fs.readFileSync(process.argv[2]||'data/fittings.json','utf8'));
const E=Function(html.slice(html.indexOf('function fitEngine('),html.indexOf('var PTU_GROUP_LABELS'))+';return fitEngine')()(db);
assert.equal(new Set(db.hulls.map(x=>x.id)).size,db.hulls.length);
for(const h of db.hulls){
 const a=E.tree(h).rows,s=E.stats(h,a,a);
 assert.ok(a.every(r=>!r.id||r.c),h.id);
 assert.equal(s.cart.length,0);
 if(h.ShieldHp!=null)assert.equal(s.shield,h.ShieldHp,h.id);
 assert.ok([s.power,s.draw,s.burst,s.sustain,s.shield].every(Number.isFinite),h.id);
}
if(db.build!=='4.10.3-LIVE.13165946'){assert.ok(E.hull('ANVL_Hornet_F7A_Mk2'));assert.ok(E.hull('AEGS_Hammerhead_GS'));console.log(db.hulls.length,'stock trees passed');process.exit(0)}
const h=E.hull('ANVL_Hornet_F7A_Mk2'),stock=E.tree(h).rows;
const calc=m=>E.stats(h,E.tree(h,m).rows,stock);
const id=code=>Object.keys(db.items).find(k=>db.items[k].code===code);
assert.equal(calc({}).guns,6);
assert.equal(calc({}).shield,6336);
assert.equal(calc({}).missiles,8);
assert.equal(calc({1:null}).guns,4);
assert.equal(calc({'1.1':null}).guns,5);
assert.throws(()=>calc({'1.0':h.ports[6].id}));
assert.throws(()=>calc({0:null}));
assert.throws(()=>calc({1:null,'1.0':null}));
const rack=id('MRCK_S04_BEHR_Octo_S01');
const m={15:rack};
assert.equal(calc(m).missiles,4);
assert.equal(E.tree(h,m).rows.filter(r=>r.root===15&&r.depth).length,8);
const socket=E.tree(h,m).rows.find(r=>r.key==='15.0');
const missile=Object.keys(db.items).find(k=>db.items[k].t==='Missile'&&E.legal(h,socket.p,k));
assert.ok(missile);
m['15.0']=missile;
assert.equal(calc(m).missiles,5);
assert.equal(calc(JSON.parse(JSON.stringify(m))).missiles,5);
assert.throws(()=>calc({...m,'15.1':h.ports[15].kids[0].id}));
for(const [name,count] of [['TMBL_Cyclone',0],['TMBL_Cyclone_TR',1],['AEGS_Hammerhead_GS',24]]){
 const x=E.hull(name),a=E.tree(x).rows;assert.equal(E.stats(x,a,a).guns,count);
}
console.log(db.hulls.length+' hulls passed. Stock, nested edits, compatibility and round trip passed.');
