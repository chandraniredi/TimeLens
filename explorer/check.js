// Optional Node smoke test of the generated page's own JS. No browser layout checks.
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname,'../reproduced/TimeLens.html'),'utf8');
const source = html.split('<script>')[1].split('</script>')[0];
const payload = html.split('id="data">')[1].split('</script>')[0];
const data = JSON.parse(payload);
const element = () => ({dataset:{}, setAttribute(){}, addEventListener(k,f){this[k]=f;},
    insertAdjacentHTML(_,s){this.innerHTML+=s;},focus(){},scrollIntoView(){},querySelector(){return {scrollLeft:0}}});
const slots = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element()]));
const buttons = [...html.matchAll(/button data-view="([^"]+)"/g)].map(m=>({ ...element(),dataset:{view:m[1]} }));
slots.data.textContent=payload;
slots.series=element();
slots.procedure=element();
const document = {getElementById:id=>slots[id], querySelector:()=>element(),querySelectorAll:()=>buttons};
const location={hash:''};
const runtime={document,history:{replaceState(a,b,url){location.hash=url;}},location,
    URLSearchParams,window:{matchMedia:()=>element(),innerWidth:1280}};
vm.runInNewContext(source,runtime);
const page=()=>slots.view.innerHTML;
assert.match(page(),/−0.00749/);
assert.match(page(),/\+0.00191/);
const switchTo=(id,value)=>slots.view.change({target:{id,value}});
const clickYear=year=>slots.view.onclick({target:{closest:()=>({dataset:{year}})}});
const samples = data.study_summary.filter(r=>r.case==='seven' && r.sample==='all');
const pretty=(v,dp)=>(v>0?'+':'')+v.toLocaleString('en-US',{maximumFractionDigits:dp}).replace('-', '−');
let count=0;
samples.forEach((sample,i)=>{
  switchTo('series',String(i));
  const match=r=>r.start===sample.start && r.series===sample.series;
  for (const s of data.study_summary.filter(r=>match(r)&&r.sample==='all')){
    switchTo('procedure',s.case);
    const dp=s.unit==='pp'?5:3;
    const rows=data.study_decisions.filter(r=>match(r)&&r.case===s.case);
    assert.equal(rows.length,12);
    for(const r of rows){
      clickYear(String(r.year));
      assert.ok(page().includes('Gap without '+r.year+' in scoring'));
      assert.ok(page().includes('Difference</h3><div class="medium">'+pretty(s.gap,dp)+'</div>'));
      const omit=(s.gap*12-r.gap)/11;
      assert.ok(page().includes('in scoring</small><div class="medium">'+pretty(Math.abs(omit)<1e-10?0:omit,dp)+'</div>'));
      assert.equal((page().match(/class="barrow /g)||[]).length,12);
      assert.ok(!page().includes('undefined')&&!page().includes('NaN'));
      count++;
    }
  }
});
switchTo('series','0'); // Fall back from payroll-only setting
assert.match(page(),/Primary comparison/);
for(const b of buttons){
  b.onclick();
  assert.equal(slots.monthly.hidden,['transfer','long','sensitivity','stability'].includes(b.dataset.view));
  assert.equal((page().match(/<h1>/g)||[]).length,1);
}
buttons.find(b=>b.dataset.view==='sensitivity').onclick();
const pick=slot=>slots.view.onclick({target:{closest:()=>({dataset:{slot}})}});
for(const r of data.diagnostics.calendar){
  pick(r.window+'-'+r.anchor);
  assert.equal((page().match(/<button data-slot=/g)||[]).length,300);
  assert.equal((page().match(/aria-pressed="true"/g)||[]).length,1);
  assert.ok(page().includes('class="medium">'+pretty(r.gap,5)+' pp'));
  assert.ok(page().includes('Different decisions</span><b>'+r.disagree+' / '+r.locks));
  assert.ok(!page().includes('undefined')&&!page().includes('NaN'));
  assert.equal(location.hash,'#view=sensitivity&window='+r.window+'&anchor='+r.anchor);
}
pick('24-1');
const key=key=>slots.view.keydown({key,preventDefault(){},target:{dataset:{slot:'24-1'}}});
key('ArrowLeft');
assert.equal(location.hash,'#view=sensitivity&window=24&anchor=1');
key('ArrowUp');
assert.match(page(),/\+0.00688 pp/);
key('ArrowRight');
assert.equal(location.hash,'#view=sensitivity&window=23&anchor=2');
assert.match(page(),/13<\/b>/);
assert.match(page(),/8 of 155/);
assert.match(page(),/5 of 276/);
buttons.find(b=>b.dataset.view==='long').onclick();
const chooseLong=dataset=>slots.view.onclick({target:{closest:()=>({dataset})}});
let inspected=0;
for(const mode of ['continuous','restart']){
  chooseLong({longMode:mode});
  for(const pool of [7,4]){
    chooseLong({longPool:String(pool)});
    const years=data.long[mode+'_annual'].filter(r=>r.pool===pool);
    assert.equal(years.length,43);
    for(const r of years){
      chooseLong({longYear:String(r.year)});
      assert.equal((page().match(/data-long-year=/g)||[]).length,43);
      assert.ok(page().includes('class="medium">'+pretty(r.gap,5)+' pp'));
      assert.ok(page().includes('Gap excluding '+r.year+' from scoring'));
      assert.equal(location.hash,'#view=long&year='+r.year+'&pool='+pool+'&mode='+mode);
      assert.ok(!page().includes('undefined')&&!page().includes('NaN'));
      if(mode==='continuous'&&pool===7){
        const year=data.stability.yearly.find(y=>y.year===r.year);
        assert.ok(page().includes('Without '+r.year));
        assert.ok(page().includes(pretty(year.refreshed_minus_huber_without,5)));
        assert.ok(page().includes(pretty(year.huber_mae,5).replace('+','')));
      }else assert.doesNotMatch(page(),/Annual comparison with Huber/);
      inspected++;
    }
  }
}
chooseLong({longMode:'continuous'});
chooseLong({longPool:'7'});
chooseLong({longYearExample:'2009'});
assert.equal(location.hash,'#view=long&year=2009&pool=7&mode=continuous');
assert.match(page(),/−0.00923/);
assert.match(page(),/1.01533/);
assert.match(page(),/0.52014/);
console.log('Verified',inspected,'long history decisions.');
console.log('Verified',count,'scenario-year renders,',data.diagnostics.calendar.length,'schedules and',buttons.length,'tabs.');
buttons.find(b=>b.dataset.view==='stability').onclick();
const stable=dataset=>slots.view.onclick({target:{closest:()=>({dataset})}});
assert.match(page(),/\+0.00175 pp/);
for(const [i,r] of data.stability.omissions.entries()){
  if(!(i%24))switchTo('st-year',String(r.year));
  stable({drop:String(i%24)});
  assert.equal((page().match(/data-drop=/g)||[]).length,24);
  assert.ok(page().includes('class="medium">'+pretty(r.gap,5)+' pp'));
  assert.equal(location.hash,'#view=stability&test=drop&year='+r.year+'&drop='+i%24);
  assert.doesNotMatch(page(),/undefined|NaN/);
}
stable({example:'1'});
assert.match(page(),/Without Jan 1998 in validation/);
assert.match(page(),/Omitting it from both gives −0.00273 pp/);
stable({test:'pools'});
assert.match(page(),/−0.00000623/);
for(const r of data.stability.pools)assert.ok(page().includes(pretty(r.gap,5)));
stable({test:'windows'});
for(const r of data.stability.schedules.filter(r=>r.first===1982)){
  if(r.width===12)switchTo('st-anchor',String(r.anchor));
  switchTo('st-width',String(r.width));
  assert.equal(location.hash,'#view=stability&test=windows&anchor='+r.anchor+'&width='+r.width);
  for(const n of [4,7])assert.ok(page().includes(pretty(r['gap'+n],5)));
  assert.doesNotMatch(page(),/undefined|NaN/);
}
console.log('Verified 288 single deletions, 16 pool results and 300 benchmark schedules.');
