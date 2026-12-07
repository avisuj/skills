"""Pull the user's blog posts for a month or a year from the blog's public GitHub repo.
Usage: python3 scripts/pull_blog.py YYYY-MM|YYYY [repo_dir] --repo <git url> --site <base url>
(the repo and site come from the profile record). Clones the repo (shallow) into repo_dir (default /tmp/blogrepo)
if it is not already there, or pulls if it is. Prints JSON:
  {"period","count","posts":[{"date","title","url","excerpt"}],"metrics":{"blog_posts":n},"writing":[...skeleton...]}
Fill each writing entry's "note" by hand at pattern level. Do not copy a family
member's private details out of the excerpt. Exit code 2 means the clone failed."""
import sys, os, re, json, glob, subprocess
args=[a for a in sys.argv[1:]]
def opt(name):
    if name in args:
        i=args.index(name); v=args[i+1]; del args[i:i+2]; return v
    return None
URL=opt('--repo'); SITE=(opt('--site') or '').rstrip('/')
if not URL or not SITE: sys.exit('pass --repo <git url> and --site <base url> from the profile record')
period=args[0]; repo=args[1] if len(args)>1 else '/tmp/blogrepo'
try:
    if os.path.isdir(repo+'/.git'):
        subprocess.run(['git','-C',repo,'pull','-q','--ff-only'],timeout=60,capture_output=True)
    else:
        r=subprocess.run(['git','clone','--depth','1','-q',URL,repo],timeout=90,capture_output=True,text=True)
        if r.returncode: raise RuntimeError(r.stderr.strip() or 'clone failed')
except Exception as e:
    print(json.dumps({"error":str(e),"hint":"github.com may be blocked, or the repo moved. Say so once and continue without the blog."})); sys.exit(2)
posts=[]
for f in sorted(glob.glob(repo+'/_posts/*')):
    n=os.path.basename(f); m=re.match(r'(\d{4}-\d{2}-\d{2})-(.*)\.(md|markdown)$',n)
    if not m or not m.group(1).startswith(period): continue
    t=open(f,encoding='utf-8').read()
    title=re.search(r'^title:\s*"?(.*?)"?\s*$',t,re.M); ex=re.search(r'^excerpt:\s*"?(.*?)"?\s*$',t,re.M)
    cats=re.search(r'^categories:\s*\[?(.*?)\]?\s*$',t,re.M)
    cats=[c for c in re.split(r'[, ]+',cats.group(1)) if c] if cats else []
    posts.append({"date":m.group(1),"title":(title.group(1) if title else m.group(2)).replace('\\',''),
      "url":SITE+'/'+'/'.join(cats)+'/'+m.group(2)+'/',"excerpt":(ex.group(1) if ex else '')})
out={"period":period,"count":len(posts),"posts":posts,"metrics":{"blog_posts":len(posts)},
     "writing":[{"date":p["date"],"title":p["title"],"url":p["url"],"note":""} for p in posts]}
print(json.dumps(out,ensure_ascii=False,indent=1))
