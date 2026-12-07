"""Build data/oura_withings.json from the full Oura daily CSV exports and Withings weight.csv,
then optionally embed it in fitness_tracker.jsx.
Usage: python3 scripts/build_oura_withings.py <uploads_dir> <skill_dir> [--embed]
Expects Oura files (semicolon-separated): dailysleep, dailyreadiness, dailyactivity, dailystress,
dailyresilience, dailyspo2, dailycardiovascularage, dailysmoothedcardiovascularage, daytimestress,
plus Withings weight.csv. fitness.json oura.signals is embedded alongside."""
import sys, os, re
import pandas as pd, numpy as np, json
U=sys.argv[1].rstrip('/')+'/'; SK=sys.argv[2].rstrip('/')+'/'; EMBED='--embed' in sys.argv
WONLY=not os.path.exists(U+'dailysleep.csv')  # Withings-only refresh: keep existing oura block
if not WONLY:
    rd=lambda f: pd.read_csv(U+f+'.csv',sep=';')
    def contrib(df,col='contributors'):
        c=pd.DataFrame([json.loads(x) if isinstance(x,str) else {} for x in df[col]],index=df.index)
        return c.apply(pd.to_numeric,errors='coerce')
    sl=rd('dailysleep'); sl=pd.concat([sl,contrib(sl).add_prefix('c_')],axis=1)
    re_=rd('dailyreadiness'); re_=pd.concat([re_,contrib(re_).add_prefix('c_')],axis=1)
    ac=rd('dailyactivity'); ac=pd.concat([ac,contrib(ac).add_prefix('c_')],axis=1)
    for x in (sl,re_,ac): x['day']=pd.to_datetime(x['day'])
    sp=rd('dailyspo2'); sp['day']=pd.to_datetime(sp.day); sp['spo']=sp.spo2_percentage.str.extract(r'([\d.]+)').astype(float); sp.loc[sp.spo<=0,'spo']=np.nan
    cv=rd('dailysmoothedcardiovascularage'); cv['day']=pd.to_datetime(cv.day)
    cv2=rd('dailycardiovascularage'); cv2['day']=pd.to_datetime(cv2.day)
    stv=rd('dailystress'); stv['day']=pd.to_datetime(stv.day)
    res=rd('dailyresilience'); res['day']=pd.to_datetime(res.day)
    dts=pd.read_csv(U+'daytimestress.csv',sep=';'); dts['ts']=pd.to_datetime(dts.timestamp,utc=True).dt.tz_convert('America/Chicago').dt.tz_localize(None)
    mo=lambda df: df.day.dt.strftime('%Y-%m')
    cvn=cv.dropna(subset=['cardiovascular_age']); pwn=cv.dropna(subset=['pulse_wave_velocity'])
    M=pd.DataFrame({'sl':sl.groupby(mo(sl)).score.mean(),'rd':re_.groupby(mo(re_)).score.mean(),'ac':ac.groupby(mo(ac)).score.mean(),
     'st':ac.groupby(mo(ac)).steps.mean(),'acal':ac.groupby(mo(ac)).active_calories.mean(),
     'hi':ac.groupby(mo(ac)).high_activity_time.mean()/60,'med':ac.groupby(mo(ac)).medium_activity_time.mean()/60,'low':ac.groupby(mo(ac)).low_activity_time.mean()/60,
     'sed':ac.groupby(mo(ac)).sedentary_time.mean()/3600,'tmp':re_.groupby(mo(re_)).temperature_deviation.mean(),
     'tim':sl.groupby(mo(sl)).c_timing.mean(),'deep':sl.groupby(mo(sl)).c_deep_sleep.mean(),'tot':sl.groupby(mo(sl)).c_total_sleep.mean(),'eff':sl.groupby(mo(sl)).c_efficiency.mean(),'rem':sl.groupby(mo(sl)).c_rem_sleep.mean(),
     'spo':sp.groupby(mo(sp)).spo.mean(),'bdi':sp.groupby(mo(sp)).breathing_disturbance_index.mean(),
     'cva':cvn.groupby(mo(cvn)).cardiovascular_age.mean(),'pwv':pwn.groupby(mo(pwn)).pulse_wave_velocity.mean(),
     'strs':stv.assign(f=(stv.day_summary=='stressful')).groupby(mo(stv)).f.sum(),'rst':stv.assign(f=(stv.day_summary=='restored')).groupby(mo(stv)).f.sum()})
    M['stn']=stv.groupby(mo(stv)).size()
    mon=[]
    for k,r in M.iterrows():
        row={'m':k}
        for c,v in r.items():
            if pd.notna(v): row[c]=round(float(v),2) if c in('pwv','tmp') else round(float(v),1)
        mon.append(row)
    end=sl.day.max()
    def win(df,cols,a,b):
        x=df[(df.day>end-pd.Timedelta(days=a))&(df.day<=end-pd.Timedelta(days=b))]
        return {c[2:]:(round(float(x[c].mean()),1) if x[c].notna().any() else None) for c in cols}
    def block(df,cols): return {'last30':win(df,cols,30,0),'prior30':win(df,cols,60,30),'lifetime':{c[2:]:(round(float(df[c].mean()),1) if df[c].notna().any() else None) for c in cols}}
    cols=lambda df:[c for c in df.columns if c.startswith('c_')]
    contr={'sleep':block(sl,cols(sl)),'readiness':block(re_,cols(re_)),'activity':block(ac,cols(ac))}
    def agg(x): return {'steps':int(round(x.steps.mean())),'acal':int(round(x.active_calories.mean())),'tcal':int(round(x.total_calories.mean())),'hi':round(float(x.high_activity_time.mean()/60),1),'med':round(float(x.medium_activity_time.mean()/60),1),'low':round(float(x.low_activity_time.mean()/60),1),'sed':round(float(x.sedentary_time.mean()/3600),1),'dist':round(float(x.equivalent_walking_distance.mean()/1609.34),1),'alerts':round(float(x.inactivity_alerts.mean()),1),'score':round(float(x.score.mean()),1)}
    w_=lambda a,b: ac[(ac.day>end-pd.Timedelta(days=a))&(ac.day<=end-pd.Timedelta(days=b))]
    actwin={'last30':agg(w_(30,0)),'prior30':agg(w_(60,30)),'lifetime':agg(ac)}
    d0=end-pd.Timedelta(days=119)
    D=pd.DataFrame(index=pd.date_range(d0,end))
    D['sl']=sl.set_index('day').score; D['rd']=re_.set_index('day').score; D['ac']=ac.set_index('day').score; D['st']=ac.set_index('day').steps
    D['tmp']=re_.set_index('day').temperature_deviation; D['spo']=sp.set_index('day').spo; D['bdi']=sp.set_index('day').breathing_disturbance_index; D['cva']=cv2.set_index('day').vascular_age
    s2=stv.set_index('day'); D['rec']=(s2.recovery_high/3600).round(1); D['str']=(s2.stress_high/3600).round(1); D['sum']=s2.day_summary
    D['res']=res.set_index('day').level
    dd=[]
    for k,r in D.iterrows():
        row={'d':k.strftime('%m-%d')}
        for c,v in r.items():
            if pd.notna(v): row[c]=(round(float(v),2) if isinstance(v,(float,np.floating,int,np.integer)) else str(v))
        dd.append(row)
    l=dts[dts.ts>end-pd.Timedelta(days=90)]
    hp=l.groupby(l.ts.dt.hour).agg(stress=('stress_value','mean'),rec=('recovery_value','mean'),n=('stress_value','count')).round(1)
    hour=[{'h':int(h),'stress':float(r.stress),'rec':float(r.rec),'n':int(r.n)} for h,r in hp.iterrows()]
    rc=lambda a:{k:int(v) for k,v in res[(res.day>end-pd.Timedelta(days=a))&(res.day<=end)].level.value_counts().items()}
    resil={'d30':rc(30),'d90':rc(90),'all':{k:int(v) for k,v in res.level.value_counts().items()}}

w=pd.read_csv(U+'weight.csv'); w.columns=['dt','wt','fat','bone','mus','hyd','c']; w['dt']=pd.to_datetime(w.dt); w=w.sort_values('dt'); _full=w.dropna(subset=['fat']).dt; w=w[~(w.fat.isna()&w.dt.apply(lambda t:((_full-t).abs()<pd.Timedelta(minutes=10)).any()))];  # drop weight-only reads that duplicate a full read
w['bf']=w.fat/w.wt*100
am=w[w.dt.dt.hour<10].copy(); am['m']=am.dt.dt.strftime('%Y-%m')
wm=am.groupby('m').agg(n=('wt','size'),w=('wt','mean'),fat=('fat','mean'),mu=('mus','mean'),bone=('bone','mean'),hyd=('hyd','mean')); wm=wm[wm.n>=3]; wm['bf']=wm.fat/wm.w*100
wmon=[]
for k,r in wm.iterrows():
    row={'m':k,'n':int(r.n),'w':round(float(r.w),1)}
    if pd.notna(r.fat): row.update(fat=round(float(r.fat),1),mu=round(float(r.mu),1),bf=round(float(r.bf),1))
    if pd.notna(r.bone): row['bone']=round(float(r.bone),1)
    if pd.notna(r.hyd): row['hyd']=round(float(r.hyd),1)
    wmon.append(row)
wd=w[w.dt>=w.dt.max().normalize()-pd.Timedelta(days=120)]
wdaily=[]
for r in wd.itertuples():
    row={'d':r.dt.strftime('%m-%d'),'h':round(r.dt.hour+r.dt.minute/60,1),'w':float(r.wt)}
    if pd.notna(r.fat): row.update(fat=float(r.fat),mu=float(r.mus),bf=round(float(r.bf),1))
    if pd.notna(r.hyd): row['hyd']=float(r.hyd)
    wdaily.append(row)
CY=w.dt.max().year
y26=w[(w.dt>=f'{CY}-01-01')&(w.dt.dt.hour<10)].dropna(subset=['fat'])
r=y26.loc[y26.bf.idxmin()]
bm=min([m for m in wmon if 'bf' in m],key=lambda m:m['bf'])
recs={'best_morning_cy':{'bf':round(float(r['bf']),1),'d':str(r['dt'].date()),'fat':float(r['fat']),'mu':float(r['mus']),'w':float(r['wt'])},
 'best_month':{'m':bm['m'],'bf':bm['bf'],'fat':bm['fat'],'mu':bm['mu']},
 'glitch_note':'Single reads can glitch: 12.5% on 2021-09-13 and 15.0% on 2024-07-25 were each followed minutes later by 27.5% and 23.9%. Records here use current-year morning reads and monthly means only.'}
am['y']=am.dt.dt.year; yy=am.groupby('y').agg(n=('wt','size'),w=('wt','mean'),fat=('fat','mean'),mu=('mus','mean'),hyd=('hyd','mean')); yy['bf']=yy.fat/yy.w*100
yearly=[]
for k,r in yy.iterrows():
    row={'y':int(k),'n':int(r.n),'w':round(float(r.w),1)}
    if pd.notna(r.fat): row.update(fat=round(float(r.fat),1),mu=round(float(r.mu),1),bf=round(float(r.bf),1))
    if pd.notna(r.hyd): row['hyd']=round(float(r.hyd),1)
    yearly.append(row)
if WONLY:
    prev=json.load(open(SK+'data/oura_withings.json')); oura_blk=prev['oura']; lu=prev['last_updated']; note0=prev['note']
else:
    oura_blk={'monthly':mon,'contributors':contr,'activity_windows':actwin,'daily_120':dd,'stress_by_hour_90d':hour,'resilience':resil}; lu=str(end.date()); note0=None
out={'last_updated':lu,'note':note0 or ('Built from full Oura daily exports (through '+str(end.date())+') and Withings weight.csv (through '+str(w.dt.max().date())+'). Withings monthlies = morning reads (<10:00), min 3 reads. Oura contributor/activity windows end '+str(end.date())+'. Zero SpO2 readings excluded (sensor dropouts). Hour-of-day stress profile uses America/Chicago local time.'),
 'oura':oura_blk,
 'withings':{'monthly':wmon,'daily_recent':wdaily,'records':recs,'yearly':yearly}}
json.dump(out,open(SK+'data/oura_withings.json','w'),separators=(',',':'))
print('wrote',SK+'data/oura_withings.json',os.path.getsize(SK+'data/oura_withings.json'),'bytes;',len(oura_blk['monthly']),'oura months,',len(wmon),'withings months; data through',lu)
if EMBED:
    sig=json.load(open(SK+'data/fitness.json'))['oura'].get('signals',{})
    OW={'oura':{**out['oura'],'signals':sig},'withings':out['withings']}
    s=open(SK+'fitness_tracker.jsx').read(); a=s.index('const OW = '); e=s.index(';\n',a)
    s=s[:a]+'const OW = '+json.dumps(OW,separators=(',',':'))+s[e:]
    open(SK+'fitness_tracker.jsx','w').write(s); print('embedded OW into fitness_tracker.jsx')
