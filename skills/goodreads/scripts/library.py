"""Maintain the skill's cached Goodreads library (data/library.csv) and its state (data/library_state.json).
Usage: python3 scripts/library.py <command> [options]   (add --data DIR to point at another data folder)
Commands
  status                         counts by shelf, refresh dates, flags (needs full refresh, slots, stale books)
  compare --read N --to-read N --currently-reading N --dnf N [--total N]
                                 compare the public-profile counts with the cache; says in sync or what drifted
  upsert rows.json [--complete SHELF]
                                 merge scraped rows. --complete SHELF means the file lists that whole shelf, so
                                 cached rows on it that are absent get shelf='check' (moved or removed)
  set-shelf --id ID --shelf S [--date-read YYYY-MM-DD] [--rating N] [--slot NAME] [--date-started YYYY-MM-DD]
                                 record a change after it was made and confirmed on Goodreads
  currently                      the currently-reading slots: age, stale flag, free slots against the target
  last-read                      the most recent finished book by date_read
  finished [--since YYYY-MM-DD]  books finished since a date
  rekey --old a:ASIN --new GOODREADS_ID [--shelf S]
                                 after adding an Audible-only title on Goodreads, swap its placeholder id for the real one
  find QUERY                     search title or author
  mark-refresh --full|--incremental [--read N --to-read N --currently-reading N --dnf N --total N]
                                 stamp the state after a refresh and save the profile counts it matched
  brain-pending                  books on read / currently-reading that are not yet marked as in the YouSpot brain,
                                 each with the note name, description and url to create (see SKILL.md, Brain sync)
  brain-stale                    books whose brain note still shows an older shelf (for example Currently reading
                                 after the book moved to Read), each with the rewritten description
  brain-mark --ids ID [ID ...] [--from-file F]
                                 stamp books as present in the brain (brain_synced = today) and record the shelf the
                                 note now shows (brain_shelf), once confirmed there: created, found, or updated
Row fields for upsert: book_id (required), title, author, shelf, rating, date_added, date_started, date_read,
pages, isbn13, tags, why, slot, notes. Unknown fields are ignored. Empty values never overwrite known ones."""
import csv, json, sys, os, datetime as dt, argparse
HERE=os.path.dirname(os.path.abspath(__file__)); DEFAULT=os.path.join(os.path.dirname(HERE),'data')
COLS=["book_id","title","author","shelf","rating","date_added","date_started","date_read","pages","isbn13","url","slot","tags","why","source","last_seen","notes","audible_asin","audible_status","audible_rating","proposed_shelf","brain_synced","brain_shelf"]
SHELVES=("read","to-read","currently-reading","did-not-finish")  # other shelf values: unknown, check, pending-add (an Audible title not yet on Goodreads)
def paths(d): return os.path.join(d,'library.csv'), os.path.join(d,'library_state.json')
def load(d):
    p,s=paths(d); rows=[]
    if os.path.exists(p):
        rows=list(csv.DictReader(open(p,encoding='utf-8',newline='')))
        for r in rows:
            for k in COLS: r.setdefault(k,'') if r.get(k) is not None else r.update({k:''})
    st=json.load(open(s,encoding='utf-8')) if os.path.exists(s) else {}
    return rows,st
def save(d,rows,st):
    p,s=paths(d)
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=COLS,extrasaction='ignore'); w.writeheader()
        for r in sorted(rows,key=lambda r:(r.get('shelf',''),r.get('title',''))): w.writerow(r)
    json.dump(st,open(s,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
def today(): return dt.date.today().isoformat()
def counts(rows):
    c={k:0 for k in SHELVES}
    for r in rows:
        if r['shelf'] in c: c[r['shelf']]+=1
    return c
def pdate(s):
    try: return dt.date.fromisoformat(s)
    except: return None
def age(r):
    d=pdate(r.get('date_started') or '') or pdate(r.get('date_added') or '')
    return (dt.date.today()-d).days if d else None
def cmd_status(a,rows,st):
    c=counts(rows); tgt=st.get('rules',{}).get('currently_reading_target',5); stale=st.get('rules',{}).get('stale_days',90)
    out={"rows":len(rows),"shelves":c,"unknown_or_check":sum(1 for r in rows if r['shelf'] not in SHELVES),
      "needs_full_refresh":st.get('needs_full_refresh',True),"last_full_refresh":st.get('last_full_refresh'),"last_incremental":st.get('last_incremental'),
      "profile_counts_seen":st.get('profile_counts_seen'),"currently_reading_target":tgt}
    cur=[r for r in rows if r['shelf']=='currently-reading']
    out["currently_reading"]=len(cur); out["free_slots"]=max(0,tgt-len(cur)); out["over_target"]=max(0,len(cur)-tgt)
    out["stale_currently_reading"]=[r['title'] for r in cur if (age(r) or 0)>stale]
    out["brain_pending"]=len(brain_pending(rows)); out["brain_stale"]=len(brain_stale(rows))
    print(json.dumps(out,indent=1,ensure_ascii=False))
def cmd_compare(a,rows,st):
    c=counts(rows); want={"read":a.read,"to-read":a.to_read,"currently-reading":a.currently_reading,"did-not-finish":a.dnf}
    drift={k:{"profile":v,"cache":c[k],"change":v-c[k]} for k,v in want.items() if v is not None and v!=c[k]}
    tot=len([r for r in rows if r['shelf'] in SHELVES])
    print(json.dumps({"in_sync":not drift and not st.get('needs_full_refresh',True),"needs_full_refresh":st.get('needs_full_refresh',True),"drift":drift,"cache_total":tot,"profile_total":a.total},indent=1))
def cmd_upsert(a,rows,st):
    new=json.load(open(a.file,encoding='utf-8')); idx={r['book_id']:r for r in rows}; added=changed=0; seen=set()
    for n in new:
        bid=str(n.get('book_id','')).strip()
        if not bid: raise SystemExit(f"row without book_id: {n}")
        seen.add(bid); r=idx.get(bid); existed=r is not None
        if not existed:
            r={k:'' for k in COLS}; r['book_id']=bid; r['url']=f"https://www.goodreads.com/book/show/{bid}"; r['source']='browser'; rows.append(r); idx[bid]=r; added+=1
        before={k:r[k] for k in COLS if k!='last_seen'}
        for k,v in n.items():
            if k in COLS and k!='book_id' and v not in (None,''):
                if k=='shelf' and v not in SHELVES: raise SystemExit(f"bad shelf {v!r} for {bid}")
                r[k]=str(v)
        if existed and before!={k:r[k] for k in COLS if k!='last_seen'}: changed+=1
        r['last_seen']=today()
    missing=0
    if a.complete:
        for r in rows:
            if r['shelf']==a.complete and r['book_id'] not in seen: r['shelf']='check'; r['notes']=(r['notes']+' | not on '+a.complete+' at '+today()).strip(' |'); missing+=1
    save(a.data,rows,st); print(json.dumps({"added":added,"updated_existing":changed,"now_missing_from_shelf":missing,"rows":len(rows)}))
def cmd_setshelf(a,rows,st):
    r=next((r for r in rows if r['book_id']==a.id),None)
    if not r: raise SystemExit(f"book_id {a.id} not in the cache; upsert it first")
    if a.shelf not in SHELVES: raise SystemExit(f"bad shelf {a.shelf!r}")
    r['shelf']=a.shelf; r['last_seen']=today(); r['proposed_shelf']=''
    if a.date_read: r['date_read']=a.date_read
    if a.rating is not None: r['rating']=str(a.rating)
    if a.slot is not None: r['slot']=a.slot
    if a.date_started: r['date_started']=a.date_started
    if a.shelf=='currently-reading' and not r['date_started']: r['date_started']=today()
    if a.shelf!='currently-reading': r['slot']=''
    save(a.data,rows,st); print(json.dumps({"updated":r['title'],"shelf":r['shelf']}))
def cmd_rekey(a,rows,st):
    r=next((r for r in rows if r['book_id']==a.old),None)
    if not r: raise SystemExit(f"{a.old} not in the cache")
    if any(x['book_id']==a.new for x in rows): raise SystemExit(f"{a.new} already in the cache")
    r['book_id']=a.new; r['url']=f"https://www.goodreads.com/book/show/{a.new}"; r['source']='audible+goodreads'; r['proposed_shelf']=''
    if a.shelf:
        if a.shelf not in SHELVES: raise SystemExit(f"bad shelf {a.shelf!r}")
        r['shelf']=a.shelf
    r['last_seen']=today(); save(a.data,rows,st); print(json.dumps({"rekeyed":r['title'],"to":a.new,"shelf":r['shelf']}))
def cmd_currently(a,rows,st):
    tgt=st.get('rules',{}).get('currently_reading_target',5); stale=st.get('rules',{}).get('stale_days',90)
    cur=[r for r in rows if r['shelf']=='currently-reading']
    slots={s['name'] for s in st.get('slots',[])}; used={r['slot'] for r in cur if r['slot']}
    print(json.dumps({"target":tgt,"count":len(cur),"free_slots":max(0,tgt-len(cur)),"over_target":max(0,len(cur)-tgt),
      "books":[{"title":r['title'],"author":r['author'],"slot":r['slot'] or None,"age_days":age(r),"stale":(age(r) or 0)>stale} for r in cur],
      "unfilled_named_slots":sorted(slots-used)},indent=1,ensure_ascii=False))
def cmd_lastread(a,rows,st):
    d=sorted([r for r in rows if r['shelf']=='read' and pdate(r['date_read'])],key=lambda r:r['date_read'],reverse=True)
    print(json.dumps({"last_read":({k:d[0][k] for k in ('title','author','date_read','rating')} if d else None),"read_rows":sum(1 for r in rows if r['shelf']=='read'),"read_rows_with_date":len(d)},indent=1,ensure_ascii=False))
def cmd_finished(a,rows,st):
    d=sorted([r for r in rows if r['shelf']=='read' and pdate(r['date_read']) and (not a.since or r['date_read']>=a.since)],key=lambda r:r['date_read'])
    print(json.dumps([{k:r[k] for k in ('title','author','date_read','rating')} for r in d],indent=1,ensure_ascii=False))
def cmd_find(a,rows,st):
    q=a.query.lower(); print(json.dumps([{k:r[k] for k in ('book_id','title','author','shelf','date_read','slot')} for r in rows if q in r['title'].lower() or q in r['author'].lower()],indent=1,ensure_ascii=False))
def cmd_mark(a,rows,st):
    if a.full: st['last_full_refresh']=today(); st['needs_full_refresh']=False
    st['last_incremental']=today()
    seen={"date":today()}
    for k,v in (("read",a.read),("to_read",a.to_read),("currently_reading",a.currently_reading),("did_not_finish",a.dnf),("total",a.total)):
        if v is not None: seen[k]=v
    if len(seen)>1: st['profile_counts_seen']=seen
    save(a.data,rows,st); print(json.dumps({"state":{k:st.get(k) for k in ('last_full_refresh','last_incremental','needs_full_refresh','profile_counts_seen')}},indent=1))
BRAIN_SHELVES=("read","currently-reading")
def brain_pending(rows):
    """Rows that belong in the brain (read or currently-reading, real Goodreads id) and are not stamped yet."""
    return [r for r in rows if r['shelf'] in BRAIN_SHELVES and not r['book_id'].startswith('a:') and not r.get('brain_synced')]
def brain_stale(rows):
    """Notes already in the brain whose shelf text no longer matches the cache (moved between read, currently-reading and did-not-finish)."""
    return [r for r in rows if r.get('brain_synced') and r['shelf'] in BRAIN_SHELVES+("did-not-finish",) and not r['book_id'].startswith('a:')
            and r.get('brain_shelf') and r['brain_shelf']!=r['shelf']]
def brain_description(r):
    """Same wording as the notes already in the brain, so new notes read like the 251 that exist."""
    d=[]
    if r['author']: d.append(f"Book by {r['author']}.")
    d.append("Goodreads shelf: "+{"currently-reading":"Currently reading","did-not-finish":"Did not finish"}.get(r['shelf'],"Read")+".")
    if r['shelf']=='did-not-finish':
        if r['date_started']: d.append(f"Started: {r['date_started']}.")
        try: stars=float(r['rating'])
        except ValueError: stars=0
        if stars>0: d.append(f"Avi's rating: {stars:g}/5.")
    elif r['shelf']=='currently-reading':
        if r['date_started']: d.append(f"Started: {r['date_started']}.")
        if r['slot']: d.append(f"Currently-reading slot: {r['slot']}.")
    else:
        try: stars=float(r['rating'])
        except ValueError: stars=0
        if stars>0: d.append(f"Avi's rating: {stars:g}/5.")
        else: d.append("Not rated on Goodreads.")
        if r['date_read']:
            d.append(f"Date read: {r['date_read']}.")
            if r['date_read']=='2026-02-28': d.append("(Marked read during the Feb 2026 library cleanup; may not be the actual finish date.)")
    return " ".join(d)
def cmd_brainpending(a,rows,st):
    out=[{"book_id":r['book_id'],"title":r['title'],"author":r['author'],"shelf":r['shelf'],"url":r['url'],
          "name":"Book: "+r['title'],"description":brain_description(r)} for r in brain_pending(rows)]
    print(json.dumps({"count":len(out),"books":out},indent=1,ensure_ascii=False))
def cmd_brainstale(a,rows,st):
    out=[{"book_id":r['book_id'],"title":r['title'],"author":r['author'],"url":r['url'],"from_shelf":r['brain_shelf'],"to_shelf":r['shelf'],
          "new_description":brain_description(r)} for r in brain_stale(rows)]
    print(json.dumps({"count":len(out),"books":out},indent=1,ensure_ascii=False))
def cmd_brainmark(a,rows,st):
    ids=list(a.ids or [])
    if a.from_file: ids+=open(a.from_file,encoding='utf-8').read().split()
    if not ids: raise SystemExit("give --ids or --from-file")
    idx={r['book_id']:r for r in rows}; missing=[i for i in ids if i not in idx]
    if missing: raise SystemExit(f"not in the cache: {missing}")
    for i in ids: idx[i]['brain_synced']=today(); idx[i]['brain_shelf']=idx[i]['shelf']
    save(a.data,rows,st); print(json.dumps({"marked":len(ids),"still_pending":len(brain_pending(rows))}))
import re
def _mkey(t,a): return re.sub(r'[^a-z0-9]','',(t+'|'+a).lower().replace('\u2019',"'").replace("'",''))
def memory_line(r): return f"- [stated] {r['title']} \u2014 {r['author']}"
def cmd_memorydiff(a,rows,st):
    """Compare the cache's Read shelf with the books-read memory file (a.file = its current text)."""
    txt=open(a.file,encoding='utf-8').read() if a.file else ''
    have={}
    for ln in txt.splitlines():
        if ln.startswith('- [stated] ') and ' \u2014 ' in ln:
            t,au=ln[len('- [stated] '):].rsplit(' \u2014 ',1); have[_mkey(t,au)]=ln
    read=[r for r in rows if r['shelf']=='read']; want={_mkey(r['title'],r['author']):r for r in read}
    add=[memory_line(r) for k,r in sorted(want.items(),key=lambda x:x[1]['title'].lower()) if k not in have]
    remove=[ln for k,ln in have.items() if k not in want]
    print(json.dumps({"read_in_cache":len(read),"lines_in_memory":len(have),"add_count":len(add),"remove_count":len(remove),"add":add,"remove":remove},indent=1,ensure_ascii=False))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',default=DEFAULT); sp=ap.add_subparsers(dest='cmd',required=True)
    sp.add_parser('status')
    c=sp.add_parser('compare')
    for k in ('read','to-read','currently-reading','dnf','total'): c.add_argument('--'+k,type=int,dest=k.replace('-','_'))
    u=sp.add_parser('upsert'); u.add_argument('file'); u.add_argument('--complete')
    s=sp.add_parser('set-shelf'); s.add_argument('--id',required=True); s.add_argument('--shelf',required=True); s.add_argument('--date-read'); s.add_argument('--rating',type=int); s.add_argument('--slot'); s.add_argument('--date-started')
    rk=sp.add_parser('rekey'); rk.add_argument('--old',required=True); rk.add_argument('--new',required=True); rk.add_argument('--shelf')
    sp.add_parser('currently'); sp.add_parser('last-read')
    f=sp.add_parser('finished'); f.add_argument('--since')
    fd=sp.add_parser('find'); fd.add_argument('query')
    m=sp.add_parser('mark-refresh'); m.add_argument('--full',action='store_true'); m.add_argument('--incremental',action='store_true')
    for k in ('read','to-read','currently-reading','dnf','total'): m.add_argument('--'+k,type=int,dest=k.replace('-','_'))
    sp.add_parser('brain-pending'); sp.add_parser('brain-stale')
    bm=sp.add_parser('brain-mark'); bm.add_argument('--ids',nargs='+'); bm.add_argument('--from-file')
    md=sp.add_parser('memory-diff'); md.add_argument('--file',required=True)
    a=ap.parse_args(); rows,st=load(a.data)
    {'status':cmd_status,'compare':cmd_compare,'upsert':cmd_upsert,'set-shelf':cmd_setshelf,'rekey':cmd_rekey,'currently':cmd_currently,'last-read':cmd_lastread,'finished':cmd_finished,'find':cmd_find,'mark-refresh':cmd_mark,'brain-pending':cmd_brainpending,'brain-stale':cmd_brainstale,'brain-mark':cmd_brainmark,'memory-diff':cmd_memorydiff}[a.cmd](a,rows,st)
if __name__=='__main__': main()
