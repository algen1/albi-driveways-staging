"""Build the Albi Driveways STAGING static site into ../dist.

Usage:  python3 src/build.py      (from the repo root, or any directory)
Inputs: src/data/media.json (Media Manager file list), src/data/photogrid.json
        (photo grids per category), templates/assets/ (CSS + JS, copied as is).
Output: dist/ (wiped and regenerated) and src/data/placeholders.json.
"""
import json, os, re, html, shutil, csv
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'src','data')
OUT=os.path.join(ROOT,'dist')
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
shutil.copytree(os.path.join(ROOT,'templates','assets'),os.path.join(OUT,'assets'))
M=json.load(open(os.path.join(DATA,'media.json')))['files']
def U(i,w=1200,h=900):
    if isinstance(i,str): u=i
    else: u=M[i][1]
    base=u.rsplit('/',1)[1]; name=base.split('~')[0]
    return f"{u}/v1/fill/w_{w},h_{h},al_c,q_80,enc_auto/{name}.jpg"
LOGO="https://static.wixstatic.com/media/cc9fca_2d8154d6e9ce49b5be7a1d594bad4ba4~mv2.png"
TEL='tel:+447909600964'; WA='https://wa.me/447909600964'; MAIL='mailto:albidriveways@gmail.com'
GBP='https://www.google.com/maps/place/Albi+Driveways+-+Patio,+Fencing+%26+Turfing/data=!4m2!3m1!1s0x48766d16af9b7369:0x182d48ddaf469a42'
AREA_LINE="Covering Ruislip, Harrow, Uxbridge, Watford and anywhere within about 45 minutes' drive of Ruislip."
AREAS=["Chiswick","Ealing","Eastcote","Greenford","Hanger Lane","Harefield","Harrow","Hayes","Hillingdon","Ickenham","Kensington","Mill Hill","Northolt","Northwood","Notting Hill","Perivale","Pinner","Ruislip","Ruislip Gardens","Ruislip Manor","South Ruislip","Southall","Sudbury","Uxbridge","Watford","Wembley","West Drayton","Yiewsley"]
def P(t): return f'<mark class="ph">[PLACEHOLDER: {html.escape(t)}]</mark>'
PH=set()
def ph(t): PH.add(t); return P(t)
# SEO pack (src/data/seo): titles/metas from meta.csv, JSON-LD files, page copy for the West & Central London pages
SEO=os.path.join(DATA,'seo')
META={r['route']:(r['title'],r['meta']) for r in csv.DictReader(open(os.path.join(SEO,'meta.csv'),encoding='utf-8'))}
BUILT=set()
def J(n): return json.load(open(os.path.join(SEO,'jsonld',n+'.jsonld'),encoding='utf-8'))
def C(tag,pg):
    """Pack placeholder ([CONFIRM…], [ADD REAL PROJECT…], [ADD REAL REVIEW…]) shown exactly as written."""
    PH.add(f'/{pg}/: [{tag}]'); return f'<mark class="ph">[{tag}]</mark>'
WCL='<a href="{{R}}ealing/">Ealing</a> · <a href="{{R}}chiswick/">Chiswick</a> · <a href="{{R}}kensington-notting-hill/">Kensington &amp; Notting Hill</a>'
WCLROW='<p class="links-row">West &amp; Central London: '+WCL+'</p>'

ALT={'drive':'Block-paving driveway laid by Albi Driveways','patio':'Garden patio laid by Albi Driveways','fence':'New garden fencing installed by Albi Driveways','turf':'Freshly laid turf in a back garden','brick':'Brick steps and edging by Albi Driveways'}

NAV=[('Home',''),('Driveways','driveways/'),('Patios','patios/'),('Fencing','fencing/'),('Garden','turfing-garden/'),('Areas','areas-we-cover/'),('Reviews','reviews/')]

def icon(path):
    return (f'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{path}"/></svg>')

PHONE=icon('M5 3h3l2 5-2.5 2a16 16 0 0 0 6.5 6.5l2-2.5 5 2v3a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2Z')
CHAT=icon('M3.8 17a10 10 0 1 1 3.4 3.5L2 22Z M8 7h1l1.4 3-1.2 1a9 9 0 0 0 3.8 3.8l1-1.2 3 1.4v1c0 1-1 1.5-2 1.5A10.5 10.5 0 0 1 6.5 9C6.5 8 7 7 8 7Z')
MENU=icon('M3 6h18M3 12h18M3 18h18')
CHECK=icon('M5 12l4.5 4.5L19 7')
INSTA=icon('M7.5 3h9A4.5 4.5 0 0 1 21 7.5v9a4.5 4.5 0 0 1-4.5 4.5h-9A4.5 4.5 0 0 1 3 16.5v-9A4.5 4.5 0 0 1 7.5 3Z M8 12a4 4 0 1 0 8 0a4 4 0 1 0-8 0 M17.3 6.7h.01')
INSTA_URL='https://www.instagram.com/albidriveways/'

def page(slug,title,desc,body,schema=None,active='',band=True):
    route='/' if slug=='' else f'/{slug}/'
    assert META[route]==(title,desc),('meta.csv mismatch',route)
    BUILT.add(route)
    pre='' if slug=='' else '../'
    L=lambda p: pre+p if p else (pre or './')
    nav=''.join(f'<a href="{L(p)}"{" class=on aria-current=page" if p==active else ""}>{html.escape(n)}</a>' for n,p in NAV)
    sch=''.join(f'<script type="application/ld+json">{json.dumps(s,ensure_ascii=False)}</script>' for s in (schema or []))
    b=body.replace('{{R}}',pre if pre else '')
    insta=f'<a class="insta" href="{INSTA_URL}" aria-label="Albi Driveways on Instagram">{INSTA}</a>'
    band_html='' if not band else (
        '<div class="band"><div class="wrap">'
        '<div><h2>Ready for a free, no-obligation quote?</h2>'
        '<p>Driveways, patios, fencing and turfing across Ruislip, Watford, North West London, West London, North London and surrounding areas.</p></div>'
        f'<div class="ctas"><a class="btn btn-dark" href="{L("contact/")}">Get a free quote</a>'
        f'<a class="btn btn-ghost" href="{TEL}" aria-label="Call 07909 600964">{PHONE} Call</a>'
        f'<a class="btn btn-wa" href="{WA}">{CHAT} WhatsApp</a></div>'
        '</div></div>'
    )
    doc=f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="google-site-verification" content="iUCwmIjI4PUmZpUyyOYjjDVDDZ0ITuk0__mTYskekpc">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Albi Driveways">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{U(103,1200,630)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Block-paving driveway laid by Albi Driveways">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<link rel="icon" href="{LOGO}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@700;800&amp;family=Inter:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/site.css">{sch}
</head><body>
<div class="topbar"><div class="wrap">
<a class="rating" href="{L('reviews/')}"><span class="stars" aria-hidden="true">★★★★★</span> <b>5.0 on Google</b> · 160 reviews</a>{insta}<span class="hide-m">Family-run · 27+ years' experience · Free, no-obligation quotes</span></div></div>
<header class="nav"><div class="wrap">
<a class="brand" href="{L('')}"><img src="{LOGO}" alt="Albi Driveways logo"><span>ALBI <em>DRIVEWAYS</em></span></a>
<nav class="links" id="menu">{nav}</nav>
<div class="nav-cta"><a class="btn btn-red" href="{L('contact/')}">Free quote</a><button class="burger" aria-label="Menu" aria-controls="menu" aria-expanded="false">{MENU}</button></div>
</div></header>
<main>{b}</main>
{band_html}
<footer><div class="wrap"><div class="cols">
<div><div class="brand"><img src="{pre}assets/logo-on-dark.png" alt=""><span>ALBI <em>DRIVEWAYS</em></span></div><p>Family-run block-paving driveways, patios, fencing and turfing, based in Ruislip (HA4).</p><p class="area-line">{AREA_LINE}</p></div>
<div><h4>Services</h4><a href="{L('driveways/')}">Driveways</a><a href="{L('patios/')}">Patios</a><a href="{L('fencing/')}">Fencing</a><a href="{L('turfing-garden/')}">Garden work</a><span>Drainage</span></div>
<div><h4>Local pages</h4><a href="{L('driveways-ruislip/')}">Driveways Ruislip</a><a href="{L('driveways-eastcote/')}">Driveways Eastcote</a><a href="{L('driveways-pinner/')}">Driveways Pinner</a><a href="{L('fencing-ruislip/')}">Fencing Ruislip</a><a href="{L('fencing-northwood/')}">Fencing Northwood</a><a href="{L('areas-we-cover/')}">All areas</a></div>
<div><h4>Contact</h4><a href="{TEL}" aria-label="Call 07909 600964">Call</a><a href="{WA}">WhatsApp</a><a href="{MAIL}">albidriveways@gmail.com</a><a href="{L('contact/')}">Free quote form</a><a href="{INSTA_URL}">Instagram</a><a href="{GBP}">Google reviews</a></div>
</div><div class="copy">© 2026 Albi Driveways · <a href="{L('privacy/')}">Privacy policy</a></div></div></footer>
<div class="mbar"><a href="{TEL}">{PHONE} Call</a><a href="{WA}">{CHAT} WhatsApp</a><a href="{L('contact/')}">Free quote</a></div>
<script src="{pre}assets/site.js"></script>
</body></html>'''
    d=os.path.join(OUT,slug); os.makedirs(d,exist_ok=True)
    doc=re.sub(r'href="((?:\.\./)?(?:[a-z-]+/)?)"', lambda m: 'href="'+(m.group(1) or '')+'index.html"' if not m.group(1).startswith(('http',)) else m.group(0), doc)
    doc=doc.replace('href="./index.html"','href="index.html"')
    open(os.path.join(d,'index.html'),'w').write(doc)

def hero(img,eyebrow,h1,sub,form=False):
    f=quoteform('hero') if form else ''
    cls='hero' if form else 'hero hero-s'
    brow=f'<p class="eyebrow light">{eyebrow}</p>' if eyebrow else ''
    ctas=(f'<div class="ctas"><a class="btn btn-red" href="{{{{R}}}}contact/">Get a free quote</a>'
          f'<a class="btn btn-ghost" href="{TEL}" aria-label="Call 07909 600964">{PHONE} Call</a>'
          f'<a class="btn btn-wa" href="{WA}">{CHAT} WhatsApp us</a></div>')
    wrap=f'<div class="wrap{" two" if form else ""}"><div>'
    if img=='home':
        pic=('<picture>'
             '<source media="(max-width:740px)" srcset="{{R}}assets/home-hero-mobile.webp">'
             '<img class="home-hero" src="{{R}}assets/home-hero.webp" width="1920" height="1497" '
             'alt="Herringbone block-paved driveway by Albi Driveways" fetchpriority="high">'
             '</picture>')
        brand='<div class="eyebrow light">ALBI DRIVEWAYS</div>'
        return (f'<section class="{cls} hero-home"><div class="hero-scene">{pic}'
                f'{wrap}{brand}{brow}<h1>{h1}</h1><p class="sub">{sub}</p>{ctas}</div>'
                f'{f}</div></div></section>')
    if img=='driveways':
        pic=('<picture>'
             '<source media="(max-width:900px)" srcset="{{R}}assets/driveways-hero-mobile.webp">'
             '<img src="{{R}}assets/driveways-hero.webp" width="1024" height="768" '
             'alt="Red herringbone block-paved driveway by Albi Driveways" fetchpriority="high">'
             '</picture>')
        return f'<section class="{cls}">{pic}{wrap}{brow}<h1>{h1}</h1><p class="sub">{sub}</p>{ctas}</div>{f}</div></section>'
    return f'<section class="{cls}"><img src="{U(img,1920,1100)}" alt="{ALT.get("drive")}" fetchpriority="high">{wrap}{brow}<h1>{h1}</h1><p class="sub">{sub}</p>{ctas}</div>{f}</div></section>'

def quoteform(k):
    return f'''<form class="quote-card" data-quote method="post" id="quote-{k}"><div class="quote-intro"><h3>Get your free quote</h3><p>Tell us about your project. We'll get back to you within one day.</p></div>
<label>Name *<input name="name" autocomplete="name" required placeholder="Your name"></label>
<label>Phone *<input name="phone" type="tel" autocomplete="tel" required placeholder="07…"></label>
<label>Email *<input name="email" type="email" autocomplete="email" required placeholder="you@example.com"></label>
<label>Tell us about your project<textarea name="message" rows="3" placeholder="Your message"></textarea></label>
<button class="btn btn-red" type="submit">Send my quote request</button>
<div class="form-note" role="status" tabindex="-1" hidden></div>
<template class="form-error">Sorry, your request could not be sent. Please try again, <a href="{TEL}" aria-label="Call 07909 600964">call us</a>, message us on <a href="{WA}">WhatsApp</a> or email <a href="{MAIL}">albidriveways@gmail.com</a>.</template>
<small>Prefer to talk? <a href="{TEL}" aria-label="Call 07909 600964">Call</a> or <a href="{WA}">WhatsApp</a><br>We only use your details to reply to you. <a href="{{{{R}}}}privacy/">Privacy policy</a></small></form>'''

def faq(items):
    return '<div class="faq">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in items)+'</div>'
def faqschema(items):
    strip=lambda t: html.unescape(re.sub(r'<[^>]+>','',re.sub(r'\s*<mark.*?</mark>','',t))).strip()
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in items]}
def ul(items): return '<ul class="ticks">'+''.join(f'<li>{x}</li>' for x in items)+'</ul>'
def ol(items, extra=''):
    cls='steps'+(' '+extra if extra else '')
    parts=[]
    for title,desc in items:
        body=f'<p>{desc}</p>' if desc else ''
        parts.append(f'<li class="step"><h3>{title}</h3>{body}</li>')
    return f'<ol class="{cls}">'+''.join(parts)+'</ol>'
def sec(inner,cls=''): return f'<section class="{cls}"><div class="wrap">{inner}</div></section>'
def area_note():
    return (
        '<div class="area-note">'
        "<h3>Don't see your area?</h3>"
        "<p>We often travel further for the right job. Get in touch and we'll let you know if we can help.</p>"
        '<p><a href="{{R}}contact/">Get a free quote →</a></p>'
        '</div>'
    )
def cta(h,extra=''): return f'<div class="cta-box"><h3>{h}</h3><p>Get your free, no-obligation quote today. <a href="{TEL}" aria-label="Call 07909 600964"><b>Call us</b></a>, email <a href="{MAIL}"><b>albidriveways@gmail.com</b></a>, or use our <a href="{{{{R}}}}contact/">quote form</a>.{extra}</p><div class="ctas"><a class="btn btn-red" href="{{{{R}}}}contact/">Get a Free Quote</a><a class="btn btn-dark" href="{TEL}">{PHONE} Call</a><a class="btn btn-wa" href="{WA}">{CHAT} WhatsApp</a></div></div>'
def chips(links=None):
    links=links or {}
    return '<div class="chips">'+''.join(f'<a href="{{{{R}}}}{links[a]}">{a}</a>' if a in links else f'<span>{a}</span>' for a in AREAS)+'</div>'
TOWNLINKS={'Ruislip':'driveways-ruislip/','Eastcote':'driveways-eastcote/','Pinner':'driveways-pinner/','Northwood':'fencing-northwood/','Ealing':'ealing/','Southall':'ealing/','Chiswick':'chiswick/','Kensington':'kensington-notting-hill/','Notting Hill':'kensington-notting-hill/'}

PG=json.load(open(os.path.join(DATA,'photogrid.json')))
def clean_alt(a):
    """Strip before/after pairing labels from media alt text; keep a plain description of the photo."""
    a=re.sub(r'\s*\((?:before|after) photo\)\s*','',a,flags=re.I)
    a=re.sub(r'\s+after the work\s*$','',a,flags=re.I)
    a=re.sub(r',?\s*before work\s*$','',a,flags=re.I)
    a=re.sub(r'\s+before (?:a new (?:block-paving )?driveway(?: was laid)?|paving|a new patio|clearance)\s*$','',a,flags=re.I)
    return a.strip()
def pgrid(k):
    L=PG[k]
    return '<div class="pgrid" data-lb-group="'+k+'">'+''.join(f'<a href="{x["full"]}" data-lb data-id="{x["id"]}"><img loading="lazy" decoding="async" width="600" height="450" src="{U(x["full"],600,450)}" alt="{html.escape(clean_alt(x["alt"]))}"></a>' for x in L)+'</div>'
def pgsec(k,label,cls=''):
    return sec(f'<h2>All our {label} photos <span class="count">({len(PG[k])})</span></h2><p class="lead">Every {label} photo from our own job library. Tap or click any photo to see it full size.</p>'+pgrid(k),cls)

def load_google_reviews():
    raw=open(os.path.join(ROOT,'docs','google-reviews.md'),encoding='utf-8').read()
    out={}
    for block in re.split(r'\n### ',raw)[1:]:
        lines=block.splitlines()
        name=re.match(r'\d+\. (.+)$',lines[0]).group(1)
        rating=next((l for l in lines if l.startswith('- Rating:')),'')
        if '5 stars' not in rating:
            continue
        paras,cur=[],[]
        for l in lines:
            if not l.startswith('>'): continue
            body=l[2:] if l.startswith('> ') else l[1:]
            if body.strip()=='' and cur:
                paras.append(' '.join(cur)); cur=[]
            else:
                cur.append(body)
        if cur: paras.append(' '.join(cur))
        out[name]=' '.join(paras)
    return out
GREV=load_google_reviews()
def cred(name):
    parts=name.split()
    if len(parts)==1: return parts[0]
    last=parts[-1]
    initial=last if len(last)==1 else last[0]
    return parts[0]+' '+initial+'.'
def RQ(*names):
    items=[]
    for name in names:
        assert name in GREV, name
        items.append((GREV[name],cred(name)))
    return items
def review_cards(items, more=True, google=True):
    cls='grid3'+(' rev-1' if len(items)==1 else '')
    cards=f'<div class="{cls}">'+''.join(f'<div class="rev"><div class="stars">★★★★★</div><p>{html.escape(q)}</p><small>{html.escape(who)}, Google review</small></div>' for q,who in items)+'</div>'
    btns='<p class="ctas" style="margin-top:18px">'
    if more: btns+='<a class="btn btn-dark" href="{{R}}reviews/">Read more reviews</a>'
    if google: btns+=f'<a class="btn btn-dark" href="{GBP}">Read our reviews on Google</a>'
    return cards+btns+'</p>'

LB=J('localbusiness')

# ---------- HOME
home=hero('home','','Driveways, Patios <br>&amp; Fencing in Ruislip, <br>West London <br>and <a href="{{R}}areas-we-cover/">beyond</a>',
 'For more than 27 years we have been building block-paving driveways, patios and fencing, and laying turf, for homeowners across Ruislip, West London and beyond. We use high-quality materials, and all our work comes with a 10-year guarantee.',form=True)
home+=f'''<div class="trustbar"><div class="wrap"><div><span class="stars">★★★★★</span> Rated five stars by 160 customers on Google</div><div>{CHECK} 10-year guarantee</div><div>{CHECK} Free, no-obligation quotes</div></div></div>'''
def work_cards(items):
    cards=[]
    for href, cat, iid, label, alt in items:
        it=next(x for x in PG[cat] if x['id']==iid)
        cards.append(
            f'<a class="work-card" href="{{{{R}}}}{href}">'
            f'<img loading="lazy" src="{U(it["full"],900,675)}" width="900" height="675" alt="{html.escape(alt)}">'
            f'<span class="work-card-label">{label}</span>'
            f'<span class="work-card-cue" aria-hidden="true">→</span>'
            f'</a>'
        )
    return '<div class="work-cards">'+''.join(cards)+'</div>'
home+=sec('<h2>Our services</h2>'+work_cards([
    ('driveways/','drive','M123','Driveways','Finished charcoal block-paving driveway'),
    ('patios/','patio','M003','Patios','Garden patio with a raised planter and timber bench'),
    ('fencing/','fence','X11','Fencing','Finished closeboard garden fence with concrete posts'),
    ('turfing-garden/','turf','M014','Garden','Newly laid striped turf either side of a slab path'),
])+'<p class="note">We also offer drainage.</p>')
home+=sec(f'''<div class="why"><img loading="lazy" src="{U(103,1000,750)}" alt="{ALT['drive']}"><div><p class="eyebrow">Why us</p><h2>Why homeowners choose Albi Driveways</h2>{ul([
    "<b>More than 27 years' experience</b>",
    "<b>High-quality materials</b>","<b>No cutting corners</b>",
    "<b>10-year guarantee</b>",
    "<b>Free, no-obligation quotes</b>",
    "<b>Local and trusted</b>",
])}</div></div>''','alt')
home+=sec(f'<div class="rev-head"><div><p class="eyebrow">Reviews</p><h2>What our customers say</h2></div><div class="score"><div class="n">5.0</div><div><div class="stars">★★★★★</div><div class="g">from 160 Google reviews</div></div></div></div>'+review_cards(RQ('Kat Freitas','Matt Crane','Altin Muzaka'), google=False))
home+=sec(f'<div class="areas"><div><p class="eyebrow">Where we work</p><h2>Areas we cover</h2><p class="lead">{AREA_LINE}</p>{chips(TOWNLINKS)}{area_note()}<p style="margin-top:18px"><a class="btn btn-dark" href="{{{{R}}}}areas-we-cover/">See all areas →</a></p></div><img class="rimg" loading="lazy" src="{U(162,900,675)}" alt="{ALT["drive"]}"></div>','alt')
hfaq=[("Do you give free quotes?","Yes, every quote is free and there is no obligation."),("Which areas do you cover?",AREA_LINE+" If you are not sure, just ask."),("Is your work guaranteed?","Yes. All our work comes with a 10-year guarantee.")]
home+=sec('<p class="eyebrow center">FAQ</p><h2 class="center">Common questions</h2>'+faq(hfaq))
page('', 'Driveways, Patios & Fencing Ruislip | Albi Driveways',"Block paving driveways, patios & fencing in Ruislip, Pinner, Harrow, Uxbridge & Watford. 27+ years' experience, guaranteed work. Free, no-obligation quote.",home,[LB,faqschema(hfaq)],'')

# ---------- DRIVEWAYS
def driveway_cutaway():
    layers = [
        ('Pavers', 'Sealed to stay strong.',
         'We fill the paver joints with kiln-dried sand, then seal the blocks to hold them firm and protect them from rain, frost and wear.'),
        ('Sharp sand', 'An even bed for the blocks.',
         'We spread sharp sand over the concrete base and level it so each paver sits evenly alongside the next.'),
        ('Concrete base', 'Built to keep weeds out.',
         'The concrete supports the paving under daily car use. Together with the sealed, tightly filled joints, it keeps weeds out.'),
        ('Hardcore stone', 'A solid base that lasts.',
         'We dig out the ground and lay hardcore stone beneath the concrete to help prevent sinking and dips over time.'),
    ]
    controls, panels = [], []
    for n, (material, benefit, description) in enumerate(layers, 1):
        controls.append(
            f'<button type="button" role="tab" id="material-{n}" aria-controls="layer-{n}">'
            f'<span aria-hidden="true"></span><span>{material}</span></button>'
        )
        panels.append(
            f'<div class="layer-panel" id="layer-{n}"><h3>{material}</h3>'
            f'<p><b>{benefit}</b> {description}</p></div>'
        )
    shield = icon('M12 2 3.5 5.5V11c0 5.4 4.5 9 8.5 11 4-2 8.5-5.6 8.5-11V5.5L12 2Z M8.5 11.5l2.4 2.4 4.8-5')
    return sec(
        '<div class="cutaway" id="driveway-layers">'
        '<h2>What makes our driveways different</h2>'
        '<div class="layer-art">'
        '<img src="{{R}}assets/driveway-four-layers.webp" width="2016" height="1512" loading="lazy" decoding="async" '
        'alt="Pavers with kiln-dried sand in the joints sit on a bed of sharp sand above a concrete base and hardcore stone.">'
        '</div>'
        '<div class="layer-copy">'
        '<div class="layer-hint">Choose a material or drag the lens.</div>'
        '<div class="materials" role="tablist" aria-label="Explore driveway layers" hidden>'
        + ''.join(controls) + '</div>'
        '<div class="layer-panels">' + ''.join(panels) + '</div>'
        f'<div class="guarantee-line">{shield}<span>Our <b>10-year guarantee</b> covers every driveway.</span></div>'
        '</div></div>', 'construction')

dfaq=[("How much does a new block-paving driveway cost?","It depends on the size of the area, the current surface, access and the design you choose. The best way to get an accurate price is a free, no-obligation quote. We visit, measure up and give you a clear price."),
("Is your work guaranteed?","Yes. All our driveways come with a 10-year guarantee."),("Do you give free quotes?","Yes, every quote is free and there is no obligation.")]
b=hero('driveways','','<span class="marked">Driveways</span>',"Smart, hard-wearing block-paving driveways, laid by our team for over 27 years.")
b+=sec(f'''<div class="two-col"><div><h2>Why choose block paving?</h2><p>Block paving is one of the most popular choices for driveways in the UK, and for good reason:</p>{ul(["<b>Hard-wearing:</b> a properly laid block-paved driveway copes with daily parking for years.","<b>Easy to repair:</b> if a block is ever damaged, it can be lifted and replaced without redoing the whole drive.","<b>Adds value:</b> a tidy, well-designed driveway improves how your home looks from the street."])}<p>We use high-quality materials, so your driveway looks good and lasts. We also offer drainage as part of our driveway work.</p></div><img class="rimg" loading="lazy" src="{U(78,900,675)}" alt="Charcoal block-paving driveway with red border"></div>''')
b+=driveway_cutaway()
b+=pgsec('drive','driveway')
b+=pgsec('brick','brickwork')
b+=sec('<h2>What our customers say</h2>'+review_cards(RQ('Jennifer S','Ness Bassoli','vipool trivedy')),'alt')
b+=sec(f'<h2>Areas we cover for driveways</h2><p>{AREA_LINE}</p><p class="links-row">Local pages: <a href="{{{{R}}}}driveways-ruislip/">Driveways in Ruislip</a> · <a href="{{{{R}}}}driveways-eastcote/">Driveways in Eastcote</a> · <a href="{{{{R}}}}driveways-pinner/">Driveways in Pinner</a> · <a href="{{{{R}}}}areas-we-cover/">All areas</a></p>'+WCLROW)
b+=sec('<h2>Driveway FAQs</h2>'+faq(dfaq)+cta('Ready for a new driveway?'),'alt')
page('driveways','Block Paving Driveways Ruislip & Harrow | Albi Driveways',"New block-paving driveways in Ruislip, Eastcote, Northwood, Pinner, Harrow & Watford. High-quality materials, 10-year guarantee. Get your free quote.",b,[faqschema(dfaq)],'driveways/')

# ---------- PATIOS
b=hero(35,'','<span class="marked">Patios</span>',f"A new patio turns your garden into an extra room: somewhere to eat outside on summer evenings, relax at the weekend or have friends round. At Albi Driveways we have been designing and laying patios for more than 27 years, for homes across Ruislip, Pinner, Harrow and North West London.")
b+=sec(f'''<div class="two-col"><div><h2>A patio designed around your garden</h2><p>No two gardens are the same. We start by finding out how you want to use the space:</p>{ul(["<b>Dining and entertaining:</b> room for a table, chairs and a barbecue.","<b>Relaxing:</b> a quiet spot in the sun, or in the shade.","<b>Linking the house and garden:</b> a smooth step out from the back door or patio doors.","<b>Making a small garden work harder:</b> a neat patio can make a compact garden feel bigger and easier to look after."])}</div><img class="rimg" loading="lazy" src="{U(3,900,675)}" alt="Garden patio with raised planter and timber bench"></div>''')
b+=sec('<h2>Quality that lasts</h2><p>We take pride in using high-quality materials and careful workmanship, so your patio keeps looking good for years. All our patios are backed by our 10-year guarantee.</p>','alt')
b+=pgsec('patio','patio')
b+=sec('<h2>What our customers say</h2>'+review_cards(RQ('Daniel Potgieter')),'alt')
b+=sec(cta('Planning a new patio?'))
page('patios','Patios Ruislip, Pinner & Harrow | Albi Driveways',"Patios designed and laid across Ruislip, Ickenham, Northwood, Pinner, Harrow & Mill Hill. Neat finish, guaranteed work, 27+ years. Free quote today.",b,None,'patios/')

# ---------- FENCING
b=hero(27,'','<span class="marked">Fencing</span>',f"Good fencing does a lot of work: it gives you privacy, keeps children and pets safe, marks your boundary and frames your garden. When a fence starts to lean, rot or blow down in a storm, it is worth getting it sorted properly. At Albi Driveways we have been putting up garden fencing for homes across Ruislip, Northwood, Uxbridge and North West London for more than 27 years.")
b+=sec(f'''<div class="two-col"><div><h2>Our fencing services</h2>{ul(["<b>New fencing:</b> for new boundaries, garden makeovers or extra privacy.","<b>Fence replacement:</b> taking down old, rotten or leaning fencing and putting up new.","<b>New gates:</b> we put up new gates."])}</div><img class="rimg" loading="lazy" src="{U(24,900,675)}" alt="New closeboard fence with concrete posts"></div>''')
b+=pgsec('fence','fencing')
b+=sec('<h2>What our customers say</h2>'+review_cards(RQ('Balazs Timar')),'alt')
b+=sec(cta('Need a new fence?'),'alt')
page('fencing','Fencing Ruislip, Northwood & Uxbridge | Albi Driveways',"Garden fencing installed and replaced in Ruislip, Eastcote, Ickenham, Northwood, Hillingdon & Uxbridge. 27+ years, guaranteed work. Free quote.",b,None,'fencing/')

# ---------- TURFING
b=hero(15,'','<span class="marked">Garden</span>',f"A fresh, well-kept garden looks better, and gives children, pets and the rest of the family somewhere to enjoy outside. If your garden is patchy, uneven or worn out, or it has just got away from you, Albi Driveways can help. We have been transforming outdoor spaces across Ruislip, Harrow and North West London for more than 27 years.")
b+=sec(f'''<div class="two-col"><div><h2>Our garden services</h2>{ul(["<b>New turf:</b> fresh turf laid on properly prepared ground.","<b>Refreshing a tired garden:</b> lifting old, patchy or weedy grass and laying fresh turf.","<b>Complete garden makeovers:</b> combining turf with a new patio or fencing for a finished look."])}</div><img class="rimg" loading="lazy" src="{U(50,900,675)}" alt="Freshly laid turf in a long back garden"></div>''')
b+=pgsec('turf','garden')
b+=sec('<h2>What our customers say</h2>'+review_cards(RQ('JULIE Alexander')),'alt')
b+=sec(cta('Want a garden you will love?'),'alt')
page('turfing-garden','Gardening Ruislip, Pinner & Harrow | Albi Driveways',"New garden work and turfing in Ruislip, Pinner, Harrow, Wembley & Watford. A local team with 27+ years' experience. Free, no-obligation quote.",b,None,'turfing-garden/')

# ---------- CONTACT
b=f'''<section class="hero hero-s"><img src="{U(128,1920,900)}" alt="Charcoal block-paving driveway"><div class="wrap two"><div><p class="eyebrow light">Free quote</p><h1>Get Your Free, <span>No-Obligation Quote</span></h1><p class="sub">Thinking about a new driveway, patio, fence or garden? Tell us a little about your project. We'll get back to you within one day.</p><p class="sub">There is no pressure and no obligation, just honest advice and a clear price.</p></div>{quoteform('contact')}</div></section>'''
b+=sec(f'''<div class="grid3"><div class="rev"><h3>Prefer to talk?</h3><p><b>Phone:</b> <a href="{TEL}">07909 600964</a><br><b>Email:</b> <a href="{MAIL}">albidriveways@gmail.com</a><br><b>Hours:</b> Monday to Saturday, 7am to 6pm. Closed Sunday.</p><div class="ctas"><a class="btn btn-dark" href="{TEL}">{PHONE} Call</a><a class="btn btn-wa" href="{WA}">{CHAT} WhatsApp</a></div></div>
<div class="rev"><h3>What happens next?</h3><ol class="plain"><li><b>We get in touch</b> to talk through your project and book a convenient time to visit.</li><li><b>We visit and measure up</b>, and talk through options with you.</li><li><b>You get a clear, written quote</b> with no obligation.</li></ol></div>
<div class="rev"><h3>Areas we cover</h3><p>{AREA_LINE} <a href="{{{{R}}}}areas-we-cover/">See all areas</a></p><h3 style="margin-top:14px">Why choose us</h3><p>More than 27 years' experience · High-quality materials · 10-year guarantee · Rated five stars by 160 customers on Google</p></div></div>''')
page('contact','Free Driveway & Patio Quote | Contact Albi Driveways',"Request a free, no-obligation quote for a driveway, patio, fencing or turfing in Ruislip, Harrow, Uxbridge, Watford & nearby. Call or email us today.",b,None,'contact/')

# ---------- AREAS (kept simple at the owner's request: short intro, compact town list, 45-minute line, quote CTA)
b=hero(139,'','<span class="marked">Areas</span>',f"Based in Ruislip, we have been working for homeowners for more than 27 years. We cover North West and West London, from Watford and Uxbridge to Harrow, Ealing and Chiswick, and beyond. Wherever you are, you get the same high-quality work and a free, no-obligation quote.")
b+=sec(f'<h2>Main towns we cover</h2>{chips(TOWNLINKS)}<p class="lead" style="margin-top:18px">We also work across West &amp; Central London, including <a href="{{{{R}}}}ealing/">Ealing</a>, Southall, Sudbury, <a href="{{{{R}}}}chiswick/">Chiswick</a>, <a href="{{{{R}}}}kensington-notting-hill/">Kensington</a> and <a href="{{{{R}}}}kensington-notting-hill/">Notting Hill</a>.</p>'+area_note())
page('areas-we-cover',*META['/areas-we-cover/'],b,None,'areas-we-cover/',band=False)

# ---------- TOWN PAGES
def town(slug,title,desc,h1,img,k,intro,blocks,local,town_,why,also,nearby,svc,svctype):
    b=hero(img,f'{town_} · local page',h1,intro)
    for h,c in blocks: b+=sec(f'<h2>{h}</h2>{c}')
    if local: b+=sec(f'<h2>Local things to think about</h2>{ul(local)}','alt')
    b+=sec(f'<h2>{why}</h2>{ul([f"Local team, based in Ruislip {ph(chr(39)+"confirm Ruislip (HA4) base can be shown publicly"+chr(39)) if False else ""}".strip(), "More than 27 years' experience.", "10-year guarantee and free, no-obligation quotes.", "Rated five stars by 160 customers on Google."])}<p>{also}</p>')
    b+=sec(cta(f'Get a free {({"drive":"driveway ","fence":"fencing "}).get(k,"")}quote in {town_}.')+f'<h3 style="margin-top:30px">Nearby areas</h3><p class="links-row">{nearby}</p>','alt')
    sch={"@context":"https://schema.org","@type":"Service","name":svc,"serviceType":svctype,"url":"https://www.albidriveways.com/"+slug,"provider":{"@id":"https://www.albidriveways.com/#business"},"areaServed":{"@type":"City","name":town_}}
    page(slug,title,desc,b,[sch],'areas-we-cover/')
town('driveways-ruislip','Driveways Ruislip | Block Paving HA4 | Albi Driveways',"Block-paving driveways in Ruislip HA4 from a local team with 27+ years' experience. High-quality materials, 10-year guarantee. Get your free quote today.",'Block-Paving Driveways in <span>Ruislip</span>',139,'drive',
 f"Ruislip is home for Albi Driveways. We are based here in HA4 and have spent more than 27 years laying block-paving driveways for neighbours across Ruislip, Ruislip Manor and South Ruislip. If you are looking for a local driveway company that knows the area and takes pride in the finish, we would love to help.",
 [("Driveways that suit Ruislip homes","<p>As a Ruislip company, we are close by when you want to talk through your plans. We can help whether you are:</p>"+ul(["<b>Making room to park:</b> turning a front garden into a driveway.","<b>Adding space:</b> extending the drive you have to fit another car.","<b>Starting again:</b> replacing a tired old drive with new block paving."])+"<p>You choose the colour and pattern, and we can keep a planted border to soften the front of the house. We use high-quality materials, so it looks good for years.</p>")],
 [],
 'Ruislip','Why choose a local Ruislip driveway company?','We also lay patios, put up fencing and lay turf in Ruislip. See our <a href="{{R}}fencing-ruislip/">Fencing in Ruislip</a> page, or our <a href="{{R}}patios/">Patios</a> and <a href="{{R}}turfing-garden/">Garden</a> services.',
 '<a href="{{R}}driveways-eastcote/">Driveways in Eastcote</a> · <a href="{{R}}driveways-pinner/">Driveways in Pinner</a> · Ickenham · Northwood · <a href="{{R}}areas-we-cover/">All areas</a>','Block-paving driveways in Ruislip','Block-paving driveway installation')
town('driveways-eastcote','Driveways Eastcote | Block Paving HA5 | Albi Driveways',"Block-paving driveways in Eastcote HA5, just next door to our Ruislip base. 27+ years' experience, high-quality materials, guaranteed work. Free quote.",'Block-Paving Driveways in <span>Eastcote</span>',82,'drive',
 f"Eastcote sits right next door to our Ruislip base, so we are often working on driveways around Field End Road, Eastcote village and the roads between Eastcote and Northwood Hills. If you want a smart, hard-wearing block-paving driveway from a local team with more than 27 years' experience, Albi Driveways is here to help.",
 [("Block-paving driveways for Eastcote homes","<p>Whether you want space for another car or an old drive replaced, we will help you choose a layout that works for your home. A well-designed block-paving driveway can:</p>"+ul(["give you <b>off-street parking for one or two cars</b>","<b>keep some planting</b> at the front so the house still looks welcoming","<b>match the style of your house</b>, with colours that suit the brickwork"])+"<p>We use high-quality materials, and all our work comes with a 10-year guarantee.</p>")],
 ["<b>Shared and narrow frontages:</b> Many semis have narrow frontages next to a neighbour's drive. We plan the edges and levels carefully so your new driveway sits neatly alongside next door."],
 'Eastcote','Why Eastcote homeowners choose us','We also lay patios, put up fencing and lay turf in Eastcote: see <a href="{{R}}patios/">Patios</a>, <a href="{{R}}fencing/">Fencing</a> and <a href="{{R}}turfing-garden/">Garden</a>.',
 '<a href="{{R}}driveways-ruislip/">Driveways in Ruislip</a> · <a href="{{R}}driveways-pinner/">Driveways in Pinner</a> · Northwood · <a href="{{R}}areas-we-cover/">All areas</a>','Block-paving driveways in Eastcote','Block-paving driveway installation')
town('driveways-pinner','Driveways Pinner | Block Paving HA5 | Albi Driveways',"Block-paving driveways in Pinner HA5, planned around your home. 27+ years' experience, high-quality materials, 10-year guarantee. Get your free quote.",'Block-Paving Driveways in <span>Pinner</span>',103,'drive',
 f"From the High Street to the leafy roads around Pinner Memorial Park and Pinner Hill, we know Pinner well. Albi Driveways has been laying block-paving driveways across this part of North West London for more than 27 years, and we enjoy creating driveways that fit Pinner's mix of homes.",
 [("A block-paving driveway to suit your Pinner home","<p>Every home is different, so we plan each driveway around the space you have and how you use it:</p>"+ul(["<b>Smaller front gardens</b> around Rayners Lane, Pinner Green and North Harrow: a neat layout that makes room for parking.","<b>Larger driveways</b> towards Pinner Hill and Hatch End: space for several cars, with room to turn.","<b>Homes near the village centre:</b> colours and patterns with a more traditional look."])+"<p>We use high-quality materials, and your new driveway is backed by our 10-year guarantee.</p>")],
 ["<b>Larger and sloping plots:</b> Some Pinner driveways are long or sit on a slope. We plan levels and edges carefully so the finished drive looks neat and works well day to day."],
 'Pinner','Why choose Albi Driveways in Pinner?','We also lay patios and put up fencing in Pinner: see <a href="{{R}}patios/">Patios</a> and <a href="{{R}}fencing/">Fencing</a>.',
 '<a href="{{R}}driveways-eastcote/">Driveways in Eastcote</a> · <a href="{{R}}driveways-ruislip/">Driveways in Ruislip</a> · Northwood · Harrow · <a href="{{R}}areas-we-cover/">All areas</a>','Block-paving driveways in Pinner','Block-paving driveway installation')
town('fencing-ruislip','Fencing Ruislip | Garden Fences HA4 | Albi Driveways',"New and replacement garden fencing in Ruislip HA4 from a local team with 27+ years' experience. Guaranteed work and free, no-obligation quotes. Call today.",'Garden Fencing in <span>Ruislip</span>',25,'fence',
 f"Albi Driveways is based in Ruislip, and fencing is one of the jobs our neighbours here ask us about most. Whether you need a brand-new boundary, want more privacy in the back garden or have a fence that has finally given up after a windy winter, we can help. We have more than 27 years' experience working on gardens across Ruislip, Ruislip Manor and South Ruislip.",
 [("Fencing for Ruislip gardens","<p>Many Ruislip homes have long, narrow back gardens with fences shared with neighbours on both sides, and often another boundary at the end of the garden. Over time, posts rot and panels lean or blow down. Replacing them properly gives you a straight, secure fence that lasts.</p><p>We offer:</p>"+ul(["<b>New fencing</b> for new boundaries and garden makeovers.","<b>Fence replacement</b> for old, rotten or leaning fences."]))],
 ["<b>Talk to your neighbours:</b> With so many shared boundaries in Ruislip's semis and terraces, it is worth agreeing the plan with your neighbour before work starts, and checking your deeds for who owns which fence.","<b>Gardens backing onto woods and open space:</b> Gardens near Ruislip Woods, Park Wood or the Lido can face more wind and wildlife, so a solidly built fence matters even more."],
 'Ruislip','Why choose us for fencing in Ruislip?','Planning more garden work? We also lay <a href="{{R}}patios/">patios</a> and <a href="{{R}}turfing-garden/">garden work</a>, and build <a href="{{R}}driveways-ruislip/">driveways in Ruislip</a>.',
 '<a href="{{R}}fencing-northwood/">Fencing in Northwood</a> · Eastcote · Ickenham · <a href="{{R}}areas-we-cover/">All areas</a>','Garden fencing in Ruislip','Fencing installation')
town('fencing-northwood','Driveways, Patios & Fencing Northwood | Albi Driveways',"Block-paving driveways, patios and garden fencing in Northwood and Northwood Hills HA6. Local team, 27+ years' experience, 10-year guarantee. Free quote.",'Driveways, Patios &amp; Fencing in <span>Northwood</span>',72,'all',
 f"Northwood is one of the greenest corners of North West London, surrounded by Copse Wood, Ruislip Woods and open countryside towards Moor Park. Many homes here have generous gardens and long boundaries. We lay block-paving driveways and patios and put up solid garden fencing to suit them. Albi Driveways is based just down the road in Ruislip and has more than 27 years' experience working across Northwood and Northwood Hills.",
 [("Block-paving driveways in Northwood","<p>We plan your driveway around the space you have and how you use it:</p>"+ul(["<b>New driveways</b>, laid on a properly prepared base.","<b>Replacement driveways</b>, when the old surface is worn, cracked or sinking.","<b>Extra parking</b>, by extending the drive you already have."])+'<p>See photos of our work on the <a href="{{R}}driveways/">Driveways</a> page.</p>'),
  ("Patios for Northwood gardens","<p>A patio gives you somewhere to enjoy the garden. We help you choose a design that suits your space:</p>"+ul(["<b>Dining and entertaining</b>, with room for a table, chairs and a barbecue.","<b>A quiet seating area</b>, in the sun or in the shade.","<b>A smooth step out</b> from the house to the garden."])+'<p>See photos of our work on the <a href="{{R}}patios/">Patios</a> page.</p>'),
  ("Fencing for Northwood's larger gardens","<p>Many Northwood homes have big back gardens. That usually means:</p>"+ul(["<b>Longer runs of fencing</b>, sometimes on more than one side of the garden.","<b>More exposure to wind</b>, especially for gardens backing onto woodland or open ground.","<b>Privacy</b> between neighbouring gardens and from nearby paths."])+"<p>We put up new fencing and replace old or leaning fences.</p>")],
 [],
 'Northwood','Why choose Albi Driveways in Northwood?','We also lay <a href="{{R}}turfing-garden/">turf</a> in Northwood.',
 '<a href="{{R}}fencing-ruislip/">Fencing in Ruislip</a> · Eastcote · Pinner · <a href="{{R}}areas-we-cover/">All areas</a>','Driveways, patios and fencing in Northwood','Block-paving driveway, patio and fencing installation')

# ---------- REVIEWS
b=hero(9,'','<span class="marked">What Our Customers Say</span>','<span class="brand brand-inline"><img src="{{R}}assets/logo-on-dark.png" alt=""><span>ALBI <em>DRIVEWAYS</em></span></span> is rated 5.0 on Google, from 160 reviews.')
b+=sec(f'<div class="rev-head"><h2>Google reviews</h2><div class="score"><div class="n">5.0</div><div><div class="stars">★★★★★</div><div class="g">from 160 Google reviews</div></div></div></div>'+review_cards(RQ('Parina P','Greg Dunn','Uma Venkataraman','Josh Smith','S Patel','Debbie Williams'), more=False))
page('reviews',*META['/reviews/'],b,None,'reviews/')

# ---------- WEST & CENTRAL LONDON LOCATION PAGES (copy from the SEO pack, section 2c; same layout as the town pages)
DOC=open(os.path.join(SEO,'doc-copy-west-central-london.md'),encoding='utf-8').read()
def md(t,pg):
    t=html.escape(t,quote=False)
    t=re.sub(r'\[([^\]]+)\]\(/([a-z\-]+/)index\.html\)',lambda m:'<a href="{{R}}'+m.group(2)+'">'+m.group(1)+'</a>',t)
    t=re.sub(r'\[((?:CONFIRM|ADD REAL)[^\]]*)\]',lambda m:C(m.group(1),pg),t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=t.replace('<b>albidriveways@gmail.com</b>',f'<a href="{MAIL}"><b>albidriveways@gmail.com</b></a>')
    t=re.sub(r'Call <b>07909 600964(?: <mark.*?</mark>)?</b>',f'<a href="{TEL}" aria-label="Call 07909 600964"><b>Call us</b></a>',t)
    return t
def blocks(lines,pg):
    out=[];bul=[];para=[]
    def flush():
        if para: out.append('<p>'+md(' '.join(para),pg)+'</p>'); para.clear()
        if bul: out.append(ul([md(x,pg) for x in bul])); bul.clear()
    for l in lines:
        if l.startswith('- '):
            if para: flush()
            bul.append(l[2:])
        elif not l.strip(): flush()
        else:
            if bul: flush()
            para.append(l.strip())
    flush(); return ''.join(out)
def wcl_page(slug,img,label):
    a=DOC.index(f'/{slug}/\n'); a=DOC.index('#### Page copy',a)
    e=DOC.index('#### FAQPage JSON-LD',a)
    txt=DOC[a:e].split('\n')[1:]
    h1=next(l[2:] for l in txt if l.startswith('# '))
    i=txt.index('# '+h1)+1
    secs=[];cur=None
    intro=[]
    for l in txt[i:]:
        if l.startswith('#### '): cur=[l[5:],[]]; secs.append(cur)
        elif cur is None: intro.append(l)
        else: cur[1].append(l)
    lead,place=h1.split(' in ',1)
    b=hero(img,f'{label} · local page',f'{html.escape(lead)} in <span>{html.escape(place)}</span>',md(' '.join(x.strip() for x in intro if x.strip()),slug))
    faqs=None;n=0
    for h,ls in secs:
        cls='alt' if n%2==0 else ''; n+=1
        if h.endswith('FAQs') or h=='FAQs':
            faqs=[];q=None
            for l in ls:
                m=re.fullmatch(r'\*\*(.+)\*\*',l.strip())
                if m: q=md(m.group(1),slug)
                elif l.strip() and q: faqs.append((q,md(l.strip(),slug))); q=None
            b+=sec(f'<h2>{html.escape(h)}</h2>'+faq(faqs),cls)
        elif h.startswith('Get a free quote'):
            ps=[x.strip() for x in ls if x.strip()]
            near=[x for x in ps if x.startswith('Nearby:')]; body=[x for x in ps if not x.startswith('Nearby:')]
            box=f'<div class="cta-box"><h3>{html.escape(h)}</h3><p>{md(" ".join(body),slug)}</p><div class="ctas"><a class="btn btn-red" href="{{{{R}}}}contact/">Get a Free Quote</a><a class="btn btn-dark" href="{TEL}">{PHONE} Call</a><a class="btn btn-wa" href="{WA}">{CHAT} WhatsApp</a></div></div>'
            nb=''.join(f'<h3 style="margin-top:30px">Nearby areas</h3><p class="links-row">{md(x[len("Nearby:"):].strip(),slug)}</p>' for x in near)
            b+=sec(box+nb,cls)
        elif 'customers say' in h:
            rv=[x for x in ls if 'ADD REAL REVIEW' in x]; rest=[x for x in ls if 'ADD REAL REVIEW' not in x]
            b+=sec(f'<h2>{html.escape(h)}</h2><div class="rev"><div class="stars">★★★★★</div>{blocks(rv,slug)}<small>Google review</small></div><p class="ctas" style="margin-top:18px"><a class="btn btn-dark" href="{{{{R}}}}reviews/">Read more reviews</a><a class="btn btn-dark" href="{GBP}">Read our reviews on Google</a></p>{blocks(rest,slug)}',cls)
        else:
            b+=sec(f'<h2>{html.escape(h)}</h2>'+blocks(ls,slug),cls)
    fs=faqschema(faqs)
    assert fs==J(slug+'.faq'),('FAQ schema differs from pack',slug)
    page(slug,*META[f'/{slug}/'],b,[J(slug+'.service'),fs],'areas-we-cover/')
wcl_page('ealing',139,'Ealing')
wcl_page('chiswick',117,'Chiswick')
wcl_page('kensington-notting-hill',16,'Notting Hill · Holland Park · Kensington')
b='<section class="hero hero-s privacy-top"><div class="wrap"><h1>Privacy <span>Policy</span></h1><p class="sub">How Albi Driveways looks after your details.</p></div></section>'
b+=sec(f'''<h2>Who we are</h2><p>Albi Driveways is a family-run business based in Ruislip (HA4). We are responsible for the personal details you give us. You can reach us at <a href="{MAIL}">albidriveways@gmail.com</a> or on <a href="{TEL}">07909 600964</a>.</p>
<h2>What we collect</h2><p>When you send the quote form, we receive your name, phone number, email address and anything you write in the message. If you call, email or WhatsApp us, we receive the details you share with us that way.</p>
<h2>How we use it</h2><p>We use your details to reply to you, prepare your quote and carry out any work you ask us to do. The law allows this because you have asked us for a quote or a service, and because we need to run our business and keep proper records. We do not sell your details.</p>
<h2>Who else handles it</h2><p>Our website and quote form are run on Wix, which stores the requests you send us. Our emails are handled by Google, and WhatsApp messages by WhatsApp. The website also loads its lettering from Google Fonts, which means Google receives your internet (IP) address. Some of these companies may store information outside the UK, under their own data protection safeguards.</p>
<h2>How long we keep it</h2><p>We keep your details only for as long as we need them to deal with your enquiry, carry out and guarantee our work, and meet our legal and tax duties.</p>
<h2>Cookies</h2><p>Wix may use cookies that are needed to keep the website secure and working.</p>
<h2>Your rights</h2><p>You can ask to see the details we hold about you, have them corrected or deleted, ask us to limit how we use them, object to us using them, or ask for a copy to take elsewhere. Just email or call us. If you are unhappy with how we have handled your details, you can complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk</a>.</p>
<p>Last updated: December 2026</p>''','privacy-text')
page('privacy',*META['/privacy/'],b,[],'')
assert faqschema(hfaq)==J('home.faq'), 'home FAQ schema differs from pack'
assert BUILT==set(META),('pages vs meta.csv',set(META)^BUILT)

open(os.path.join(OUT,'robots.txt'),'w').write("User-agent: *\nAllow: /\n")
json.dump(sorted(PH),open(os.path.join(DATA,'placeholders.json'),'w'),indent=1,ensure_ascii=False)
print(len(PH),'placeholders')
