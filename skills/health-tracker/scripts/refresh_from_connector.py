"""Refresh data/oura_withings.json (and optionally fitness.json + the tracker) from athletedata connector pulls.
Usage: python3 scripts/refresh_from_connector.py <pull_dir> <skill_dir> [--embed] [--apply-fitness]

<pull_dir> holds raw tool results saved as JSON, one or more files per prefix (chunked pulls are merged, de-duplicated by day):
  sleep*.json      oura_get_daily_sleep        readiness*.json  oura_get_daily_readiness
  activity*.json   oura_get_daily_activity     stress*.json     oura_get_daily_stress
  spo2*.json       oura_get_daily_spo2         cvage*.json      oura_get_cardiovascular_age
  withings*.json   withings_get_measurements   (all optional; a missing prefix leaves that block untouched)
Pull DAILY rows (never aggregate:"month") and start at the 1st of the month containing the stored last_updated,
or 60 days back if later windows should refresh. Withings units arrive in kg and are converted to lb (the stored unit).
Not available from the connector, so carried forward unchanged: stress-by-hour profile, resilience counts."""
import sys, os, json, glob
import pandas as pd, numpy as np
P=sys.argv[1].rstrip('/')+'/'; SK=sys.argv[2].rstrip('/')+'/'; EMBED='--embed' in sys.argv; APPLY='--apply-fitness' in sys.argv
LB=2.2046226
def load(prefix):
    rows=[]
    for f in sorted(glob.glob(P+prefix+'*.json')):
        j=json.load(open(f)); rows+= j if isinstance(j,list) else j.get('data',j.get('measurements',[]))
    return rows
def frame(prefix):
    r=load(prefix)
    if not r: return None
    df=pd.DataFrame(r); df['day']=pd.to_datetime(df['day']); return df.drop_duplicates('day',keep='last').sort_values('day').reset_index(drop=True)
def contrib(df):
    c=pd.DataFrame([x if isinstance(x,dict) else {} for x in df['contributors']],index=df.index).apply(pd.to_numeric,errors='coerce')
    return pd.concat([df,c.add_prefix('c_')],axis=1)
prev=json.load(open(SK+'data/oura_withings.json')); notes=[]
sl,rd,ac,st,sp,cv=[frame(x) for x in ('sleep','readiness','activity','stress','spo2','cvage')]
if sl is not None: sl=contrib(sl)
if rd is not None: rd=contrib(rd)
if ac is not None: ac=contrib(ac)
if sp is not None:
    sp['spo']=sp.spo2_percentage.apply(lambda v:v.get('average') if isinstance(v,dict) else v).astype(float); sp.loc[sp.spo<=0,'spo']=np.nan
oura=prev['oura']; ends=[d.day.max() for d in (sl,rd,ac,st,sp,cv) if d is not None]
if ends:
    end=max(ends); mo=lambda df: df.day.dt.strftime('%Y-%m'); g=lambda df,c: df.groupby(mo(df))[c].mean()
    cols={}
    if sl is not None: cols.update(sl=g(sl,'score'),tim=g(sl,'c_timing'),deep=g(sl,'c_deep_sleep'),tot=g(sl,'c_total_sleep'),eff=g(sl,'c_efficiency'),rem=g(sl,'c_rem_sleep'))
    if rd is not None: cols.update(rd=g(rd,'score'),tmp=g(rd,'temperature_deviation'))
    if ac is not None: cols.update(ac=g(ac,'score'),st=g(ac,'steps'),acal=g(ac,'active_calories'),hi=g(ac,'high_activity_time')/60,med=g(ac,'medium_activity_time')/60,low=g(ac,'low_activity_time')/60,sed=g(ac,'sedentary_time')/3600)
    if sp is not None: cols.update(spo=g(sp,'spo'),bdi=g(sp,'breathing_disturbance_index'))
    if cv is not None: cols.update(cva=g(cv,'vascular_age'),pwv=g(cv,'pulse_wave_velocity'))
    if st is not None:
        cols.update(strs=st.assign(f=st.day_summary=='stressful').groupby(mo(st)).f.sum(),rst=st.assign(f=st.day_summary=='restored').groupby(mo(st)).f.sum(),stn=st.groupby(mo(st)).size())
    firsts={k:d.day.min() for k,d in zip('sl rd ac st sp cv'.split(),(sl,rd,ac,st,sp,cv)) if d is not None}
    first=min(firsts.values()); M=pd.DataFrame(cols); by={r['m']:r for r in oura['monthly']}
    for k,r in M.iterrows():
        month_start=pd.Timestamp(k+'-01')
        if first>month_start and k in by:
            notes.append(f'{k}: pull starts {first.date()}, after the 1st; stored month row kept (not overwritten).'); continue
        row=by.get(k,{'m':k}) if first>month_start else {'m':k}
        for c,v in r.items():
            if pd.notna(v): row[c]=round(float(v),2) if c in('pwv','tmp') else round(float(v),1)
        by[k]=row
    oura['monthly']=[by[k] for k in sorted(by)]
    # daily_120: merge by full date, keep 120 days ending at the newest day
    ly=pd.Timestamp(prev['last_updated']); old={}
    for r in oura['daily_120']:
        m,d=map(int,r['d'].split('-')); y=ly.year-1 if m>ly.month+1 else ly.year; old[pd.Timestamp(y,m,d)]=dict(r)
    D=pd.DataFrame(index=pd.date_range(end-pd.Timedelta(days=119),end))
    def put(col,df,c):
        if df is not None: D[col]=df.set_index('day')[c].reindex(D.index)
    put('sl',sl,'score'); put('rd',rd,'score'); put('ac',ac,'score'); put('st',ac,'steps'); put('tmp',rd,'temperature_deviation'); put('spo',sp,'spo'); put('bdi',sp,'breathing_disturbance_index'); put('cva',cv,'vascular_age')
    if st is not None:
        s2=st.set_index('day'); D['rec']=(s2.recovery_high/3600).round(1).reindex(D.index); D['str']=(s2.stress_high/3600).round(1).reindex(D.index); D['sum']=s2.day_summary.reindex(D.index)
    dd=[]
    for k in pd.date_range(end-pd.Timedelta(days=119),end):
        row=old.get(k,{}); row['d']=k.strftime('%m-%d')
        for c in D.columns:
            v=D.at[k,c]
            if pd.notna(v): row[c]=(round(float(v),2) if isinstance(v,(float,np.floating,int,np.integer)) else str(v))
        if len(row)>1: dd.append(row)
    oura['daily_120']=dd
    # 30/60-day windows only when the pull spans 60 days
    if (end-first).days>=59:
        cl=lambda df:[c for c in df.columns if c.startswith('c_')]
        def win(df,cs,a,b):
            x=df[(df.day>end-pd.Timedelta(days=a))&(df.day<=end-pd.Timedelta(days=b))]; return {c[2:]:(round(float(x[c].mean()),1) if x[c].notna().any() else None) for c in cs}
        for key,df in (('sleep',sl),('readiness',rd),('activity',ac)):
            if df is not None:
                cs=cl(df); oura['contributors'][key]['last30']=win(df,cs,30,0); oura['contributors'][key]['prior30']=win(df,cs,60,30)
        if ac is not None:
            def agg(x): return {'steps':int(round(x.steps.mean())),'acal':int(round(x.active_calories.mean())),'tcal':int(round(x.total_calories.mean())),'hi':round(float(x.high_activity_time.mean()/60),1),'med':round(float(x.medium_activity_time.mean()/60),1),'low':round(float(x.low_activity_time.mean()/60),1),'sed':round(float(x.sedentary_time.mean()/3600),1),'dist':round(float(x.equivalent_walking_distance.mean()/1609.34),1),'alerts':round(float(x.inactivity_alerts.mean()),1),'score':round(float(x.score.mean()),1)}
            w_=lambda a,b: ac[(ac.day>end-pd.Timedelta(days=a))&(ac.day<=end-pd.Timedelta(days=b))]
            oura['activity_windows']['last30']=agg(w_(30,0)); oura['activity_windows']['prior30']=agg(w_(60,30))
    else: notes.append('Pull spans <60 days: last30/prior30 windows and lifetime contributor means carried forward from the previous build.')
    prev['last_updated']=str(end.date())
# ---- Withings ----
W=prev['withings']; wk=None
raw=load('withings')
if raw:
    reads={}
    for m in raw:
        if 'weight_kg' not in m and 'fat_mass_kg' not in m: continue
        t=pd.Timestamp(m['date']); t=t.tz_convert(m.get('timezone','America/Chicago')).tz_localize(None); reads[t]={**reads.get(t,{}),**m}
    rows=[]
    for t,m in sorted(reads.items()):
        if 'weight_kg' not in m: continue
        rows.append({'dt':t,'wt':m['weight_kg']*LB,'fat':m['fat_mass_kg']*LB if 'fat_mass_kg' in m else np.nan,'mus':m['muscle_mass_kg']*LB if 'muscle_mass_kg' in m else np.nan,'bone':m['bone_mass_kg']*LB if 'bone_mass_kg' in m else np.nan,'hyd':m['hydration_kg']*LB if 'hydration_kg' in m else np.nan})
    w=pd.DataFrame(rows); w['bf']=w.fat/w.wt*100
    full=w.dropna(subset=['fat']).dt; w=w[~(w.fat.isna()&w.dt.apply(lambda t:((full-t).abs()<pd.Timedelta(minutes=10)).any()))].reset_index(drop=True)
    wfirst=w.dt.min()
    am=w[w.dt.dt.hour<10].copy(); am['m']=am.dt.dt.strftime('%Y-%m')
    mon={r['m']:r for r in W['monthly']}
    for k,x in am.groupby('m'):
        if len(x)<3: continue
        if wfirst>pd.Timestamp(k+'-01') and k in mon: notes.append(f'Withings {k}: pull starts {wfirst.date()}, after the 1st; stored month row kept.'); continue
        r={'m':k,'n':int(len(x)),'w':round(float(x.wt.mean()),1)}
        if x.fat.notna().any(): r.update(fat=round(float(x.fat.mean()),1),mu=round(float(x.mus.mean()),1),bf=round(float(x.fat.mean()/x.wt.mean()*100),1))
        if x.bone.notna().any(): r['bone']=round(float(x.bone.mean()),1)
        if x.hyd.notna().any(): r['hyd']=round(float(x.hyd.mean()),1)
        mon[k]=r
    W['monthly']=[mon[k] for k in sorted(mon)]
    end_w=w.dt.max().normalize(); keep=end_w-pd.Timedelta(days=120)
    dr={(r['d'],r['h']):r for r in W['daily_recent']}
    for r in w[w.dt>=keep].itertuples():
        row={'d':r.dt.strftime('%m-%d'),'h':round(r.dt.hour+r.dt.minute/60,1),'w':round(float(r.wt),1)}
        if pd.notna(r.fat): row.update(fat=round(float(r.fat),1),mu=round(float(r.mus),1),bf=round(float(r.bf),1))
        if pd.notna(r.hyd): row['hyd']=round(float(r.hyd),1)
        dr[(row['d'],row['h'])]=row
    cut=keep.strftime('%m-%d'); W['daily_recent']=[r for (d,h),r in sorted(dr.items(),key=lambda kv:(kv[0][0] if kv[0][0]<=end_w.strftime('%m-%d') else '0'+kv[0][0],kv[0][1])) if True]
    # records: never auto-overwrite (scale glitches); report candidates
    cy=end_w.year; c=am[(am.dt.dt.year==cy)].dropna(subset=['fat'])
    if len(c):
        b=c.loc[c.bf.idxmin()]; cur=W['records']['best_morning_cy']['bf']
        if b.bf<cur: notes.append(f'CHECK record: morning read {b.dt} shows {b.bf:.1f}% (< stored best {cur}%). Confirm it is not a scale glitch (see glitch_note) before updating records.best_morning_cy.')
    # current-year yearly row from monthly rows, weighted by n
    ym=[m for m in W['monthly'] if m['m'].startswith(str(cy)) and 'fat' in m]
    if ym:
        n=sum(m['n'] for m in ym); wa=lambda k: sum(m[k]*m['n'] for m in ym if k in m)/n
        row={'y':cy,'n':int(n),'w':round(wa('w'),1),'fat':round(wa('fat'),1),'mu':round(wa('mu'),1)}; row['bf']=round(row['fat']/row['w']*100,1)
        if all('hyd' in m for m in ym): row['hyd']=round(wa('hyd'),1)
        W['yearly']=[y for y in W['yearly'] if y['y']!=cy]+[row]
    wk=(w,am)
prev['note']='Maintained from the athletedata connector (Oura + Withings), incrementally merged; originally built from full Oura/Withings exports. Withings monthlies = morning reads (<10:00 local), min 3 reads; Withings pulled in kg and stored in lb. Stress-by-hour and resilience counts come from the original export and are not refreshed by the connector. Cardiovascular age/PWV monthlies from Oura vascular_age after the Dec 2026 switch.'
json.dump(prev,open(SK+'data/oura_withings.json','w'),separators=(',',':'))
print('wrote oura_withings.json; last_updated',prev['last_updated'],'| oura months',len(oura['monthly']),'| withings months',len(W['monthly']))
# ---- fitness.json: monthly_trend + weekly context ----
if APPLY:
    F=json.load(open(SK+'data/fitness.json'))
    if wk is not None:
        w,am=wk
        mt={r['month']:r for r in F['monthly_trend']}
        for k,x in am.groupby('m'):
            if len(x)<3 or x.fat.isna().all(): continue
            if wfirst>pd.Timestamp(k+'-01') and k in mt: continue
            r=mt.get(k,{'month':k}); r.update(weight=round(float(x.wt.mean()),1),fat=round(float(x.fat.mean()),1),muscle=round(float(x.mus.mean()),1),n=int(len(x)))
            r['note']=r.get('note') or 'Morning reads <10:00, min 3; refreshed from athletedata connector.'; mt[k]=r
        F['monthly_trend']=[mt[k] for k in sorted(mt)]
    wl={r['week_start']:r for r in F['weekly_logs']}
    if ends:
        def wk_of(df,c):
            t=df[['day',c]].dropna(); t['ws']=(t.day-pd.to_timedelta((t.day.dt.dayofweek+1)%7,unit='D')).dt.strftime('%Y-%m-%d'); return t.groupby('ws')[c].mean()
        ctx={}
        if sl is not None: ctx['sleep']=wk_of(sl,'score')
        if rd is not None: ctx['readiness']=wk_of(rd,'score')
        if ac is not None: ctx['activity']=wk_of(ac,'score')
        if wk is not None:
            a=wk[1].dropna(subset=['bf']).copy(); a['ws']=(a.dt-pd.to_timedelta((a.dt.dt.dayofweek+1)%7,unit='D')).dt.strftime('%Y-%m-%d'); ctx['morning_avg_bf_pct']=a.groupby('ws').bf.mean()
        first_ws=(first-pd.to_timedelta((first.dayofweek+1)%7,unit='D')).strftime('%Y-%m-%d')
        weeks=sorted(set().union(*[set(s.index) for s in ctx.values()]))
        for ws in weeks:
            if ws==first_ws and first.dayofweek!=6 and ws in wl: continue  # partial first week: keep stored values
            r=wl.get(ws) or {'week_start':ws,'sleep_hours':None,'withings':None,'intensity':None,'pull_ups':None,'chin_ups':None,'sessions':[],'summary':'Context from athletedata connector only; no sessions logged.'}
            for k,s in ctx.items():
                if ws in s.index: r[k]=round(float(s[ws]),1)
            wl[ws]=r
        F['weekly_logs']=[wl[k] for k in sorted(wl)]
    F['last_updated']=str(pd.Timestamp.today().date()); json.dump(F,open(SK+'data/fitness.json','w'),indent=1); print('updated fitness.json monthly_trend + weekly_logs context')
if EMBED:
    sig=json.load(open(SK+'data/fitness.json'))['oura'].get('signals',{})
    OW={'oura':{**prev['oura'],'signals':sig},'withings':prev['withings']}
    s=open(SK+'fitness_tracker.jsx').read(); a=s.index('const OW = '); e=s.index(';\n',a)
    open(SK+'fitness_tracker.jsx','w').write(s[:a]+'const OW = '+json.dumps(OW,separators=(',',':'))+s[e:]); print('embedded OW into fitness_tracker.jsx')
for n in notes: print('NOTE:',n)
