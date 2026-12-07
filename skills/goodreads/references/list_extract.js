// Run in a signed-in Goodreads list page (…/review/list/<user_id>?shelf=…) with the JavaScript tool, after navigate.
// Verified on all four shelves on Oct 10, 2026.
// It waits for the table, builds pipe-delimited lines (book_id|title|author|rating|date_started|date_read|date_added|pages),
// and writes them into the page body so get_page_text can return them untruncated (the tool truncates returned values near 1,300 characters).
// It returns the row count. Then call get_page_text on the same tab. The page is replaced, so navigate again for the next page.
await (async () => {
  for (let i = 0; i < 40 && document.querySelectorAll('tr.bookalike').length === 0; i++) await new Promise(r => setTimeout(r, 500));
  const MON = 'JanFebMarAprMayJunJulAugSepOctNovDec';
  const val = (tr, c) => { const td = tr.querySelector('td.field.' + c); if (!td) return ''; const lab = td.querySelector('label'); let t = td.textContent.replace(/\s+/g, ' ').trim(); if (lab) t = t.replace(lab.textContent.replace(/\s+/g, ' ').trim(), '').trim(); return t.replace(/\[edit\]/g, '').replace(/\[ ?\]/g, '').trim(); };
  const iso = s => { s = (s || '').trim(); let m = s.match(/^([A-Z][a-z]{2}) (\d{1,2}), (\d{4})$/); if (m) return `${m[3]}-${String(MON.indexOf(m[1]) / 3 + 1).padStart(2, '0')}-${String(m[2]).padStart(2, '0')}`; m = s.match(/^([A-Z][a-z]{2}) (\d{4})$/); if (m) return `${m[2]}-${String(MON.indexOf(m[1]) / 3 + 1).padStart(2, '0')}`; return ''; };
  const rating = tr => { const m = val(tr, 'rating').match(/\[ (\d) of 5 stars \]/); return m ? m[1] : ''; };
  const rows = [...document.querySelectorAll('tr.bookalike')];
  if (!rows.length) return { error: 'no rows', state: document.readyState };
  const lines = rows.map(tr => {
    const a = tr.querySelector('td.field.title a[href*="/book/show/"]'); const id = a ? (a.getAttribute('href').match(/\/book\/show\/(\d+)/) || [])[1] : '';
    const title = (a ? a.textContent : '').replace(/\s+/g, ' ').trim().replace(/:.*$/, '').replace(/ \(.*$/, '').slice(0, 60);
    let au = val(tr, 'author').replace(/\*/g, '').replace(/^author\s*/i, '').trim(); const p = au.split(', '); if (p.length === 2) au = p[1] + ' ' + p[0];
    return [id, title, au, rating(tr), iso(val(tr, 'date_started').replace(/^date started\s*/i, '')), iso(val(tr, 'date_read').replace(/^date read\s*/i, '')), iso(val(tr, 'date_added').replace(/^date added\s*/i, '')), (val(tr, 'num_pages').match(/\d+/) || [''])[0]].join('|');
  });
  document.body.innerHTML = '<pre id="out"></pre>'; document.getElementById('out').textContent = lines.join('\n');
  return lines.length;
})()
