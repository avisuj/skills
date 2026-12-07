// Run on a signed-in Audible library page (https://www.audible.com/library/titles?pageSize=50&page=N) with the JavaScript tool, after navigate.
// Verified on all five pages on Oct 10, 2026 (241 titles). Read-only: it only reads the page.
// Prints lines: asin|title|author|rating|status  (rating = YOUR stars, 0 if unrated; status = Finished | Unfinished | "3h 38m left")
// It writes the lines into the page body so get_page_text can return them untruncated, and returns the row count.
// Then call get_page_text on the same tab, save the lines to a file, and run: python3 scripts/audible_sync.py ingest lines.txt
await (async () => {
  for (let i = 0; i < 40 && document.querySelectorAll('.adbl-library-content-row').length === 0; i++) await new Promise(r => setTimeout(r, 500));
  await new Promise(r => setTimeout(r, 1500));
  const rows = [...document.querySelectorAll('.adbl-library-content-row')];
  if (!rows.length) return { error: 'no rows', state: document.readyState };
  const clean = s => (s || '').replace(/\s+/g, ' ').trim();
  const lines = rows.map(r => {
    const asin = r.id.replace('adbl-library-content-row-', '');
    const t = r.innerText.split('\n').map(s => s.trim()).filter(Boolean);
    const title = clean(t[0]).replace(/\s*\(.*?\)\s*/g, ' ').trim();
    const by = clean((t.find(s => /^By:/.test(s)) || '').replace(/^By:\s*/, '')).split(',')[0].replace(/\b(Ph\.?D\.?|M\.?D\.?|PhD|LPC)\b/g, '').trim();
    const w = r.querySelector('.bc-rating-stars'); const rating = w ? w.getAttribute('data-star-count') : '0';
    const txt = r.innerText;
    const st = /(^|\n)\s*Finished\s*(\n|$)/.test(txt) ? 'Finished' : ((txt.match(/(\d+h \d+m|\d+m) left/) || [])[0] || (/Mark as finished/.test(txt) ? 'Unfinished' : ''));
    return [asin, title, by, rating, st].join('|');
  });
  document.body.innerHTML = '<pre id="out"></pre>'; document.getElementById('out').textContent = lines.join('\n');
  return lines.length;
})()
