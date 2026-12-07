#!/usr/bin/env python3
"""Keep the Fitness Tracker page in step with the fitness data before the store is saved.

usage: python3 scripts/check_tracker.py <work_dir> [--fix]

The page draws data/tracker.json (store records tracker-meta, tracker-weeks); the skill's analysis
lives in data/fitness.json. The tracker's monthly rows are a curated subset, so old gaps are fine,
but the recent ones must match. Reports, and with --fix repairs:
  - months from the last 6 of fitness monthly_trend missing from tracker MONTHLY (added),
  - months from the last 6 of the connector's Oura monthly (oura_withings.json; else fitness oura.monthly)
    missing from or different in OURA_MONTHLY (added/updated),
Reports only (a judgment, not auto-fixed):
  - goals whose `current` differs between fitness.goals and tracker GOALS,
  - goal ids present in one and not the other.
Exit code 1 while anything is left to fix, so a refresh doesn't save a page that disagrees with its data.
"""
import json, sys
W = sys.argv[1].rstrip('/') + '/'; FIX = '--fix' in sys.argv
F = json.load(open(W + 'data/fitness.json')); T = json.load(open(W + 'data/tracker.json'))
issues, fixed = [], []

tm = {r['m']: r for r in T.get('MONTHLY', [])}
for r in [x for x in F.get('monthly_trend', []) if x.get('fat') is not None and x.get('muscle') is not None][-6:]:
    if r['month'] not in tm:
        row = {'m': r['month'], 'w': r['weight'], 'fat': r['fat'], 'mu': r['muscle']}
        if FIX: T['MONTHLY'].append(row); fixed.append(f"MONTHLY + {r['month']}")
        else: issues.append(f"MONTHLY is missing {r['month']} ({r['weight']} lb / {r['fat']} fat / {r['muscle']} muscle)")
T['MONTHLY'].sort(key=lambda r: r['m'])

to = {r['m']: r for r in T.get('OURA_MONTHLY', [])}
# Oura monthly truth: the connector data (oura_withings.json, refreshed each run), else fitness.oura.monthly.
try:
    src = [{'month': r['m'], 'sleep': r.get('sl'), 'readiness': r.get('rd'), 'activity': r.get('ac')}
           for r in json.load(open(W + 'data/oura_withings.json'))['oura']['monthly']]
except (FileNotFoundError, KeyError):
    src = F.get('oura', {}).get('monthly', [])
for r in src[-6:]:
    want = {'m': r['month'], 'sleep': r.get('sleep'), 'readiness': r.get('readiness'), 'activity': r.get('activity')}
    have = to.get(r['month'])
    if have != want:
        if FIX:
            if have: T['OURA_MONTHLY'][T['OURA_MONTHLY'].index(have)] = want
            else: T['OURA_MONTHLY'].append(want)
            fixed.append(f"OURA_MONTHLY {'~' if have else '+'} {r['month']}")
        else: issues.append(f"OURA_MONTHLY {r['month']}: tracker {have} vs data {want}")
T['OURA_MONTHLY'].sort(key=lambda r: r['m'])

fg = {g['id']: g for g in F.get('goals', [])}; tg = {g['id']: g for g in T.get('GOALS', [])}
for gid in sorted(set(fg) | set(tg)):
    if gid not in fg or gid not in tg: issues.append(f"goal {gid} is only in {'fitness' if gid in fg else 'tracker'}"); continue
    if str(fg[gid].get('current')) != str(tg[gid].get('current')):
        issues.append(f"goal {gid}: fitness current {fg[gid].get('current')!r} vs tracker {tg[gid].get('current')!r}; set both to the right value")

if FIX and fixed: json.dump(T, open(W + 'data/tracker.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({"fixed": fixed, "left": issues}, indent=1))
sys.exit(1 if issues else 0)
