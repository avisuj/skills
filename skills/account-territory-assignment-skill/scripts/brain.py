#!/usr/bin/env python3
"""brain: enforce the YouSpot note registry (registry.json).

Every skill publishes brain notes and reads other skills' data. registry.json says what
each note family must look like and which hand-offs exist. This tool checks it.

  name     <family> key=value ...        print the canonical note name, e.g.
                                          brain.py name capability-lattice company=Acme date=2026-12-07
  lint     <name> <body_file>            check a note before publishing it: the name matches a
                                          family the caller owns, the body follows the family's
                                          rules, and nothing forbidden is in it. Exit 1 on errors
  audit    <listing_file> [...]           compare what is in YouSpot with the registry. Input: saved
                                          query_graph_objects results (JSON) or one name per line.
                                          Reports each family's count and newest date, store keys that
                                          no layout declares, and names no family governs
  contracts [repo_root]                   check every CONTRACT.md against the registry's interfaces:
                                          both sides of each hand-off must declare it

In a skill package this file is scripts/brain.py and the registry is references/registry.json.
In the repo it is tools/brain.py and the registry is youspot/protocols/registry.json.
"""
import json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))


def find(*candidates):
    for c in candidates:
        p = os.path.normpath(os.path.join(HERE, c))
        if os.path.exists(p):
            return p
    return None


def registry():
    p = find('../references/registry.json', '../youspot/protocols/registry.json')
    if not p:
        sys.exit('registry.json not found next to this script')
    return json.load(open(p, encoding='utf-8'))


def layouts():
    """skill -> set of declared store keys (prefixes for grouped records)."""
    out = {}
    for p in glob.glob(os.path.join(HERE, '../references/layouts/*.json')) + glob.glob(os.path.join(HERE, '../skills/*/store_layout.json')):
        L = json.load(open(p, encoding='utf-8'))
        keys = set()
        for f in L.get('files', []):
            k = f.get('key') or f.get('key_prefix') or ''
            if f.get('group_by') or f.get('chunk') or k.endswith('/'):
                keys.add(k.rstrip('/') + '/')
            keys.add(k)
            for part in f.get('parts', []):
                if part.get('key'):
                    keys.add(part['key'])
        for op in L.get('operations', {}).values():
            for k in op.get('read', []) + op.get('write', []):
                keys.add(k)
        out[L['skill']] = keys
    return out


def match(reg, name):
    for fam in reg['families']:
        m = re.match(fam['name'], name)
        if m:
            return fam, m.groupdict()
    return None, {}


def words(text):
    return len(re.findall(r"\b[\w'’$%.-]+\b", text))


# ------------------------------------------------------------------ name
def cmd_name(args):
    reg = registry()
    if not args:
        sys.exit('usage: brain.py name <family> key=value ...')
    fam = next((f for f in reg['families'] if f['id'] == args[0]), None)
    if not fam or 'template' not in fam:
        sys.exit(f"unknown family or no template: {args[0]}. Families: {', '.join(f['id'] for f in reg['families'] if 'template' in f)}")
    vals = dict(a.split('=', 1) for a in args[1:])
    try:
        name = fam['template'].format(**vals)
    except KeyError as e:
        sys.exit(f'missing value: {e.args[0]}')
    if not re.match(fam['name'], name):
        sys.exit(f'built name does not match the family pattern: {name}')
    print(name)


# ------------------------------------------------------------------ lint
def lint(reg, name, body, owner=None):
    errors, warnings = [], []
    fam, _ = match(reg, name)
    if not fam:
        return [f'name matches no registered family: {name!r} (see youspot/protocols/registry.json)'], warnings, None
    if fam['kind'] not in ('brain', 'tag'):
        return [f"{name!r} is a {fam['kind']} name; skills publish only brain notes (store notes go through store.py)"], warnings, fam
    if owner and fam['owner'] != owner:
        errors.append(f"family {fam['id']} belongs to {fam['owner']}, not {owner}: stay in your lane")
    text = body.strip()
    if 'words' in fam:
        n, (lo, hi) = words(text), fam['words']
        if n < lo or n > hi:
            (errors if n > hi * 1.25 or n < lo * 0.75 else warnings).append(f'{n} words; the contract asks for {lo}–{hi}')
    if 'starts_with' in fam and not re.match(fam['starts_with'], text):
        errors.append(f"must start with /{fam['starts_with']}/")
    if 'ends_with' in fam and not re.search(fam['ends_with'], text):
        errors.append(f"must end with /{fam['ends_with']}/")
    if 'sections' in fam:
        pos = -1
        for s in fam['sections']:
            m = re.search(r'(?m)^[\s*\-]*\**' + re.escape(s) + r'\**\s*:', text)
            if not m:
                errors.append(f'missing section "{s}:"')
            elif m.start() < pos:
                errors.append(f'section "{s}:" is out of order')
            else:
                pos = m.start()
    if 'lines' in fam:
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        kinds = {k: [l for l in lines if re.match(p, l)] for k, p in fam['lines'].items()}
        for k in fam.get('require_lines', []):
            if not kinds[k]:
                errors.append(f'no {k} lines in the expected format /{fam["lines"][k]}/')
        other = [l for l in lines if not any(re.match(p, l) for p in fam['lines'].values())]
        if other:
            warnings.append(f'{len(other)} line(s) match no expected format, e.g. {other[0][:70]!r}')
    for rule in reg['global_forbidden']:
        hit = re.search(rule['pattern'], text)
        if hit:
            errors.append(f"{rule['why']} (found {hit.group(0)[:40]!r})")
    for rule in fam.get('forbidden', []):
        hit = re.search(rule['pattern'], text, re.I)
        if hit:
            errors.append(f"{rule['why']} (found {hit.group(0)[:40]!r})")
    if fam.get('privacy'):
        warnings.append(f"privacy ({fam['owner']}): {fam['privacy']} Check the body against it before publishing")
    if 'connect' in fam:
        c = fam['connect']
        warnings.append(f"after publishing, connect it: {c.get('from', 'note')} → {c.get('to', 'tag')} with connection_type={c['type']!r}")
    return errors, warnings, fam


def cmd_lint(args):
    owner = None
    if '--owner' in args:
        i = args.index('--owner'); owner = args[i + 1]; args = args[:i] + args[i + 2:]
    if len(args) != 2:
        sys.exit('usage: brain.py lint <name> <body_file> [--owner <skill>]')
    name, path = args
    body = sys.stdin.read() if path == '-' else open(path, encoding='utf-8').read()
    errors, warnings, fam = lint(registry(), name, body, owner)
    for w in warnings:
        print('warn ', w)
    for e in errors:
        print('ERROR', e)
    print(('FAIL' if errors else 'ok') + f": {name}" + (f" [{fam['id']}]" if fam else ''))
    sys.exit(1 if errors else 0)


# ------------------------------------------------------------------ audit
def read_listing(paths):
    """Accept saved tool results (JSON, possibly wrapped) or plain name lists. Returns [(name, created, description)]."""
    rows = []
    for p in paths:
        raw = open(p, encoding='utf-8').read()
        try:
            data = json.loads(raw)
        except ValueError:
            rows += [(l.strip(), '', '') for l in raw.splitlines() if l.strip()]
            continue
        stack = [data]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                if 'name' in x and ('object_id' in x or 'type' in x):
                    rows.append((x['name'], x.get('created_at', '') or '', x.get('description') or ''))
                    continue
                if 'text' in x and isinstance(x['text'], str):
                    try:
                        stack.append(json.loads(x['text']))
                        continue
                    except ValueError:
                        pass
                stack += list(x.values())
            elif isinstance(x, list):
                stack += x
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0]); out.append(r)
    return out


def cmd_audit(args):
    if not args:
        sys.exit('usage: brain.py audit <listing_file> [...]')
    reg, lay = registry(), layouts()
    rows = read_listing(args)
    fams = collections.OrderedDict((f['id'], []) for f in reg['families'])
    unknown_store, ungoverned = [], collections.Counter()
    lint_fail = []
    for name, created, desc in rows:
        fam, g = match(reg, name)
        if not fam:
            ungoverned[re.split(r'[:—–\-(\d]', name, maxsplit=1)[0].strip()[:40] or name[:40]] += 1
            continue
        fams[fam['id']].append((name, created))
        if fam['kind'] == 'store':
            skill, key = g['skill'], g['key']
            decl = lay.get(skill)
            if decl is None or not (key in decl or any(key.startswith(k) for k in decl if k.endswith('/'))):
                unknown_store.append(name)
        elif fam['kind'] == 'brain' and desc and len(desc) < 1400:
            e, _, _ = lint(reg, name, desc)
            if e:
                lint_fail.append((name, e[0]))
    print(f'{len(rows)} objects read\n')
    print(f"{'family':24} {'kind':6} {'count':>5}  newest")
    for fid, items in fams.items():
        kind = next(f['kind'] for f in reg['families'] if f['id'] == fid)
        newest = max((c for _, c in items), default='')[:10]
        flag = '' if items or kind != 'brain' else '   ← none in this listing'
        print(f'{fid:24} {kind:6} {len(items):>5}  {newest}{flag}')
    if unknown_store:
        print(f'\nStore notes no layout declares ({len(unknown_store)}):')
        for n in unknown_store[:20]:
            print('  ', n)
    if lint_fail:
        print(f'\nBrain notes that fail lint ({len(lint_fail)}; only short descriptions are checked):')
        for n, e in lint_fail[:20]:
            print(f'   {n}: {e}')
    if ungoverned:
        print('\nNames no family governs (written outside the skills; informational):')
        for k, v in ungoverned.most_common(15):
            print(f'  {v:4}  {k}')


# ------------------------------------------------------------------ contracts
def cmd_contracts(args):
    root = os.path.abspath(args[0]) if args else os.path.normpath(os.path.join(HERE, '..'))
    reg = registry()
    fams = {f['id']: f for f in reg['families']}
    contracts = {os.path.basename(os.path.dirname(p)): open(p, encoding='utf-8').read()
                 for p in glob.glob(os.path.join(root, 'skills/*/CONTRACT.md'))}
    if not contracts:
        sys.exit(f'no skills/*/CONTRACT.md under {root}')
    problems = []

    def tokens(iface):
        t = [iface['producer']]
        if 'family' in iface:
            t.append(re.sub(r'\s*\{.*', '', fams[iface['family']].get('template', '')).strip())
        t += [k.split('/', 2)[-1].rstrip('/').split('/')[0] for k in iface.get('keys', [])]
        t += [p.split(':', 1)[1] for p in iface['producer'].split(', ') if p.startswith('agent:')]
        return [x for x in t if x]

    for iface in reg['interfaces']:
        for c in iface['consumers']:
            text = contracts.get(c)
            if text is None:
                problems.append(f"{iface['id']}: consumer {c} has no CONTRACT.md"); continue
            if not any(tok in text for tok in tokens(iface)):
                problems.append(f"{iface['id']}: {c}/CONTRACT.md doesn't declare what it reads ({' / '.join(tokens(iface))})")
        prod = iface['producer']
        if prod in contracts:
            for c in iface['consumers']:
                if c not in contracts[prod]:
                    problems.append(f"{iface['id']}: {prod}/CONTRACT.md doesn't name its consumer {c}")
    for f in reg['families']:
        if f['kind'] in ('brain', 'tag') and f['owner'] in contracts:
            prefix = re.sub(r'\s*\{.*', '', f.get('template', '')).strip()
            if prefix and prefix not in contracts[f['owner']]:
                problems.append(f"family {f['id']}: owner {f['owner']}/CONTRACT.md never mentions '{prefix}'")
            if f['kind'] == 'brain' and '| Privacy |' not in contracts[f['owner']]:
                problems.append(f"family {f['id']}: owner {f['owner']}/CONTRACT.md has no Privacy row (each skill governs its own note privacy)")
            if f['kind'] == 'brain' and not f.get('privacy'):
                problems.append(f"family {f['id']}: registry.json has no privacy text (copy it from the owner's Privacy row)")
    for p in problems:
        print('ERROR', p)
    print(f"{'FAIL' if problems else 'ok'}: {len(reg['interfaces'])} interfaces, {len(contracts)} contracts")
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    cmds = {'name': cmd_name, 'lint': cmd_lint, 'audit': cmd_audit, 'contracts': cmd_contracts}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__); sys.exit(2)
    cmds[sys.argv[1]](sys.argv[2:])
