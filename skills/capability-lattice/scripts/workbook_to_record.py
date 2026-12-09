#!/usr/bin/env python3
"""Turn a finished lattice .xlsx into a store record for the skill-store.

usage: workbook_to_record.py <xlsx> <company> <YYYY-MM-DD> <work_dir>
Writes <work_dir>/data/workbooks.json with {"workbooks":[{"slug","company","date","sheets":{tab:[[cell,...],...]}}]},
merging with any workbooks already assembled there (same slug is replaced, so a re-run bumps rev
and the Account Board refreshes). Cells are text; formulas are not kept.
"""
import sys, os, re, json, openpyxl
xlsx, company, date, work = sys.argv[1:5]
slug = re.sub(r'[^a-z0-9]+', '-', company.lower()).strip('-')
wb = openpyxl.load_workbook(xlsx, data_only=True)
sheets = {ws.title: [["" if c is None else str(c) for c in row] for row in ws.iter_rows(values_only=True)] for ws in wb}
path = os.path.join(work, 'data', 'workbooks.json'); os.makedirs(os.path.dirname(path), exist_ok=True)
doc = json.load(open(path)) if os.path.exists(path) else {}
items = [w for w in doc.get('workbooks', []) if w.get('slug') != slug]
items.append({"slug": slug, "company": company, "date": date, "sheets": sheets})
doc['workbooks'] = items
json.dump(doc, open(path, 'w'), ensure_ascii=False)
print(f"{slug}: {sum(len(v) for v in sheets.values())} rows in {len(sheets)} tabs")
