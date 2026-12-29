(() => {
  const factions = repScales.flatMap(({type,ranks,orgs}) => orgs.map(name => ({
    name,type,ranks, search:[name,name.split(' ').map(w=>w[0]).join(''),type,...ranks.map(r=>r[0])].join(' ').toLowerCase()
  }))).sort((a,b)=>a.name.localeCompare(b.name));
  const fmt = n => n.toLocaleString('en-US');
  let selected='Bounty Hunters Guild';
  const cache=new Map();
  const key='ssstrike.rep.5.v1.';
  const fresh=last=>({rank:0,target:last,earned:0,reward:100,mode:'bar',runs:0});
  function read(f){
    const last=f.ranks.length-1;
    if(cache.has(f.name))return cache.get(f.name);
    try{
      const s=JSON.parse(localStorage.getItem(key+f.name));
      if(s && [s.rank,s.target,s.earned,s.reward,s.runs].every(n=>Number.isSafeInteger(n)&&n>=0)
        && s.rank<=s.target && s.target<=last && s.reward>0 && s.reward<=1e6 && s.runs<=1e6
        && s.earned<=(s.rank===last?0:f.ranks[s.rank+1][1]-f.ranks[s.rank][1])
        && ['bar','points'].includes(s.mode))return s;
    }catch{}
    return fresh(last);
  }
  window.mountRep=(root,query='')=>{
    const app=document.createElement('section');
    app.className='rep';
    root.append(app);
    app.innerHTML=`
      <div class="rpFind"><label>Find a faction or rank<input type="search" placeholder="Search BHG, Covalex, Elite…" id="rpQ"></label>
      <label>Organization <span id="rpCount"></span><select id="rpOrg"></select></label></div>
      <div id="rpMain"></div>
      <p class="rpNote">5.0 community data · <a href="https://www.citadelsc.com/en/contracts/reputations" target="_blank" rel="noopener">Rank sources ↗</a> · Estimates assume a linear bar and fixed rewards. Contract unlocks, losses and eligibility gates can vary. No game account connection. <span id="rpSave"></span></p>
      <h3>External resources</h3>`;
    const get=id=>app.querySelector('#rp'+id), q=get('Q'), org=get('Org'), main=get('Main');
    q.value=query;
    function filter(){
      const words=q.value.trim().toLowerCase().split(/\s+/);
      const list=factions.filter(f=>words.every(w=>f.search.includes(w)));
      org.replaceChildren(...list.map(f=>new Option(f.name,f.name)));
      get('Count').textContent=list.length+' / '+factions.length;
      org.disabled=!list.length;
      if(!list.length){main.textContent='No matching faction or rank. Clear the search to show all factions.';return}
      if(list.some(f=>f.name===selected))org.value=selected;
      open();
    }
    function open(){
      selected=org.value;
      const f=factions.find(x=>x.name===selected), ranks=f.ranks,last=ranks.length-1;
      let s=read(f);
      main.innerHTML=`
      <div class="rpLayout"><div class="rpPanel">
      <div class="rpTop"><strong>Mission setup</strong><button id="rpReset">Reset faction</button></div>
      <label>Current rank<select id="rpRank"></select></label>
      <div class="rpTop"><b>Rank progress</b><div><button id="rpBar">Match bar</button><button id="rpPoints">Exact REP</button></div></div>
      <div id="rpSlide"><input aria-label="Current rank percent" type="range" min="0" max="100" step=".1" id="rpPct"></div>
      <label id="rpExact">REP earned within this rank<input id="rpEarn" type="number" min="0"></label>
      <div class="rpTop rpMuted" id="rpHint"></div>
      <label>Target rank<select id="rpTarget"></select></label>
      <label>REP per successful mission<input id="rpReward" type="number" min="1" max="1000000"></label>
      <div class="rpQuick">${[50,100,175,400,425].map(n=>'<button data-rate="'+n+'">'+n+'</button>').join('')}</div>
      <div class="rpSim"><label>Simulate missions<input id="rpRuns" type="number" min="0" max="1000000"></label>
      <div class="rpQuick"><button id="rpOne">+1</button><button id="rpTen">+10</button><button id="rpClear">Clear</button></div>
      <div id="rpForecast"></div></div></div>
      <div class="rpPanel"><div class="rpTop"><strong>${f.name}</strong><span class="rpTag">${ranks.length} RANKS</span></div>
      <div id="rpResult" aria-live="polite"></div>
      <div class="rpScroll"><table><thead><tr><th>Rank</th><th>Entry REP</th><th>To next</th><th>REP left</th><th>Missions</th></tr></thead><tbody id="rpRows"></tbody></table></div>
      <p class="rpMuted">Entry REP is cumulative. “To next” is the full cost of that rank. The last two columns show what you still need to reach each row from your current position.</p>
      </div></div>`;
      const width=()=>s.rank===last?0:ranks[s.rank+1][1]-ranks[s.rank][1];
      function sync(){
        get('Rank').replaceChildren(...ranks.map(([r],i)=>new Option(r,i)));
        get('Rank').value=s.rank;
        get('Target').replaceChildren(...ranks.map(([r],i)=>new Option(r+' · '+fmt(ranks[i][1]),i)).slice(s.rank));
        get('Target').value=s.target;
        get('Reward').value=s.reward;
        get('Runs').value=s.runs;
        get('Earn').max=width();get('Earn').value=s.earned;
        get('Pct').value=width()?100*s.earned/width():100;
        get('Pct').disabled=get('Earn').disabled=!width();
        get('Slide').hidden=s.mode!=='bar';get('Exact').hidden=s.mode==='bar';
        for(const id of ['Bar','Points'])get(id).setAttribute('aria-pressed',String((id==='Bar')===(s.mode==='bar')));
        update();
      }
      function update(){
        const total=ranks[s.rank][1]+s.earned, goal=ranks[s.target][1], left=Math.max(0,goal-total);
        const missions=n=>fmt(Math.ceil(n/s.reward));
        const pct=width()?100*s.earned/width():100;
        get('Hint').innerHTML=width()?'<span>'+fmt(s.earned)+' / '+fmt(width())+' REP</span><b>'+Number(pct.toFixed(2))+'%</b>':'Highest rank reached';
        get('Pct').style.setProperty('--fill',pct+'%');
        get('Result').innerHTML=`<div class="rpStats">${[['Current REP',fmt(total)],['Target REP',fmt(goal)],['REP left',fmt(left)],['Missions left',missions(left)]].map(([k,v])=>'<div>'+k+'<strong>'+v+'</strong></div>').join('')}</div>
        <div class="rpTrack"><div style="width:${goal?Math.min(100,100*total/goal):100}%"></div></div>
        <div class="rpTop rpMuted"><b>${left?'Target · '+ranks[s.target][0]:'Target reached'}</b><span>${left?Math.floor(1000*total/goal)/10:100}%</span></div>`;
        const reached=ranks.findLastIndex(r=>r[1]<=total);
        get('Rows').innerHTML=ranks.map(([r,n],i)=>{
          const gap=Math.max(0,n-total);
          return `<tr class="${i===reached?'rpNow':i===s.target?'rpGoal':''}"><td>${r}${i===reached?' <small>NOW</small>':i===s.target?' <small>GOAL</small>':''}</td><td>${fmt(n)}</td><td>${i===last?'—':fmt(ranks[i+1][1]-n)}</td><td>${fmt(gap)}</td><td>${missions(gap)}</td></tr>`;
        }).join('');
        const after=Math.min(ranks[last][1],total+s.runs*s.reward);
        get('Forecast').textContent='After '+fmt(s.runs)+' • '+ranks.findLast(r=>r[1]<=after)[0]+' · '+fmt(after)+' REP · '+missions(Math.max(0,goal-after))+' missions left to target';
        app.querySelectorAll('[data-rate]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.rate===s.reward)));
        cache.set(f.name,s);
        try{localStorage.setItem(key+f.name,JSON.stringify(s));get('Save').textContent='Saved on this device per faction.'}catch{get('Save').textContent='Session only.'}
      }
      get('Rank').onchange=e=>{s.rank=+e.target.value;s.target=Math.max(s.rank,s.target);s.earned=0;sync()};
      get('Target').onchange=e=>{s.target=+e.target.value;update()};
      get('Pct').oninput=e=>{s.earned=Math.round(width()*e.target.value/100);update()};
      for(const [id,field] of [['Earn','earned'],['Runs','runs'],['Reward','reward']]){
        const input=get(id);
        input.oninput=()=>{
          if(input.value===''||!input.validity.valid){input.setAttribute('aria-invalid','true');return}
          input.removeAttribute('aria-invalid');s[field]=+input.value;update();
        };
        input.onblur=()=>{input.value=s[field];input.removeAttribute('aria-invalid')};
      }
      get('Reset').onclick=()=>{s=fresh(last);sync()};
      get('Bar').onclick=()=>{s.mode='bar';sync()};
      get('Points').onclick=()=>{s.mode='points';sync()};
      for(const [id,n] of [['One',1],['Ten',10],['Clear',0]])get(id).onclick=()=>{s.runs=n?Math.min(1e6,s.runs+n):0;sync()};
      app.querySelectorAll('[data-rate]').forEach(b=>b.onclick=()=>{s.reward=+b.dataset.rate;sync()});
      sync();
    }
    q.oninput=filter;org.onchange=open;filter();
  };
})();
