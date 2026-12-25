// Annual policy comparisons use a separate year and sample from the payroll tabs.
let studyPanel=0, studyCase='seven', studyYear=2000;
const studyNames={ar1:'AR(1)',ridge2:'Ridge',huber:'Huber',persistence:'Persistence',
  mean2:'2-month mean',mean12:'12-month mean',median12:'12-month median',
  first_mean12:'12-month mean · first',first_median12:'12-month median · first'};
const caseNames={seven:'Seven candidates',four:'Four candidates',bounded:'Seven · bounded',
  average:'Seven · averaged',four_bound:'Four · bounded',four_23:'Four · 23 months',
  add_mean12:'Four + 12-month mean · latest',add_median12:'Four + 12-month median · latest',
  add_first_mean12:'Four + 12-month mean · first',add_first_median12:'Four + 12-month median · first',
  add_huber:'Four + Huber'};
function studyRows(){
  const all=data.study_summary.filter(r=>r.sample==='all');
  const samples=all.filter(r=>r.case==='seven');
  const sample=samples[studyPanel];
  const match=r=>r.series===sample.series && r.start===sample.start;
  const options=all.filter(match);
  const summary=options.find(r=>r.case===studyCase);
  const years=data.study_decisions.filter(r=>match(r)&&r.case===studyCase);
  return {samples,options,summary,years};
}
const seriesName=r=>(r.series==='Total'?'Total industrial production':r.series)+' · '+r.start+'–'+(r.start+11);
function studyStatus(){
  const {summary}=studyRows();
  return seriesName(summary)+' / '+caseNames[studyCase]+' / '+studyYear;
}
function transferPanel(){
  const {samples,options,summary:s,years}=studyRows();
  const point=years.find(r=>r.year===studyYear);
  const pp=s.unit==='pp', dp=pp?5:3;
  const unit=pp?'percentage points':'thousand jobs';
  const fmt=v=>num(v,dp);
  const signed=v=>(v>0?'+':'')+fmt(v);
  const kept=years.filter(r=>r!==point).reduce((sum,r)=>sum+r.gap,0)/11;
  const peak=Math.max(...years.map(r=>Math.abs(r.gap)))||1;
  const bars=years.map(r=>{
    const tone=r.gap<0?'gain':r.gap>0?'loss':'flat';
    const w=Math.min(50,50*Math.abs(r.gap)/peak);
    return `<button class="barrow ${tone}" data-year="${r.year}" aria-pressed="${r===point}" aria-label="${r.year}, gap ${signed(r.gap)} ${unit}">
      <span>${r.year}</span><span class="rail" aria-hidden="true"><i style="width:${w}%;left:${r.gap<0?50-w:50}%"></i></span>
      <span>${signed(r.gap)}</span></button>`;
  }).join('');
  const detail=['original','refreshed'].map(k=>`
    <div><small>${k==='original'?'Original':'Refreshed'} validation</small>
    <div class="line"><strong>${studyNames[point[k]]}</strong><b>${fmt(point[k+'_mae'])} MAE</b></div>
    <p class="small">Led ${studyNames[point[k+'_second']]} by ${fmt(point[k+'_margin'])} in validation.
    Omitting one validation month changed the winner ${point[k+'_changes']} of ${studyCase==='four_23'?23:24} times.</p>
    ${studyCase==='average'?'<p class="small">Votes · '+point[k+'_votes'].split(' ').map(x=>{const [key,n]=x.split('=');return studyNames[key]+' × '+n;}).join(', ')+'</p>':''}</div>`).join('<hr>');
  const choices=options.map(r=>{
     const cells=[caseNames[r.case],r.disagree+'/12',fmt(r.original_mae),fmt(r.refreshed_mae),signed(r.gap)];
     cells.active=r.case===studyCase;return cells;
  });
  return `<div class="study">
    <div class="picker"><label>Series and scoring period<select id="series">${samples.map((v,i)=>`<option value="${i}" ${i===studyPanel?'selected':''}>${seriesName(v)}</option>`).join('')}</select></label>
    <label>Selection procedure<select id="procedure">${options.map(v=>`<option value="${v.case}" ${v.case===studyCase?'selected':''}>${caseNames[v.case]}</option>`).join('')}</select></label></div>
    <div class="tag">${studyPanel===0&&studyCase==='seven'?'Primary comparison':pp?'Secondary comparison':'Development study'} · ${unit}</div>
    <h1>What did a different choice cost?</h1>
    <p class="sub">Each January, two procedures rank models on past forecasts. Original validation uses the inputs available when each forecast was made. Refreshed validation uses revisions available by January. Both procedures then forecast the same 12 months using the same data. A negative difference means refreshing lowered mean absolute error (MAE).</p>
    <div class="facts">${[['Original MAE',fmt(s.original_mae)],['Refreshed MAE',fmt(s.refreshed_mae)],['Difference',signed(s.gap)]].map(([a,b])=>`<div class="card"><h3>${a}</h3><div class="medium">${b}</div><small>${unit}</small></div>`).join('')}</div>
    <div class="grid"><div class="card">
    <div class="line"><h3>Annual error difference</h3><small>Choose a year</small></div>
    <div class="line legend"><span class="known">← Refresh helped</span><span class="later">Refresh hurt →</span></div>
    ${bars}
    <p class="small spacer">Refreshed minus original mean absolute error (MAE). Each series and procedure has its own scale. ${s.disagree} of 12 annual winners differed.</p></div>
    <aside class="dark"><div class="tag">${studyYear} · ${when(point.decision)}</div>
    ${detail}
    <hr><div><small>Gap without ${studyYear} in scoring</small><div class="medium">${signed(kept)}</div><p class="small">${unit} over 132 months. This exploratory check keeps all fitted models and selections fixed.</p></div>
    ${studyCase==='average'?'<p class="small">Each month’s forecast averages the predictions of the 24 winners obtained by leaving out one validation month at a time. The margins and disagreement counts use the full 24-month ranking.</p>':''}</aside></div>
    <h2>Change the candidates</h2>
    <p>The four core rules are persistence, the two-month mean, AR(1) and Ridge. The full set adds Huber regression and the 12-month mean and median. “Latest” uses the most recent of the first three estimates available at the cutoff. “First” uses the initial estimate only.</p>
    ${table('Selection procedures',['Procedure','Different choices','Original MAE','Refreshed MAE','Gap'],choices)}
    <p class="small">Bounded forecasts stay within the range of training outcomes. The averaging procedure combines predictions from 24 rankings, each omitting a different validation month. All procedures use the same 144 first estimates for scoring.</p>
    <p class="small spacer">${pp?'Monthly growth is reconstructed from Federal Reserve index levels. Early levels have less precision. Only total production covers the earlier period. Sector results share economic shocks.':'The payroll results informed the study design. The Evidence tab shows the original four-rule comparison.'} The validation windows overlap. Only the seven-candidate total production comparison for 1992–2003 was designated primary.</p>
    ${diagnosticTables(s)}
    <div class="choices"><button class="primary" id="download">Save evidence JSON</button></div></div>`;
}
document.getElementById('view').addEventListener('change',event=>{
  if(event.target.id.startsWith('st-'))return stabilityChange(event.target.id,event.target.value);
  if(event.target.id==='series'){
    studyPanel=Number(event.target.value);
    const {options}=studyRows();
    if(!options.some(r=>r.case===studyCase))studyCase='seven';
    studyYear=studyPanel===0?2000:2020;
  }else if(event.target.id==='procedure')studyCase=event.target.value;
  else return;
  render();
  $(event.target.id).focus({preventScroll:true});
});
