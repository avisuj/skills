#!/usr/bin/env python3
"""skill-store: keep a skill's data in YouSpot notes instead of inside the skill package.

Every record is one YouSpot note named  skill-store/<skill>/<key>  (extra parts: <key>~2, ~3 ...).
Its description is a one-line JSON envelope:
  {"ss":1,"skill":..,"key":..,"rev":N,"updated":"YYYY-MM-DD","file":"data/x.json","fmt":"json|text|csv",
   "data":<payload>, ["part":i,"parts":n,"sliced":true], ["i":<list index>], ["header":<csv header>]}

The layout (which file and which part of it each record holds) lives in the skill's store_layout.json.
See references/STORAGE.md for the protocol. Commands:

  plan     <layout> <operation>                 which records an operation reads and writes
  assemble <layout> <bundle_dir> <work_dir>      rebuild data files from records you read
  split    <layout> <work_dir> <out_dir> (--base <bundle_dir> | --new) [--date YYYY-MM-DD] [--all]
                                                 cut data files into records, write the changed ones.
                                                 --base is the bundle you read this run; --new means
                                                 nothing exists yet (first write). One of the two is
                                                 required so revisions can never silently restart at 1
  check    <layout> <bundle_dir>                 validate a bundle: parts complete, envelopes well formed
  ingest   <bundle_dir> <result_file> [...]      turn saved YouSpot query results into bundle files

A bundle_dir holds one file per note you read: optional first line "# <object_id>", then the
note's description exactly as YouSpot returned it.
"""
import csv, io, json, os, re, sys, copy, datetime

SCHEMA = 1
MAX = 12000          # max characters per note description (envelope included)
CSV_TARGET = 9000    # target characters of rows per csv chunk

def jdump(x): return json.dumps(x, ensure_ascii=False, separators=(',', ':'))

# ---------------------------------------------------------------- dotted paths
def get_path(doc, path):
    cur = doc
    for p in path.split('.'):
        if not isinstance(cur, dict) or p not in cur: return None, False
        cur = cur[p]
    return cur, True

def pop_path(doc, path):
    parts = path.split('.'); cur = doc
    for p in parts[:-1]:
        if not isinstance(cur, dict) or p not in cur: return None, False
        cur = cur[p]
    if isinstance(cur, dict) and parts[-1] in cur: return cur.pop(parts[-1]), True
    return None, False

def set_path(doc, path, val):
    parts = path.split('.'); cur = doc
    for p in parts[:-1]: cur = cur.setdefault(p, {})
    cur[parts[-1]] = val

# ---------------------------------------------------------------- layout -> records
def load_layout(p):
    L = json.load(open(p, encoding='utf-8')); L.setdefault('operations', {}); return L

def name_of(skill, key, part=1):
    return f"skill-store/{skill}/{key}" + ("" if part == 1 else f"~{part}")

def records_from_work(L, work):
    """Return {key: (record_dict_without_rev)} for every record the layout defines."""
    skill = L['skill']; out = {}
    for fspec in L['files']:
        f = fspec['file']; fp = os.path.join(work, f)
        if not os.path.exists(fp):
            continue
        fmt = fspec['fmt']
        if fmt == 'text':
            out[fspec['key']] = dict(file=f, fmt='text', data=open(fp, encoding='utf-8').read())
        elif fmt == 'csv':
            text = open(fp, encoding='utf-8', newline='').read()
            rows = [r for r in csv.reader(io.StringIO(text)) if r]  # blank lines are not rows
            if not rows: raise SystemExit(f"{f}: empty CSV; it needs a header row")
            header, body = rows[0], rows[1:]
            if fspec['group'] not in header: raise SystemExit(f"{f}: group column {fspec['group']!r} not in header {header}")
            gi = header.index(fspec['group'])
            for n, r in enumerate(body, 2):
                if len(r) != len(header): raise SystemExit(f"{f}: line {n} has {len(r)} columns, header has {len(header)}")
            groups = {}
            for r in body: groups.setdefault(r[gi] or '_none', []).append(r)
            for g, rs in groups.items():
                chunk, size, n = [], 0, 1
                def flush(chunk, n):
                    buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(chunk)
                    out[f"{fspec['key']}/{g}/{n:02d}"] = dict(file=f, fmt='csv', header=header, data=buf.getvalue())
                for r in rs:
                    ln = len(jdump(r))
                    if chunk and size + ln > CSV_TARGET:
                        flush(chunk, n); chunk, size, n = [], 0, n + 1
                    chunk.append(r); size += ln
                if chunk: flush(chunk, n)
        elif fmt == 'json':
            doc = json.load(open(fp, encoding='utf-8'))
            rest_key = None
            for r in fspec['records']:
                if r.get('rest'): rest_key = r['key']; continue
                val, ok = pop_path(doc, r['path'])
                if not ok: continue
                if r.get('each'):
                    fld = r['each']
                    for i, item in enumerate(val):
                        k = r['key'].replace('{' + fld + '}', str(item.get(fld)))
                        out[k] = dict(file=f, fmt='json', path=r['path'], i=i, data=item)
                else:
                    out[r['key']] = dict(file=f, fmt='json', path=r['path'], data=val)
            if rest_key is None: raise SystemExit(f"layout for {f} needs a rest record")
            out[rest_key] = dict(file=f, fmt='json', path=None, data=doc)
    return out

def envelopes_for(L, key, rec, rev, date):
    """One or more envelopes (parts) for a record."""
    base = {"ss": SCHEMA, "skill": L['skill'], "key": key, "rev": rev, "updated": date}
    base.update({k: v for k, v in rec.items()})
    whole = jdump(base)
    if len(whole) <= MAX: return [base]
    payload = rec['data'] if isinstance(rec['data'], str) and rec['fmt'] != 'json' else jdump(rec['data'])
    head = {k: v for k, v in base.items() if k != 'data'}
    room = MAX - len(jdump(head)) - 120
    # slice on character boundaries; json-escaping can grow a slice, so shrink until it fits
    parts, pos = [], 0
    while pos < len(payload):
        n = room
        while True:
            s = payload[pos:pos + n]
            if len(jdump(s)) <= room: break
            n = int(n * 0.85)
        parts.append(s); pos += len(s)
    envs = []
    for i, s in enumerate(parts, 1):
        e = dict(head); e.update(part=i, parts=len(parts), sliced=True, data=s); envs.append(e)
    return envs

# ---------------------------------------------------------------- bundles (what was read)
def read_bundle(d):
    """-> {key: {"rev":..,"ids":{part:id},"record":dict}} from note descriptions saved by the model."""
    pieces = {}
    if not d or not os.path.isdir(d): return {}
    for fn in sorted(os.listdir(d)):
        p = os.path.join(d, fn)
        if not os.path.isfile(p): continue
        txt = open(p, encoding='utf-8').read().strip()
        oid = None
        if txt.startswith('#'):
            first, _, txt = txt.partition('\n'); oid = first.lstrip('#').strip() or None
        try: e = json.loads(txt)
        except Exception as ex: raise SystemExit(f"{fn}: not a JSON envelope ({ex})")
        if e.get('ss') != SCHEMA: raise SystemExit(f"{fn}: unknown envelope schema {e.get('ss')}")
        pieces.setdefault(e['key'], []).append((e, oid))
    out = {}
    for key, ps in pieces.items():
        ps.sort(key=lambda t: t[0].get('part', 1))
        e0 = ps[0][0]; revs = {e.get('rev') for e, _ in ps}
        if len(revs) > 1: raise SystemExit(f"{key}: parts have different revs {revs}; re-read the record")
        n = e0.get('parts', 1)
        if len(ps) != n: raise SystemExit(f"{key}: have {len(ps)} of {n} parts; read the missing ones")
        rec = {k: v for k, v in e0.items() if k not in ('ss', 'skill', 'key', 'rev', 'updated', 'part', 'parts', 'sliced')}
        if e0.get('sliced'):
            payload = ''.join(e['data'] for e, _ in ps)
            rec['data'] = json.loads(payload) if rec['fmt'] == 'json' else payload
        out[key] = {"rev": e0['rev'], "updated": e0.get('updated'), "deleted": e0.get('deleted', False),
                    "ids": {e.get('part', 1): oid for e, oid in ps}, "record": rec}
    return out

def assemble(L, bundle, work):
    B = read_bundle(bundle); live = {k: v for k, v in B.items() if not v['deleted'] and k != '_index'}
    built = []
    for fspec in L['files']:
        f = fspec['file']; fp = os.path.join(work, f)
        if fspec['fmt'] == 'text':
            if fspec['key'] in live:
                os.makedirs(os.path.dirname(fp), exist_ok=True)
                open(fp, 'w', encoding='utf-8').write(live[fspec['key']]['record']['data']); built.append(f)
        elif fspec['fmt'] == 'csv':
            pre = fspec['key'] + '/'
            ks = sorted(k for k in live if k.startswith(pre))
            if not ks: continue
            header = live[ks[0]]['record']['header']
            order = fspec.get('group_order', [])
            ks.sort(key=lambda k: (order.index(k.split('/')[-2]) if k.split('/')[-2] in order else 99, k))
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            with open(fp, 'w', encoding='utf-8', newline='') as fh:
                w = csv.writer(fh, lineterminator='\n'); w.writerow(header)
                for k in ks: fh.write(live[k]['record']['data'])
            built.append(f)
        else:
            rest = next(r['key'] for r in fspec['records'] if r.get('rest'))
            if rest not in live:
                claimed = [k for k in live if live[k]['record'].get('file') == f]
                if claimed: print(f"warning: {f}: rest record '{rest}' not read; {f} not rebuilt")
                continue
            doc = copy.deepcopy(live[rest]['record']['data'])
            for r in fspec['records']:
                if r.get('rest'): continue
                if r.get('each'):
                    fld = r['each']; pat = '^' + re.escape(r['key']).replace(re.escape('{' + fld + '}'), '(.+)') + '$'
                    items = sorted((v['record'].get('i', 0), v['record']['data']) for k, v in live.items() if re.match(pat, k))
                    if items: set_path(doc, r['path'], [it for _, it in items])
                elif r['key'] in live:
                    set_path(doc, r['path'], live[r['key']]['record']['data'])
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            json.dump(doc, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=fspec.get('indent', 1))
            built.append(f)
    print(jdump({"assembled": built, "records_read": sorted(live)}))

def split(L, work, outdir, base=None, date=None, everything=False, new=False):
    if not base and not new:
        raise SystemExit('split needs --base <bundle_dir> (the records you read this run) or --new (first write, nothing read); without one, revisions would restart at 1')
    if base and new: raise SystemExit('use --base or --new, not both')
    date = date or datetime.date.today().isoformat()
    B = read_bundle(base) if base else {}
    recs = records_from_work(L, work)
    os.makedirs(outdir, exist_ok=True)
    plan = []; written = set()
    for key, rec in sorted(recs.items()):
        old = B.get(key)
        if old and not everything:
            same = {k: v for k, v in old['record'].items()} == rec
            if same: continue
        rev = (old['rev'] + 1) if old else 1
        written.add(key)
        for e in envelopes_for(L, key, rec, rev, date):
            part = e.get('part', 1); nm = name_of(L['skill'], key, part)
            oid = old['ids'].get(part) if old else None
            fn = os.path.join(outdir, nm.replace('/', '__') + '.json')
            open(fn, 'w', encoding='utf-8').write(jdump(e))
            plan.append({"action": "update" if oid else "create", "object_id": oid, "name": nm, "rev": rev, "chars": len(jdump(e)), "file": fn})
        if old:  # parts that no longer exist become tombstones
            newn = len(envelopes_for(L, key, rec, rev, date))
            for part, oid in old['ids'].items():
                if part > newn and oid:
                    t = {"ss": SCHEMA, "skill": L['skill'], "key": key, "rev": rev, "updated": date, "deleted": True, "part": part, "data": None}
                    fn = os.path.join(outdir, name_of(L['skill'], key, part).replace('/', '__') + '.json')
                    open(fn, 'w').write(jdump(t)); plan.append({"action": "tombstone", "object_id": oid, "name": name_of(L['skill'], key, part), "rev": rev, "file": fn})
    # records that were read but no longer exist in the data -> tombstone (never delete notes)
    for key, old in B.items():
        if key == '_index' or old['deleted'] or key in recs: continue
        if old['record'].get('file') and os.path.exists(os.path.join(work, old['record']['file'])):
            for part, oid in old['ids'].items():
                t = {"ss": SCHEMA, "skill": L['skill'], "key": key, "rev": old['rev'] + 1, "updated": date, "deleted": True, "part": part, "data": None}
                fn = os.path.join(outdir, name_of(L['skill'], key, part).replace('/', '__') + '.json')
                open(fn, 'w').write(jdump(t)); plan.append({"action": "tombstone", "object_id": oid, "name": name_of(L['skill'], key, part), "rev": old['rev'] + 1, "file": fn})
    print(jdump({"skill": L['skill'], "date": date, "writes": plan, "unchanged": sorted(k for k in recs if k in B and k not in written)}))

def do_plan(L, op):
    o = L['operations'].get(op)
    if not o: raise SystemExit(f"unknown operation {op}; known: {', '.join(L['operations'])}")
    sk = L['skill']
    print(jdump({"operation": op, "read": [f"skill-store/{sk}/{p}" for p in o.get('read', [])],
                 "may_write": [f"skill-store/{sk}/{p}" for p in o.get('write', [])],
                 "query": "query_graph_objects(type='note', name_contains=<each read prefix>, limit=50)"}))

def check(L, bundle):
    B = read_bundle(bundle)
    print(jdump({"ok": True, "records": {k: {"rev": v['rev'], "parts": len(v['ids']), "deleted": v['deleted']} for k, v in sorted(B.items())}}))

def ingest(bundle, files):
    os.makedirs(bundle, exist_ok=True); n = 0; cut = []
    for f in files:
        raw = json.load(open(f))
        if isinstance(raw, list):
            raw = json.loads(''.join(x.get('text', '') for x in raw if isinstance(x, dict)))
        objs = raw.get('objects') or ([raw['object']] if 'object' in raw else [])
        for o in objs:
            if not str(o.get('name', '')).startswith('skill-store/'): continue
            try: json.loads(o['description'])
            except Exception:
                cut.append({"name": o['name'], "object_id": o['object_id']}); continue
            fn = os.path.join(bundle, o['name'].replace('/', '__') + '.json')
            open(fn, 'w', encoding='utf-8').write(f"# {o['object_id']}\n{o['description']}"); n += 1
    print(jdump({"ingested": n, "bundle": bundle, "truncated_refetch": cut}))

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    if a[0] == 'ingest': ingest(a[1], a[2:]); sys.exit(0)
    cmd, L = a[0], load_layout(a[1])
    if cmd == 'plan': do_plan(L, a[2])
    elif cmd == 'assemble': assemble(L, a[2], a[3])
    elif cmd == 'check': check(L, a[2])
    elif cmd == 'split':
        opt = {'base': None, 'date': None}
        for i, x in enumerate(a):
            if x in ('--base', '--date'):
                if i + 1 >= len(a) or a[i + 1].startswith('--'): raise SystemExit(f'{x} needs a value')
                opt[x[2:]] = a[i + 1]
        split(L, a[2], a[3], opt['base'], opt['date'], '--all' in a, '--new' in a)
    else: raise SystemExit(__doc__)
