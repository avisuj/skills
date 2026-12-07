#!/usr/bin/env python3
"""Build installable .skill packages from this repo.

usage: python3 build.py [skill ...]        (no names = every skill under skills/)
Output: dist/<skill>.skill (a zip with <skill>/SKILL.md at the top).

Each package gets the skill's own folder plus the shared pieces it needs at run time:
  references/STORAGE.md, references/BRAIN.md   the shared protocols
  references/layouts/<skill>.json              every skill's store layout (for read-only sibling reads)
  scripts/store.py                             the store tool
Nothing personal is in this repo; a skill's personal settings and data live in the user's
YouSpot store (skill-store/<skill>/...), which the skill reads at run time.
"""
import os, sys, shutil, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(ROOT, 'skills'); DIST = os.path.join(ROOT, 'dist')
names = sys.argv[1:] or sorted(d for d in os.listdir(SK) if os.path.isfile(os.path.join(SK, d, 'SKILL.md')))
os.makedirs(DIST, exist_ok=True)
layouts = {d: os.path.join(SK, d, 'store_layout.json') for d in os.listdir(SK) if os.path.isfile(os.path.join(SK, d, 'store_layout.json'))}
for name in names:
    src = os.path.join(SK, name)
    if not os.path.isfile(os.path.join(src, 'SKILL.md')): sys.exit(f'{name}: no SKILL.md')
    if not os.path.isfile(os.path.join(src, 'CONTRACT.md')): sys.exit(f'{name}: no CONTRACT.md')
    out = os.path.join(DIST, name + '.skill')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', 'data')]
            for f in files:
                if f.endswith('.pyc'): continue
                p = os.path.join(base, f); z.write(p, os.path.join(name, os.path.relpath(p, src)))
        z.write(os.path.join(ROOT, 'STORAGE.md'), f'{name}/references/STORAGE.md')
        z.write(os.path.join(ROOT, 'BRAIN.md'), f'{name}/references/BRAIN.md')
        z.write(os.path.join(ROOT, 'tools', 'store.py'), f'{name}/scripts/store.py')
        for other, lp in sorted(layouts.items()):
            z.write(lp, f'{name}/references/layouts/{other}.json')
    print(f'built {os.path.relpath(out, ROOT)} ({os.path.getsize(out):,} bytes)')
