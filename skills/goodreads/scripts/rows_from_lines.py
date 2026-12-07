"""Turn the pipe-delimited lines the page extractor prints into a rows file for `library.py upsert`.
Usage: python3 scripts/rows_from_lines.py SHELF < lines.txt > rows.json
Line format: book_id|title|author|rating|date_started|date_read|date_added|pages
A date of the form YYYY-MM becomes YYYY-MM-01 and the row's notes say it was month-only."""
import sys, json, re
shelf=sys.argv[1]; out=[]
for ln in sys.stdin:
    ln=ln.strip()
    if not ln or ln.count('|')<7: continue
    p=ln.split('|')
    import re as _re
    r={"book_id":p[0],"title":_re.sub(r"\s+\(.*$","",p[1]).strip(),"author":p[2],"shelf":shelf,"rating":p[3],"date_started":p[4],"date_read":p[5],"date_added":p[6],"pages":p[7]}
    month_only=[k for k in ("date_started","date_read","date_added") if re.fullmatch(r"\d{4}-\d{2}",r[k] or "")]
    for k in month_only: r[k]+="-01"
    if month_only: r["notes"]="Month-only date on Goodreads: "+", ".join(month_only)+"."
    out.append(r)
print(json.dumps(out,ensure_ascii=False))
