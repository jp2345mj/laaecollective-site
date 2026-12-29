#!/usr/bin/env python3
"""Builds the static site into site/ from data/apps.json. Run: python3 build.py"""
import json, html, os, re, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f'{ROOT}/data/apps.json'))
META = json.load(open(f'{ROOT}/data/store_meta.json'))
S, CATS, APPS = D['site'], D['categories'], D['apps']
PLATS = D['platforms']
# Coming soon drafts: one file each in data/soon/, so any one can be dropped on its own.
APPS += [json.load(open(f)) for f in sorted(glob.glob(f'{ROOT}/data/soon/*.json'))]
LEGAL = 'https://jp2345mj.github.io/terms-conditions/'
e = html.escape
for a in APPS:
    m = META.get(a['slug'], {})
    a.setdefault('desc', m.get('desc', a['tagline']))
    a['ios'] = m.get('ios')
    a['shots'] = m.get('shots', 0) or len([f for f in os.listdir(f"{ROOT}/site/assets/apps/{a['slug']}") if f.startswith('shot')]) if os.path.isdir(f"{ROOT}/site/assets/apps/{a['slug']}") else 0
    a['playurl'] = 'https://play.google.com/store/apps/details?id=' + a['play'] if a.get('play') else None

NAMES = ['Fire TV', 'TV', 'Mac', 'PC', 'iPhone', 'iPad', 'Jukebox XD', 'Roku']
def heading(l):
    """SHOUTED heading -> sentence case, keeping product names right."""
    l = l.capitalize()
    for n in NAMES: l = re.sub(rf'\b{n}\b', n, l, flags=re.I)
    return l

def desc_html(t):
    out = []
    for block in re.split(r'\n\s*\n', t.strip()):
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        para, items = [], []
        def flush():
            if para: out.append('<p>' + '<br>'.join(e(x) for x in para) + '</p>'); para.clear()
            if items: out.append('<ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'); items.clear()
        for l in lines:
            bullet = re.match(r'^[-•*]\s+(.*)', l)
            if bullet:
                if para: flush()
                items.append(bullet.group(1))
            elif len(l) < 60 and l.upper() == l and re.search('[A-Z]', l):
                flush(); out.append(f'<h3>{e(heading(l))}</h3>')
            else:
                if items: flush()
                para.append(l)
        flush()
    return '\n'.join(out)

def chip(a):
    return CATS[a['cat']] + ('' if a['age'] == 'Kids' else ' · ' + a['age'])

def plats(a):
    return a.get('platforms') or ' · '.join(p for p, ok in (('iPhone & iPad', a['ios']), ('Android', a['playurl'])) if ok)

def icon(a, base, cls='', size=112):
    if a.get('noicon'):
        return f'<span class="mono {cls}" aria-hidden="true">{e(a["noicon"])}</span>'
    return f'<img class="{cls}" src="{base}assets/apps/{a["slug"]}/icon.jpg" alt="" width="{size}" height="{size}" loading="lazy">'

def badges(a, cls=''):
    b = ''
    if a['ios']: b += f'<a class="store {cls}" href="{a["ios"]}" rel="noopener"><span>Download on the</span>App Store</a>'
    if a['playurl']: b += f'<a class="store {cls}" href="{a["playurl"]}" rel="noopener"><span>Get it on</span>Google Play</a>'
    if a.get('site'): b += f'<a class="store {cls}" href="{a["site"]["url"]}" rel="noopener"><span>{e(a["site"]["label"])}</span>{e(a["site"]["name"])}</a>'
    if a.get('soon'): b += '<span class="soon">Coming soon</span>'
    if not b: b = f'<span class="soon avail">Available on {e(plats(a))}</span>'
    return b

def page(title, desc, body, base, canonical=''):
    year = 2026
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="https://laaecollective.com/{canonical}">
<link rel="canonical" href="https://laaecollective.com/{canonical}">
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}assets/style.css">
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{base or './'}"><span class="mark" aria-hidden="true"></span>{e(S['name'])}</a>
<nav aria-label="Main"><a href="{base}#apps">Apps</a><a href="{base}#services">Services</a><a href="{base}about/">About</a><a class="navbtn" href="{base}#contact">Contact</a></nav>
</div></header>
<main id="main">{body}</main>
<footer><div class="wrap foot">
<div><a class="brand" href="{base or './'}"><span class="mark" aria-hidden="true"></span>{e(S['name'])}</a><p>{e(S['tagline'])}</p></div>
<div class="footlinks"><a href="{base}#apps">Apps</a><a href="{base}about/">About</a><a href="{base}#contact">Contact</a><a href="mailto:{S['email']}">{S['email']}</a></div>
<p class="copy">© {year} {e(S['legal_name'])}. All rights reserved. Apple, the App Store, Google Play and Fire TV are trademarks of their owners.</p>
</div></footer>
<script>window.LAAE={{key:{json.dumps(S['form_access_key'])},email:{json.dumps(S['email'])}}}</script>
<script src="{base}assets/site.js" defer></script>
</body></html>'''

def card(a, base=''):
    return f'''<a class="card" data-cat="{a['cat']}" data-plat="{' '.join(a['plat'])}" href="{base}apps/{a['slug']}/" style="--c:{a['color']}">
<span class="tile"><span class="tag">{chip(a)}</span>{icon(a, base)}</span>
<h3>{e(a['name'])}</h3><p>{e(a['tagline'])}</p><span class="plats">{e(plats(a))}</span></a>'''

def home():
    icons = ''.join(f'<img src="assets/apps/{a["slug"]}/icon.jpg" alt="" width="88" height="88">' for a in APPS if not a.get('noicon') and not a.get('pair'))
    pchips = ''.join(f'<button class="filter" data-p="{k}" aria-pressed="false">{v}</button>' for k, v in PLATS.items())
    live = len([a for a in APPS if not a.get('soon')])
    chips = '<button class="filter on" data-f="all" aria-pressed="true">All</button>' + ''.join(
        f'<button class="filter" data-f="{k}" aria-pressed="false"><i class="dot d-{k}"></i>{v}</button>' for k, v in CATS.items())
    opts = ''.join(f'<option>{e(a["name"])}</option>' for a in APPS)
    body = f'''
<section class="hero"><div class="wrap">
<p class="eyebrow">{e(S['eyebrow'])}</p>
<h1>{e(S['tagline'])}</h1>
<p class="lead">{e(S['intro'])}</p>
<div class="cta"><a class="btn primary" href="#apps">See our apps</a><a class="btn" href="#contact">Contact us</a></div>
<div class="iconrow" aria-hidden="true">{icons}</div>
</div></section>
<section id="apps" class="wrap sec"><h2>What we have made</h2>
<div class="filters" role="group" aria-label="Filter by type">{chips}</div>
<div class="filters pf" role="group" aria-label="Filter by platform"><button class="filter on" data-p="all" aria-pressed="true">Every platform</button>{pchips}</div>
<p id="none" hidden>Nothing here yet for that mix. Try another filter.</p>
<div class="grid">{''.join(card(a) for a in APPS)}</div></section>
<section id="services" class="wrap sec"><h2>What we do</h2>
<p class="lead">We build our own products, and we take on strategy and development work for others.</p>
<div class="svc">
<div><i class="n n1">1</i><h3>Product strategy</h3><p>Shaping an idea into something people will use: who it is for, what goes in the first version, and how it reaches the stores.</p></div>
<div><i class="n n2">2</i><h3>Phone and tablet apps</h3><p>iPhone, iPad and Android apps and games, from the first sketch to the App Store, Google Play and Amazon Appstore.</p></div>
<div><i class="n n3">3</i><h3>Mac and PC applications</h3><p>Desktop applications and games for Mac and Windows, including tools that work with your own audio and video.</p></div>
<div><i class="n n4">4</i><h3>TV apps and casting</h3><p>Roku channels and Fire TV apps, and casting a phone or a computer screen to the TV with picture and sound together.</p></div>
</div><a class="btn primary" href="#contact">Talk to us about a project</a></section>
<section id="about"><div class="wrap sec about">
<div><h2>About us</h2><p>{e(S['name'])} is a small, family-run studio named after four sisters. We keep learning, and we make things that solve a problem or bring a little joy.</p><a class="btn" href="about/">Read our story</a></div>
<ul class="facts"><li><b>{live}</b> apps and games out now</li><li><b>No ads</b> in our kids' games</li><li><b>Private</b> by design, with clear policies</li></ul>
</div></section>
<section id="contact" class="wrap sec contact"><div><h2>Contact us</h2>
<p>Questions, feedback or a problem with one of our apps? Send us a note and we will reply by email.</p>
<p class="muted">Or write to <a href="mailto:{S['email']}">{S['email']}</a>.</p></div>
<form id="cform" novalidate>
<label>Your name<input name="name" autocomplete="name" required maxlength="80"></label>
<label>Your email<input name="email" type="email" autocomplete="email" required maxlength="120"></label>
<label>About<select name="app"><option>General question</option><option>A project for us</option>{opts}</select></label>
<label>Message<textarea name="message" rows="5" required maxlength="4000"></textarea></label>
<input class="hp" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn primary" type="submit">Send message</button>
<p id="cstatus" role="status" aria-live="polite"></p>
</form></section>'''
    return page(f"{S['name']}: {S['eyebrow'].lower()}", S['intro'], body, '')

def app_page(a):
    base = '../../'
    shots = ''.join(f'<img src="{base}assets/apps/{a["slug"]}/shot{i}.jpg" alt="{e(a["name"])} screenshot {i}" loading="lazy" height="900">' for i in range(1, a['shots'] + 1))
    links = []
    if a.get('privacy'): links.append(f'<a href="{LEGAL}{a["privacy"]}" rel="noopener">Privacy policy</a>')
    if a.get('terms'): links.append(f'<a href="{LEGAL}{a["terms"]}" rel="noopener">Terms of use</a>')
    if a.get('support'): links.append(f'<a href="{a["support"]}" rel="noopener">Help form</a>')
    links.append(f'<a href="{base}#contact">Contact us</a>')
    more = ''.join(card(o, base) for o in ([x for x in APPS if x['slug'] == a.get('pair')] + [x for x in APPS if x['cat'] == a['cat'] and x is not a and x['slug'] != a.get('pair')])[:4])
    body = f'''
<section class="apphero" style="--c:{a['color']}"><div class="wrap apphead">
{icon(a, base, 'appicon', 160)}
<div><a class="back" href="{base}#apps">← All apps</a><span class="chip">{chip(a)}</span>
<h1>{e(a['name'])}</h1><p class="lead">{e(a['tagline'])}</p>
<p class="platline">{e(plats(a))}</p>
<div class="stores">{badges(a)}</div></div>
</div></section>
{f'<section class="wrap shots" aria-label="Screenshots"><div class="strip{" wide" if a.get("wide") else ""}" tabindex="0">{shots}</div></section>' if shots else ''}
<section class="wrap sec appbody"><article class="desc"><h2>About this app</h2>{desc_html(a['desc'])}</article>
<aside><h2>Get it</h2><div class="stores col">{badges(a)}</div><h2>Help and policies</h2><div class="alinks">{''.join(links)}</div></aside></section>
{f'<section class="wrap sec"><h2>More like this</h2><div class="grid">{more}</div></section>' if more else ''}'''
    return page(f"{a['name']} | {S['name']}", a['tagline'], body, base, f"apps/{a['slug']}/")

def about_page():
    base = '../'
    girls = ['Lailuh', 'Adelaide', 'Arianna', 'Ember']
    letters = ''.join(f'<li class="l{i}"><b>{g[0]}</b><span>{g}</span></li>' for i, g in enumerate(girls))
    body = f'''
<section class="hero abouthero"><div class="wrap">
<p class="eyebrow">Our story</p>
<h1>Four daughters, one name.</h1>
<p class="lead">LAAE is not a word. It is four first letters, one for each of our daughters.</p>
<ul class="letters">{letters}</ul>
</div></section>
<section class="wrap sec story">
<div><h2>Where the name comes from</h2>
<p>Lailuh, Adelaide, Arianna and Ember are the reason this studio exists, and the reason it is called what it is. They are our first testers, our toughest critics and the spark behind most of our ideas. When something we make gets a smile from one of them, we know we are on the right track.</p></div>
<div><h2>What we hope to do</h2>
<p>We are always learning. Every project teaches us something new, and we put that into the next one.</p>
<p>Our hope is simple: to make things that are worth your time. Some of them solve an everyday problem. Others are just for fun. Either way, we want there to be something here for every age, from a toddler's first learning game to a game night with friends.</p></div>
</section>
<section class="wrap sec"><h2>How we work</h2>
<p class="lead">We make what is needed, not what is quickest to make. Three things shape every product before we build it, and we let the evidence decide.</p>
<div class="bg"><h3>Where these habits come from</h3>
<p>Behind the studio is more than ten years of product management in healthcare technology: communication tools that hospital care teams depend on, where a feature has to be right before it ships. That work meant sitting with the people who use the product, turning what they need into clear requirements, and working side by side with designers and engineers until it was done properly.</p>
<p>Add a computer science background and formal training in agile product management, and you get the way we work today, whether the product is a hospital tool or a toddler's first game.</p></div>
<div class="svc three">
<div><i class="n n1">1</i><h3>User research</h3><p>We start with the people who will use it. We watch how they play and work, listen to what gets in their way, and test early versions with real users, including our own kids.</p></div>
<div><i class="n n2">2</i><h3>Product strategy</h3><p>We decide what belongs in a product and what does not: who it is for, the problem it solves, and what has to be right in the first version.</p></div>
<div><i class="n n3">3</i><h3>Technical investigation</h3><p>We dig into how things really work, measure the options on real devices, and choose the approach that holds up, even when it is the harder one.</p></div>
</div>
<p class="creed">We would rather follow the data than a hunch, and we do not take the easy way out. If the right answer takes longer, we take longer.</p></section>
<section><div class="wrap sec about">
<div><h2>What we care about</h2><p>Kind, calm design. Honest apps with clear privacy policies. Kids' games with no ads.</p><a class="btn primary" href="{base}#apps">See our apps</a></div>
<ul class="facts"><li><b>Keep learning</b> with every project</li><li><b>Solve problems</b> people really have</li><li><b>Bring joy</b> to every age group</li></ul>
</div></section>'''
    return page(f"About us | {S['name']}", 'LAAE Collective is named after four daughters: Lailuh, Adelaide, Arianna and Ember.', body, base, 'about/')

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)
write(f'{ROOT}/site/index.html', home())
write(f'{ROOT}/site/about/index.html', about_page())
for a in APPS: write(f'{ROOT}/site/apps/{a["slug"]}/index.html', app_page(a))
nf = page(f"Page not found | {S['name']}", 'Page not found', '<section class="wrap sec"><h1>Page not found</h1><p><a class="btn" href="/">Go to the home page</a></p></section>', '/')
write(f'{ROOT}/site/404.html', nf)
urls = ['', 'about/'] + [f'apps/{a["slug"]}/' for a in APPS]
write(f'{ROOT}/site/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://laaecollective.com/{u}</loc></url>' for u in urls) + '</urlset>')
write(f'{ROOT}/site/robots.txt', 'User-agent: *\nAllow: /\nSitemap: https://laaecollective.com/sitemap.xml\n')
write(f'{ROOT}/site/CNAME', 'laaecollective.com\n')
write(f'{ROOT}/site/.nojekyll', '')
print(f'built {len(urls)} pages, {len(APPS)} apps')
