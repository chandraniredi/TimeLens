'use strict';
const $ = id => document.getElementById(id);
const data = JSON.parse($('data').textContent);
const names = {ridge2:'Ridge',ols2:'OLS',ar1:'AR(1)',persistence:'Persistence',mean2:'2-month mean'};
const title = m => new Date(m+'-01T12:00Z').toLocaleDateString('en-US',{month:'short',year:'numeric',timeZone:'UTC'});
const when = v => new Date(v.slice(0,10)+'T12:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
const num = (n,dp=1) => Number(n).toLocaleString('en-US',{maximumFractionDigits:dp}).replace('-', '−');
const change = n => (n>0 ? '+' : '')+num(n);
const table = (label,head,rows) => `<div class="table" tabindex="0" role="region" aria-label="${label}">
<table><thead><tr>${head.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>
`<tr class="${r.active?'active':''}"><th scope="row">${r[0]}</th>${r.slice(1).map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const src = r => `<a href="${r.source}" target="_blank" rel="noopener">BLS · p. ${r.source.split('page=')[1]}</a>`;
const byMonth = new Map();
for (const r of data.ledger) {
  if (!byMonth.has(r.month)) byMonth.set(r.month,[]);
  byMonth.get(r.month).push(r);
}
const months = Array.from(byMonth.keys()).sort();
const dates = data.forecasts.map(r=>r.month);
const tabs = Array.from(document.querySelectorAll('[data-view]'));
const params = new URLSearchParams(location.hash.slice(1));
let index=0, model='ridge2', view='transfer', revealed=false, target='first', without=false;
function warn(s){$('warning').hidden=false; $('warning').textContent=s;}
if(params.has('month') && dates.includes(params.get('month'))) index=dates.indexOf(params.get('month'));
else if(params.has('month')) warn('Unknown month. Showing January 2013.');
if(Object.prototype.hasOwnProperty.call(names,params.get('model'))) model=params.get('model');
else if(params.has('model')) warn('Unknown model. Showing Ridge.');
if(tabs.some(b=>b.dataset.view===params.get('view'))) view=params.get('view');
else if(params.has('view')) warn('Unknown view. Showing model selection.');
if(view==='stability'){readStability(params);}
else if(view==='long'){
 if(params.get('pool')==='4')longPool=4;
 if(params.get('mode')==='restart')longMode='restart';
 const y=Number(params.get('year'));
 if(longRows().some(r=>r.year===y))longYear=y;
}else if(view==='sensitivity'){
 const w=Number(params.get('window')),a=Number(params.get('anchor'));
 if(data.diagnostics.calendar.some(r=>r.window===w && r.anchor===a)){spanMonths=w;lockMonth=a;}
 else if(params.has('window')||params.has('anchor'))warn('Unknown schedule. Showing January with 24 months.');
}else if(view==='transfer'){
 const requested=Number(params.get('sample'));
 if(Number.isInteger(requested) && requested>=0 && requested<studyRows().samples.length)studyPanel=requested;
 if(studyRows().options.some(r=>r.case===params.get('case')))studyCase=params.get('case');
 const years=studyRows().years.map(r=>r.year);
 studyYear=years.includes(Number(params.get('year')))?Number(params.get('year')):years[8];
}else if(!params.has('view') && (params.has('month')||params.has('model')))view='time';
$('date').innerHTML=dates.map(d=>`<option value="${d}">${title(d)}</option>`).join('');
document.querySelector('.track span').innerHTML='<span>Jan 2013</span><span>Dec 2024</span>';
function select(i){index=i;revealed=false;target='first';render();}
$('timeline').oninput=e=>select(Number(e.target.value));
$('date').onchange=e=>select(dates.indexOf(e.target.value));
$('model').onchange=e=>{model=e.target.value;select(index);};
for(const b of tabs) b.onclick=()=>{view=b.dataset.view;render();};

function graph(items, description){
  const w=window.innerWidth < 540 ? 340 : 630, h=260, left=w===340?66:78, right=w-26;
  const v=items.flatMap(r=>r.extra===undefined?[r.y]:[r.y,r.extra]);
  const lo=Math.min(...v),hi=Math.max(...v),pad=Math.max(1,(hi-lo)*.18);
  const x=t=>left+(right-left)*(t-items[0].t)/(items[items.length-1].t-items[0].t);
  const y=n=>18+(hi+pad-n)/(hi-lo+2*pad)*(h-60);
  let out=`<svg class="chart" role="img" aria-label="${description}" viewBox="0 0 ${w} ${h}">`;
  for(let i=0;i<5;i++){
    const n=lo-pad+(hi-lo+2*pad)*i/4;
    out+=`<path d="M${left} ${y(n)}H${right}" stroke="#d8e1df"/><text x="${left-10}" y="${y(n)+4}" text-anchor="end">${num(n,hi-lo<7?1:0)}</text>`;
  }
  for(let i=0;i<items.length;i++){
    const a=items[i],prev=items[i-1],cx=x(a.t),cy=y(a.y);
    if(prev)out+=`<path d="M${x(prev.t)} ${y(prev.y)}L${cx} ${cy}" stroke="${a.pred?'#12666d':a.later?'#aa5625':'#50777b'}" stroke-width="2.5" ${a.pred?'stroke-dasharray="5 4"':''}/>`;
    if(a.extra!==undefined)out+=`<path d="M${cx} ${cy}V${y(a.extra)}" stroke="#b65b26" stroke-dasharray="3 3" stroke-width="2"/><rect x="${cx-6}" y="${y(a.extra)-6}" width="12" height="12" fill="#b65b26"><title>Scoring value ${num(a.extra)}</title></rect>`;
    out+=`<circle cx="${cx}" cy="${cy}" r="${a.pred||a.later?5.5:4}" fill="${a.pred?'white':a.later?'#a24c1e':'#12666d'}" stroke="${a.pred?'#12666d':'white'}" stroke-width="2"><title>${a.label} · ${num(a.y)}</title></circle>`;
    if(items.length===3||i===0||i===items.length-1||i===Math.floor(items.length/2)||(w>400&&i%3===0))
      out+=`<text x="${cx}" y="${h-14}" text-anchor="${i===items.length-1?'end':i===0?'start':'middle'}">${a.label}</text>`;
  }
  return out+'</svg>';
}
function timePanel(f,e,records){
  const j=months.indexOf(f.month);
  const history=months.slice(j-12,j).map(m=>byMonth.get(m)[0]);
  const chart=history.map(a=>({t:Date.parse(a.month+'-01'),label:title(a.month),y:a.value_k}));
  chart.push({t:Date.parse(f.month+'-01'),label:title(f.month),y:f[model],pred:true,
    extra:revealed ? e[target+'_k'] : undefined});
  const record=records[target==='first'?0:2];
  const lag1=byMonth.get(months[j-1])[0],lag2=byMonth.get(months[j-2])[1];
  const outcome=revealed?`<div class="choices">
    <button data-score="first" aria-pressed="${target==='first'}">First estimate</button>
    <button data-score="third" aria-pressed="${target==='third'}">Third estimate</button></div>
    <div class="line"><strong class="later">Scoring value &nbsp; ${change(record.value_k)}</strong><strong>Absolute error &nbsp; ${num(e[target+'_'+model+'_k'])}</strong></div>
    <p class="small">Available by ${when(record.available_by_et)} · ${src(record)}. Switching the score leaves the prediction fixed.</p>`:'';
  return `<h1>What could a forecaster have known?</h1>
  <p class="sub">Replay a monthly US jobs forecast, then see how a revision changes its score. All values are in thousands of jobs.</p>
  <div class="grid"><div class="card">
  <div class="line"><h3>Payroll change</h3><small>First estimates &nbsp; · &nbsp; ○ Forecast ${revealed?' &nbsp; <span class="later">■ Score</span>':''}</small></div>
  ${graph(chart,'Twelve prior first estimates and the current forecast. Values follow in the table.')}
  ${outcome}
  <details><summary>Prior 12 months of first estimates</summary>${table('Prior estimates',['Month','Change','Report'],history.map(a=>[title(a.month),change(a.value_k),src(a)]))}</details>
  </div>
  <aside class="dark"><div><div class="tag">${names[model]} · ${title(f.month)}</div>
  <div class="big">${change(f[model])}</div><p>Predicted change in thousands of jobs</p></div><hr>
  <div><small>Information cutoff</small><div>${when(f.cutoff_et)} · 9:00 am ET</div></div>
  <div>${[lag1,lag2].map((r,i)=>`<div class="line"><span>${title(r.month)} · ${i?'second':'first'}</span><b>${change(r.value_k)}</b></div>`).join('')}</div>
  <p class="small">${model==='persistence'||model==='ar1'?'Uses the first lag.':'Uses both lags.'} ${src(lag1)}</p>
  <button id="reveal" class="primary warm">${revealed?'Hide outcome':'Reveal outcome'}</button></aside></div>
  <p class="spacer small">The line shows the first estimate for each prior month. The panel lists the latest estimates available for the two most recent months. All forecasts are historical reconstructions.</p>`;
}
function revisions(f,e,records){
  const label=['First','Second','Third'];
  const points=records.map((r,i)=>({t:Date.parse(r.available_by_et),label:when(r.available_by_et).split(',')[0],y:r.value_k,later:i>0}));
  return `<h1>One month, three estimates</h1>
  <p class="sub">Follow the estimates for ${title(f.month)} after the ${when(f.cutoff_et)} forecast. Each point measures the same month. The third estimate can still change in later benchmarks.</p>
  <div class="grid"><div class="card"><h3>Payroll change by release date · thousands of jobs</h3>
  ${graph(points,'Three estimates spaced by available date. See the release table.')}
  <p class="small">The horizontal axis uses elapsed time. The vertical axis adapts to the selected month.</p></div>
  <aside class="dark"><div class="tag">Third minus first</div><div class="medium">${change(records[2].value_k-records[0].value_k)}</div>
  <p>Revision in thousands of jobs</p><hr><div class="line"><span>${names[model]} forecast</span><strong>${change(f[model])}</strong></div>
  <p>The prediction stays fixed. The absolute error below uses a different version of the target each time.</p></aside></div>
  ${table('Release history',['Release','Available by · ET','Estimate','Abs. error','Source'],records.map((r,i)=>[label[i],when(r.available_by_et),change(r.value_k),num(Math.abs(f[model]-r.value_k)),src(r)]))}
  <p class="small">Revisions apply to this target independently of the model. Dates follow the publication calendar except for the May 2020 correction, which uses the study’s documented availability cutoff.</p>`;
}
function modelSummary(){
 const cohort=without?'without_2020':'all';
 const rows=data.metrics.filter(r=>r.cohort===cohort).map(r=>{
   const c=data.contrasts.find(c=>c.cohort===cohort && c.model===r.model);
   const row=[names[r.model],num(r.first_mae_k),num(r.third_mae_k),c?num(c.abs_shift_k):'—'];
   row.active=r.model===model;return row;
 });
 return `<h2>How did each model do?</h2><p>The two MAE columns score the same forecasts against the first and third payroll estimates. Lower mean absolute error (MAE) is better. The final column shows the average absolute change in the forecast when only the inputs are revised. All values are in thousands of jobs.</p>
 ${cohortControl()}${table('Model comparison',['Model','First MAE','Third MAE','Mean absolute shift'],rows)}
 <p class="small">The paired test covers Ridge and OLS. Omitting 2020 removes those months from scoring. Later fits still include those observations.</p>`;
}
function cohortControl(){return `<div class="choices"><button data-omit="no" aria-pressed="${!without}">All 144 months</button><button data-omit="yes" aria-pressed="${without}">Without 2020 · 132</button></div>`;}
function lab(f){
 const p=data.paired.find(r=>r.month===f.month && r.model===model);
 const intro=`<h1>Which revision moved the prediction?</h1>
 <p class="sub">The historical ${names[model]} forecast for ${title(f.month)} was <strong>${change(f[model])}</strong> thousand jobs. The paired test measures how later revisions affect the forecast and its error.</p>`;
 if(!p)return intro+`<p class="callout">Ridge and ordinary least squares (OLS) use the same two predictors. Select either model to compare the effects of revisions to its training data and inputs.</p>`+modelSummary();
 const cell=k=>`<strong>${change(p['pred_'+k+'_k'])}</strong> / ${num(p['loss_'+k+'_k'])}`;
 const agg=data.contrasts.find(r=>r.model===model&&r.cohort===(without?'without_2020':'all'));
 return intro+`<h3>Forecast and absolute error against the first estimate · thousands of jobs</h3>
 ${table('Paired comparison',['Training predictors','Original inputs','Third-estimate inputs'],[['Original',cell('B'),cell('D')],['Third estimates',cell('E'),cell('C')]])}
 <p>Each cell shows the forecast followed by its absolute error. Only the upper left uses the original information throughout. All four use the same ${f.n_train} training labels and scaling. Each row shares one fit.</p>
 <h2>Break down the difference</h2>
 ${table('Changes compared with original',['Change','Forecast change','Change in absolute error'],['training','input','interaction','total'].map((k,i)=>[['Training only','Input only','Interaction','Both together'][i],change(p['pred_'+k+'_k']),change(p['loss_'+k+'_k'])]))}
 <p class="small">A positive error change means worse accuracy. Interaction is the remainder after subtracting both individual changes from the total. Absolute loss alone can introduce an interaction.</p>
 <details><summary>Inspect fitted slopes and contributions</summary>
 ${table('Contributions',['Lag','Original','Third','Slope','Input effect'],[1,2].map(i=>[i,num(f['lag'+i+'_k']),num(p['revised_lag'+i+'_k']),num(p['original_beta'+i],5),change(p['lag'+i+'_effect_k'])]))}
 <p>Each input effect equals its original slope times the change in that lag. The effects sum to the fixed-fit prediction shift before rounding.</p></details>
 ${modelSummary()}<div class="callout">For ${names[model]}, revising both training predictors and forecast inputs changed MAE by <b>${change(agg.loss_total_k)}</b> thousand jobs over ${agg.n} months. The retrospective forecast improved in ${agg.lower} months and worsened in ${agg.higher}.</div>`;
}

function evidence(f){
 const y=f.month.slice(0,4), a=data.annual.find(r=>String(r.year)===y);
 const policy=data.policy[0], omit=data.omissions.find(r=>String(r.omit)==='2020');
 const delta=data.contrasts.find(r=>r.model==='ridge2'&&r.cohort==='all').loss_total_k;
 const inf=data.influence[index];
 const annual=data.annual.map(r=>{
   const row=[r.year,names[r.original_choice],names[r.refreshed_choice],change(r.gap_k),change(r.ridge_delta_k)];
   row.active=String(r.year)===y;return row;
 });
 return `<h1>Did revisions change the choice?</h1>
 <p class="sub">For US payrolls in 2013–2024, each January decision ranked four models on the previous 24 months of absolute errors. One ranking used the original inputs and the other used revisions available by January. Both procedures then used the same historical inputs to forecast the next 12 months.</p>
 <div class="facts">
 <div class="card"><div class="tag">Choices changed</div><div class="medium">${policy.switches} / ${policy.n_years}</div><p>Annual decisions</p></div>
 <div class="card"><div class="tag">Forward MAE gap</div><div class="medium">${change(policy.gap_k)}</div><p>All 144 months</p></div>
 <div class="card"><div class="tag">Forward MAE gap</div><div class="medium">${change(omit.gap_k)}</div><p>2020 omitted from scoring</p></div></div>
 <p>The gap is refreshed minus original mean absolute error (MAE), in thousands of jobs. A positive gap indicates higher error after refreshing. The 12 annual decisions use overlapping validation periods.</p>
 <div class="callout">Omitting 2020 reverses the sign of the selection gap. In the separate test of revised training predictors and forecast inputs, the change in Ridge MAE goes from ${change(delta)} to ${change(omit.ridge_delta_k)} thousand jobs when 2020 is omitted. <button id="shock">Inspect May 2020</button></div>
 <h2>Annual results</h2>
 ${table('Annual model choices',['Year','Original choice','Refreshed choice','Forward gap','Ridge MAE change'],annual)}
 <p class="small">The final column shows the change in Ridge MAE when both training predictors and forecast inputs are revised. The selection gap is zero whenever both procedures choose the same model.</p>
 <h2>Inside the January ${y} decision</h2>
 <p>Smallest validation MAE wins. The original policy chose ${names[a.original_choice]}. The refreshed policy chose ${names[a.refreshed_choice]}. OLS is a separate benchmark.</p>
 ${table('Validation MAE',['Candidate','Original','Refreshed'],data.decisions.filter(r=>String(r.year)===y).map(r=>[names[r.model],num(r.original_mae_k,3),num(r.refreshed_mae_k,3)]))}
 <h2 id="diagnosis">Ridge under stress · ${title(f.month)}</h2>
 <p>This exploratory check isolates the newest training example. With scaling and penalty fixed, the forecast without that example’s loss term was ${change(inf.prior_fit_k)}. Adding it changed the prediction by ${change(inf.latest_update_k)}, giving ${change(inf.ridge_k)} thousand jobs.</p>
 <p class="spacer">With only this month removed from scoring, the 143-month selection gap is ${change(inf.gap_without_month_k)} and the paired Ridge change is ${change(inf.ridge_delta_without_month_k)}. This diagnostic leaves every fit in the main comparison unchanged.</p>
 <h2>How to check this case</h2>
 <p>The payroll forecast uses the information available by ${when(f.cutoff_et)}. Explore its input reports under Time machine and target reports under Revisions. The JSON download includes source records, forecasts, model choices and scores.</p>
 <details><summary>Eligible record fingerprint</summary><code>${f.eligible_sha256}</code></details>
 <div class="choices"><button class="primary" id="download">Save evidence JSON</button></div>
 <p class="small">All 144 planned months were scored. Scoring persistence and the two-month mean against the third estimate instead of the first reversed the winner in ${policy.reversals} months. The rules tied on at least one estimate in ${policy.ties} months. The forecasts stayed fixed. These descriptive results are specific to one US series.</p>`;
}
function render(){
 const f=data.forecasts[index],e=data.errors[index],records=byMonth.get(f.month);
 $('timeline').value=index;
 $('timeline').setAttribute('aria-valuetext',title(f.month));
 $('model').value=model;
 $('date').value=f.month;
 tabs.forEach(b=>b.setAttribute('aria-pressed',String(view===b.dataset.view)));
 const url=new URLSearchParams(view==='stability'?stabilityUrl():view==='long'?{view,year:longYear,pool:longPool,mode:longMode}:
   view==='sensitivity'?{view,window:spanMonths,anchor:lockMonth}:
   view==='transfer'?{view,sample:studyPanel,case:studyCase,year:studyYear}:{view,month:f.month,model});
 try{history.replaceState(null,'','#'+url);}catch{ /* Some local file viewers block history changes. */ }
 $('monthly').hidden=['transfer','sensitivity','long','stability'].includes(view);
 const renderer={time:timePanel,revisions,lab,evidence,transfer:transferPanel,sensitivity:sensitivityPanel,long:historyPanel,stability:stabilityPanel}[view];
 $('view').innerHTML=renderer(f,e,records);
 const note=f.month==='2020-05'||f.month==='2020-04'||(view==='revisions'&&['2020-02','2020-03'].includes(f.month));
 if(note && !$('monthly').hidden)$('view').insertAdjacentHTML('beforeend','<div class="callout">BLS corrected its May 8, 2020 report on May 11. The study treats the corrected figures as available on May 12 and sets the May forecast cutoff at 9 am ET that day. <a target="_blank" rel="noopener" href="https://www.bls.gov/news.release/archives/empsit_05082020.pdf#page=1">Correction note</a></div>');
 $('status').textContent=view==='stability'?stabilityStatus():view==='long'?longStatus():view==='sensitivity'?scheduleStatus():view==='transfer'?studyStatus():title(f.month)+' · '+names[model]+' · '+view+(view==='time'&&revealed?' · '+target+' estimate, absolute error '+num(e[target+'_'+model+'_k']):'');
}
$('view').onclick=event=>{
 const b=event.target.closest('button');
 if(!b)return;
 if(view==='stability' && stabilityClick(b))return;
 let refocus;
 if(b.dataset.slot){pickSlot(...b.dataset.slot.split('-').map(Number));return;}
 if(b.id==='reset-schedule'){spanMonths=24;lockMonth=1;render();$('reset-schedule').focus({preventScroll:true});return;}
 if(b.dataset.longYearExample){
   longYear=Number(b.dataset.longYearExample);
   render();
   document.querySelector('[data-long-year-example]').focus({preventScroll:true});
   return;
 }
 if(b.dataset.longYear){
   const scroll=$('view').querySelector('.long-scroll').scrollLeft;
   longYear=Number(b.dataset.longYear);
   render();
   $('view').querySelector('.long-scroll').scrollLeft=scroll;
   document.querySelector('[data-long-year="'+longYear+'"]').focus({preventScroll:true});
   return;
 }
 if(b.dataset.longPool){longPool=Number(b.dataset.longPool);refocus='[data-long-pool="'+longPool+'"]';}
 else if(b.dataset.longMode){longMode=b.dataset.longMode;refocus='[data-long-mode="'+longMode+'"]';}
 else if(b.dataset.year){studyYear=Number(b.dataset.year);refocus='[data-year="'+studyYear+'"]';}
 else if(b.id==='reveal'){revealed=!revealed;refocus='#reveal';}
 else if(b.dataset.score){target=b.dataset.score;refocus='[data-score="'+target+'"]';}
 else if(b.dataset.omit){without=b.dataset.omit==='yes';refocus='[data-omit="'+b.dataset.omit+'"]';}
 else if(b.id==='shock'){
   model='ridge2';select(dates.indexOf('2020-05'));$('diagnosis').tabIndex=-1;$('diagnosis').focus();return;
 }else if(b.id==='download'){
   const a=document.createElement('a');
   const url=URL.createObjectURL(new Blob([$('data').textContent],{type:'application/json'}));
   a.href=url;a.download='TimeLens-evidence.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);return;
 }else return;
 render();
 document.querySelector(refocus)?.focus({preventScroll:true});
};
const small=window.matchMedia('(max-width: 539px)');
small.addEventListener('change',render);
$('interactive').hidden=false;
if(data.diagnostics.calendar.length!==300||dates.length!==144||byMonth.size!==252||data.paired.length!==288||
 data.errors.some((r,i)=>r.month!==dates[i])||dates.some(d=>byMonth.get(d)?.length!==3)){
 warn('Incomplete evidence. Run verify.py to regenerate this file.');
}else render();
