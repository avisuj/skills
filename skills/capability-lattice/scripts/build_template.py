#!/usr/bin/env python3
"""Rebuild templates/capability-lattice-template.xlsx from the layout SKILL.md defines.

usage: python3 skills/capability-lattice/scripts/build_template.py
Run it after changing the lattice columns, the scenario columns or the brand in references/ORG.md,
then commit the regenerated workbook. The workbook is blank: never commit a populated copy.
"""
import os
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'templates', 'capability-lattice-template.xlsx')
FONT = 'Century Gothic'
NAVY, CREAM, WHITE = '0C193A', 'EDEADF', 'FFFFFF'
HIGH, MED, LOW = '005DE8', '00B3E2', '9EE0EF'
TINT = dict(initiative='F6F4EE', contact='EEF7E8', warm='E6F7FB', play=CREAM, usd='E5EFFD')

COLUMNS = ['Summarize Context', 'Draft Content', 'Role-Based Assist', 'Operational Insight',
           'Workflow Assist', 'Data Unify', 'Process Orchestrate']
LAYER = ['D365 native Copilot'] * 2 + ['D365 + Copilot Studio'] * 3 + ['D365 + Power Platform / Azure AI Foundry'] * 2
GROUPS = [('GROWTH + SERVICE', 3), ('SITE + FINANCE', 3), ('DATA + JOURNEYS', 2)]  # 8 priority areas; delete extras

SCENARIO_COLS = [  # (header, width, tint key or None)
    ('Scenario #', 10, None), ('Lattice Reference (Row × Column)', 30, None), ('Value Score', 9, None),
    ('Company Initiative (company\'s own words + source)', 34, 'initiative'), ('Persona', 22, None),
    ('Contact Name', 22, 'contact'), ('Contact Email', 28, 'contact'), ('LinkedIn', 28, 'contact'),
    ('Warm Path (YouSpot) — internal, delete before sharing', 30, 'warm'), ('I want to…', 34, None),
    ('Technology (product, feature, Roadmap ID, status, GA date)', 38, None), ('Play', 20, 'play'),
    ('Success is when…', 30, None), ('# Users Impacted', 11, None), ('Business Impact / ROI', 30, None),
    ('Est. Annual $ Impact (tag Est. or Modeled)', 18, 'usd'), ('Calculation Basis', 40, 'usd'),
    ('Impact (H/M/L)', 10, None), ('Difficulty (L/M/H)', 11, None),
]

PROFILE = ['Company', 'Website', 'Industry', 'Revenue', 'Employees', 'Funding / Ownership', 'ERP (source)', 'CRM (source)',
           'Microsoft Footprint', 'Active Signals', 'Hiring Signals', 'Top Strategic Priority 1 (source)',
           'Top Strategic Priority 2 (source)', 'Top Strategic Priority 3 (source)']
PROFILE += [f'ERP/CRM AI note: {g.title()}' for g, _ in GROUPS] + ['ZoomInfo Company ID', 'Run Date']

SOURCE_COLS = [('#', 5), ('Citation', 34), ('Description', 44), ('URL', 44), ('Date', 12), ('Tier (1/2)', 10),
               ('Notes (roadmap ?id= link, contact accuracy score, ZoomInfo/YouSpot call)', 44)]

LEGEND = [
    ('High', 'Explicit company priority + known pain + clear fit. Cell text: LABEL (high)', HIGH, WHITE),
    ('Medium', 'Adjacent or implied. Conflicting evidence scores medium. Cell text: LABEL (medium)', MED, '000000'),
    ('Low', 'Plausible but unconfirmed. Cell text: LABEL (low)', LOW, '000000'),
    ('None', 'Blank cell. No scenario may come from a none cell', WHITE, '000000'),
    ('★', 'The 1-2 highest-value cells in a row. Write it before the label (★ TRIAGE (high)). Every ★ cell must appear as a scenario and ranks ahead of every non-★ scenario', None, None),
    ('Agent label', '1-2 word ALL-CAPS name derived from a roadmap feature (TRIAGE, RECONCILE, SPEND; never ASSIST, BOT, TOOL)', None, None),
    ('Technology layer', 'Columns 1-2: D365 native Copilot. 3-5: D365 + Copilot Studio. 6-7: D365 + Power Platform / Azure AI Foundry', None, None),
    ('Value Score', 'Priority Area Strength × 0.40 + Cell Intensity × 0.35 + Roadmap Match × 0.25, each 3/2/1. Rank ★ scenarios first, then the rest, each by score', None, None),
    ('Est. / Modeled', '(Est.) by default; (Modeled — disclosed data) only when base, rate and % all come from company disclosures. Show the formula with numbers in Calculation Basis', None, None),
    ('Tier 1', 'IR filings, earnings calls, newsroom, homepage, leadership interviews. At least 8 sources, at least 60% Tier 1', None, None),
    ('Tier 2', 'ZoomInfo, YouSpot: corroborate only, never alone justify a high cell', None, None),
    ('Rule', 'Every scenario must cite a lattice cell and an initiative the company itself named', None, None),
    ('Private', 'Warm Path and internal-note content never go in a customer-facing copy; delete that column before sharing', None, None),
]


def fill(hex_): return PatternFill('solid', fgColor=hex_)
def font(**kw): return Font(name=FONT, **kw)


def header(ws, row, labels, widths=None):
    for j, label in enumerate(labels, 1):
        c = ws.cell(row, j, label); c.font = font(bold=True, color=WHITE); c.fill = fill(NAVY)
        c.alignment = Alignment(wrap_text=True, vertical='center')
        if widths: ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    ws.row_dimensions[row].height = 34


def build():
    wb = Workbook()

    # ---- Lattice
    ws = wb.active; ws.title = 'Lattice'
    header(ws, 1, ['Priority Area', 'KPI / Benchmark (quantified)', 'Rationale (company-specific, with source)'] + COLUMNS,
           [30, 30, 46] + [18] * 7)
    ws.cell(2, 1, 'Technology layer').font = font(italic=True, color=NAVY)
    for j, t in enumerate(LAYER, 4):
        c = ws.cell(2, j, t); c.font = font(italic=True, size=8, color=NAVY); c.alignment = Alignment(wrap_text=True, vertical='center')
    for j in range(1, 11): ws.cell(2, j).fill = fill('F6F4EE')
    ws.row_dimensions[2].height = 36
    r = 3
    for name, n in GROUPS:
        for j in range(1, 11): ws.cell(r, j).fill = fill(CREAM)
        ws.cell(r, 1, name).font = font(bold=True, color=NAVY); r += 1
        for _ in range(n):
            for j in range(1, 11):
                c = ws.cell(r, j); c.font = font(bold=(j == 1)); c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if j > 3 else None)
            ws.row_dimensions[r].height = 64; r += 1
    last = r - 1
    rng = f'D3:J{last}'
    for word, bg, fg in (('(high)', HIGH, WHITE), ('(medium)', MED, '000000'), ('(low)', LOW, '000000')):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'ISNUMBER(SEARCH("{word}",D3))'], fill=fill(bg), font=Font(name=FONT, bold=True, color=fg)))
    ws.freeze_panes = 'D3'

    # ---- Scenarios
    ws = wb.create_sheet('Scenarios')
    header(ws, 1, [h for h, _, _ in SCENARIO_COLS], [w for _, w, _ in SCENARIO_COLS])
    for i in range(1, 13):  # keep the top 10-12
        for j, (h, _, tint) in enumerate(SCENARIO_COLS, 1):
            c = ws.cell(i + 1, j, i if j == 1 else None)
            c.font = font(bold=(j == 1), italic=(tint in ('contact', 'warm')), size=9 if tint in ('contact', 'warm') else 10)
            c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='right' if tint == 'usd' and j == 16 else None)
            if tint: c.fill = fill(TINT[tint])
    last = 13
    dv = DataValidation(type='list', formula1='"H,M,L"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'R2:R{last}')
    dv = DataValidation(type='list', formula1='"L,M,H"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'S2:S{last}')
    for word, bg, fg in (('H', HIGH, WHITE), ('M', MED, '000000'), ('L', LOW, '000000')):
        ws.conditional_formatting.add(f'R2:R{last}', FormulaRule(formula=[f'R2="{word}"'], fill=fill(bg), font=Font(name=FONT, color=fg)))
    for word, bg in (('L', '7AC14C'), ('M', CREAM), ('H', '061E82')):
        ws.conditional_formatting.add(f'S2:S{last}', FormulaRule(formula=[f'S2="{word}"'], fill=fill(bg), font=Font(name=FONT, color=WHITE if word == 'H' else '000000')))
    ws.freeze_panes = 'C2'

    # ---- Company Profile
    ws = wb.create_sheet('Company Profile')
    header(ws, 1, ['Field', 'Value'], [34, 90])
    for i, k in enumerate(PROFILE, 2):
        a = ws.cell(i, 1, k); a.font = font(bold=True); a.fill = fill(CREAM)
        b = ws.cell(i, 2); b.font = font(); b.alignment = Alignment(wrap_text=True, vertical='top')

    # ---- Source Log
    ws = wb.create_sheet('Source Log')
    header(ws, 1, [h for h, _ in SOURCE_COLS], [w for _, w in SOURCE_COLS])
    for i in range(1, 21):
        ws.cell(i + 1, 1, i).font = font()
        for j in range(2, 8): ws.cell(i + 1, j).font = font(); ws.cell(i + 1, j).alignment = Alignment(wrap_text=True, vertical='top')
    dv = DataValidation(type='list', formula1='"1,2"', allow_blank=True); ws.add_data_validation(dv); dv.add('F2:F21')
    ws.freeze_panes = 'A2'

    # ---- Legend
    ws = wb.create_sheet('Legend')
    header(ws, 1, ['Item', 'Meaning'], [22, 110])
    for i, (k, v, bg, fg) in enumerate(LEGEND, 2):
        a = ws.cell(i, 1, k); a.font = font(bold=True, color=fg or '000000')
        if bg: a.fill = fill(bg)
        b = ws.cell(i, 2, v); b.font = font(); b.alignment = Alignment(wrap_text=True, vertical='top')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT); print('wrote', os.path.normpath(OUT))


if __name__ == '__main__':
    build()
