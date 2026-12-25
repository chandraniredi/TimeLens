// Exploratory comparisons hold the seven candidates fixed.
let spanMonths=24, lockMonth=1;
const lockNames='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
const signedGap=(n,dp=5)=>(n>0?'+':'')+num(n,dp);
const panelCache=new Map();
function diagnosticTables(s){
  const key=s.series+s.start;
  if(panelCache.has(key))return panelCache.get(key);
  const rows=name=>data.diagnostics[name].filter(r=>r.series===s.series&&r.start===s.start);
  const policy={original:'Original',training:'Training only',inputs:'Validation inputs only',
    joint:'Both',label:'Inputs at label release',training_label:'Training + inputs at label release',
    monthly:'Update at each fit'};
  const labels={...studyNames,original:'Original selector',refreshed:'Refreshed selector',
    equal_mean:'Mean of seven',cross_median:'Median of seven',expanding_mean:'Expanding mean'};
  const dp=s.unit==='pp'?5:3, fmt=v=>num(v,dp);
  const policies=rows('mechanisms').map(r=>[policy[r.policy],r.switches+'/12',fmt(r.mae),
    signedGap(r.gap,dp),[r.wins,r.losses,r.ties].join(' / ')]);
  const scores=rows('benchmarks').map(r=>[labels[r.method],fmt(r.mae),fmt(r.median),fmt(r.worst),
    signedGap(r.minus_refreshed,dp)]);
  const markup=`<h2>Which updates changed the winner?</h2>
    <div class="tag">Exploratory · seven candidates · ${seriesName(s)} · ${s.unit}</div>
    <p class="spacer">Both tables use the selected series with seven candidates and 24 months of validation, regardless of the procedure selected above. Each row compares one update policy with original validation. The final column counts months with lower, higher or equal absolute error.</p>
    ${table('Timing comparisons',['Update','Changed choices','MAE','Gap','Better / worse / tied'],policies)}
    <p class="small">Training updates change the predictors used to fit the model. Validation updates change the inputs for the forecast being scored. The label release is the day the target first appeared. Only “Update at each fit” also rebuilds training rows each month during deployment.</p>
    <h2>What if we skipped selection?</h2>
    <p>Compare both selectors with fixed forecasts. The median of seven combines the seven predictions for one month. The 12-month median uses twelve past observations.</p>
    ${table('Fixed forecasts and selectors',['Method','MAE','Median error¹','Worst error¹','MAE vs refreshed'],scores)}
    <p class="small">¹ Absolute errors. The expanding mean uses all earlier first estimates from the same training period. Negative differences favor the method in that row. These comparisons reuse the observed outcomes.</p>`;
  panelCache.set(key,markup);
  return markup;
}
const scheduleRow=()=>data.diagnostics.calendar.find(r=>r.window===spanMonths && r.anchor===lockMonth);
const scheduleLabel=r=>lockNames[r.anchor-1]+' · '+r.window+' months';
function scheduleStatus(){
  const r=scheduleRow();
  return scheduleLabel(r)+', MAE difference '+signedGap(r.gap)+' percentage points, '+r.disagree+' of '+r.locks+' decisions differ.';
}
function pickSlot(w,a){
  spanMonths=Math.max(12,Math.min(36,w));
  lockMonth=Math.max(1,Math.min(12,a));
  render();
  document.querySelector('.matrix [aria-pressed="true"]').focus({preventScroll:true});
}
document.getElementById('view').addEventListener('keydown',event=>{
  const delta={ArrowUp:[-1,0],ArrowDown:[1,0],ArrowLeft:[0,-1],ArrowRight:[0,1]}[event.key];
  if(!delta||!event.target.dataset.slot)return;
  event.preventDefault();
  pickSlot(spanMonths+delta[0],lockMonth+delta[1]);
  document.querySelector('.matrix [aria-pressed="true"]').scrollIntoView({block:'nearest',inline:'nearest'});
});
let matrixRows;
function sensitivityPanel(){
  const {calendar,local,observations}=data.diagnostics;
  const selected=scheduleRow();
  if(!matrixRows){
    matrixRows=calendar.map(r=>{
      const label=scheduleLabel(r)+' · '+signedGap(r.gap)+' pp';
      const tone=r.gap<0?'lower':r.gap>0?'higher':'tie';
      const strong=Math.abs(r.gap)>=0.01?' strong':'';
      return {label,tone:tone+strong,sign:r.gap<0?'−':r.gap>0?'+':'=',r};
    });
  }
  const keys=matrixRows.map(({label,tone,sign,r})=>{
    const planned=r.window===24&&r.anchor===1;
    const active=selected===r;
    const hint=label+(planned?' · planned':'');
    return (r.anchor===1?'<b>'+r.window+'</b>':'')+
      `<button data-slot="${r.window}-${r.anchor}" class="${tone}${planned?' planned':''}" title="${hint}"
       aria-label="${hint}" aria-pressed="${active}" tabindex="${active?0:-1}">${sign}</button>`;
  }).join('');
  const nBetter=calendar.filter(r=>r.gap<0).length, nWorse=calendar.filter(r=>r.gap>0).length;
  const flags=observations.filter(r=>r.rerun_sign_change);
  const localFlags=local.filter(r=>r.sign_change);
  const summary=observations.filter(r=>r.flagged_local||r.rerun_sign_change).map(r=>
    [r.observation, r.flagged_local?'Yes':'No',signedGap(r.fixed_deployment_gap_pp,6),
      signedGap(r.rerun_gap_pp,6),r.rerun_sign_change?'Yes':'No']);
  const r=selected;
  return `<div class="sensitivity">
    <div class="tag spacer">Exploratory · total US industrial production · 1992–2003</div>
    <h1>Does the calendar change the answer?</h1>
    <p class="sub">All 300 schedules use the same seven models and 144 targets. Refreshing reduced mean absolute error (MAE) in <b class="known">${nBetter} schedules</b>, raised it in <b class="later">${nWorse}</b> and tied in ${calendar.length-nBetter-nWorse}. The counts measure sensitivity to the calendar. The schedules share outcomes.</p>
    <div class="grid sensitivity-grid">
      <div class="card map-card">
        <div class="line"><h3>Annual decision month</h3><small>Rows show validation months</small></div>
        <div class="line legend"><span class="known">− Refresh helped</span><span class="later">+ Refresh hurt</span><span>= Tied</span></div>
        <div class="mobile-result">${scheduleLabel(r)} &nbsp; · &nbsp; ${signedGap(r.gap)} pp</div>
        <div class="matrix" role="group" aria-label="Error differences. Choose a cell with arrow keys or click."><span></span>${lockNames.map(m=>'<b>'+m+'</b>').join('')}${keys}</div>
        <p class="small">Darker cells mark an absolute gap of at least 0.01 percentage points. The dotted border marks the planned January decision with 24 validation months.</p>
      </div>
      <aside class="dark">
        <div class="line"><div class="tag">${scheduleLabel(r)}</div><button class="warm" id="reset-schedule">Reset</button></div>
        <div><small>Refreshed minus original MAE</small><div class="medium">${signedGap(r.gap)} pp</div></div>
        <div class="line"><span>Original MAE</span><b>${num(r.original_mae,5)}</b></div>
        <div class="line"><span>Refreshed MAE</span><b>${num(r.refreshed_mae,5)}</b></div>
        <hr>
        <div class="line"><span>Different decisions</span><b>${r.disagree} / ${r.locks}</b></div>
        <div class="line"><span>Months affected</span><b>${r.affected} / 144</b></div>
        <p class="small">${r.anchor===1?'January gives twelve full years.':'Other decision months split the first and last years. Thirteen decisions cover the same 144 months.'} Errors are in percentage points of monthly growth.</p>
        <p class="small">Choose any cell or use the arrow keys. Try January with 23 and 24 months of validation.</p>
      </aside>
    </div>
    <h2>What can one revision change?</h2>
    <p>This separate test always uses January decisions and 24 months of validation. Replacing a third estimate with its second estimate for one validation forecast reversed the sign of the overall gap in ${localFlags.length} of ${local.length} trials. Replacing it everywhere it was used reversed the result for ${flags.length} of ${observations.length} distinct months.</p>
    <div class="callout">All ${flags.length} full reversals changed the refreshed choice for 2000 from AR(1) to the 12-month mean. Only ${flags.filter(r=>r.flagged_local).length} of those months also triggered a single-use reversal.</div>
    <details><summary>Inspect every month flagged by either test</summary>
    ${table('Revisions reversing the result',['Input month','Single-use reversal','Fixed forecasts','Full replay','Full reversal'],summary)}
    <p class="small">Both numerical columns show the MAE gap in percentage points after withholding one revision wherever it entered validation. The first keeps each model’s deployed forecasts fixed. The second also recomputes those forecasts. Each row starts from the original archive.</p></details>
    <div class="choices"><button class="primary" id="download">Save evidence JSON</button></div></div>`;
}
