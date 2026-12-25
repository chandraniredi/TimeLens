// The omission test drops one validation score and keeps all forward targets fixed.
const stabilityModes={drop:'One observation',pools:'Candidate sets',windows:'Validation windows'};
let checkMode='drop', decisionYear=2000, dropIndex=0, checkAnchor=1, checkWidth=24;
function readStability(params){
  if(Object.prototype.hasOwnProperty.call(stabilityModes,params.get('test')))checkMode=params.get('test');
  const integer=(key,min,max,fallback)=>{
    const value=Number(params.get(key));
    return Number.isInteger(value)&&value>=min&&value<=max?value:fallback;
  };
  decisionYear=integer('year',1992,2003,2000);
  dropIndex=integer('drop',0,23,0);
  checkAnchor=integer('anchor',1,12,1);
  checkWidth=integer('width',12,36,24);
}
function stabilityUrl(){
  const base={view:'stability',test:checkMode};
  if(checkMode==='drop')return {...base,year:decisionYear,drop:dropIndex};
  if(checkMode==='windows')return {...base,anchor:checkAnchor,width:checkWidth};
  return base;
}
const trial=()=>data.stability.omissions[(decisionYear-1992)*24+dropIndex];
const longSchedules=()=>data.stability.schedules.filter(r=>r.first===1982);
const scheduleTest=()=>longSchedules().find(r=>r.anchor===checkAnchor&&r.width===checkWidth);
function stabilityStatus(){
  if(checkMode==='drop')return 'Decision '+decisionYear+', omitting '+trial().omitted+', gap '+signedGap(trial().gap)+' pp';
  if(checkMode==='windows')return lockNames[checkAnchor-1]+', '+checkWidth+' months, seven-rule gap '+signedGap(scheduleTest().gap)+' pp';
  return 'Eight candidate sets over two histories';
}
function optionList(values,active,label=String){
  return values.map(x=>`<option value="${x}" ${x===active?'selected':''}>${label(x)}</option>`).join('');
}
function stabilityChange(id,value){
  const n=Number(value);
  if(id==='st-year')decisionYear=n;
  else if(id==='st-anchor')checkAnchor=n;
  else if(id==='st-width')checkWidth=n;
  else return;
  render();document.querySelector('#'+id).focus({preventScroll:true});
}
function stabilityClick(b){
  if(b.dataset.test){checkMode=b.dataset.test;}
  else if(b.dataset.drop!==undefined){dropIndex=Number(b.dataset.drop);}
  else if(b.dataset.example){decisionYear=2000;dropIndex=0;}
  else return false;
  const target=b.dataset.test?'[data-test="'+checkMode+'"]':b.dataset.example?'[data-example]':'[data-drop="'+dropIndex+'"]';
  render();document.querySelector(target).focus({preventScroll:true});return true;
}
function singleScore(){
  const set=data.stability.omissions.filter(r=>r.year===decisionYear);
  const t=trial();
  const original=data.study_decisions.find(r=>r.series==='Total'&&r.start===1992&&r.case==='seven'&&r.year===decisionYear);
  const controls=[0,12].map(offset=>`<h3>${decisionYear-2+offset/12}</h3><div class="drop-months">${set.slice(offset,offset+12).map((r,j)=>
    `<button data-drop="${offset+j}" class="${r.gap>0?'reverse':r.changed_original||r.changed_refreshed?'moved':''}"
      aria-label="Omit ${r.omitted}, gap ${signedGap(r.gap)} pp" aria-pressed="${offset+j===dropIndex}">${lockNames[j]}${r.gap>0?' +':''}</button>`).join('')}</div>`).join('');
  const pair=r=>studyNames[r.original]+' → '+studyNames[r.refreshed];
  const scores=data.stability.trace.map(r=>[studyNames[r.rule],...[r.original24,r.refreshed24,r.original23,r.refreshed23,r.forward2000].map(x=>num(x,5))]);
  return `<div class="tag">1992–2003 · Seven rules · 144 forward forecasts</div>
    <h2>Remove one validation score</h2>
    <p>Choose a January decision, then remove one month from both rankings for that decision. All fitted models, the other eleven decisions and all 144 outcomes stay fixed. The gap is refreshed minus original mean absolute error (MAE). Negative values favor refreshing.</p>
    <div class="grid"><div class="card">
      <div class="line"><label>Decision year<select id="st-year">${optionList(Array.from({length:12},(_,i)=>i+1992),decisionYear)}</select></label>
      <button data-example="1">Reset to January 2000</button></div>
      ${controls}<p class="small">A plus sign marks a reversal of the 12-year result. Teal marks a change of model that left the sign of the gap unchanged.</p>
    </div><div class="dark">
      <div class="tag">Without ${title(t.omitted)} in validation</div>
      <div class="medium">${signedGap(t.gap)} pp</div>
      <div>12-year MAE gap · ${t.gap>0?'direction reversed':'same direction'}</div>
      <hr><div><small>All 24 scores · original → refreshed</small><br><b>${pair(original)}</b></div>
      <div><small>After omission · original → refreshed</small><br><b>${pair(t)}</b></div>
      <div class="line"><small>Original MAE</small>${num(t.original_mae,5)}</div>
      <div class="line"><small>Refreshed MAE</small>${num(t.refreshed_mae,5)}</div>
    </div></div>
    <div class="callout">The planned comparison gave a gap of −0.00749 percentage points (pp). Of 288 omissions, 79 changed at least one choice. In 13 cases both selectors made the same switch, leaving the gap unchanged. Of the 66 gaps that changed, eight reversed sign. Seven reversals involved 2000 and one involved 2003.</div>
    <h2>Why January 1998 mattered in 2000</h2>
    <p>With training from 1983, the refreshed January 2000 ranking favored AR(1). Its absolute error in January 1998 was 0.17966 points lower than that of the 12-month mean. Across all 24 validation months, its total advantage was only 0.04914 points. Dropping that first score put the mean ahead. In the separate replay with training from 1973, the refreshed selector chose Huber in 2000.</p>
    ${table('January 2000 validation and forward MAE',['Rule','Original 24','Refreshed 24','Original 23','Refreshed 23','Forward 2000'],scores)}
    <p>Omitting January 1998 only from the January 2000 ranking gives +0.00175 pp. The same month also appears in the 1999 ranking. Omitting it from both gives −0.00273 pp. Shortening every January window to 23 months gives +0.00688 pp. Excluding 2000 from scoring leaves 132 targets and gives +0.00191 pp.</p>`;
}
function poolTest(){
  const pools=data.stability.pools;
  const median=pools.find(r=>r.first===1982&&r.added==='median12');
  const huber=data.stability.benchmarks.find(r=>r.first===1982).huber;
  const rows=pools.filter(r=>r.first===1992).map(r=>{
    const other=pools.find(t=>t.first===1982&&t.added===r.added);
    return [r.added==='none'?'Core only':r.added.split('+').map(k=>studyNames[k]).join(' + '),
      r.switches+'/12',signedGap(r.gap),other.switches+'/43',signedGap(other.gap)];
  });
  return `<div class="tag">January decisions · 24 months</div><h2>Which rules can compete?</h2>
    <p>The four core rules are persistence, the two-month mean, AR(1) and Ridge. Each row changes which rules can compete. The counts show how often the two procedures selected different rules. Each gap is refreshed minus original mean absolute error (MAE) in percentage points. Negative gaps favor refreshing.</p>
    ${table('Candidate sets',['Added to core','1992–2003','Gap','1982–2024','Gap'],rows)}
    <p>Adding only the 12-month median to the core produced a near tie with fixed Huber regression over 1982–2024. Refreshed MAE was ${num(median.refreshed_mae,8)} against Huber’s ${num(huber,8)}, a difference of ${signedGap(median.refreshed_mae-huber,8)} pp. The extra digits show the direction of this small difference. Huber was chosen as a benchmark in hindsight.</p>
    <p>Over 43 years the gap was negative in all six sets containing a 12-month summary. Adding only the median gave a positive gap in 1992–2003. The two histories overlap.</p>
    <div class="callout">In 1991 both procedures chose AR(1) from the four core rules. With seven rules, the original selector chose the 12-month mean. The refreshed selector kept AR(1).</div>`;
}
function windowTest(){
  const selected=scheduleTest(),fixed=data.stability.benchmarks.find(r=>r.first===1982);
  const widths=Array.from({length:25},(_,i)=>i+12);
  const jan=longSchedules().filter(r=>r.anchor===checkAnchor);
  const counts=['original4','refreshed4','original7','refreshed7'].map((k,i)=>{
    const best=jan.reduce((a,b)=>a[k]<b[k]?a:b);
    return [['Original · 4','Refreshed · 4','Original · 7','Refreshed · 7'][i],num(selected[k],5),signedGap(selected[k]-fixed.huber),
       best.width+' months',num(best[k],5),jan.filter(r=>r[k]<fixed.huber).length+' / 25'];
  });
  return `<div class="tag">1982–2024 · Continuous training from 1973</div>
    <h2>Does selection beat a fixed rule?</h2>
    <div class="picker"><label>Annual decision month<select id="st-anchor">${optionList(lockNames.map((_,i)=>i+1),checkAnchor,k=>lockNames[k-1])}</select></label>
      <label>Validation length in months<select id="st-width">${optionList(widths,checkWidth)}</select></label></div>
    <div class="facts">${[4,7].map(n=>`<div class="card"><h3>${n} rules · MAE gap</h3><div class="medium">${signedGap(selected['gap'+n])}</div><small>${selected['differ'+n]} / ${selected.locks} different choices</small></div>`).join('')}
      <div class="card"><h3>Fixed Huber MAE</h3><div class="medium">${num(fixed.huber,5)}</div><small>Expanding median MAE · ${num(fixed.expanding_median,5)}</small></div></div>
    <p>The first two cards show refreshed minus original mean absolute error (MAE). Negative gaps favor refreshing. The table compares each procedure with Huber, refitted monthly and chosen as a benchmark in hindsight. For ${lockNames[checkAnchor-1]} decisions, each row shows the best validation length in hindsight and how many of the 25 lengths beat Huber.</p>
    ${table('Fixed Huber benchmark',['Policy · rules','MAE at '+checkWidth,'Minus Huber','Best width','Best MAE','Wins vs Huber'],counts)}
    <p class="small">Every schedule scores all 516 months. Non-January schedules include partial years at each end. Each decision month has 25 overlapping validation windows. The expanding median uses all available first estimates starting with training month three.</p>
    <h2>What happens across all 300 schedules?</h2>
    <div class="outcome-strip" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
    <p>With seven rules, refreshing raised MAE in <b>74</b> schedules. Of the 226 schedules where refreshing helped, the refreshed selector still lost to both fixed benchmarks in <b>176</b>, beat the expanding median alone in <b>34</b> and beat both in <b>16</b>.</p>
    <p>Switching between four and seven rules reversed the sign of the gap in 131 schedules. These counts describe one shared set of outcomes.</p>`;
}
function stabilityPanel(){
  return `<div class="study"><div class="tag spacer">Exploratory · US industrial production · percentage points</div>
    <h1>How stable is the model choice?</h1>
    <div class="choices stability-nav">${Object.entries(stabilityModes).map(([k,n])=>`<button data-test="${k}" aria-pressed="${checkMode===k}">${n}</button>`).join('')}</div>
    ${({drop:singleScore,pools:poolTest,windows:windowTest})[checkMode]()}
    <button class="primary spacer" id="download">Save evidence JSON</button></div>`;
}
