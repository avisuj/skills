"""Sync Avi's Audible library into the Goodreads cache (data/library.csv) and stage the Goodreads changes.
Usage:
  python3 scripts/audible_sync.py compare lines.txt    # how many rows in this page are new / changed / unchanged against data/audible.csv
  python3 scripts/audible_sync.py ingest lines.txt     # lines: asin|title|author|rating(0-5)|status (Finished | Unfinished | 'Xh Ym left')
  python3 scripts/audible_sync.py ingest lines.txt --partial   # merge into the saved Audible list (the normal, incremental run)
  python3 scripts/audible_sync.py diff                 # writes data/audible_batch.json and prints a summary
  python3 scripts/audible_sync.py batch                # prints the staged batch in full
  python3 scripts/audible_sync.py reset                # drops pending-add rows and Audible fields so a fresh full ingest re-matches everything
Cache changes are automatic. NOTHING is written to Goodreads by this script: the batch is shown to Avi, he confirms,
and the changes are made in his browser (see SKILL.md). Audible stars: 1 Not for me, 2 It's okay, 3 Pretty good, 4 It's great, 5 I love it.
A rating of 0 means he has not rated the title on Audible."""
import sys, os, re, csv, json, difflib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as L
DATA=L.DEFAULT
AUD_COLS=["asin","title","author","rating","status","matched_book_id","match_type"]
PRIVATE=("grief","griev","shame","trauma","depress","anxiety","suicid","sorrow","inner child","self-compassion","unf*ck","betray","apolog","mourning","recovery handbook","dad she needs")
SERIES_PREFIX=("His Dark Materials","The Book of Dust","Percy Jackson and the Olympians")
KIDS=("minecraft",)
KIDS_AUTHORS=("winter morgan","mark cheverton","jill murphy","dr. seuss")
def norm(s):
    s=(s or '').lower().replace("’","'"); s=re.sub(r"\(.*?\)","",s); s=re.sub(r"[^a-z0-9' ]"," ",s); s=s.replace("'",""); s=re.sub(r"\s+"," ",s).strip()
    return re.sub(r"^(the|a|an) ","",s)
def keys(t):
    base=re.sub(r"\(.*?\)","",t or ''); parts=[p.strip() for p in base.split(':') if p.strip()]
    ks={norm(base)}|{norm(p) for p in parts}
    return {k for k in ks if k}
SKIP={"phd","ph","d","md","m","lpc","dr","st","jr","sj","s","j"}
def lastnames(a):
    out=set()
    for name in re.split(r",| and |&",a or ''):
        toks=[t for t in re.sub(r"[^A-Za-z\u00c0-\u024f' ]"," ",name).split() if t.lower().strip(".") not in SKIP]
        if toks: out.add(toks[-1].lower())
    return out
def best(rows,asin_title,asin_author):
    ks=keys(asin_title); al=lastnames(asin_author); cand=[]
    for r in rows:
        if r['shelf'] not in L.SHELVES: continue
        g=norm(r['title']); 
        score=1.0 if g in ks else max((difflib.SequenceMatcher(None,g,k).ratio() for k in ks),default=0)
        am=bool(al & lastnames(r['author']))
        prefix=am and any(len(k)>=12 and (g.startswith(k+' ') or k.startswith(g+' ')) for k in ks if k!=g)
        if score>=0.93 or prefix:
            cand.append((am,score if score>=0.93 else 0.93,r))
    if not cand: return None,None
    cand.sort(key=lambda x:(x[0],x[1]),reverse=True)
    am,score,r=cand[0]
    return r,('title+author' if am else 'title-only')
def read_audible(d):
    p=os.path.join(d,'audible.csv'); return list(csv.DictReader(open(p,encoding='utf-8',newline=''))) if os.path.exists(p) else []
def load_overrides():
    p=os.path.join(DATA,'audible_overrides.json'); return json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
def parse_lines(path):
    out=[]
    for ln in open(path,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.count('|')<4: continue
        asin,title,author,rating,status=ln.split('|',4)
        out.append({"asin":asin.strip(),"title":title.strip(),"author":author.strip(),"rating":rating.strip() or '0',"status":status.strip() or 'Unfinished'})
    return out
def cmd_compare(a):
    known={x['asin']:x for x in read_audible(DATA)}; new=chg=same=0; changed=[]
    for x in parse_lines(a.file):
        k=known.get(x['asin'])
        if k is None: new+=1
        else:
            fin=lambda st:'Finished' if st=='Finished' else 'Unfinished'
            if k['rating']!=x['rating'] or fin(k['status'])!=fin(x['status']): chg+=1; changed.append(x['title'])
            else: same+=1
    n=new+chg+same
    print(json.dumps({"rows":n,"new":new,"changed":chg,"unchanged":same,"changed_titles":changed,"read_next_page":bool(n) and same==0}))
def cmd_ingest(a):
    rows,st=L.load(DATA); seen={}; ov=load_overrides()
    aud=parse_lines(a.file)
    idx={r['book_id']:r for r in rows}; byasin={r['audible_asin']:r for r in rows if r['audible_asin']}
    matched=newrows=0
    for x in aud:
        status='Finished' if x['status']=='Finished' else 'Unfinished'
        r=byasin.get(x['asin']); mt='asin' if r else ''
        o=ov.get(x['asin'])
        if o=='skip': continue
        if o=='new': r=None; mt=''
        elif o and o in idx: r=idx[o]; mt='override'
        elif r is None:
            r,mt=best(rows,x['title'],x['author'])
        if r is not None:
            x['matched_book_id']=r['book_id']; x['match_type']=mt; matched+=1
            if not r['audible_asin'] or r['audible_asin']==x['asin']: r['audible_asin']=x['asin']
            if mt=='title-only' and not o: pass
            r['audible_status']=status if (status=='Finished' or r['audible_status']!='Finished') else r['audible_status']
            if int(x['rating'])>int(r['audible_rating'] or 0): r['audible_rating']=x['rating']
            r['last_seen']=L.today()
        else:
            key='a:'+x['asin']; x['matched_book_id']=key; x['match_type']='new'
            nr={k:'' for k in L.COLS}
            ptitle=re.sub(r"\(.*?\)","",x['title']).strip()
            if ':' in ptitle:
                pre,post=[p.strip() for p in ptitle.split(':',1)]
                ptitle=post if pre in SERIES_PREFIX and post else pre
            nr.update({"book_id":key,"title":ptitle,"author":x['author'],"shelf":"pending-add","source":"audible","last_seen":L.today(),
              "audible_asin":x['asin'],"audible_status":status,"audible_rating":x['rating'] if x['rating']!='0' else '',
              "proposed_shelf":"read" if status=='Finished' else "to-read",
              "notes":("Audible: "+x['status']) if 'left' in x['status'] else ''})
            # fold duplicates of the same title and author
            dup=next((q for q in rows if q['shelf']=='pending-add' and norm(q['title'])==norm(nr['title']) and lastnames(q['author'])&lastnames(nr['author'])),None)
            if dup:
                x['matched_book_id']=dup['book_id']; x['match_type']='duplicate'
                if status=='Finished': dup['proposed_shelf']='read'; dup['audible_status']='Finished'
                if int(nr['audible_rating'] or 0)>int(dup['audible_rating'] or 0): dup['audible_rating']=nr['audible_rating']
            else:
                rows.append(nr); newrows+=1
    L.save(DATA,rows,st)
    allaud=aud
    if a.partial:
        merged={x['asin']:x for x in read_audible(DATA)}
        for x in aud: merged[x['asin']]=x
        allaud=list(merged.values())
    with open(os.path.join(DATA,'audible.csv'),'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=AUD_COLS,extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in allaud]
    st['last_audible_sync']=L.today(); st['last_audible_mode']='incremental' if a.partial else 'full'
    st['audible_counts']={"titles":len(allaud),"finished":sum(1 for x in allaud if x['status']=='Finished'),"rated":sum(1 for x in allaud if x['rating']!='0')}
    json.dump(st,open(os.path.join(DATA,'library_state.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    print(json.dumps({"rows_read":len(aud),"matched_to_goodreads_rows":matched,"new_pending_rows":newrows,"mode":st['last_audible_mode'],"state":st['audible_counts']}))
def flags(r):
    t=(r['title']+' '+r['author']).lower(); f=[]
    if any(k in t for k in PRIVATE): f.append('private-topic')
    if any(k in t for k in KIDS) or any(k in r['author'].lower() for k in KIDS_AUTHORS): f.append('kids')
    return f
def cmd_diff(a):
    rows,st=L.load(DATA); aud=read_audible(DATA); byid={r['book_id']:r for r in rows}
    adds=[];moves=[];rate=[];conflicts=[];info=[];ambiguous=[];held=[]
    done=set()
    for r in rows:
        if not r['audible_asin']: continue
        if r['book_id'] in done: continue
        done.add(r['book_id'])
        fin=r['audible_status']=='Finished'; ar=int(r['audible_rating'] or 0)
        base={"book_id":r['book_id'],"title":r['title'],"author":r['author'],"goodreads_shelf":r['shelf'],"goodreads_rating":r['rating'] or None,"audible_rating":ar or None,"flags":flags(r)}
        am=next((x for x in aud if x['matched_book_id']==r['book_id'] and x['match_type']=='title-only'),None)
        if r['shelf']=='pending-add':
            (held if base['flags'] else adds).append({**base,"to_shelf":r['proposed_shelf'],"note":r['notes']})
            if ar: rate.append({**base,"rating":ar,"reason":"new book, rated on Audible","held":bool(base['flags'])})
            continue
        if am: ambiguous.append({**base,"audible_title":am['title'],"audible_author":am['author'],"why":"same title, different author"}); continue
        if fin and r['shelf']!='read':
            (conflicts if r['shelf']=='did-not-finish' else moves).append({**base,"to_shelf":"read","why":"finished on Audible"})
        if ar:
            if not r['rating']: rate.append({**base,"rating":ar,"reason":"unrated on Goodreads"})
            elif int(r['rating'])!=ar: rate.append({**base,"rating":ar,"from":int(r['rating']),"reason":"Audible rating differs from Goodreads; Audible is the source"})
        if (not fin) and r['shelf']=='read': info.append({**base,"why":"unfinished on Audible, but read on Goodreads (probably read in print or on Kindle)"})
    out={"generated":L.today(),"counts":{"add_to_goodreads":len(adds),"add_as_read":sum(1 for x in adds if x['to_shelf']=='read'),"add_as_to_read":sum(1 for x in adds if x['to_shelf']=='to-read'),
         "held_back_private_or_kids":len(held),"held_private_topic":sum(1 for x in held if 'private-topic' in x['flags']),"held_kids":sum(1 for x in held if 'kids' in x['flags']),
         "move_to_read":len(moves),"ratings_to_set_or_change":len(rate),"shelf_conflicts":len(conflicts),"ambiguous_matches":len(ambiguous)},
         "add":adds,"held":held,"move_to_read":moves,"rate":rate,"conflicts":conflicts,"ambiguous":ambiguous,"info":info}
    json.dump(out,open(os.path.join(DATA,'audible_batch.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    print(json.dumps(out['counts'],indent=1))
def cmd_reset(a):
    rows,st=L.load(DATA); n=len([r for r in rows if r['shelf']=='pending-add'])
    rows=[r for r in rows if r['shelf']!='pending-add']
    for r in rows:
        for k in ('audible_asin','audible_status','audible_rating','proposed_shelf'): r[k]=''
    L.save(DATA,rows,st); print(json.dumps({"removed_pending_rows":n,"rows":len(rows)}))
def cmd_batch(a): print(open(os.path.join(DATA,'audible_batch.json'),encoding='utf-8').read())
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data'); sp=ap.add_subparsers(dest='cmd',required=True)
    i=sp.add_parser('ingest'); i.add_argument('file'); i.add_argument('--partial',action='store_true')
    c=sp.add_parser('compare'); c.add_argument('file'); sp.add_parser('diff'); sp.add_parser('batch'); sp.add_parser('reset')
    a=ap.parse_args()
    global DATA
    if a.data: DATA=a.data
    {'ingest':cmd_ingest,'compare':cmd_compare,'diff':cmd_diff,'batch':cmd_batch,'reset':cmd_reset}[a.cmd](a)
if __name__=='__main__': main()
