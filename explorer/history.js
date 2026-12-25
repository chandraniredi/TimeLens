// Separate controls for the exploratory 43-year history. All losses are in pp.
let longYear=1991, longPool=7, longMode='continuous';
function longRows(){
  return data.long[longMode+'_annual'].filter(r=>r.pool===longPool);
}
function longStatus(){
  const r=longRows().find(x=>x.year===longYear);
  return longYear+', '+longPool+' rules, '+longMode+', annual gap '+signedGap(r.gap)+' percentage points.';
}
function yearlyBenchmark(year){
  const annual=data.stability.yearly.find(r=>r.year===year);
  const full=data.stability.schedules.find(r=>r.first===1982&&r.anchor===1&&r.width===24);
  const huber=data.stability.benchmarks.find(r=>r.first===1982).huber;
  const row=(label,a,b,h)=>[label,num(a,5),num(b,5),num(h,5),signedGap(b-a),signedGap(b-h)];
  const rows=[
    row('All 516 months',full.original7,full.refreshed7,huber),
    row(year+' only',annual.original_mae,annual.refreshed_mae,annual.huber_mae),
    row('Without '+year,annual.original_without,annual.refreshed_without,annual.huber_without)
  ];
  return `<h2>What does the gap miss?</h2>
    <p>Compare both selectors with Huber, refitted every month. The last row keeps all decisions and training data, excluding only the twelve scores for ${year}. Negative differences favor refreshed selection.</p>
    ${table('Annual comparison with Huber',['Scoring period','Original','Refreshed','Huber','Refreshed − original','Refreshed − Huber'],rows)}
    <div class="callout"><button class="primary" data-long-year-example="2009">Show 2009</button>
    In 2009 both selectors chose the 12-month mean. Its MAE exceeded Huber’s by 0.49520 percentage points. Of 43 single-year exclusions, only omitting 2009 put both selectors ahead of Huber. The main comparison includes all years.</div>
    <p class="small">This check is exploratory. Huber and the example year were identified in hindsight. Values are rounded after subtraction.</p>`;
}
function historyPanel(){
  const rows=longRows(), selected=rows.find(r=>r.year===longYear);
  const avg=xs=>xs.reduce((s,r)=>s+r.gap,0)/xs.length;
  const changed=rows.filter(r=>r.original!==r.refreshed);
  const max=Math.max(...rows.map(r=>Math.abs(r.gap)));
  const bars=rows.map(r=>{
    const side=r.gap>0?'loss':r.gap<0?'gain':'flat';
    const height=100*Math.abs(r.gap)/max;
    const label=r.year+' · '+studyNames[r.original]+' → '+studyNames[r.refreshed]+' · '+signedGap(r.gap)+' pp';
    return `<button class="year-stick ${side}" data-long-year="${r.year}" aria-pressed="${r.year===longYear}"
      aria-label="${label}" title="${label}"><i style="height:${height/2}%"></i></button>`;
  }).join('');
  const periods=data.long.periods.filter(r=>r.mode===longMode&&r.pool===longPool&&r.last-r.first<42);
  const fmt=x=>num(x,5);
  const tableRows=periods.map(r=>{
    const cells=[r.first+'–'+r.last,r.train_from,r.changes+' / '+(r.last-r.first+1),fmt(r.original),fmt(r.refreshed),signedGap(r.gap)];
    cells.active=r.first<=longYear && longYear<=r.last;
    return cells;
  });
  const poolLabel=longPool===7?'Seven rules':'Four rules';
  const details=data.long.benchmarks.filter(r=>r.first===1982);
  const labels={...studyNames,original:'Original selector',refreshed:'Refreshed selector',
    equal_mean:'Mean of seven',cross_median:'Median of seven'};
  const precision=data.long.precision;
  const same=precision.filter(r=>r.same_pair_1991===0).length;
  const worst=precision.map(r=>r.fixed_score_gap);
  return `<div class="study long-study">
    <div class="tag spacer">Exploratory · total US industrial production · 1982–2024</div>
    <h1>Where did the difference come from?</h1>
    <p class="sub">Select a year to see which rule won with the original inputs and which won after revisions. Each January decision covers twelve forecasts. Training periods overlap, and this replay includes the 1992–2003 study period.</p>
    <div class="line">
      <div class="choices" role="group" aria-label="Candidate pool">${[7,4].map(k=>`<button data-long-pool="${k}" aria-pressed="${k===longPool}">${k} rules</button>`).join('')}</div>
      <div class="choices" role="group" aria-label="Training history">${[['continuous','Train from 1973'],['restart','Restart each period']].map(([key,label])=>`<button data-long-mode="${key}" aria-pressed="${key===longMode}">${label}</button>`).join('')}</div>
    </div>
    <div class="grid"><div class="card">
      <div class="line"><h3>Annual MAE gap</h3><small>${changed.length} of 43 choices differed</small></div>
      <div class="line legend"><span class="known">↓ Refresh helped</span><span class="later">↑ Refresh hurt</span></div>
      <div class="long-scroll"><div class="year-canvas">
        <div class="year-chart">${bars}</div>
        <div class="year-scale">${[1982,1991,2000,2010,2024].map(y=>`<span style="grid-column:${y-1981}">${y}</span>`).join('')}</div>
      </div></div>
      <p class="small">Each bar shows refreshed minus original mean absolute error (MAE) in percentage points (pp). The scale runs from −${fmt(max)} to +${fmt(max)} pp and adjusts to the selection. Flat marks mean identical choices.</p>
      <div class="line spacer"><b>All 516 months</b><b>${signedGap(avg(rows))} pp</b></div>
    </div>
    <aside class="dark">
      <div class="tag">${when(selected.decision)} · ${poolLabel}</div>
      <div class="medium">${signedGap(selected.gap)} pp</div>
      ${['original','refreshed'].map(k=>`<div><small>${k==='original'?'Original validation':'Refreshed validation'}</small><div class="line"><b>${studyNames[selected[k]]}</b><span>${fmt(selected[k+'_mae'])} MAE</span></div></div>`).join('')}
      <hr><div><small>Gap excluding ${longYear} from scoring</small><div class="medium">${signedGap(avg(rows.filter(r=>r!==selected)))} pp</div></div>
      <p class="small">Training starts in ${selected.train_from}. Each January decision uses 24 validation months. Excluding a year leaves all fits fixed.</p>
    </aside></div>
    ${longMode==='continuous'&&longPool===7?yearlyBenchmark(longYear):''}
    <h2>Compare four periods</h2>
    <p>Continuous training starts in 1973. Restarting limits the initial training history for each period to the preceding nine years. With four rules, this choice reverses the sign of the 2004–2012 gap.</p>
    ${table('Long history by period',['Years','Training start','Different choices','Original MAE','Refreshed MAE','Gap'],tableRows)}
    <div class="callout">With seven rules and continuous training, 96.2% of the net gain came before 2004. Removing both 1991 and 2000 from scoring changed the gap to +0.00035 pp. No single year did this.</div>
    <h2>What if we used one rule?</h2>
    <div class="tag">Fixed comparison · seven rules · continuous training</div>
    ${table('Forecast errors, 1982–2024',['Forecast','MAE','Median absolute error','Worst absolute error'],
      details.map(r=>[labels[r.method],fmt(r.mae),fmt(r.median_absolute),fmt(r.worst_absolute)]))}
    <p class="small">This table always uses seven candidates and continuous training. Huber had the lowest MAE in hindsight. AR(1) had the smallest median and maximum absolute errors.</p>
    <h2>What if early levels were rounded differently?</h2>
    <p>The simulation varied 887 early index levels independently by up to 0.05 index points. With seven rules and continuous training, the 1991 disagreement disappeared in ${same} of ${precision.length} runs. The 2000 switch persisted in every run. With archived targets, the MAE gap ranged from ${signedGap(Math.min(...worst),8)} to ${signedGap(Math.max(...worst),8)} pp. These results describe sensitivity to rounding assumptions.</p>
    <div class="choices"><button class="primary" id="download">Save evidence JSON</button></div></div>`;
}
