# HTML Design Spec — Capability Lattice Visual

This file defines the exact visual design for the Capability Lattice HTML artifact.
Follow these specifications precisely to match the reference output style.

---

## OVERALL LAYOUT

- Full-width HTML page, dark background
- Single-page artifact, no scrolling required (or minimal)
- Font: Century Gothic, with fallback stack 'Century Gothic', 'URW Gothic', 'Avant Garde', Futura, sans-serif (default brand from `references/ORG.md`; headings Regular, subheads Bold with letter-spacing 0.1em, body Regular)
- Brand: the brand in `references/ORG.md` (default: Quisitive 2026 guide). Full backgrounds use only Knowing Navy, Cutting-Edge Cream, or white; secondary colors are accents only. No AI-generated images or illustrations; icons, if any, are Material Symbols Rounded (weight 300)
- Page padding: 32px
- Max width: 1100px, centered

---

## COLOR PALETTE

```css
:root {
  --bg-page: #0C193A;        /* Knowing Navy */
  --bg-card: #0C193A;
  --bg-section-header: rgba(255,255,255,0.05);
  --text-title: #FFFFFF;
  --text-label: #EDEADF;     /* Cutting-Edge Cream */
  --text-kpi: #00B3E2;       /* Signaling Cyan */
  --text-rationale: #9EE0EF; /* Leading Light Blue */
  --cell-high: #005DE8;      /* New Blue */
  --cell-high-hover: #061E82; /* Reliable Royal */
  --cell-medium: #00B3E2;    /* Signaling Cyan */
  --cell-low: #9EE0EF;       /* Leading Light Blue */
  --cell-low-text: #0C193A;
  --cell-none: rgba(255,255,255,0.04);
  --cell-text: #ffffff;
  --star-color: #ffffff;
  --border-subtle: rgba(255,255,255,0.08);
  --group-growth: #7AC14C;   /* Growth Green — Growth + Service */
  --group-finance: #00B3E2;  /* Signaling Cyan — Site + Finance */
  --group-data: #9EE0EF;     /* Leading Light Blue — Data + Journeys */
}
```

---

## HEADER

```html
<header>
  <div class="header-eyebrow">CAPABILITY LATTICE</div>
  <div class="header-company">· COMPANY NAME</div>
  <div class="legend">
    <span class="legend-item high">● high</span>
    <span class="legend-item medium">● medium</span>
    <span class="legend-item low">○ low</span>
  </div>
</header>
```

```css
header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 28px;
  border-bottom: 1px solid var(--border-subtle);
  padding-bottom: 16px;
}
.header-eyebrow {
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.15em;
  color: var(--text-label);
  text-transform: uppercase;
}
.header-company {
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.15em;
  color: var(--text-title);
  text-transform: uppercase;
}
.legend {
  margin-left: auto;
  display: flex;
  gap: 16px;
  font-size: 11px;
}
.legend-item.high { color: var(--cell-high); }
.legend-item.medium { color: var(--cell-medium); }
.legend-item.low { color: var(--cell-low); }
```

---

## GRID STRUCTURE

The lattice is an HTML table or CSS grid with:
- **Column 0**: Priority area label + KPI + rationale (fixed width ~200px)
- **Columns 1–7**: Agent pattern columns (equal width, flexible)

```css
.lattice-grid {
  display: grid;
  grid-template-columns: 200px repeat(7, 1fr);
  gap: 6px;
  width: 100%;
}
```

### Column Headers

```html
<div class="col-header"></div>  <!-- empty corner -->
<div class="col-header">SUMMARIZE<br>CONTEXT</div>
<div class="col-header">DRAFT<br>CONTENT</div>
<div class="col-header">ROLE-BASED<br>ASSIST</div>
<div class="col-header">OPERATIONAL<br>INSIGHT</div>
<div class="col-header">WORKFLOW<br>ASSIST</div>
<div class="col-header">DATA<br>UNIFY</div>
<div class="col-header">PROCESS<br>ORCHESTRATE</div>
```

```css
.col-header {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-label);
  text-align: center;
  padding: 8px 4px;
  line-height: 1.4;
}
```

---

## GROUP SECTION DIVIDER

```html
<div class="group-divider growth">GROWTH + SERVICE</div>
```

```css
.group-divider {
  grid-column: 1 / -1;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  padding: 8px 12px;
  border-radius: 4px;
  margin-top: 8px;
}
.group-divider.growth { color: var(--group-growth); border-left: 3px solid var(--group-growth); background: rgba(122,193,76,0.08); }
.group-divider.finance { color: var(--group-finance); border-left: 3px solid var(--group-finance); background: rgba(0,179,226,0.08); }
.group-divider.data { color: var(--group-data); border-left: 3px solid var(--group-data); background: rgba(158,224,239,0.08); }
```

---

## ROW LABEL CELL (Column 0)

```html
<div class="row-label">
  <div class="area-name">CUSTOMER SERVICE</div>
  <div class="kpi">96%+</div>
  <div class="rationale">client retention makes issue recovery, routing, and closed-loop service consistency worth prioritizing</div>
</div>
```

```css
.row-label {
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.area-name {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-title);
  letter-spacing: 0.05em;
  text-transform: uppercase;
}
.kpi {
  font-size: 16px;
  font-weight: 800;
  color: var(--text-kpi);
}
.rationale {
  font-size: 9px;
  color: var(--text-rationale);
  line-height: 1.5;
}
```

---

## CELL DESIGN

Each active cell is a rounded box with a label. Stars appear in the top-right corner.

```html
<div class="cell high starred">
  <span class="star">✦</span>
  <span class="cell-label">SERVICE</span>
</div>

<div class="cell medium">
  <span class="cell-label">REPLY</span>
</div>

<div class="cell none"></div>
```

```css
.cell {
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 52px;
  position: relative;
  padding: 8px;
  transition: opacity 0.15s;
}
.cell.high { background: var(--cell-high); }
.cell.medium { background: var(--cell-medium); }
.cell.low { background: var(--cell-low); }
.cell.none { background: var(--cell-none); }

.cell-label {
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  text-align: center;
  color: var(--cell-text);
}
.cell.low .cell-label { color: var(--cell-low-text); }
.cell.none .cell-label { display: none; }

.star {
  position: absolute;
  top: 5px;
  right: 6px;
  font-size: 7px;
  color: var(--star-color);
  opacity: 0.9;
}
```

---

## COMPLETE TEMPLATE SKELETON

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    /* paste all CSS above here */
    body { background: var(--bg-page); margin: 0; padding: 32px; font-family: 'Century Gothic', 'URW Gothic', 'Avant Garde', Futura, sans-serif; }
  </style>
</head>
<body>
  <header>...</header>
  
  <!-- Sub-header row: "COPILOT AGENT PATTERN → / COMPASS PRIORITY AREA" -->
  <div class="lattice-grid">
    <!-- Column headers row -->
    <div class="col-header-meta">COPILOT, AGENT PATTERN →<br><span>↓ PRIORITY AREA</span></div>
    <div class="col-header">SUMMARIZE<br>CONTEXT</div>
    <!-- ... 6 more col headers -->
    
    <!-- GROUP 1 -->
    <div class="group-divider growth">GROWTH + SERVICE</div>
    
    <!-- Row 1 -->
    <div class="row-label">...</div>
    <div class="cell high starred"><span class="star">✦</span><span class="cell-label">CASE</span></div>
    <!-- ... 6 more cells -->
    
    <!-- GROUP 2 -->
    <div class="group-divider finance">SITE + FINANCE</div>
    <!-- rows... -->
    
    <!-- GROUP 3 -->
    <div class="group-divider data">DATA + JOURNEYS</div>
    <!-- rows... -->
  </div>
</body>
</html>
```

---

## PRIORITIZED SCENARIOS TABLE STYLING

The Scenarios table is rendered separately from the Lattice — use a light background to contrast.

```css
.scenarios-section {
  background: #FFFFFF;
  border-radius: 12px;
  padding: 32px;
  margin-top: 32px;
  font-family: 'Century Gothic', 'URW Gothic', 'Avant Garde', Futura, sans-serif;
}
.scenarios-title {
  font-size: 22px;
  font-weight: 700;
  color: #0C193A;
  margin-bottom: 4px;
}
.scenarios-subtitle {
  font-size: 14px;
  color: #000000;
  margin-bottom: 24px;
}
.scenarios-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.scenarios-table thead tr {
  background: #0C193A;
  color: #ffffff;
}
.scenarios-table thead th {
  padding: 10px 12px;
  text-align: left;
  font-weight: 600;
  font-size: 11px;
  letter-spacing: 0.03em;
  border: none;
}
.scenarios-table tbody tr:nth-child(even) {
  background: #EDEADF;
}
.scenarios-table tbody tr:nth-child(odd) {
  background: #ffffff;
}
.scenarios-table tbody td {
  padding: 10px 12px;
  vertical-align: top;
  color: #000000;
  border-bottom: 1px solid #EDEADF;
  line-height: 1.5;
}
.scenario-num {
  font-weight: 700;
  text-align: center;
  color: #0C193A;
}

/* Impact badges */
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.05em;
}
.badge-impact-high   { background: #005DE8; color: #ffffff; }
.badge-impact-medium { background: #00B3E2; color: #0C193A; }
.badge-impact-low    { background: #9EE0EF; color: #0C193A; }

/* Difficulty badges */
.badge-diff-low    { background: #7AC14C; color: #0C193A; }  /* Growth Green = easy win */
.badge-diff-medium { background: #EDEADF; color: #0C193A; }  /* Cream */
.badge-diff-high   { background: #061E82; color: #ffffff; }  /* Reliable Royal = hardest */
```

### Scenarios Table Header Title
Use this copy above the table:
```
Summary of prioritized scenarios
Ranked by lattice value score — each scenario traces to a specific capability lattice cell
```

### Lattice Reference Column
Add a **Lattice Reference** column as the second column (after #), styled with a subtle blue-tinted background (`#E6F7FB`) and small italic text (`font-style: italic; color: #005DE8; font-size: 10px`) to visually signal it as a link back to the heat map. Format the value as: `[Row Name] × [Column Pattern]` — e.g., *Finance × Operational Insight*.

---

## DESIGN NOTES

- Do NOT add tooltips, hover states, or interactive elements unless specifically requested
- Cell min-height should be consistent across all rows in the same group
- KPI number should be the most visually prominent element in the row label column
- Keep rationale text very small (9px) and muted — it's supporting context, not primary
- Group divider labels use the group's accent color consistently
- Stars only appear on high or medium cells, never on low or none
- Aim for the full lattice to fit in a single viewport on a 1280px wide screen
