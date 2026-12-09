/* youspot.js — live loader shared by every skill page.
   Reads skill-store records and brain notes from the viewer's YouSpot connector,
   re-fetches descriptions YouSpot cut short, rebuilds data files the way
   tools/store.py assemble does, and reports connector problems by code. */
window.YS = (() => {
  const SERVER = 'YouSpot', DAY = 864e5;
  let mcpP = null;
  const mcp = () => (mcpP ||= (window.claude && claude.use ? claude.use('mcp') : Promise.resolve(null)));

  const body = p => {
    if (p == null) return null;
    if (typeof p === 'string') { try { return JSON.parse(p); } catch { return null; } }
    if (Array.isArray(p.content) && !p.objects && !p.object) {
      try { return JSON.parse(p.content.filter(b => b.type === 'text').map(b => b.text).join('')); } catch { return null; }
    }
    return p;
  };
  // Python's json writes NaN/Infinity, which JSON.parse refuses: read them as null.
  const jparse = t => { try { return JSON.parse(t); } catch { return JSON.parse(t.replace(/([:,\[]\s*)-?(?:NaN|Infinity)(?=\s*[,\]}])/g, '$1null')); } };
  const revOf = d => { const m = /"rev":(\d+)/.exec(d || ''); return m ? +m[1] : null; };
  const envOf = desc => { try { const e = jparse(desc); return e && e.ss === 1 ? e : null; } catch { return null; } };

  async function fullDesc(m, o, ttl) {
    if (!o.description_truncated && o.description != null) return o.description;
    const call = refresh => m.callTool(SERVER, 'get_graph_object', { object_id: o.object_id },
      { cache: { staleTime: ttl, gcTime: Math.max(ttl, DAY), refresh } });
    let r = body((await call(false)).payload);
    let d = r && r.object ? r.object.description : null;
    const want = revOf(o.description);
    if (want != null && revOf(d) !== want) { r = body((await call(true)).payload); d = r && r.object ? r.object.description : null; }
    return d;
  }

  async function pool(items, n, fn) {
    const out = new Array(items.length); let i = 0;
    await Promise.all(Array.from({ length: Math.min(n, items.length) }, async () => {
      while (i < items.length) { const k = i++; out[k] = await fn(items[k]); }
    }));
    return out;
  }

  // ---------- records and assembly (mirror of tools/store.py) ----------
  function records(envs) {
    const by = {};
    for (const e of envs) if (e && e.ss === 1) (by[e.key] ||= []).push(e);
    const out = {};
    for (const [k, ps] of Object.entries(by)) {
      ps.sort((a, b) => (a.part || 1) - (b.part || 1));
      const e0 = ps[0];
      if (e0.deleted) continue;
      if ((e0.parts || 1) !== ps.length || new Set(ps.map(p => p.rev)).size > 1) throw Object.assign(new Error(`Record ${k} is incomplete`), { code: 'incomplete' });
      let data = e0.data;
      if (e0.sliced) { const s = ps.map(p => p.data).join(''); data = e0.fmt === 'json' ? jparse(s) : s; }
      out[k] = { ...e0, data };
    }
    return out;
  }
  const setPath = (doc, path, v) => { const ps = path.split('.'); let c = doc; for (const p of ps.slice(0, -1)) c = (c[p] ||= {}); c[ps.at(-1)] = v; };
  function assemble(layout, recs) {
    const files = {};
    for (const f of layout.files) {
      if (f.fmt === 'text') { if (recs[f.key]) files[f.file] = recs[f.key].data; continue; }
      if (f.fmt === 'csv') {
        const pre = f.key + '/', order = f.group_order || [];
        const ks = Object.keys(recs).filter(k => k.startsWith(pre));
        if (!ks.length) continue;
        const g = k => k.split('/').at(-2);
        ks.sort((a, b) => ((order.indexOf(g(a)) + 1 || 99) - (order.indexOf(g(b)) + 1 || 99)) || (a < b ? -1 : 1));
        const header = recs[ks[0]].header, rows = [];
        for (const k of ks) for (const r of parseCSV(recs[k].data)) if (r.length > 1 || r[0]) rows.push(Object.fromEntries(header.map((h, i) => [h, r[i] ?? ''])));
        files[f.file] = rows; continue;
      }
      const rest = f.records.find(r => r.rest).key;
      if (!recs[rest]) continue;
      const doc = structuredClone(recs[rest].data);
      for (const r of f.records) {
        if (r.rest) continue;
        if (r.each) {
          const re = new RegExp('^' + r.key.replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace('{' + r.each + '}', '(.+)') + '$');
          const items = Object.entries(recs).filter(([k]) => re.test(k)).map(([, v]) => v).sort((a, b) => (a.i || 0) - (b.i || 0));
          if (items.length) setPath(doc, r.path, items.map(v => v.data));
        } else if (recs[r.key]) setPath(doc, r.path, recs[r.key].data);
      }
      files[f.file] = doc;
    }
    return files;
  }
  function parseCSV(t) {
    const rows = []; let row = [], f = '', q = false;
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true;
      else if (c === ',') { row.push(f); f = ''; }
      else if (c === '\n') { row.push(f); rows.push(row); row = []; f = ''; }
      else if (c !== '\r') f += c;
    }
    if (f || row.length) { row.push(f); rows.push(row); }
    return rows;
  }

  // ---------- watching ----------
  function watchQuery(m, input, onObjs, onErr) {
    return m.watchTool(SERVER, 'query_graph_objects', input, ev => {
      if (ev.type === 'error') return onErr(ev.error);
      const p = body(ev.result.payload);
      onObjs((p && p.objects) || [], ev.result.cache ? ev.result.cache.storedAt : Date.now(), p && p.total);
    }, { cache: { staleTime: 60e3, gcTime: 7 * DAY } });
  }

  /* Store of one skill. opts.want(key) limits which records are fetched in full.
     onData(recs, info) gets records keyed by store key; onState({code,message,server}). */
  async function store(skill, { want = () => true, onData, onState }) {
    const m = await mcp();
    if (!m) return onState({ code: 'no_mcp' });
    const prefix = `skill-store/${skill}/`; let sig = null;
    watchQuery(m, { type: 'note', name_contains: prefix, limit: 50 }, async (objs, at, total) => {
      try {
        objs = objs.filter(o => o.name.startsWith(prefix));
        if (total > 50) {
          for (let off = 50; off < total; off += 50) {
            const r = body((await m.callTool(SERVER, 'query_graph_objects', { type: 'note', name_contains: prefix, limit: 50, offset: off },
              { cache: { staleTime: 60e3, gcTime: 7 * DAY } })).payload);
            objs.push(...((r && r.objects) || []).filter(o => o.name.startsWith(prefix)));
          }
        }
        const keyOf = o => o.name.slice(prefix.length).replace(/~\d+$/, '');
        const need = objs.filter(o => want(keyOf(o)));
        const s = need.map(o => o.name + '@' + revOf(o.description)).sort().join('|');
        if (s === sig) return; sig = s;
        onState({ code: 'loading', count: need.length });
        const envs = (await pool(need, 6, o => fullDesc(m, o, 7 * DAY))).map(envOf);
        onData(records(envs), { at, count: need.length, objs: need.map(o => ({ id: o.object_id, key: keyOf(o) })) });
      } catch (e) { onState(e.code ? e : { code: 'bad_data', message: String(e.message || e) }); }
    }, onState);
  }

  /* Brain notes by name prefix, newest first; the first `full` get their whole text. */
  async function notes(prefix, { full = 12, onData, onState }) {
    const m = await mcp();
    if (!m) return onState({ code: 'no_mcp' });
    let sig = null;
    watchQuery(m, { type: 'note', name_contains: prefix, limit: 50, sort: 'newest' }, async (objs, at) => {
      try {
        objs = objs.filter(o => o.name.startsWith(prefix));
        const s = objs.map(o => o.object_id + ':' + (o.description_chars || (o.description || '').length)).join('|');
        if (s === sig) return; sig = s;
        const top = objs.slice(0, full);
        const texts = await pool(top, 6, o => fullDesc(m, o, 10 * 60e3));
        onData(objs.map((o, i) => ({ id: o.object_id, name: o.name, url: o.page_url, created: o.created_at, text: i < full ? texts[i] : o.description, partial: i >= full && o.description_truncated })), { at });
      } catch (e) { onState(e.code ? e : { code: 'bad_data', message: String(e.message || e) }); }
    }, onState);
  }

  async function refresh() { const m = await mcp(); if (m) { try { await m.invalidate(SERVER); } catch {} } }

  // ---------- status pill ----------
  const MSG = {
    no_mcp: 'Open this page in Claude to load your data from YouSpot.',
    not_granted: 'Open this page in Claude to load your data from YouSpot.',
    capability_disabled: 'Live data isn’t available in this view. Open the page on claude.ai.',
    server_not_connected: 'Add YouSpot in claude.ai Settings → Connectors, then reload.',
    needs_reauth: 'Reconnect YouSpot in claude.ai Settings → Connectors, then reload.',
    selection_required: 'You have more than one YouSpot connector. Choose one when Claude asks.',
    not_in_manifest: 'This page isn’t allowed to read YouSpot. Allow it to load your data.',
    approval_required: 'Reading YouSpot needs your OK.',
    blocked_by_policy: 'Your organization blocks this page from reading YouSpot.',
    server_unavailable: 'YouSpot isn’t answering right now. Try again in a minute.',
    response_too_large: 'YouSpot sent more than the page can take.',
    incomplete: 'Part of a stored record is missing. Ask Claude to check the store.',
    bad_data: 'A stored record couldn’t be read.'
  };
  function pill(onRetry) {
    const el = document.createElement('div');
    el.className = 'ys-pill'; el.setAttribute('role', 'status');
    el.innerHTML = '<span class="ys-dot"></span><span class="ys-txt">Connecting to YouSpot…</span><button type="button" class="ys-btn" hidden>Refresh</button>';
    const st = document.createElement('style');
    st.textContent = '.ys-pill{position:fixed;right:12px;bottom:12px;z-index:9999;display:flex;align-items:center;gap:8px;max-width:min(92vw,520px);padding:8px 10px 8px 12px;border-radius:999px;background:light-dark(#fff,#1c1c1f);color:light-dark(#222,#eee);box-shadow:0 2px 14px rgb(0 0 0/.18);font:13px/1.35 system-ui,sans-serif}.ys-dot{flex:none;width:8px;height:8px;border-radius:50%;background:#c9a227}.ys-pill[data-s=ok] .ys-dot{background:#2e9e62}.ys-pill[data-s=err] .ys-dot{background:#d1453b}.ys-btn{font:inherit;min-height:32px;padding:4px 12px;border-radius:999px;border:1px solid currentColor;background:none;color:inherit;cursor:pointer}.ys-btn:focus-visible{outline:2px solid #2e7dd1;outline-offset:2px}';
    document.head.appendChild(st); document.body.appendChild(el);
    const txt = el.querySelector('.ys-txt'), btn = el.querySelector('.ys-btn');
    btn.addEventListener('click', async () => { btn.disabled = true; await refresh(); if (onRetry) await onRetry(); btn.disabled = false; });
    return {
      state(s) {
        if (s.code === 'loading') { if (el.dataset.s === 'ok') return; el.dataset.s = 'load'; txt.textContent = `Loading ${s.count} records from YouSpot…`; btn.hidden = true; return; }
        el.dataset.s = 'err'; txt.textContent = MSG[s.code] || (s.message ? 'YouSpot: ' + s.message : 'Couldn’t load from YouSpot.');
        btn.hidden = !['server_unavailable', 'approval_required', 'not_in_manifest', 'upstream_error', 'tool_error', 'bad_data', 'incomplete'].includes(s.code);
        btn.textContent = s.code === 'approval_required' || s.code === 'not_in_manifest' ? 'Allow' : 'Try again';
      },
      ok(at) {
        el.dataset.s = 'ok'; btn.hidden = false; btn.textContent = 'Refresh';
        const d = new Date(at || Date.now());
        txt.textContent = 'Live from YouSpot · ' + d.toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
      },
      stale() { el.dataset.s = 'load'; btn.hidden = false; btn.textContent = 'Reload'; txt.textContent = 'Newer data in YouSpot.'; btn.onclick = () => location.reload(); }
    };
  }

  // Run a template's app code once, as a classic global script, with data constants in front.
  function boot(consts, codeId) {
    const src = document.getElementById(codeId).textContent;
    const pre = Object.entries(consts).map(([k, v]) => `const ${k} = ${JSON.stringify(v).replace(/</g, '\\u003c')};`).join('\n');
    const s = document.createElement('script'); s.textContent = pre + '\n' + src; document.body.appendChild(s);
  }

  // Small, safe Markdown: text is escaped first; then headings, tables, lists, bold, italics, code.
  function md(src) {
    const inl = t => esc(t).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>');
    const L = String(src || '').split('\n'), out = []; let i = 0;
    while (i < L.length) {
      const l = L[i];
      if (/^\s*\|/.test(l)) {
        const rows = []; while (i < L.length && /^\s*\|/.test(L[i])) rows.push(L[i++]);
        const cells = r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
        const body = rows.filter(r => !/^\s*\|[\s:|-]+\|\s*$/.test(r));
        const [h, ...rs] = body;
        out.push('<div class="scroll"><table class="stack"><thead><tr>' + cells(h).map(c => '<th>' + inl(c) + '</th>').join('') + '</tr></thead><tbody>' +
          rs.map(r => '<tr>' + cells(r).map(c => '<td>' + inl(c) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>');
        continue;
      }
      let m;
      if ((m = /^(#{1,4})\s+(.*)/.exec(l))) { const n = Math.min(m[1].length + 1, 5); out.push(`<h${n}>${inl(m[2])}</h${n}>`); i++; continue; }
      if (/^\s*[-*]\s+/.test(l)) { const it = []; while (i < L.length && /^\s*[-*]\s+/.test(L[i])) it.push('<li>' + inl(L[i++].replace(/^\s*[-*]\s+/, '')) + '</li>'); out.push('<ul>' + it.join('') + '</ul>'); continue; }
      if (/^\s*\d+\.\s+/.test(l)) { const it = []; while (i < L.length && /^\s*\d+\.\s+/.test(L[i])) it.push('<li>' + inl(L[i++].replace(/^\s*\d+\.\s+/, '')) + '</li>'); out.push('<ol>' + it.join('') + '</ol>'); continue; }
      if (!l.trim()) { i++; continue; }
      const para = []; while (i < L.length && L[i].trim() && !/^(#|\s*\||\s*[-*]\s|\s*\d+\.\s)/.test(L[i])) para.push(L[i++]);
      out.push('<p>' + inl(para.join(' ')) + '</p>');
    }
    return out.join('\n');
  }
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  return { store, notes, records, envOf, md, assemble, parseCSV, pill, boot, refresh, esc, mcp };
})();
