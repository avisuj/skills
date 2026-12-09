#!/usr/bin/env python3
"""Merge validated lattice sheet rows into the existing workbook store format.

Usage: lattice_to_record.py <sheets.json> <company> <YYYY-MM-DD> <work_dir>
The input is an object mapping the four required sheet names to arrays of text rows.
"""
import datetime
import json
import re
import sys
from pathlib import Path

source, company, date, work = sys.argv[1:5]
datetime.date.fromisoformat(date)
slug = re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-")
if not slug:
    raise ValueError("Company must yield a nonempty slug")
sheets = json.loads(Path(source).read_text(encoding="utf-8"))
required = {"Lattice", "Scenarios", "Company Profile", "Source Log"}
if not isinstance(sheets, dict) or not required.issubset(sheets):
    raise ValueError("Input must contain the four required sheets")
for name, rows in sheets.items():
    if not isinstance(name, str) or not isinstance(rows, list) or not rows:
        raise ValueError("Each sheet must have a name and nonempty rows")
    if any(not isinstance(row, list) or any(not isinstance(cell, str) for cell in row) for row in rows):
        raise ValueError("Sheet rows must be arrays of text cells")
path = Path(work) / "data" / "workbooks.json"
path.parent.mkdir(parents=True, exist_ok=True)
doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
items = [item for item in doc.get("workbooks", []) if item.get("slug") != slug]
items.append({"slug": slug, "company": company, "date": date, "sheets": sheets})
doc["workbooks"] = items
path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
print(f"{slug}: {sum(len(rows) for rows in sheets.values())} rows in {len(sheets)} sheets")
