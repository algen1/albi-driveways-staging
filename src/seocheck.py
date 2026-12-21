"""SEO check for a built or deployed staging site.

Usage:  python3 src/seocheck.py [BASE_URL]
Without BASE_URL it reads dist/. With one it fetches each page from the live site.
Checks on every page: noindex, nofollow and the STAGING ribbon; title and meta description equal
src/data/seo/meta.csv; every JSON-LD block parses; every FAQPage question and answer is visible
on the page; the expected pack JSON-LD files are present unchanged.
"""
import csv, html, json, os, re, sys, urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEO=os.path.join(ROOT,'src','data','seo')
META={r['route']:(r['title'],r['meta']) for r in csv.DictReader(open(os.path.join(SEO,'meta.csv'),encoding='utf-8'))}
J=lambda n: json.load(open(os.path.join(SEO,'jsonld',n+'.jsonld'),encoding='utf-8'))
EXPECT={'/':['localbusiness','home.faq'],'/brickwork/':['brickwork.faq']}
for s in ['ealing','chiswick','kensington-notting-hill']: EXPECT[f'/{s}/']=[s+'.service',s+'.faq']
base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else None
def get(route):
    if base: return urllib.request.urlopen(base+route+'index.html',timeout=30).read().decode('utf-8')
    return open(os.path.join(ROOT,'dist',route.strip('/'),'index.html'),encoding='utf-8').read()
txt=lambda t: html.unescape(re.sub(r'<[^>]+>','',re.sub(r'\s*<mark.*?</mark>','',t))).strip()
bad=0; blocks=0; faqs=0
for route,(t,d) in META.items():
    h=get(route); errs=[]
    if '<meta name="robots" content="noindex, nofollow">' not in h: errs.append('noindex missing')
    if 'class="ribbon"' not in h: errs.append('ribbon missing')
    if [html.unescape(x) for x in re.findall(r'<title>(.*?)</title>',h)]!=[t]: errs.append('title')
    if [html.unescape(x) for x in re.findall(r'<meta name="description" content="([^"]*)">',h)]!=[d]: errs.append('description')
    vis=dict((txt(q),txt(a)) for q,a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>',h,re.S))
    lds=[]
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
        try: lds.append(json.loads(raw)); blocks+=1
        except Exception as e: errs.append(f'JSON-LD parse error {e}')
    for o in lds:
        if o.get('@type')=='FAQPage':
            for q in o['mainEntity']:
                faqs+=1
                if vis.get(q['name'])!=q['acceptedAnswer']['text']: errs.append('FAQ not visible: '+q['name'])
    for n in EXPECT.get(route,[]):
        if J(n) not in lds: errs.append('pack JSON-LD missing/changed: '+n)
    print(('OK  ' if not errs else 'FAIL'),route,len(lds),'JSON-LD',('; '.join(errs)))
    bad+=bool(errs)
print(f'pages {len(META)}  JSON-LD blocks parsed {blocks}  FAQ questions checked {faqs}  failing pages {bad}')
sys.exit(1 if bad else 0)
