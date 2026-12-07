import { useState, useEffect, Fragment } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, ReferenceLine } from "recharts";

/* ===== TRACKER_DATA_START ===== */
const DATA_VERSION = "";
const GOALS = [];
const ROUTINE = {};
const RULES = [];
const MONTHLY = [];
const YOY_SUMMER = [];
const OURA_MONTHLY = [];
const WEEKS = [];
const LIVING_PLAN = [];
const HEADER = "";
/* ===== TRACKER_DATA_END ===== */

const TABS = ["Dashboard","A/B Routine","Monthly Trend","Weekly Log","Recovery","Activity","Body & Vitals","Narrative"];

const s = {
  bg: "#09090b", card: "#18181b", border: "#27272a",
  amber: "#f59e0b", amberD: "#b45309",
  zinc200: "#e4e4e7", zinc300: "#d4d4d8", zinc400: "#a1a1aa", zinc500: "#71717a",
  green: "#22c55e", red: "#ef4444", yellow: "#eab308",
};

function Badge({children, color="#f59e0b"}) {
  return <span style={{background:color+"22",color,border:`1px solid ${color}44`,borderRadius:4,padding:"1px 7px",fontSize:11,fontWeight:600}}>{children}</span>;
}

function Card({children, style={}}) {
  return <div style={{background:s.card,border:`1px solid ${s.border}`,borderRadius:8,padding:16,...style}}>{children}</div>;
}

function Eyebrow({children}) {
  return <div style={{fontFamily:"Georgia,serif",textTransform:"uppercase",letterSpacing:"0.12em",fontSize:10,color:s.zinc500,marginBottom:6}}>{children}</div>;
}

const OW = {};

const TT = {contentStyle:{background:"#18181b",border:"1px solid #27272a",fontSize:11}};
const AX = {tick:{fontSize:10,fill:"#71717a"}};
const BLUE="#60a5fa", PURPLE="#a78bfa", TEAL="#2dd4bf";
const num = (v,d=0) => (v===null||v===undefined||Number.isNaN(v)) ? "—" : Number(v).toLocaleString(undefined,{minimumFractionDigits:d,maximumFractionDigits:d});
const avg = (arr,k) => { const v = arr.map(x=>x[k]).filter(x=>typeof x==="number"); return v.length ? v.reduce((a,b)=>a+b,0)/v.length : null; };
const prettify = k => k.replace(/_/g," ");

function Stat({label,value,sub,tone}) {
  return (
    <div style={{flex:"1 1 130px",background:"#111113",border:`1px solid ${s.border}`,borderRadius:6,padding:"8px 10px"}}>
      <div style={{fontSize:10,color:s.zinc400,textTransform:"uppercase",letterSpacing:"0.05em"}}>{label}</div>
      <div style={{fontSize:20,fontWeight:700,color:tone||s.zinc200,fontFamily:"Georgia,serif"}}>{value}</div>
      {sub && <div style={{fontSize:11,color:s.zinc500}}>{sub}</div>}
    </div>
  );
}

function ChartCard({title,note,height=200,children}) {
  return (
    <Card style={{marginBottom:12}}>
      <Eyebrow>{title}</Eyebrow>
      <ResponsiveContainer width="100%" height={height}>{children}</ResponsiveContainer>
      {note && <div style={{fontSize:11,color:s.zinc500,marginTop:6}}>{note}</div>}
    </Card>
  );
}

function CompareTable({title,rows,cols,note}) {
  // rows: [{label, vals:[a,b,c], worseWhenHigher?, d?}] ; cols: header labels for vals
  return (
    <Card style={{marginBottom:12}}>
      <Eyebrow>{title}</Eyebrow>
      <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
        <thead><tr style={{borderBottom:`1px solid ${s.border}`}}>
          {["",...cols,"Δ vs lifetime"].map(h=><th key={h} style={{textAlign:h===""?"left":"right",padding:"4px 6px",color:s.zinc400,fontSize:11,fontWeight:600}}>{h}</th>)}
        </tr></thead>
        <tbody>
          {rows.map(r => {
            const last=r.vals[0], life=r.vals[r.vals.length-1];
            const delta = (typeof last==="number" && typeof life==="number") ? last-life : null;
            const rel = delta===null ? 0 : (r.worseWhenHigher ? -delta : delta) / (Math.abs(life)||1);
            const color = delta===null ? s.zinc500 : rel<=-0.08 ? s.red : rel>=0.08 ? s.green : s.zinc300;
            return (
              <tr key={r.label} style={{borderBottom:`1px solid ${s.border}`}}>
                <td style={{padding:"4px 6px",color:s.zinc300,textTransform:"capitalize"}}>{r.label}</td>
                {r.vals.map((v,i)=><td key={i} style={{padding:"4px 6px",textAlign:"right",color:s.zinc200,fontFamily:"monospace"}}>{num(v,r.d||0)}</td>)}
                <td style={{padding:"4px 6px",textAlign:"right",color,fontFamily:"monospace",fontWeight:600}}>{delta===null?"—":(delta>0?"+":"")+num(delta,r.d||0)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {note && <div style={{fontSize:11,color:s.zinc500,marginTop:6}}>{note}</div>}
    </Card>
  );
}

function contribRows(block) {
  return Object.keys(block.last30).map(k => ({label:prettify(k),vals:[block.last30[k],block.prior30[k],block.lifetime[k]],d:0}));
}

function RecoveryTab() {
  const daily = OW.oura.daily_120;
  const d30 = daily.slice(-30), d90 = daily.slice(-90);
  const res = OW.oura.resilience;
  const hour = OW.oura.stress_by_hour_90d;
  const m36 = OW.oura.monthly.slice(-36);
  const stressDays = d30.filter(x=>x.sum==="stressful").length;
  const restoredDays = d30.filter(x=>x.sum==="restored").length;
  return (
    <div>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Last 30 days (Oura, through Oct 9)</Eyebrow>
        <div style={{display:"flex",flexWrap:"wrap",gap:8}}>
          <Stat label="Sleep" value={num(avg(d30,"sl"),1)} sub="lifetime 71.4" tone={avg(d30,"sl")<65?s.red:s.zinc200}/>
          <Stat label="Readiness" value={num(avg(d30,"rd"),1)} sub="lifetime 77.2" tone={avg(d30,"rd")<70?s.yellow:s.green}/>
          <Stat label="Stressful days" value={stressDays} sub={`${restoredDays} restored`}/>
          <Stat label="Resilience" value={`${res.d30.strong||0}/${res.d30.solid||0}/${res.d30.adequate||0}`} sub="strong / solid / adequate"/>
          <Stat label="Temp dev" value={(avg(d30,"tmp")>=0?"+":"")+num(avg(d30,"tmp"),2)+"°"} sub="vs baseline"/>
        </div>
      </Card>
      <ChartCard title="Daily Sleep & Readiness — last 90 days" height={220} note="Gaps are nights Oura didn't record. Dashed line = lifetime sleep average 71.4.">
        <LineChart data={d90} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="d" {...AX} interval={9}/><YAxis {...AX} domain={[30,100]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <ReferenceLine y={71.4} stroke={s.zinc500} strokeDasharray="3 3"/>
          <Line type="monotone" dataKey="sl" name="Sleep" stroke={BLUE} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="rd" name="Readiness" stroke={s.green} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <CompareTable title="Sleep contributors" cols={["Last 30d","Prior 30d","Lifetime"]} rows={contribRows(OW.oura.contributors.sleep)}
        note="Scores are 0-100. Red = more than 8% below your lifetime average, green = more than 8% above. Timing is the bedtime-consistency score."/>
      <CompareTable title="Readiness contributors" cols={["Last 30d","Prior 30d","Lifetime"]} rows={contribRows(OW.oura.contributors.readiness)}
        note="Red = more than 8% below lifetime, green = more than 8% above. Previous night and sleep balance reflect recent sleep debt."/>
      <ChartCard title="Sleep contributors by month — last 36 months" height={220}>
        <LineChart data={m36} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={5}/><YAxis {...AX} domain={[20,100]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line type="monotone" dataKey="tim" name="Timing" stroke={s.amber} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="deep" name="Deep sleep" stroke={PURPLE} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="tot" name="Total sleep" stroke={BLUE} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="eff" name="Efficiency" stroke={TEAL} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Stress vs recovery hours per day — last 60 days" height={200} note="Hours Oura classed as high-stress vs high-recovery during the day.">
        <BarChart data={daily.slice(-60)} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="d" {...AX} interval={6}/><YAxis {...AX}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Bar dataKey="str" name="Stress hrs" fill={s.red}/><Bar dataKey="rec" name="Recovery hrs" fill={s.green}/>
        </BarChart>
      </ChartCard>
      <ChartCard title="Stress and recovery by hour of day — last 90 days" height={200} note="Average daytime stress and recovery value (0-100), local time. Overnight hours have few readings.">
        <LineChart data={hour} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="h" {...AX}/><YAxis {...AX} domain={[0,100]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line type="monotone" dataKey="stress" name="Stress" stroke={s.red} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="rec" name="Recovery" stroke={s.green} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Body temperature deviation — last 90 days" height={160} note="Degrees C vs your baseline. Sustained rises can precede illness or flag a hard recovery.">
        <BarChart data={d90} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="d" {...AX} interval={9}/><YAxis {...AX}/><Tooltip {...TT}/><ReferenceLine y={0} stroke={s.zinc500}/>
          <Bar dataKey="tmp" name="Temp dev °C" fill={s.amber}/>
        </BarChart>
      </ChartCard>
    </div>
  );
}

function ActivityTab() {
  const daily = OW.oura.daily_120;
  const w = OW.oura.activity_windows;
  const m36 = OW.oura.monthly.slice(-36), m24 = OW.oura.monthly.slice(-24);
  const rows = [
    {label:"Steps",key:"steps"},{label:"Active calories",key:"acal"},{label:"Total calories",key:"tcal"},
    {label:"High-intensity min",key:"hi",d:1},{label:"Medium min",key:"med",d:1},{label:"Low min",key:"low",d:1},
    {label:"Sedentary hrs",key:"sed",d:1,worseWhenHigher:true},{label:"Walking-equiv miles",key:"dist",d:1},
    {label:"Inactivity alerts",key:"alerts",d:1,worseWhenHigher:true},{label:"Activity score",key:"score",d:1},
  ].map(r=>({label:r.label,vals:[w.last30[r.key],w.prior30[r.key],w.lifetime[r.key]],d:r.d||0,worseWhenHigher:r.worseWhenHigher}));
  const low = daily.slice(-90).filter(x=>x.st<2000).length;
  return (
    <div>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Activity — last 30 days vs lifetime</Eyebrow>
        <div style={{display:"flex",flexWrap:"wrap",gap:8}}>
          <Stat label="Steps / day" value={num(w.last30.steps)} sub={`lifetime ${num(w.lifetime.steps)}`}/>
          <Stat label="Active cal" value={num(w.last30.acal)} sub={`lifetime ${num(w.lifetime.acal)}`}/>
          <Stat label="Sedentary" value={num(w.last30.sed,1)+" h"} sub={`lifetime ${num(w.lifetime.sed,1)} h`} tone={w.last30.sed>w.lifetime.sed+1?s.yellow:s.zinc200}/>
          <Stat label="Days <2,000 steps" value={low} sub="of last 90" tone={low>10?s.red:s.zinc200}/>
        </div>
      </Card>
      <ChartCard title="Daily steps — last 90 days" height={200} note="Dashed line = 2,000 steps, the threshold counted as a very low-movement day.">
        <BarChart data={daily.slice(-90)} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="d" {...AX} interval={9}/><YAxis {...AX}/><Tooltip {...TT}/>
          <ReferenceLine y={2000} stroke={s.amber} strokeDasharray="4 2"/>
          <Bar dataKey="st" name="Steps" fill={BLUE}/>
        </BarChart>
      </ChartCard>
      <CompareTable title="Activity detail" cols={["Last 30d","Prior 30d","Lifetime"]} rows={rows}/>
      <ChartCard title="Monthly average steps — last 36 months" height={200}>
        <BarChart data={m36} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={5}/><YAxis {...AX}/><Tooltip {...TT}/>
          <Bar dataKey="st" name="Steps/day" fill={s.amber}/>
        </BarChart>
      </ChartCard>
      <ChartCard title="Daily minutes by intensity — monthly average, last 24 months" height={220} note="Low = light movement, medium = brisk, high = hard. High-intensity minutes are the training signal.">
        <BarChart data={m24} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={3}/><YAxis {...AX}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Bar dataKey="low" name="Low" stackId="a" fill="#3f3f46"/><Bar dataKey="med" name="Medium" stackId="a" fill={s.amber}/><Bar dataKey="hi" name="High" stackId="a" fill={s.red}/>
        </BarChart>
      </ChartCard>
      <CompareTable title="Activity contributors" cols={["Last 30d","Prior 30d","Lifetime"]} rows={contribRows(OW.oura.contributors.activity)}
        note="Red = more than 8% below lifetime, green = more than 8% above."/>
      <ChartCard title="Monthly activity score and sedentary hours" height={200}>
        <LineChart data={m36} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={5}/><YAxis {...AX}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line type="monotone" dataKey="ac" name="Activity score" stroke={s.amber} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="sed" name="Sedentary hrs" stroke={s.zinc400} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
    </div>
  );
}

function VitalsTab() {
  const W = OW.withings, O = OW.oura;
  const wm = W.monthly.filter(m=>m.bf!==undefined);
  const last = W.daily_recent[W.daily_recent.length-1];
  const vit = O.monthly.filter(m=>m.cva!==undefined).slice(-24);
  const sp = O.monthly.filter(m=>m.spo!==undefined).slice(-24);
  const R = W.records;
  return (
    <div>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Withings — latest read and records</Eyebrow>
        <div style={{display:"flex",flexWrap:"wrap",gap:8}}>
          <Stat label={`Latest (${last.d})`} value={num(last.w,1)+" lb"} sub={`${num(last.bf,1)}% BF · ${num(last.mu,1)} lb muscle`}/>
          <Stat label="Best morning read this year" value={num(R.best_morning_cy.bf,1)+"%"} sub={`${R.best_morning_cy.d} · ${num(R.best_morning_cy.fat,1)} fat / ${num(R.best_morning_cy.mu,1)} muscle`}/>
          <Stat label="Best month (BF%)" value={num(R.best_month.bf,1)+"%"} sub={`${R.best_month.m} · ${num(R.best_month.fat,1)} fat / ${num(R.best_month.mu,1)} muscle`}/>
        </div>
        <div style={{fontSize:11,color:s.zinc500,marginTop:8}}>{R.glitch_note} Monthly charts below use morning reads only (before 10:00, minimum 3).</div>
      </Card>
      <ChartCard title="Body fat % by month — full history" height={220} note="Dashed line = 15% goal.">
        <LineChart data={wm} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={7}/><YAxis {...AX} domain={[10,35]}/><Tooltip {...TT}/>
          <ReferenceLine y={15} stroke={s.amber} strokeDasharray="4 2"/>
          <Line type="monotone" dataKey="bf" name="BF %" stroke={s.amber} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Weight, fat and muscle by month — full history" height={240}>
        <LineChart data={W.monthly} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={7}/><YAxis {...AX} domain={[30,240]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line type="monotone" dataKey="w" name="Weight" stroke={s.zinc300} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="fat" name="Fat" stroke={s.red} dot={false} strokeWidth={2}/>
          <Line type="monotone" dataKey="mu" name="Muscle" stroke={s.green} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Hydration and bone mass by month" height={180} note="Low-hydration mornings read high on body fat. Compare outlier reads against hydration before trusting them.">
        <LineChart data={W.monthly.filter(m=>m.hyd!==undefined)} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={7}/><YAxis {...AX} domain={[90,125]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line type="monotone" dataKey="hyd" name="Hydration lb" stroke={TEAL} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Every weigh-in, last 120 days — body fat %" height={200} note="All reads, any time of day. Single-read swings of 3-4 points are normal; trust the monthly mean.">
        <LineChart data={W.daily_recent.filter(x=>x.bf!==undefined)} margin={{top:4,right:8,bottom:0,left:-20}}>
          <XAxis dataKey="d" {...AX} interval={9}/><YAxis {...AX} domain={[18,27]}/><Tooltip {...TT}/>
          <ReferenceLine y={15} stroke={s.amber} strokeDasharray="4 2"/>
          <Line type="monotone" dataKey="bf" name="BF %" stroke={s.amber} dot={{r:2}} strokeWidth={1}/>
        </LineChart>
      </ChartCard>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Yearly averages (Withings morning reads)</Eyebrow>
        <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
          <thead><tr style={{borderBottom:`1px solid ${s.border}`}}>{["Year","Reads","Weight","Fat","Muscle","BF %","Hydration"].map(h=><th key={h} style={{textAlign:h==="Year"?"left":"right",padding:"4px 6px",color:s.zinc400,fontSize:11,fontWeight:600}}>{h}</th>)}</tr></thead>
          <tbody>{W.yearly.map(y=>(
            <tr key={y.y} style={{borderBottom:`1px solid ${s.border}`}}>
              <td style={{padding:"4px 6px",color:s.zinc300,fontFamily:"monospace"}}>{y.y}</td>
              {[y.n,y.w,y.fat,y.mu,y.bf,y.hyd].map((v,i)=><td key={i} style={{padding:"4px 6px",textAlign:"right",color:s.zinc200,fontFamily:"monospace"}}>{num(v,i===0?0:1)}</td>)}
            </tr>))}</tbody>
        </table>
      </Card>
      <ChartCard title="Cardiovascular (vascular) age and pulse wave velocity — Oura, monthly" height={200} note="Oura's estimate, not a clinical measurement. Vascular age tracks arterial stiffness (PWV, m/s).">
        <LineChart data={vit} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={3}/><YAxis yAxisId="a" {...AX} domain={[40,55]}/><YAxis yAxisId="b" orientation="right" {...AX} domain={[6.5,8.5]}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line yAxisId="a" type="monotone" dataKey="cva" name="Vascular age" stroke={s.red} dot={false} strokeWidth={2}/>
          <Line yAxisId="b" type="monotone" dataKey="pwv" name="PWV" stroke={PURPLE} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <ChartCard title="Overnight SpO2 and breathing disturbance — Oura, monthly" height={200} note="Zero SpO2 readings (sensor dropouts) are excluded. The index counts breathing disturbances per night; rising values are worth a PCP mention.">
        <LineChart data={sp} margin={{top:4,right:8,bottom:0,left:-10}}>
          <XAxis dataKey="m" {...AX} tickFormatter={v=>v.slice(2)} interval={3}/><YAxis yAxisId="a" {...AX} domain={[90,100]}/><YAxis yAxisId="b" orientation="right" {...AX}/><Tooltip {...TT}/><Legend wrapperStyle={{fontSize:11}}/>
          <Line yAxisId="a" type="monotone" dataKey="spo" name="SpO2 %" stroke={BLUE} dot={false} strokeWidth={2}/>
          <Line yAxisId="b" type="monotone" dataKey="bdi" name="Breathing index" stroke={s.yellow} dot={false} strokeWidth={2}/>
        </LineChart>
      </ChartCard>
      <Card>
        <Eyebrow>Oura signals to raise with the PCP</Eyebrow>
        <div style={{fontSize:12,color:s.zinc300,lineHeight:1.5}}>
          <div>• Blood-pressure signal read above threshold on {O.signals.blood_pressure_signal_above_threshold_days.join(", ")}. No blood pressure is entered in Oura's heart check-in, so there is no cuff reading to compare. Bring home readings.</div>
          <div>• Smoothed vascular age: {Object.entries(O.signals.smoothed_cardiovascular_age).filter(([k])=>k!=="pwv_latest").map(([k,v])=>`${k.slice(5)}: ${v}`).join(" · ")} (PWV {O.signals.smoothed_cardiovascular_age.pwv_latest} m/s).</div>
          <div>• {O.signals.spo2}</div>
          <div>• Metabolic score {O.signals.metabolic_score}</div>
          {O.signals.vo2max && <div>• {O.signals.vo2max}</div>}
        </div>
      </Card>
    </div>
  );
}

function Dashboard() {
  return (
    <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fill,minmax(200px,1fr))",gap:12}}>
      {GOALS.map(g => {
        const pct = g.id==="body_fat" ? Math.round((1-(20.5-15)/(30-15))*100) :
                    g.id==="mile" ? 40 :
                    g.id==="muscle_ups" ? 0 :
                    g.id==="l_sit" ? 30 :
                    15;
        return (
          <Card key={g.id}>
            <Eyebrow>{g.name}</Eyebrow>
            <div style={{fontSize:26,fontWeight:700,color:s.amber,fontFamily:"Georgia,serif"}}>{g.current}</div>
            <div style={{fontSize:12,color:s.zinc400,margin:"4px 0"}}>→ <span style={{color:s.zinc200}}>{g.target}</span></div>
            <div style={{height:4,background:s.border,borderRadius:2,marginTop:8}}>
              <div style={{height:4,background:s.amber,borderRadius:2,width:`${pct}%`}}/>
            </div>
            <div style={{fontSize:10,color:s.zinc500,marginTop:4}}>{pct}% to target</div>
          </Card>
        );
      })}
    </div>
  );
}

function ABRoutine() {
  return (
    <div>
      <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fill,minmax(240px,1fr))",gap:12,marginBottom:16}}>
        {["A","B","Rest"].map(key => {
          const r = ROUTINE[key];
          return (
            <Card key={key}>
              <Eyebrow>{key === "A" ? "A Day" : key === "B" ? "B Day" : "Rest Day"}</Eyebrow>
              <div style={{fontSize:12,color:s.zinc400,marginBottom:10}}>{r.days}</div>
              {r.morning.length > 0 && <>
                <div style={{fontSize:11,color:s.amber,fontWeight:600,marginBottom:4}}>MORNING</div>
                {r.morning.map((x,i) => <div key={i} style={{fontSize:12,color:s.zinc300,padding:"2px 0",borderBottom:`1px solid ${s.border}`}}>{x}</div>)}
              </>}
              {r.afternoon.length > 0 && <>
                <div style={{fontSize:11,color:s.amber,fontWeight:600,marginTop:r.morning.length>0?10:0,marginBottom:4}}>AFTERNOON</div>
                {r.afternoon.map((x,i) => <div key={i} style={{fontSize:12,color:s.zinc300,padding:"2px 0",borderBottom:`1px solid ${s.border}`}}>{x}</div>)}
              </>}
            </Card>
          );
        })}
      </div>
      <Card>
        <Eyebrow>Permanent Rules</Eyebrow>
        {RULES.map((r,i) => <div key={i} style={{fontSize:12,color:s.zinc300,padding:"4px 0",borderBottom:`1px solid ${s.border}`}}>• {r}</div>)}
      </Card>
    </div>
  );
}

function MonthlyTrend() {
  const recent = MONTHLY.slice(-12);
  const bfData = recent.map(m => ({name:m.m.slice(2),fat:m.fat,muscle:m.mu,bf:+(m.fat/m.w*100).toFixed(1)}));
  return (
    <div>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Body Composition — Monthly (last 12 readings)</Eyebrow>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={bfData} margin={{top:4,right:8,bottom:0,left:-20}}>
            <XAxis dataKey="name" tick={{fontSize:10,fill:s.zinc500}}/>
            <YAxis tick={{fontSize:10,fill:s.zinc500}}/>
            <Tooltip contentStyle={{background:s.card,border:`1px solid ${s.border}`,fontSize:11}}/>
            <Legend wrapperStyle={{fontSize:11}}/>
            <Line type="monotone" dataKey="fat" stroke={s.red} dot={false} name="Fat lb" strokeWidth={2}/>
            <Line type="monotone" dataKey="muscle" stroke={s.green} dot={false} name="Muscle lb" strokeWidth={2}/>
          </LineChart>
        </ResponsiveContainer>
      </Card>
      <Card style={{marginBottom:12}}>
        <Eyebrow>YoY Mid-Summer Body Fat %</Eyebrow>
        <ResponsiveContainer width="100%" height={140}>
          <BarChart data={YOY_SUMMER} margin={{top:4,right:8,bottom:0,left:-20}}>
            <XAxis dataKey="year" tick={{fontSize:10,fill:s.zinc500}}/>
            <YAxis tick={{fontSize:10,fill:s.zinc500}} domain={[15,35]}/>
            <Tooltip contentStyle={{background:s.card,border:`1px solid ${s.border}`,fontSize:11}}/>
            <ReferenceLine y={15} stroke={s.amber} strokeDasharray="4 2" label={{value:"Goal 15%",fill:s.amber,fontSize:10}}/>
            <Bar dataKey="fatPct" fill={s.amber} name="BF%" radius={[3,3,0,0]}/>
          </BarChart>
        </ResponsiveContainer>
      </Card>
      <Card>
        <Eyebrow>Oura Monthly — Sleep / Readiness / Activity</Eyebrow>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={OURA_MONTHLY.slice(-12)} margin={{top:4,right:8,bottom:0,left:-20}}>
            <XAxis dataKey="m" tick={{fontSize:10,fill:s.zinc500}} tickFormatter={v=>v.slice(2)}/>
            <YAxis tick={{fontSize:10,fill:s.zinc500}} domain={[40,95]}/>
            <Tooltip contentStyle={{background:s.card,border:`1px solid ${s.border}`,fontSize:11}}/>
            <Legend wrapperStyle={{fontSize:11}}/>
            <ReferenceLine y={71.6} stroke={s.zinc500} strokeDasharray="3 3" label={{value:"Sleep baseline 71.6",fill:s.zinc500,fontSize:9}}/>
            <Line type="monotone" dataKey="sleep" stroke="#60a5fa" dot={false} name="Sleep" strokeWidth={2}/>
            <Line type="monotone" dataKey="readiness" stroke={s.green} dot={false} name="Readiness" strokeWidth={2}/>
            <Line type="monotone" dataKey="activity" stroke={s.amber} dot={false} name="Activity" strokeWidth={2}/>
          </LineChart>
        </ResponsiveContainer>
      </Card>
    </div>
  );
}

function WeeklyLog() {
  const [expanded, setExpanded] = useState(null);
  return (
    <div>
      <Card style={{marginBottom:12}}>
        <Eyebrow>Weekly Oura + Body Comp</Eyebrow>
        <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
          <thead>
            <tr style={{borderBottom:`1px solid ${s.border}`}}>
              {["Week of","Sleep","Readiness","Activity","BF%","Notes"].map(h =>
                <th key={h} style={{textAlign:"left",padding:"4px 6px",color:s.zinc400,fontWeight:600,fontSize:11}}>{h}</th>
              )}
            </tr>
          </thead>
          <tbody>
            {WEEKS.map((w,i) => {
              const sleepFlag = typeof w.sleep === "number" && w.sleep < 65;
              const hasDetail = w.sessions || w.notes;
              return (
                <Fragment key={w.week_of}>
                  <tr key={w.week_of} style={{borderBottom:`1px solid ${s.border}`,cursor:hasDetail?"pointer":"default",background:expanded===i?"#1f1f23":"transparent"}}
                      onClick={()=>hasDetail&&setExpanded(expanded===i?null:i)}>
                    <td style={{padding:"5px 6px",color:s.zinc300,fontFamily:"monospace"}}>{w.week_of}</td>
                    <td style={{padding:"5px 6px",color:sleepFlag?s.red:s.zinc200,fontWeight:sleepFlag?700:400}}>{w.sleep}{sleepFlag?" ⚠":""}</td>
                    <td style={{padding:"5px 6px",color:w.readiness>=70?s.green:s.yellow}}>{w.readiness}</td>
                    <td style={{padding:"5px 6px",color:s.zinc300}}>{w.activity}</td>
                    <td style={{padding:"5px 6px",color:s.amber}}>{w.bf ? w.bf+"%" : "—"}</td>
                    <td style={{padding:"5px 6px",color:s.zinc500,fontSize:11}}>{hasDetail ? (expanded===i?"▲ collapse":"▼ detail") : ""}</td>
                  </tr>
                  {expanded===i && hasDetail && (
                    <tr key={w.week_of+"_detail"} style={{background:"#1c1c1f"}}>
                      <td colSpan={6} style={{padding:"10px 12px"}}>
                        {w.weigh_ins && (
                          <div style={{marginBottom:8}}>
                            <div style={{fontSize:11,color:s.amber,fontWeight:600,marginBottom:4}}>WEIGH-INS</div>
                            {Object.entries(w.weigh_ins).map(([k,v])=>
                              <div key={k} style={{fontSize:12,color:s.zinc300,marginBottom:2}}>
                                <span style={{color:s.zinc400}}>{k}:</span> {v}
                              </div>
                            )}
                          </div>
                        )}
                        {w.sessions && (
                          <div style={{marginBottom:8}}>
                            <div style={{fontSize:11,color:s.amber,fontWeight:600,marginBottom:4}}>SESSIONS</div>
                            {Object.entries(w.sessions).map(([k,v])=>
                              <div key={k} style={{fontSize:12,color:v.includes("⚠")?s.yellow:s.zinc300,marginBottom:2}}>
                                <span style={{color:s.zinc400,textTransform:"uppercase",fontSize:10}}>{k.replace(/_/g," ")}: </span>{v}
                              </div>
                            )}
                          </div>
                        )}
                        {w.notes && <div style={{fontSize:12,color:s.zinc400,borderTop:`1px solid ${s.border}`,paddingTop:6,marginTop:6}}>{w.notes}</div>}
                      </td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

function Narrative() {
  return (
    <div>
      {LIVING_PLAN.map((s2,i) => (
        <Card key={i} style={{marginBottom:12}}>
          <Eyebrow>Living Plan</Eyebrow>
          <div style={{fontSize:14,fontWeight:600,color:s.zinc200,marginBottom:8,fontFamily:"Georgia,serif"}}>{s2.title}</div>
          <div style={{fontSize:13,color:s.zinc300,lineHeight:1.7}}>{s2.body}</div>
        </Card>
      ))}
    </div>
  );
}

export default function FitnessTracker() {
  const [tab, setTab] = useState(0);
  return (
    <div style={{background:s.bg,minHeight:"100vh",color:s.zinc200,fontFamily:"system-ui,sans-serif",padding:16}}>
      <div style={{maxWidth:900,margin:"0 auto"}}>
        <div style={{marginBottom:16}}>
          <div style={{fontFamily:"Georgia,serif",fontSize:22,fontWeight:700,color:s.amber,letterSpacing:"0.04em"}}>
            18-YEAR-OLD STANDARD
          </div>
          <div style={{fontSize:11,color:s.zinc500,marginTop:2}}>
            {HEADER}
          </div>
        </div>
        <div style={{display:"flex",flexWrap:"wrap",gap:2,marginBottom:16,borderBottom:`1px solid ${s.border}`,paddingBottom:0}}>
          {TABS.map((t,i) => (
            <button key={t} onClick={()=>setTab(i)} style={{
              background:"none",border:"none",cursor:"pointer",
              padding:"8px 11px",fontSize:12,fontWeight:600,
              color: tab===i ? s.amber : s.zinc400,
              borderBottom: tab===i ? `2px solid ${s.amber}` : "2px solid transparent",
              transition:"color 0.15s",
            }}>{t}</button>
          ))}
        </div>
        {tab===0 && <Dashboard/>}
        {tab===1 && <ABRoutine/>}
        {tab===2 && <MonthlyTrend/>}
        {tab===3 && <WeeklyLog/>}
        {tab===4 && <RecoveryTab/>}
        {tab===5 && <ActivityTab/>}
        {tab===6 && <VitalsTab/>}
        {tab===7 && <Narrative/>}
      </div>
    </div>
  );
}
