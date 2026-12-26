#!/usr/bin/env python3
"""Builds the static site into site/ from data/apps.json. Run: python3 build.py"""
import json, html, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f'{ROOT}/data/apps.json'))
META = json.load(open(f'{ROOT}/data/store_meta.json'))
S, CATS, APPS = D['site'], D['categories'], D['apps']
LEGAL = 'https://jp2345mj.github.io/terms-conditions/'
e = html.escape
for a in APPS:
    m = META.get(a['slug'], {})
    a.setdefault('desc', m.get('desc', a['tagline']))
    a['ios'] = m.get('ios')
    a['shots'] = m.get('shots', 0)
    a['playurl'] = 'https://play.google.com/store/apps/details?id=' + a['play'] if a.get('play') else None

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
                flush(); out.append(f'<h3>{e(l.capitalize())}</h3>')
            else:
                if items: flush()
                para.append(l)
        flush()
    return '\n'.join(out)

def chip(a):
    return CATS[a['cat']] + ('' if a['age'] == 'Kids' else ' · ' + a['age'])

def badges(a, cls=''):
    b = ''
    if a['ios']: b += f'<a class="store {cls}" href="{a["ios"]}" rel="noopener"><span>Download on the</span>App Store</a>'
    if a['playurl']: b += f'<a class="store {cls}" href="{a["playurl"]}" rel="noopener"><span>Get it on</span>Google Play</a>'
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
<nav aria-label="Main"><a href="{base}#apps">Apps</a><a href="{base}about/">About</a><a class="navbtn" href="{base}#contact">Contact</a></nav>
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
    plats = ' · '.join(p for p, ok in (('iPhone & iPad', a['ios']), ('Android', a['playurl'])) if ok)
    return f'''<a class="card" data-cat="{a['cat']}" href="{base}apps/{a['slug']}/" style="--c:{a['color']}">
<span class="tile"><span class="tag">{chip(a)}</span><img src="{base}assets/apps/{a['slug']}/icon.jpg" alt="" width="112" height="112" loading="lazy"></span>
<h3>{e(a['name'])}</h3><p>{e(a['tagline'])}</p><span class="plats">{plats}</span></a>'''

def home():
    icons = ''.join(f'<img src="assets/apps/{a["slug"]}/icon.jpg" alt="" width="88" height="88">' for a in APPS)
    chips = '<button class="filter on" data-f="all" aria-pressed="true">All</button>' + ''.join(
        f'<button class="filter" data-f="{k}" aria-pressed="false"><i class="dot d-{k}"></i>{v}</button>' for k, v in CATS.items())
    opts = ''.join(f'<option>{e(a["name"])}</option>' for a in APPS)
    body = f'''
<section class="hero"><div class="wrap">
<p class="eyebrow">Independent app studio</p>
<h1>{e(S['tagline'])}</h1>
<p class="lead">{e(S['intro'])}</p>
<div class="cta"><a class="btn primary" href="#apps">See our apps</a><a class="btn" href="#contact">Contact us</a></div>
<div class="iconrow" aria-hidden="true">{icons}</div>
</div></section>
<section id="apps" class="wrap sec"><h2>Our apps</h2>
<div class="filters" role="group" aria-label="Filter apps">{chips}</div>
<div class="grid">{''.join(card(a) for a in APPS)}</div></section>
<section id="about"><div class="wrap sec about">
<div><h2>About us</h2><p>{e(S['name'])} is a small, family-run studio named after four sisters. We keep learning, and we make things that solve a problem or bring a little joy.</p><a class="btn" href="about/">Read our story</a></div>
<ul class="facts"><li><b>{len(APPS)}</b> apps in the stores</li><li><b>No ads</b> in our kids' games</li><li><b>Private</b> by design, with clear policies</li></ul>
</div></section>
<section id="contact" class="wrap sec contact"><div><h2>Contact us</h2>
<p>Questions, feedback or a problem with one of our apps? Send us a note and we will reply by email.</p>
<p class="muted">Or write to <a href="mailto:{S['email']}">{S['email']}</a>.</p></div>
<form id="cform" novalidate>
<label>Your name<input name="name" autocomplete="name" required maxlength="80"></label>
<label>Your email<input name="email" type="email" autocomplete="email" required maxlength="120"></label>
<label>About<select name="app"><option>General question</option>{opts}</select></label>
<label>Message<textarea name="message" rows="5" required maxlength="4000"></textarea></label>
<input class="hp" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn primary" type="submit">Send message</button>
<p id="cstatus" role="status" aria-live="polite"></p>
</form></section>'''
    return page(f"{S['name']}: apps and games for kids, families and couples", S['intro'], body, '')

def app_page(a):
    base = '../../'
    shots = ''.join(f'<img src="{base}assets/apps/{a["slug"]}/shot{i}.jpg" alt="{e(a["name"])} screenshot {i}" loading="lazy" height="900">' for i in range(1, a['shots'] + 1))
    links = []
    if a.get('privacy'): links.append(f'<a href="{LEGAL}{a["privacy"]}" rel="noopener">Privacy policy</a>')
    if a.get('support'): links.append(f'<a href="{a["support"]}" rel="noopener">Help form</a>')
    links.append(f'<a href="{base}#contact">Contact us</a>')
    more = ''.join(card(o, base) for o in APPS if o['cat'] == a['cat'] and o is not a)[:6000]
    body = f'''
<section class="apphero" style="--c:{a['color']}"><div class="wrap apphead">
<img class="appicon" src="{base}assets/apps/{a['slug']}/icon.jpg" alt="{e(a['name'])} icon" width="160" height="160">
<div><a class="back" href="{base}#apps">← All apps</a><span class="chip">{chip(a)}</span>
<h1>{e(a['name'])}</h1><p class="lead">{e(a['tagline'])}</p>
<div class="stores">{badges(a)}</div></div>
</div></section>
<section class="wrap shots" aria-label="Screenshots"><div class="strip" tabindex="0">{shots}</div></section>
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
