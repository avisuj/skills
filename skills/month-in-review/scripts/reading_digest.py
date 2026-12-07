"""Summarize the user's reading from the Goodreads skill's cached library for the Month in Review.
Usage: python3 scripts/reading_digest.py <path/to/library.csv> <YYYY-MM | YYYY>
Get library.csv by assembling the goodreads store (references/layouts/goodreads.json) into a temp dir.
Prints JSON: finished (dated reads in the period), started, shelved (date added in the period, excluding the Dec 2021 / Jul 2018 / Feb 28 2026 bulk imports),
shelf counts, and the dated-read count by year. Only books with a Date Read count as finished: most of his read shelf has none, so say so."""
import csv, sys, json, collections
path,period=sys.argv[1],sys.argv[2]
rows=list(csv.DictReader(open(path,encoding='utf-8')))
BULK={'2018-07-05','2021-12-12','2026-02-28','2019-04-25'}
def brief(r,k): return {"title":r['title'],"author":r['author'],"date":r[k],"rating":r['rating'] or None,"audible":r.get('audible_status') or None}
read=[r for r in rows if r['shelf']=='read']
dated=[r for r in read if r['date_read']]
out={"period":period,
 "finished":[brief(r,'date_read') for r in sorted(dated,key=lambda r:r['date_read']) if r['date_read'].startswith(period)],
 "started":[brief(r,'date_started') for r in rows if r['date_started'].startswith(period)],
 "shelved":[{"title":r['title'],"shelf":r['shelf'],"date_added":r['date_added']} for r in rows if r['date_added'].startswith(period) and r['date_added'] not in BULK and r['shelf'] in ('read','to-read','currently-reading','did-not-finish')],
 "shelf_counts":dict(collections.Counter(r['shelf'] for r in rows if r['shelf'] in ('read','to-read','currently-reading','did-not-finish'))),
 "read_total":len(read),"read_with_date":len(dated),
 "dated_reads_by_year":dict(sorted(collections.Counter(r['date_read'][:4] for r in dated).items())),
 "audible":{"finished":sum(1 for r in rows if r.get('audible_status')=='Finished'),"titles":sum(1 for r in rows if r.get('audible_asin'))}}
out["shelved_count"]=len(out["shelved"]); out["shelved"]=out["shelved"][:12]
print(json.dumps(out,indent=1,ensure_ascii=False))
