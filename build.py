#!/usr/bin/env python3
"""Build installable .skill packages from this repo.

usage: python3 build.py [skill ...]          sync shared pieces into each skill folder, then build dist/<skill>.skill
       python3 build.py --sync [skill ...]   sync only (run after editing youspot/protocols/STORAGE.md, youspot/protocols/BRAIN.md, youspot/protocols/registry.json, tools/store.py, tools/brain.py or any store_layout.json)
       python3 build.py --check              fail if any skill folder is out of sync
(no names = every skill under skills/)

Each skill folder under skills/ is the complete package, exactly as installed. The shared
pieces are edited once under youspot/protocols/ and tools/ and copied into every folder by --sync:
  references/STORAGE.md, references/BRAIN.md   the shared protocols
  references/layouts/<skill>.json              every skill's store layout (for read-only sibling reads)
  scripts/store.py                             the store tool
  scripts/brain.py, references/registry.json   the note registry and its checker
Nothing personal is in this repo; a skill's personal settings and data live in the user's
YouSpot store (skill-store/<skill>/...), which the skill reads at run time.
"""
import os, sys, shutil, zipfile, filecmp

ROOT = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(ROOT, 'skills'); DIST = os.path.join(ROOT, 'dist')
args = sys.argv[1:]
check = '--check' in args; sync_only = '--sync' in args
names = [a for a in args if not a.startswith('--')] or sorted(d for d in os.listdir(SK) if os.path.isfile(os.path.join(SK, d, 'SKILL.md')))
layouts = {d: os.path.join(SK, d, 'store_layout.json') for d in os.listdir(SK) if os.path.isfile(os.path.join(SK, d, 'store_layout.json'))}

def shared_files(name):
    """(source, destination-inside-skill-folder) for every shared piece a package carries."""
    yield os.path.join(ROOT, 'youspot', 'protocols', 'STORAGE.md'), 'references/STORAGE.md'
    yield os.path.join(ROOT, 'youspot', 'protocols', 'BRAIN.md'), 'references/BRAIN.md'
    yield os.path.join(ROOT, 'youspot', 'protocols', 'EXECUTION.md'), 'references/EXECUTION.md'
    yield os.path.join(ROOT, 'tools', 'store.py'), 'scripts/store.py'
    yield os.path.join(ROOT, 'tools', 'brain.py'), 'scripts/brain.py'
    yield os.path.join(ROOT, 'youspot', 'protocols', 'registry.json'), 'references/registry.json'
    if 'references/ORG.md' in open(os.path.join(SK, name, 'SKILL.md'), encoding='utf-8').read():
        yield os.path.join(SK, 'shared', 'ORG.md'), 'references/ORG.md'
    for other, lp in sorted(layouts.items()):
        yield lp, f'references/layouts/{other}.json'

stale = []
for name in names:
    src = os.path.join(SK, name)
    if not os.path.isfile(os.path.join(src, 'SKILL.md')): sys.exit(f'{name}: no SKILL.md')
    if not os.path.isfile(os.path.join(src, 'CONTRACT.md')): sys.exit(f'{name}: no CONTRACT.md')
    # 1. Sync: every skill folder holds its complete package, shared pieces included.
    for s_path, rel in shared_files(name):
        dst = os.path.join(src, rel)
        if os.path.isfile(dst) and filecmp.cmp(s_path, dst, shallow=False): continue
        if check: stale.append(os.path.relpath(dst, ROOT)); continue
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(s_path, dst)
        print(f'synced {os.path.relpath(dst, ROOT)}')
    if check or sync_only: continue
    # 2. Package: zip the skill folder exactly as it sits in the repo.
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, name + '.skill')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', 'data')]
            for f in files:
                if f.endswith('.pyc'): continue
                p = os.path.join(base, f); z.write(p, os.path.join(name, os.path.relpath(p, src)))
    print(f'built {os.path.relpath(out, ROOT)} ({os.path.getsize(out):,} bytes)')

if check:
    if stale: sys.exit('out of sync (run python3 build.py --sync):\n  ' + '\n  '.join(stale))
    print('all skill folders in sync')
