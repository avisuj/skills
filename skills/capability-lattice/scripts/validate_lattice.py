#!/usr/bin/env python3
"""Check a finished lattice against the acceptance rules before it is published.

usage: validate_lattice.py <sheets.json>
The input is the same file lattice_to_record.py takes: {"Lattice": rows, "Scenarios": rows,
"Company Profile": rows, "Source Log": rows}, every row a list of text cells.

Errors (exit 1) are rule breaks the SKILL.md says must never ship. Warnings (exit 0) are things
the script could not parse or that deserve a look. Columns are found by header text, so the
sheet layout can change without breaking the check.
"""
import json, re, sys

REQUIRED = ("Lattice", "Scenarios", "Company Profile", "Source Log")
NUM = re.compile(r"\$?\s*(\d[\d,]*\.?\d*)\s*([KMB%]?)(?![A-Za-z])", re.I)
MULT = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9, "%": 0.01}


def col(header, *names):
    for i, h in enumerate(header):
        if any(n in h.lower() for n in names):
            return i
    return None


def cell(row, i):
    return row[i].strip() if i is not None and i < len(row) else ""


def num(text):
    m = NUM.search(text.replace("≈", " "))
    return float(m.group(1).replace(",", "")) * MULT[m.group(2).upper()] if m else None


def formula_value(basis):
    """Multiply the numbers left of ≈/= in a Calculation Basis; None if it is not a plain product."""
    left, sep, right = re.split(r"(≈|=|~)", basis, maxsplit=1) if re.search(r"≈|=|~", basis) else (basis, "", "")
    nums = [float(m.group(1).replace(",", "")) * MULT[m.group(2).upper()] for m in NUM.finditer(left)]
    if len(nums) < 2:
        return None, None
    prod = 1.0
    for n in nums:
        prod *= n
    return prod, num(right)


def validate(sheets):
    errors, warnings = [], []
    for name in REQUIRED:
        if not isinstance(sheets.get(name), list) or not sheets[name]:
            errors.append(f"sheet {name!r} is missing or empty")
    if errors:
        return errors, warnings

    # ---- Scenarios
    rows = sheets["Scenarios"]; head = [h.lower() for h in rows[0]]
    c_ref, c_init = col(head, "lattice ref"), col(head, "company initiative")
    c_score, c_calc = col(head, "value score"), col(head, "calculation")
    c_usd = col(head, "$ impact", "annual $")
    for need, c in (("Lattice Reference", c_ref), ("Company Initiative", c_init), ("Value Score", c_score)):
        if c is None: errors.append(f"Scenarios sheet has no {need} column")
    body = [r for r in rows[1:] if any(x.strip() for x in r[1:])]
    if not 10 <= len(body) <= 12:
        errors.append(f"{len(body)} scenarios; the skill keeps the top 10-12")
    scored = []
    for r in body:
        n = cell(r, 0) or "?"
        if c_ref is not None and not cell(r, c_ref): errors.append(f"scenario {n}: no lattice reference")
        if c_init is not None and not cell(r, c_init): errors.append(f"scenario {n}: no company initiative")
        s = num(cell(r, c_score)) if c_score is not None else None
        star = "★" in cell(r, c_ref) or "★" in cell(r, c_score)
        if s is None and c_score is not None: errors.append(f"scenario {n}: value score is not a number")
        scored.append((n, star, s))
        if c_calc is not None:
            basis = cell(r, c_calc)
            if not basis:
                errors.append(f"scenario {n}: no calculation basis")
            else:
                prod, stated = formula_value(basis)
                if prod is None or stated is None:
                    warnings.append(f"scenario {n}: could not parse the calculation basis; check by hand")
                elif abs(prod - stated) > 0.03 * max(prod, stated):
                    errors.append(f"scenario {n}: formula multiplies to {prod:,.0f} but states {stated:,.0f}")
        if c_usd is not None and c_calc is not None and cell(r, c_usd) and not re.search(r"\(\s*(Est\.|Modeled)", cell(r, c_usd)):
            errors.append(f"scenario {n}: dollar figure is not tagged (Est.) or (Modeled ...)")
    seen_plain = False
    for n, star, s in scored:  # star tier first, then non-star
        if star and seen_plain: errors.append(f"scenario {n}: a star scenario ranks below a non-star scenario")
        if not star: seen_plain = True
    for tier in (True, False):
        vals = [(n, s) for n, st, s in scored if st == tier and s is not None]
        for (a, x), (b, y) in zip(vals, vals[1:]):
            if y > x + 1e-9: errors.append(f"scenarios {a} and {b}: score order is not descending within the {'star' if tier else 'non-star'} tier")

    # ---- Lattice: every star cell must be a scenario
    lat = sheets["Lattice"]; lhead = lat[0] if lat else []
    refs = " | ".join(cell(r, c_ref).lower() for r in body) if c_ref is not None else ""
    stars = 0
    for r in lat[1:]:
        for j, v in enumerate(r):
            if "★" in v and j < len(lhead):
                stars += 1
                area, colname = (r[0] or "").strip().lower(), lhead[j].strip().lower()
                if not (area and colname and area in refs and colname in refs):
                    errors.append(f"star cell {r[0]!r} x {lhead[j]!r} has no scenario")
    if stars == 0: warnings.append("no star cells found in the Lattice sheet; star checks skipped")
    areas = [r for r in lat[1:] if (r[0] if r else "").strip()]
    if not 6 <= len(areas) <= 8 + 3: warnings.append(f"{len(areas)} non-empty lattice rows (6-8 priority areas plus group headers expected)")

    # ---- Source Log: count and Tier-1 share
    log = sheets["Source Log"]; lh = [h.lower() for h in log[0]]
    c_tier = col(lh, "tier")
    srcs = [r for r in log[1:] if any(x.strip() for x in r[1:])]
    if len(srcs) < 8: errors.append(f"{len(srcs)} sources logged; at least 8 needed")
    if c_tier is None:
        warnings.append("Source Log has no Tier column; Tier-1 share not checked")
    else:
        pub = [r for r in srcs if cell(r, c_tier) in ("1", "2")]
        t1 = sum(cell(r, c_tier) == "1" for r in pub)
        if pub and t1 / len(pub) < 0.6: errors.append(f"Tier-1 share is {t1}/{len(pub)}; at least 60% needed")
    return errors, warnings


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    errs, warns = validate(json.load(open(sys.argv[1], encoding="utf-8")))
    for w in warns: print("warn ", w)
    for e in errs: print("ERROR", e)
    print("FAIL" if errs else "ok")
    sys.exit(1 if errs else 0)
