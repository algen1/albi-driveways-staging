"""Turn dist/ into the Wix project in wix/ (run after src/build.py).

Each page becomes an Astro route with a clean address (/driveways), because Wix hosting does not
serve folder index files. Do not edit wix/src/pages, wix/src/html or wix/public by hand.
"""
import os, re, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST=os.path.join(ROOT,'dist'); WIX=os.path.join(ROOT,'wix')
PAGES=os.path.join(WIX,'src','pages'); HTML=os.path.join(WIX,'src','html'); PUBLIC=os.path.join(WIX,'public')
for d in (PAGES,HTML,PUBLIC): shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
shutil.copytree(os.path.join(DIST,'assets'),os.path.join(PUBLIC,'assets'))
slugs=['']+sorted(d for d in os.listdir(DIST) if os.path.isfile(os.path.join(DIST,d,'index.html')))
def link(m):
    attr,url=m.groups()
    path=re.sub(r'^(\.\./|\./)+','',url)
    if url in ('./','../'): return f'{attr}="/"'
    if path.startswith('assets/'): return f'{attr}="/{path}"'
    m2=re.fullmatch(r'(?:([a-z-]+)/)?index\.html(#.*)?',path)
    if m2:
        assert (m2.group(1) or '') in slugs,url
        return f'{attr}="/{m2.group(1) or ""}{m2.group(2) or ""}"'
    assert re.match(r'(https?:|tel:|mailto:|#|data:)',url),('unhandled link',url)
    return m.group(0)
for s in slugs:
    doc=open(os.path.join(DIST,s,'index.html'),encoding='utf-8').read()
    doc=re.sub(r'\b(href|src|srcset)="([^"]*)"',link,doc)
    head,body=re.fullmatch(r'<!doctype html><html lang="en-GB"><head>(.*)</head><body>(.*)</body></html>\s*',doc,re.S).groups()
    name=s or 'index'
    for part,text in (('head',head),('body',body)):
        open(os.path.join(HTML,f'{name}.{part}.html'),'w',encoding='utf-8').write(text)
    open(os.path.join(PAGES,name+'.astro'),'w').write(f'''---
import Page from '../layouts/Page.astro';
import head from '../html/{name}.head.html?raw';
import body from '../html/{name}.body.html?raw';
---
<Page head={{head}} body={{body}} />
''')
print(len(slugs),'pages written to wix/')
