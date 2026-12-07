#!/usr/bin/env python3
"""Build the live pages: each one reads its skill's data from YouSpot when it opens.

usage: python3 live/build.py            -> live/dist/<page>.html

Template pages reuse a skill's own template: the template's data constants are removed,
its app code waits in a text/plain script, and lib/youspot.js loads the data from the
store and then runs the code with the data in front. New pages live in live/pages/ and
use the same library (inserted where they write /*__YS_LIB__*/).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SK = os.path.join(ROOT, 'skills'); OUT = os.path.join(HERE, 'dist')
LIB = open(os.path.join(HERE, 'lib', 'youspot.js'), encoding='utf-8').read()
layout = lambda s: json.load(open(os.path.join(SK, s, 'store_layout.json')))


def text_script(code, id_):
    return f'<script type="text/plain" id="{id_}">' + code.replace('</script', '<\\/script') + '</script>'


def live_template(tpl, markers, loader, layouts):
    html = open(tpl, encoding='utf-8').read()
    start = html.index(markers[0][0])
    a = html.rindex('<script>', 0, start); b = html.index('</script>', start)
    code = html[a + len('<script>'):b]
    for s, e in markers:
        i = code.index(s); j = code.index(e) + len(e)
        code = code[:i] + code[j:]
    html = html[:a] + text_script(code, 'app-src') + html[b + len('</script>'):]
    tail = '<script>' + LIB + '</script>\n<script>{\nconst LAYOUTS = ' + json.dumps(layouts) + ';\n' + loader + '\n}</script>\n'
    i = html.rindex('</body>')
    return html[:i] + tail + html[i:]


LEDGER = r"""
const pill = YS.pill(); let booted = false;
YS.store('financial-tracking', {
  want: k => k !== 'plan-script',
  onState: s => pill.state(s),
  onData: (recs, info) => {
    if (booted) return pill.stale();
    const files = YS.assemble(LAYOUTS['financial-tracking'], recs);
    const d = files['data/financial_data.json'];
    if (!d) return pill.state({ code: 'bad_data', message: 'No ledger data in the store yet.' });
    const m = /^\s*[-*]?\s*Household:\s*(.+)$/m.exec(files['data/profile.md'] || '');
    if (m) { const h = m[1].trim(); document.title = h + ' — Wealth Ledger'; const el = document.getElementById('household'); if (el) el.textContent = ' — ' + h; }
    YS.boot({ FINANCIAL_DATA: d }, 'app-src'); booted = true; pill.ok(info.at);
  }
});
"""

REVIEW = r"""
const pill = YS.pill(); let booted = false;
YS.store('month-in-review', {
  want: k => k !== 'profile',
  onState: s => pill.state(s),
  onData: (recs, info) => {
    if (booted) return pill.stale();
    const files = YS.assemble(LAYOUTS['month-in-review'], recs);
    const d = files['data/reviews.json'];
    if (!d) return pill.state({ code: 'bad_data', message: 'No review archive in the store yet.' });
    YS.boot({ REVIEW_DATA: d, IDP_DOC: files['data/idp.md'] || '', OBIT_DOC: files['data/obituary.md'] || '' }, 'app-src');
    booted = true; pill.ok(info.at);
  }
});
"""

TRACKER_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fitness Tracker</title>
<style>:root{color-scheme:light}body{margin:0;background:#f6f7f9;font:15px/1.5 system-ui,sans-serif;color:#1d2330}#root{min-height:100vh}
.wait{padding:64px 20px;text-align:center;color:#5b6475}</style></head>
<body><div id="root"><p class="wait">Loading your fitness data from YouSpot…</p></div>
__BUNDLE__
<script>__LIB__</script>
<script>{
const pill = YS.pill(); let booted = false;
const WANT = new Set(['tracker-meta','tracker-weeks','living-plan','oura-summary','ow-oura-monthly','ow-oura-daily','ow-withings','ow-meta']);
YS.store('health-tracker', {
  want: k => WANT.has(k),
  onState: s => pill.state(s),
  onData: (recs, info) => {
    if (booted) return pill.stale();
    const t = recs['tracker-meta'] && recs['tracker-meta'].data;
    if (!t) return pill.state({ code: 'bad_data', message: 'No tracker data in the store yet.' });
    const ow = (recs['ow-meta'] && structuredClone(recs['ow-meta'].data)) || {};
    ow.oura = ow.oura || {};
    if (recs['ow-oura-monthly']) ow.oura.monthly = recs['ow-oura-monthly'].data;
    if (recs['ow-oura-daily']) ow.oura.daily_120 = recs['ow-oura-daily'].data;
    if (recs['ow-withings']) ow.withings = recs['ow-withings'].data;
    const sig = (recs['oura-summary'] && recs['oura-summary'].data.signals) || {};
    const lp = recs['living-plan'] && recs['living-plan'].data;
    window.__T = { ...t, WEEKS: (recs['tracker-weeks'] && recs['tracker-weeks'].data) || [],
      LIVING_PLAN: (lp && lp.sections) || [], HEADER: String(t.HEADER || '').replace('{DATA_VERSION}', t.DATA_VERSION || ''),
      OW: { oura: { ...ow.oura, signals: sig }, withings: ow.withings || {} } };
    const s = document.createElement('script'); s.textContent = document.getElementById('bundle').textContent; document.body.appendChild(s);
    const root = document.getElementById('root'); root.textContent = ''; window.__mountTracker(root);
    booted = true; pill.ok(info.at);
  }
});
}</script></body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    built = {}
    all_layouts = {s: layout(s) for s in os.listdir(SK) if os.path.isfile(os.path.join(SK, s, 'store_layout.json'))}

    built['wealth-ledger'] = live_template(os.path.join(SK, 'financial-tracking', 'dashboard_template.html'),
        [('/* ===== FINANCIAL_DATA_START ===== */', '/* ===== FINANCIAL_DATA_END ===== */')], LEDGER,
        {'financial-tracking': all_layouts['financial-tracking']})
    built['month-in-review'] = live_template(os.path.join(SK, 'month-in-review', 'month_in_review_template.html'),
        [('/* ===== REVIEW_DATA_START ===== */', '/* ===== REVIEW_DATA_END ===== */'),
         ('/* ===== IDP_DOC_START ===== */', '/* ===== IDP_DOC_END ===== */'),
         ('/* ===== OBIT_DOC_START ===== */', '/* ===== OBIT_DOC_END ===== */')], REVIEW,
        {'month-in-review': all_layouts['month-in-review']})

    tdir = os.path.join(HERE, 'tracker')
    subprocess.run([sys.executable, os.path.join(tdir, 'make_app.py'), os.path.join(SK, 'health-tracker', 'fitness_tracker.template.jsx'), os.path.join(tdir, 'app.jsx')], check=True)
    subprocess.run(['npx', 'esbuild', 'entry.jsx', '--bundle', '--minify', '--format=iife', '--jsx=automatic',
                    '--define:process.env.NODE_ENV="production"', '--outfile=tracker.bundle.js', '--log-level=warning'], cwd=tdir, check=True)
    bundle = open(os.path.join(tdir, 'tracker.bundle.js'), encoding='utf-8').read()
    built['fitness-tracker'] = TRACKER_PAGE.replace('__BUNDLE__', text_script(bundle, 'bundle')).replace('__LIB__', LIB)

    pdir = os.path.join(HERE, 'pages')
    for fn in sorted(os.listdir(pdir)):
        if fn.endswith('.html'):
            src = open(os.path.join(pdir, fn), encoding='utf-8').read()
            built[fn[:-5]] = src.replace('/*__YS_LIB__*/', LIB).replace('/*__LAYOUTS__*/', json.dumps(all_layouts))

    for name, html in built.items():
        p = os.path.join(OUT, name + '.html'); open(p, 'w', encoding='utf-8').write(html)
        print(f'{name}: {len(html):,} bytes')


if __name__ == '__main__':
    main()
