#!/usr/bin/env python3
"""Build the Wealth Ledger dashboard from the template and data/financial_data.json.

usage: python3 scripts/build_dashboard.py <work_dir> <out.html>
The household name comes from the profile record (a line "Household: <name>" in data/profile.md).
"""
import json, os, re, subprocess, sys
W = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); TPL = os.path.join(os.path.dirname(HERE), 'dashboard_template.html')
data = json.load(open(W + 'data/financial_data.json'))
house = ''
if os.path.exists(W + 'data/profile.md'):
    m = re.search(r'^\s*[-*]?\s*Household:\s*(.+)$', open(W + 'data/profile.md').read(), re.M)
    if m: house = m.group(1).strip()
s = open(TPL, encoding='utf-8').read()
a = s.index('/* ===== FINANCIAL_DATA_START ===== */'); b = s.index('/* ===== FINANCIAL_DATA_END ===== */')
s = s[:a] + '/* ===== FINANCIAL_DATA_START ===== */\nconst FINANCIAL_DATA = ' + json.dumps(data, ensure_ascii=False) + ';\n' + s[b:]
if house:
    s = s.replace('<title>Wealth Ledger</title>', f'<title>{house} — Wealth Ledger</title>').replace('<span id="household"></span>', f' — {house}')
open(OUT, 'w', encoding='utf-8').write(s)
blob = s[s.index('const FINANCIAL_DATA = ') + 23: s.index(';\n/* ===== FINANCIAL_DATA_END')]
json.loads(blob)
print(json.dumps({"built": OUT, "bytes": len(s), "json_ok": True}))
