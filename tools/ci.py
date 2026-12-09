#!/usr/bin/env python3
"""Every check this repo relies on, in one command. GitHub runs it on each pull request.

  python3 tools/ci.py

1. sync       each skill folder holds current copies of the shared pieces (build.py --check)
2. registry   registry.json parses and every pattern compiles
3. contracts  both sides of every hand-off are declared (brain.py contracts)
4. layouts    every store_layout.json plans cleanly with store.py
   tests      unit tests for store.py and brain.py (tests/)
5. links      every relative link in the Markdown resolves
6. privacy    nothing that looks like personal data is in the tracked files
7. execution policy entrypoints   all skills reference the synced policy

The privacy check enforces the one blanket rule on the repo side: data lives in YouSpot and
never leaves it for other systems, this repo included. It blocks: anything under a data/
folder; spreadsheets, documents and exports outside a skill's templates/ folder; store-note
envelopes; YouSpot object IDs; email addresses; phone numbers; long digit runs; dollar amounts of
ten thousand or more. A file can be exempted from one rule only by listing it, the rule and the reason in ALLOW below.
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.chdir(ROOT)
failures = []


def step(name, ok, detail=''):
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f'\n{detail}' if detail and not ok else ''))
    if not ok:
        failures.append(name)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def tracked():
    ok, out = run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'])
    if ok and out:
        return out.splitlines()
    return [os.path.relpath(p, ROOT) for p in glob.glob('**/*', recursive=True) if os.path.isfile(p)]


# 1 sync
step('sync', *run([sys.executable, 'build.py', '--check']))

# 2 registry
try:
    reg = json.load(open('youspot/protocols/registry.json', encoding='utf-8'))
    for f in reg['families']:
        re.compile(f['name'])
        for k in ('starts_with', 'ends_with'):
            if k in f:
                re.compile(f[k])
        for p in f.get('lines', {}).values():
            re.compile(p)
    for f in reg['families']:
        for g in f.get('forbidden', []):
            re.compile(g['pattern'])
    step('registry', True)
except Exception as e:
    step('registry', False, f'  {e}')

# 3 contracts
step('contracts', *run([sys.executable, 'tools/brain.py', 'contracts']))

# 4 layouts
bad = []
for lp in sorted(glob.glob('skills/*/store_layout.json')):
    L = json.load(open(lp, encoding='utf-8'))
    for op in L.get('operations', {}):
        ok, out = run([sys.executable, 'tools/store.py', 'plan', lp, op])
        if not ok:
            bad.append(f'  {lp} {op}: {out.splitlines()[-1] if out else ""}')
step('layouts', not bad, '\n'.join(bad))

# Each portable skill must load the shared execution policy.
missing_policy = []
for path in sorted(glob.glob('skills/*/SKILL.md')):
    with open(path, encoding='utf-8') as skill:
        if 'references/EXECUTION.md' not in skill.read():
            missing_policy.append(path)
step('execution policy entrypoints', not missing_policy, '\n'.join(missing_policy))

# 4b tests
step('tests', *run([sys.executable, '-W', 'ignore', '-m', 'unittest', 'discover', '-s', 'tests']))

# 5 links
files = [f for f in tracked() if f.endswith('.md')]
broken = []
for f in files:
    if re.search(r'skills/[^/]+/references/(BRAIN|STORAGE)\.md$', f):
        continue  # copies; their links are relative to youspot/protocols/
    for m in re.findall(r'\]\(([^)\s]+)\)', open(f, encoding='utf-8').read()):
        if re.match(r'[a-z]+:', m) or m.startswith('#'):
            continue
        path = m.split('#')[0]
        if path and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), path))):
            broken.append(f'  {f}: {m}')
step('links', not broken, '\n'.join(broken))

# 6 privacy
ALLOW = {
    # file: {rule label: reason}. Keep this list short.
    'youspot/design/storage-contract.md': {'store envelope': 'an example envelope with placeholder values'},
}
RULES = [
    ('store envelope', r'\{"ss":\d+,"skill":"'),
    ('YouSpot object ID', r'\b(?:note|company|grp|per|web|fact|agent|trace|tag|file|lipost|ctx|user|proj)_[A-Za-z0-9]{20,24}\b'),
    ('email address', r'[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.(?:com|org))[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}'),
    ('phone number', r'(?<![\d.])\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\d.])'),
    ('long digit run', r'(?<![\w.#-])\d{9,}(?![\w.])'),
    ('dollar amount of 10,000 or more', r'\$\s?\d{1,3}(?:,\d{3}){1,}(?:\.\d+)?(?![\d])'),
]
BINARY = re.compile(r'\.(xlsx|xlsm|xls|csv|tsv|docx|doc|pptx|pdf|zip|skill|db|sqlite)$', re.I)
hits = []
for f in tracked():
    parts = f.split('/')
    if 'data' in parts[:-1]:
        hits.append(f'  {f}: file under a data/ folder')
        continue
    if BINARY.search(f):
        if not re.match(r'skills/[^/]+/templates/', f):
            hits.append(f'  {f}: data-shaped file outside a skill templates/ folder')
        continue
    try:
        text = open(f, encoding='utf-8').read()
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        continue
    for label, pat in RULES:
        if label in ALLOW.get(f, {}):
            continue
        for m in re.finditer(pat, text):
            line = text.count('\n', 0, m.start()) + 1
            hits.append(f'  {f}:{line}: {label}: {m.group(0)[:40]!r}')
            break
step('privacy', not hits, '\n'.join(hits[:60]))

print(f"\n{'FAILED: ' + ', '.join(failures) if failures else 'all checks passed'}")
sys.exit(1 if failures else 0)
