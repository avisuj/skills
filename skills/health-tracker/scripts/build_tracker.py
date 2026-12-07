#!/usr/bin/env python3
"""Build fitness_tracker.jsx from the template and the assembled data files.

usage: python3 scripts/build_tracker.py <work_dir> <out.jsx> [--bump]
  <work_dir> holds data/tracker.json, data/fitness.json, data/oura_withings.json (from store.py assemble).
  --bump sets DATA_VERSION to vYYYYMMDD<letter> (next letter if today's already used) and saves it
         back into data/tracker.json so the next store split records it.
Constants come from data/tracker.json (DATA_VERSION, GOALS, ROUTINE, RULES, MONTHLY, YOY_SUMMER,
OURA_MONTHLY, WEEKS, HEADER), LIVING_PLAN from fitness.json living_plan.sections, OW from oura_withings.json
(oura + fitness.oura.signals, and withings), the same shape refresh_from_connector.py --embed used.
HEADER may contain {DATA_VERSION}; it is filled in.
"""
import json, os, sys, datetime, string
W = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); TPL = os.path.join(os.path.dirname(HERE), 'fitness_tracker.template.jsx')
T = json.load(open(W + 'data/tracker.json')); F = json.load(open(W + 'data/fitness.json'))
OW = json.load(open(W + 'data/oura_withings.json'))
if '--bump' in sys.argv:
    base = 'v' + datetime.date.today().strftime('%Y%m%d'); cur = T.get('DATA_VERSION', '')
    nxt = base + (string.ascii_lowercase[string.ascii_lowercase.index(cur[-1]) + 1] if cur.startswith(base) and cur[-1].isalpha() else 'a')
    T['DATA_VERSION'] = nxt; json.dump(T, open(W + 'data/tracker.json', 'w'), indent=1, ensure_ascii=False)
j = lambda x: json.dumps(x, ensure_ascii=False)
consts = {k: T.get(k) for k in ['DATA_VERSION', 'GOALS', 'ROUTINE', 'RULES', 'MONTHLY', 'YOY_SUMMER', 'OURA_MONTHLY', 'WEEKS']}
consts['LIVING_PLAN'] = F.get('living_plan', {}).get('sections', [])
consts['HEADER'] = (T.get('HEADER') or '').replace('{DATA_VERSION}', T.get('DATA_VERSION', ''))
block = '/* ===== TRACKER_DATA_START ===== */\n' + '\n'.join(f'const {k} = {j(v)};' for k, v in consts.items()) + '\n/* ===== TRACKER_DATA_END ===== */'
s = open(TPL, encoding='utf-8').read()
a = s.index('/* ===== TRACKER_DATA_START ===== */'); b = s.index('/* ===== TRACKER_DATA_END ===== */') + len('/* ===== TRACKER_DATA_END ===== */')
s = s[:a] + block + s[b:]
# same shape the refresh script embeds: oura (+ fitness signals) and withings only
EMB = {'oura': {**OW.get('oura', {}), 'signals': F.get('oura', {}).get('signals', {})}, 'withings': OW.get('withings', {})}
a = s.index('const OW = '); e = s.index(';\n', a); s = s[:a] + 'const OW = ' + json.dumps(EMB, separators=(',', ':')) + s[e:]
os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True); open(OUT, 'w', encoding='utf-8').write(s)
print(json.dumps({"built": OUT, "data_version": T.get('DATA_VERSION'), "bytes": len(s)}))
