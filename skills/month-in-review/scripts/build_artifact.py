"""Splice data/reviews.json into month_in_review_template.html and write the artifact.
Usage: python3 scripts/build_artifact.py <skill_dir> <output_html>
Validates the data first; exits non-zero with a message if anything is wrong."""
import json, re, sys, os
SK=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2]
d=json.load(open(SK+'data/reviews.json'))
errs=[]
keys={m['key'] for m in d['metric_defs']}
seen=set()
for m in d['months']:
    k=m.get('month','')
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',k): errs.append(f'bad month key {k!r}')
    if k in seen: errs.append(f'duplicate month {k}')
    seen.add(k)
    if m.get('status') not in ('full','partial','metrics_only'): errs.append(f'{k}: bad status')
    for mk in (m.get('metrics') or {}):
        if mk not in keys: errs.append(f'{k}: metric {mk!r} not in metric_defs')
    for dom,x in (m.get('drift') or {}).items():
        if dom not in d['domains']: errs.append(f'{k}: unknown domain {dom}')
        if x.get('status') not in ('honored','mixed','drifted','stalled','unknown'): errs.append(f'{k}: bad drift status for {dom}')
    for q in m.get('open_questions',[]):
        if q.get('status','open') not in ('open','resolved','dropped','deepened'): errs.append(f'{k}: bad question status')
for y in d.get('year_reviews',[]):
    if not re.fullmatch(r'\d{4}',str(y.get('year',''))) or not y.get('one_line'): errs.append(f'bad year_review {y.get("year")!r}')
for y,am in (d.get('annual_metrics') or {}).items():
    for mk in am:
        if mk not in keys: errs.append(f'annual {y}: metric {mk!r} not in metric_defs')
for m in d['months']:
    for w in m.get('writing',[]):
        if not w.get('date') or not w.get('title') or not w.get('url'): errs.append(f"{m['month']}: writing entry needs date, title, url")
gids=set(); sids=set()
GS=('on_track','behind','stalled','overdue','done','dropped','gated','unknown'); CATS=('is_it_a_goal','push_harder','new_goals','will_it_get_me_there')
for g in d.get('goals',[]):
    if g['id'] in gids or g['id'] in sids: errs.append(f"duplicate goal id {g['id']}")
    gids.add(g['id'])
    if g.get('level') not in (1,2): errs.append(f"{g['id']}: level must be 1 (north star) or 2 (goal)")
    if g.get('area') not in ('family','finance','wholeness','sales','legacy'): errs.append(f"{g['id']}: bad area")
    for tk in ('outcome','measurable','dated','controllable'):
        if g.get('tests',{}).get(tk) not in (True,False,'partly'): errs.append(f"{g['id']}: tests.{tk} must be true, false or 'partly'")
    for s_ in g.get('supports',[]):
        if s_['id'] in gids or s_['id'] in sids: errs.append(f"duplicate support id {s_['id']}")
        sids.add(s_['id'])
        if s_.get('kind') not in ('practice','milestone','rule','decision'): errs.append(f"{s_['id']}: support kind must be practice, milestone, rule or decision")
for m in d['months']:
    ga=m.get('goals_audit')
    if not ga: continue
    for x in ga.get('goals',[]):
        if x['id'] not in gids: errs.append(f"{m['month']}: goals_audit goal {x['id']} not in register")
        if x.get('status') not in GS: errs.append(f"{m['month']}: bad status {x.get('status')!r}")
    for x in ga.get('supports',[]):
        if x['id'] not in sids: errs.append(f"{m['month']}: goals_audit support {x['id']} not in register")
        if x.get('status') not in GS: errs.append(f"{m['month']}: bad status {x.get('status')!r}")
    cats=set()
    for q in ga.get('questions',[]):
        if q.get('category') not in CATS: errs.append(f"{m['month']}: bad question category {q.get('category')!r}")
        cats.add(q.get('category'))
    if len(ga.get('questions',[]))<4 or cats!=set(CATS): errs.append(f"{m['month']}: goals_audit needs 4-7 questions covering all four categories")
idp=d.get('idp')
if idp:
    if not os.path.exists(SK+'data/idp.md'): errs.append('idp is set but data/idp.md is missing')
    for c in idp.get('chapters',[]):
        if not re.fullmatch(r'\d{4}-\d{2}',c.get('month','')): errs.append(f"idp chapter has bad month {c.get('month')!r}")
for sn in (d.get('reading') or {}).get('snapshots',[]):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',sn.get('date','')): errs.append(f"reading snapshot has bad date {sn.get('date')!r}")
for m in d['months']:
    r=m.get('reading')
    if r:
        for k in ('finished','started'):
            for x in r.get(k,[]) or []:
                if not x.get('title') or not x.get('date'): errs.append(f"{m['month']}: reading.{k} entry needs title and date")
ob=d.get('obituary')
if ob:
    if not os.path.exists(SK+'data/obituary.md'): errs.append('obituary is set but data/obituary.md is missing')
    if ob.get('status') not in ('draft','final'): errs.append('obituary status must be draft or final')
    for k in ('version','last_revised'):
        if not ob.get(k): errs.append(f'obituary needs {k}')
if errs:
    print('VALIDATION FAILED'); [print(' -',e) for e in errs]; sys.exit(1)
html=open(SK+'month_in_review_template.html').read()
a='/* ===== REVIEW_DATA_START ===== */'; b='/* ===== REVIEW_DATA_END ===== */'
i=html.index(a)+len(a); j=html.index(b)
html=html[:i]+'\nconst REVIEW_DATA = '+json.dumps(d,ensure_ascii=False)+';\n'+html[j:]
os.makedirs(os.path.dirname(OUT) or '.',exist_ok=True)
i2=html.index('/* ===== IDP_DOC_START ===== */')+len('/* ===== IDP_DOC_START ===== */'); j2=html.index('/* ===== IDP_DOC_END ===== */')
idp_text=open(SK+'data/idp.md',encoding='utf-8').read() if os.path.exists(SK+'data/idp.md') else ''
html=html[:i2]+'\nconst IDP_DOC = '+json.dumps(idp_text,ensure_ascii=False)+';\n'+html[j2:]
i3=html.index('/* ===== OBIT_DOC_START ===== */')+len('/* ===== OBIT_DOC_START ===== */'); j3=html.index('/* ===== OBIT_DOC_END ===== */')
ob_text=open(SK+'data/obituary.md',encoding='utf-8').read() if os.path.exists(SK+'data/obituary.md') else ''
html=html[:i3]+'\nconst OBIT_DOC = '+json.dumps(ob_text,ensure_ascii=False)+';\n'+html[j3:]
open(OUT,'w').write(html)
print('wrote',OUT,len(html),'bytes;',len(d['months']),'months')
