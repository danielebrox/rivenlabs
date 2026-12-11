#!/usr/bin/env python3
"""Costruisce il sito del profilo e quello di RivenLabs a partire dai file in content/.

Uso:
  python build.py --site profile --out _site     sito del profilo
  python build.py --site lab --out _site         sito di RivenLabs
  python build.py --preview --out anteprima      entrambi, il lab in /lab/, con segnaposto visibili

L'inglese (britannico) sta nella radice del sito, l'italiano in /it/.
Si modificano i file YAML in content/; questo script di solito non va toccato.
"""
import argparse, html, json, random, re, shutil
from pathlib import Path
import yaml

HERE = Path(__file__).parent
C = {n: yaml.safe_load((HERE / 'content' / f'{n}.yml').read_text(encoding='utf-8'))
     for n in ['site', 'profile', 'lab', 'talks', 'publications', 'projects', 'experiments', 'training']}
TODAY = __import__('datetime').date.today().isoformat()
LANGS = ['en', 'it']
E = lambda s: html.escape(str(s), quote=True)

def typo(s):
    """Apostrofi e virgolette tipografiche; niente lineette lunghe o medie."""
    s = str(s)
    s = re.sub(r"(?<=\w)'(?=\w)", '’', s)
    s = re.sub(r"(^|[\s(>])'", r'\1‘', s)
    s = s.replace("'", '’')
    return s.replace(' – ', ' - ').replace('–', '-').replace('—', ', ')

def tr(x, lang):
    if isinstance(x, dict) and set(x) & set(LANGS):
        x = x.get(lang) or x.get('en')
    return '' if x is None else typo(x)

# ---------- etichette dell'interfaccia ----------
UI = {
 'en': dict(skip='Skip to content', nav='Main', research='Research', projects='Projects', talks='Talks',
            publications='Publications', training='Training', cv='CV', other='Italiano', b_talks='Talks and slides', b_cv='Download CV',
            scene='Enter RivenLabs', photo='photo coming', talks_h='Talks and slides', pubs_h='Selected publications',
            more='All publications on ORCID', cv_h='Curriculum vitae', bio_h='Teaching and background',
            lab_b='Enter RivenLabs', slides='Slides', slides_todo='slides to link', upcoming='upcoming',
            paper='paper', invited='invited', webinar='webinar', symposium='symposium', keynote='keynote',
            experiments='Experiments', tryit='Try it', profile='Daniele Agostini', steps=['idea', 'prototype', 'pilot', 'available'],
            status='Status', comment='Comment', yes='yes', partly='partly', no='no', back='Daniele’s profile', photo_alt='Daniele Agostini, pixel-art portrait', photo_toggle='Show the photo of Daniele Agostini'),
 'it': dict(skip='Vai al contenuto', nav='Navigazione', research='Ricerca', projects='Progetti', talks='Interventi',
            publications='Pubblicazioni', training='Formazione', cv='CV', other='English', b_talks='Interventi e slide', b_cv='Scarica il CV',
            scene='Entra in RivenLabs', photo='foto in arrivo', talks_h='Interventi e slide', pubs_h='Pubblicazioni selezionate',
            more='Tutte le pubblicazioni su ORCID', cv_h='Curriculum vitae', bio_h='Didattica e percorso',
            lab_b='Entra in RivenLabs', slides='Slide', slides_todo='slide da collegare', upcoming='in arrivo',
            paper='paper', invited='su invito', webinar='webinar', symposium='simposio', keynote='keynote',
            experiments='Esperimenti', tryit='Prova', profile='Daniele Agostini', steps=['idea', 'prototipo', 'pilota', 'disponibile'],
            status='Stato', comment='Commento', yes='sì', partly='in parte', no='no', back='Profilo di Daniele', photo_alt='Daniele Agostini, ritratto in pixel art', photo_toggle='Mostra la foto di Daniele Agostini'),
}

# ---------- icone a pixel ----------
ICONS = {
'chat': ["..AAAAAAA...", ".AAAAAAAAA..", ".AAwAwAwAA..", ".AAAAAAAAA..", "..AAAAAAA...", "..AA.BBBBBB.",
         "..A.BBBBBBBB", "....BBwBwBBB", "....BBBBBBBB", ".....BBBBBB.", ".........BB.", "..........B."],
'rubric': ["....KKKK....", "..PPKKKKPP..", "..PwwwwwwP..", "..PGwSSSwP..", "..PwwwwwwP..", "..PGwSSSwP..",
           "..PwwwwwwP..", "..PRwSSSwP..", "..PwwwwwwP..", "..PPPPPPPP..", "............", "............"],
'temple': [".....TT.....", "....TTTT....", "...TTTTTT...", "..TTTTTTTT..", ".TTTTTTTTTT.", "............",
           "..C.C..C.C..", "..C.C..C.C..", "..C.C..C.C..", "..C.C..C.C..", ".TTTTTTTTTT.", "TTTTTTTTTTTT"],
'robot': ["..A......A..", "...A....A...", "..RRRRRRRR..", ".RRRRRRRRRR.", ".RSSSSSSSSR.", ".RSkSSSSkSR.",
          ".RSSSSSSSSR.", ".RSSSkkSSSR.", ".RRRRRRRRRR.", "...RRRRRR...", "..RRRRRRRR..", "..RR....RR.."],
'bars': ["..........G.", "..........G.", "......B...G.", "......B...G.", "..M...B...G.", "..M...B...G.",
         "..M...B...G.", "..M...B...G.", "..M...B...G.", "..M...B...G.", "............", "LLLLLLLLLLLL"],
'bust': ["....HHHH....", "...HHHHHH...", "...FFFFFF...", "...FkFFkF...", "...FFFFFF...", "....FFFF....",
         ".....NN.....", "..CCCCCCCC..", ".CCCCCCCCCC.", ".CCCCCCCCCC.", ".CCCCCCCCCC.", "............"],
'pencil': [".........RR.", "........RRRR", ".......YYRR.", "......YYYY..", ".....YYYY...", "....YYYY....",
           "...YYYY.....", "..YYYY......", ".WWYY.......", ".WWW........", "KK..........", "............"],
'scroll': [".PPPPPPPPP..", "PwwwwwwwwwP.", ".PwSSSSSSwP.", ".PwwwwwwwwP.", ".PwSSSSSwwP.", ".PwwwwwwwwP.",
           ".PwSSSSSSwP.", ".PwwwwwwwwP.", ".PwSSSwwwwP.", ".PwwwwwwwwwP", "..PPPPPPPPP.", "............"],
'cap': ["............", ".....PP.....", "...PPPPPP...", ".PPPPPPPPPP.", "PPPPPPPPPPPP", ".PPPPPPPPPPF",
        "...PPPPPP..F", "...PPPPPP..F", "...PPPPPP.FF", "....PPPP..FF", "............", "............"],
'board': ["............", "NNNNNNNNNNNN", "NTTTTTTTTTTN", "NTwwwTTTTTTN", "NTTTTTwwwTTN", "NTwwwwTTTTTN",
          "NTTTTTTTwwTN", "NTTTTTTTTTTN", "NNNNNNNNNNNN", "..N......N..", ".N........N.", "............"],
'lock': ["....LLLL....", "...L....L...", "...L....L...", "...L....L...", "..AAAAAAAA..", "..AAAAAAAA..",
         "..AAAkkAAA..", "..AAAkkAAA..", "..AAAAkAAA..", "..AAAAAAAA..", "..AAAAAAAA..", "............"],
'barrier': ["............", ".k........k.", "AAkkAAkkAAkk", "kAAkkAAkkAAk", "kkAAkkAAkkAA", ".k........k.",
            ".k........k.", "AAkkAAkkAAkk", "kAAkkAAkkAAk", ".k........k.", ".k........k.", "kkk......kkk"],
'flag': ["P...........", "PwkwkwkwK...", "PkwkwkwkK...", "PwkwkwkwK...", "PkwkwkwkK...", "P...........",
         "P...........", "P...........", "P...........", "P...........", "P...........", "PP.........."],
'face': ["..HHHHHHHH..", ".HHHHHHHHHH.", ".HFFFFFFFFH.", ".FFkFFFFkFF.", ".FFFFFFFFFF.", ".FFFFNNFFFF.",
         ".FFkFFFFkFF.", "..FFkkkkFF..", "...FFFFFF...", "....FFFF....", "............", "............"],
}
DAY = dict(A='#2fb6c9', B='#c2306a', w='#ffffff', K='#13262b', P='#12504f', G='#3f8f5a', S='#9fb4b3', R='#c2306a',
           T='#0d3b3e', C='#12504f', M='#c2306a', L='#13262b', H='#13262b', F='#f0b23b', k='#13262b', N='#d49a2f',
           Y='#f0b23b', W='#f6d9a7')
NIGHT = dict(DAY, R='#7b3cff', S='#c9b8ff', k='#15123a', P='#c9b8ff', w='#26206a', K='#f0b23b',
             C='#7b3cff', B='#7b3cff', G='#f0b23b', M='#7b3cff', L='#c9b8ff', H='#c9b8ff', T='#c9b8ff')

def icon(name, pal=DAY):
    g = ICONS[name]; h = len(g); w = max(len(r) for r in g)
    rects = ''.join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{pal[c]}"/>'
                    for y, r in enumerate(g) for x, c in enumerate(r) if c != '.')
    return f'<svg class="px" viewBox="0 0 {w} {h}" aria-hidden="true">{rects}</svg>'

def ground():
    rnd = random.Random(7); cols = 120; out = []
    for x in range(cols):
        top = rnd.choice([2, 2, 3, 3, 3, 4, 5]); out.append(f'<rect x="{x}" y="{top}" width="1" height="{8-top}" fill="#ffffff"/>')
        if rnd.random() < .12: out.append(f'<rect x="{x}" y="{top-1}" width="1" height="1" fill="#3f8f5a"/>')
        if rnd.random() < .04: out.append(f'<rect x="{x}" y="{top-2}" width="1" height="1" fill="#c2306a"/>')
    return f'<svg class="ground px" viewBox="0 0 {cols} 8" preserveAspectRatio="none" aria-hidden="true">{"".join(out)}</svg>'

# ---------- impaginazione comune ----------
class Ctx:
    def __init__(self, site, lang, preview):
        self.site, self.lang, self.preview, self.u = site, lang, preview, UI[lang]
        self.root = '' if lang == 'en' else '../'          # dalla pagina alla radice del sito
    def other_lang(self):
        return 'it/index.html' if self.lang == 'en' else '../index.html'
    def cross(self, target):
        """Link all'altro sito (profilo o lab) nella stessa lingua."""
        suffix = '' if self.lang == 'en' else 'it/'
        if not self.preview:
            return C['site'][f'{target}_url'] + suffix
        f = suffix + 'index.html'
        if target == 'lab':     # anteprima: lab dentro /lab/
            return self.root + 'lab/' + f
        return self.root + '../' + f

def strip_tags(x): return re.sub(r'<[^>]+>', ' ', re.sub(r'<br\s*/?>', ', ', str(x))).replace('  ', ' ').strip()

def page_url(base_url, lang): return base_url + ('' if lang == 'en' else 'it/')

def jsonld(data):
    """Dati strutturati schema.org, leggibili da motori di ricerca e modelli linguistici."""
    return ('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
            + '</script>')

def org(o, L): return {'@type': 'CollegeOrUniversity', 'name': tr(o['name'], L), 'url': o['url']}

def person(L):
    s, p = C['site'], C['site']['person']
    return {'@type': 'Person', '@id': s['profile_url'] + '#person', 'name': f'{p["given_name"]} {p["family_name"]}',
            'givenName': p['given_name'], 'familyName': p['family_name'], 'url': s['profile_url'],
            'jobTitle': tr(p['job_title'], L), 'worksFor': [org(o, L) for o in p['works_for']],
            'affiliation': [org(o, L) for o in p['works_for'] + p.get('affiliations', [])],
            'alumniOf': [org(o, L) for o in p.get('alumni_of', [])], 'knowsAbout': p['knows_about'][L],
            'email': 'mailto:' + s['email'], 'sameAs': [s['orcid'], s['github']],
            'identifier': {'@type': 'PropertyValue', 'propertyID': 'ORCID', 'value': s['orcid'].rsplit('/', 1)[-1]},
            **({'image': s['profile_url'] + s['photo']} if s.get('photo') else {})}

def head(c, title, desc, base_url, kind='profile'):
    url = page_url(base_url, c.lang)
    alt = (f'<link rel="alternate" hreflang="en-GB" href="{base_url}"><link rel="alternate" hreflang="it" href="{base_url}it/">'
           f'<link rel="alternate" hreflang="x-default" href="{base_url}">')
    loc, other = ('en_GB', 'it_IT') if c.lang == 'en' else ('it_IT', 'en_GB')
    img = base_url + 'assets/rivenlabs-scene.jpg'
    if exists(C['site']['photo']) and kind == 'profile':
        img = base_url + C['site']['photo']
    lang = 'en-GB' if c.lang == 'en' else 'it'
    if kind == 'profile':
        data = {'@context': 'https://schema.org', '@type': 'ProfilePage', '@id': url, 'url': url, 'name': title,
                'description': desc, 'inLanguage': lang, 'dateModified': TODAY, 'mainEntity': person(c.lang)}
        og_type = '<meta property="og:type" content="profile"><meta property="profile:first_name" content="Daniele"><meta property="profile:last_name" content="Agostini">'
    else:
        data = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': url, 'url': url, 'name': 'RivenLabs',
                'description': desc, 'inLanguage': lang, 'creator': person(c.lang), 'publisher': {'@id': C['site']['profile_url'] + '#person'}}
        og_type = '<meta property="og:type" content="website">'
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)}</title>'
            f'<meta name="description" content="{E(desc)}"><meta name="author" content="Daniele Agostini">'
            + ''.join(f'<meta name="google-site-verification" content="{E(v)}">' for v in C['site'].get('google_site_verification') or []) +
            f'<link rel="canonical" href="{url}">{alt}'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">'
            f'<meta property="og:site_name" content="{"Daniele Agostini" if kind == "profile" else "RivenLabs"}">'
            f'<meta property="og:locale" content="{loc}"><meta property="og:locale:alternate" content="{other}">{og_type}'
            f'<meta name="twitter:card" content="summary">'
            f'<link rel="icon" href="{c.root}assets/rivenlabs-mark.png"><link rel="stylesheet" href="{c.root}assets/style.css">'
            f'{jsonld(data)}</head>')

def footer(c, address):
    s = C['site']
    return (f'<footer id="contact"><div class="wrap"><p>{address}</p><div class="links">'
            f'<a href="mailto:{s["email"]}">{s["email"]}</a><a href="{s["orcid"]}">ORCID</a><a href="{s["github"]}">GitHub</a></div></div></footer>')

def exists(rel): return (HERE / rel).exists()

# ---------- ritratto: pixel art che si dissolve nella foto ----------
GRID = 8
def portrait_html(c):
    """Ritratto in pixel art; al passaggio del mouse (o al tocco) la foto vera compare tessera dopo tessera."""
    S, u = C['site'], c.u
    real = c.root + S['photo']
    pix = S.get('photo_pixel')
    if not pix or not exists(pix):
        return f'<div class="portrait"><img src="{real}" alt="Daniele Agostini" width="504" height="504"></div>'
    rnd = random.Random(11); n = GRID - 1; tiles = []
    for y in range(GRID):
        for x in range(GRID):
            d = int(rnd.random() * 260 + (abs(x - n / 2) + abs(y - n / 2)) * 22)   # dal centro verso i bordi, con un po' di caso
            tiles.append(f'<i style="--x:{x};--y:{y};--d:{d}ms"></i>')
    return (f'<button class="portrait reveal" type="button" aria-pressed="false" aria-label="{u["photo_toggle"]}"">'
            f'<img src="{c.root}{pix}" alt="{u["photo_alt"]}" width="504" height="504"><span class="tiles" aria-hidden="true" style="background-image:url({real})">{"".join(tiles)}</span></button>'
            '<script>{const b=document.currentScript.previousElementSibling;b.addEventListener("click",()=>{const on=!b.classList.contains("on");'
            'b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});b.addEventListener("mouseleave",()=>{b.classList.remove("on");b.setAttribute("aria-pressed","false")})}</script>')

# ---------- profilo ----------
def profile_page(c):
    u, L, P, S = c.u, c.lang, C['profile'], C['site']
    has_cv = exists(S['cv_file']) or c.preview
    nav = [('research', u['research']), ('projects', u['projects']), ('talks', u['talks']), ('publications', u['publications'])]
    if has_cv: nav.append(('cv', u['cv']))
    nav.append(('training', u['training']))
    out = [head(c, tr(P['title'], L), tr(P['description'], L), S['profile_url']), '<body class="home">',
           f'<a class="skip" href="#main">{u["skip"]}</a><header class="top"><div class="wrap">'
           f'<a class="brand" href="{c.root}{"" if L == "en" else "it/"}index.html">{icon("face")}Daniele Agostini</a>'
           f'<nav aria-label="{u["nav"]}">' + ''.join(f'<a href="#{k}">{v}</a>' for k, v in nav) +
           f'<a href="{c.cross("lab")}">RivenLabs</a><a class="lang" href="{c.other_lang()}" hreflang="{"it" if L == "en" else "en-GB"}">{u["other"]}</a></nav></div></header>']
    if exists(S['photo']):
        portrait = portrait_html(c)
    elif c.preview:
        portrait = f'<div class="portrait"><div class="ph">{icon("bust")}{u["photo"]}</div></div>'
    else:
        portrait = ''
    cv_btn = f'<a class="btn ghost" href="#cv">{u["b_cv"]}</a>' if has_cv else ''
    out.append(f'<main id="main"><section class="hero"><div class="wrap"><div><div class="who">{portrait}<div><h1>Daniele<br>Agostini</h1>'
               f'<p class="role">{tr(P["role"], L)}</p></div></div><p class="claim">{tr(P["claim"], L)}</p>'
               f'<div class="actions"><a class="btn" href="#talks">{u["b_talks"]}</a>{cv_btn}</div></div>'
               f'<a class="scene" href="{c.cross("lab")}"><img src="{c.root}assets/rivenlabs-scene.jpg" alt="" width="1000" height="1000">'
               f'<span>{u["scene"]} <i class="mini">{icon("robot", NIGHT)}</i></span></a></div>{ground()}</section>')
    # ricerca
    out.append(f'<section class="band" id="research"><div class="wrap"><h2>{u["research"]}</h2><p class="lead">{tr(P["research_intro"], L)}</p><div class="strands">')
    for r in P['research']:
        out.append(f'<article class="strand">{icon(r["icon"])}<div><h3>{tr(r["title"], L)}</h3><p>{tr(r["text"], L)}</p>'
                   f'<a href="{E(r["link"])}">{tr(r["link_text"], L)}</a></div></article>')
    out.append('</div></div></section>')
    # progetti
    out.append(f'<section class="band" id="projects"><div class="wrap"><h2>{u["projects"]}</h2><ul class="rows">')
    for p in C['projects']:
        link = f' <a href="{E(p["link"])}">{tr(p.get("link_text"), L)}</a>' if p.get('link') else ''
        out.append(f'<li><span class="when">{tr(p["when"], L)}</span><div><h3>{tr(p["name"], L)}</h3><p>{tr(p["text"], L)}{link}</p></div></li>')
    out.append('</ul></div></section>')
    # interventi
    out.append(f'<section class="band" id="talks"><div class="wrap"><h2>{u["talks_h"]}</h2><p class="lead">{tr(P["talks_intro"], L)}</p>')
    years = sorted({str(t['year']) for t in C['talks']}, reverse=True)
    for y in years:
        out.append(f'<div class="year"><h3>{y}</h3><ul class="talks">')
        for t in [t for t in C['talks'] if str(t['year']) == y]:
            chips = [f'<span class="chip">{tr(t["date"], L)}</span>']
            if t.get('upcoming'): chips.append(f'<span class="chip next">{u["upcoming"]}</span>')
            chips.append(f'<span class="chip">{u.get(t.get("type", "paper"), t.get("type", ""))}</span>')
            if t.get('slides'): chips.append(f'<a class="slides" href="{E(t["slides"])}">{u["slides"]}</a>')
            elif c.preview and not t.get('upcoming'): chips.append(f'<span class="slides todo">{u["slides_todo"]}</span>')
            out.append(f'<li><div class="t">{E(tr(t["title"], L))}</div><div class="v">{E(tr(t["venue"], L))}</div><div class="chips">{"".join(chips)}</div></li>')
        out.append('</ul></div>')
    out.append('</div></section>')
    # pubblicazioni
    out.append(f'<section class="band pubs" id="publications"><div class="wrap"><h2>{u["pubs_h"]}</h2><ul class="rows">')
    for p in C['publications']:
        out.append(f'<li><span class="when">{p["year"]}</span><div><div class="t"><h3><a href="{E(p["url"])}">{E(tr(p["title"], L))}</a></h3></div>'
                   f'<p class="meta">{E(tr(p["authors"], L))}. <i>{E(tr(p["venue"], L))}</i></p></div></li>')
    out.append(f'</ul><p class="more"><a href="{S["orcid"]}">{u["more"]}</a></p></div></section>')
    if has_cv:
        out.append(f'<section class="band cv" id="cv"><div class="wrap">{icon("scroll")}<div><h2>{u["cv_h"]}</h2><p>{tr(S["cv_text"], L)}</p></div>'
                   f'<a class="btn" href="{c.root}{S["cv_file"]}">{u["b_cv"]}</a></div></section>')
    out.append(f'<section class="band bio" id="teaching"><div class="wrap"><h2>{u["bio_h"]}</h2><div class="cols">'
               + ''.join(f'<p>{typo(p)}</p>' for p in P['bio'][L]) + '</div></div></section>')
    out.append(training_section(c))
    out.append(f'<section class="band labteaser"><div class="wrap"><img class="mark" src="{c.root}assets/rivenlabs-mark.png" alt="RivenLabs" width="330" height="161">'
               f'<div><h2>RivenLabs</h2><p>{tr(P["lab_teaser"], L)}</p><div class="actions"><a class="btn" href="{c.cross("lab")}">{u["lab_b"]}</a></div></div></div></section>')
    out.append('</main>' + footer(c, tr(P['address'], L)) + '</body></html>')
    return ''.join(out)

def training_section(c):
    L, T = c.lang, C['training']
    out = [f'<section class="band training" id="training"><div class="wrap"><h2>{tr(T["title"], L)}</h2><p class="lead">{tr(T["intro"], L)}</p>'
           '<ul class="topics">' + ''.join(f'<li class="chip">{tr(t, L)}</li>' for t in T['topics']) + '</ul><div class="groups">']
    for g in T['groups']:
        out.append(f'<div class="group"><div class="gh">{icon(g["icon"])}<h3>{tr(g["title"], L)}</h3></div><ul class="tl">')
        for it in g['items']:
            out.append(f'<li><span class="when">{tr(it["when"], L)}</span><div><h4>{tr(it["where"], L)}</h4><p>{tr(it["what"], L)}</p></div></li>')
        out.append('</ul>' + (f'<p class="also">{tr(g["also"], L)}</p>' if g.get('also') else '') + '</div>')
    out.append('</div></div></section>')
    return ''.join(out)

# ---------- testo per i modelli linguistici (llms.txt) ----------
def llms_profile():
    L, P, S, T = 'en', C['profile'], C['site'], C['training']
    t = lambda x: strip_tags(tr(x, L))
    o = ['# Daniele Agostini', '', f'> {t(P["description"])}', '', t(P['role']) + '.', '', t(P['claim']), '',
         f'Profile in English: {S["profile_url"]}', f'Profile in Italian: {S["profile_url"]}it/', '', '## Research', '']
    o += [f'- **{t(r["title"])}**: {t(r["text"])} [{t(r["link_text"])}]({r["link"]})' for r in P['research']]
    o += ['', '## Projects', '']
    o += [f'- **{t(p["name"])}** ({t(p["when"])}): {t(p["text"])}' + (f' {p["link"]}' if p.get('link') else '') for p in C['projects']]
    o += ['', f'## {t(T["title"])}', '', t(T['intro']), '', 'Topics: ' + ', '.join(t(x) for x in T['topics']) + '.']
    for g in T['groups']:
        o += ['', f'### {t(g["title"])}', '']
        o += [f'- {t(i["when"])}, {t(i["where"])}: {t(i["what"])}' for i in g['items']]
        if g.get('also'): o += ['', t(g['also'])]
    o += ['', '## Selected publications', '']
    o += [f'- [{t(p["title"])}]({p["url"]}). {t(p["authors"])} ({p["year"]}). {t(p["venue"])}.' for p in C['publications']]
    o += [f'- All publications: {S["orcid"]}', '', '## Recent talks', '']
    o += [f'- {t(x["date"])} {x["year"]}: "{t(x["title"])}", {t(x["venue"])}' + (f'. Slides: {x["slides"]}' if x.get('slides') else '') for x in C['talks']]
    o += ['', '## Teaching and background', ''] + [typo(p) + '\n' for p in P['bio']['en']]
    o += ['## RivenLabs', '', f'- [RivenLabs]({S["lab_url"]}): {t(P["lab_teaser"])}', '', '## Contact', '',
          f'- Email: {S["email"]}', f'- ORCID: {S["orcid"]}', f'- GitHub: {S["github"]}', f'- Address: {t(P["address"])}', '']
    return '\n'.join(o)

def llms_lab():
    L, B, S = 'en', C['lab'], C['site']
    t = lambda x: strip_tags(tr(x, L))
    o = ['# RivenLabs', '', f'> {t(B["description"])}', '', t(B['claim']), '',
         f'Run by Daniele Agostini, University of Trento: {S["profile_url"]}', f'Italian version: {S["lab_url"]}it/', '',
         '## Experiments', '', t(B['experiments_intro']), '']
    for x in C['experiments']:
        links = '; '.join((f'[{t(l["text"])}]({(S["lab_url"] if l["url"].startswith("#") else "") + l["url"]})' if l.get('url') else t(l['text'])) for l in x.get('links', []))
        o.append(f'- **{t(x["title"])}** (status: {t(x["status"])}): {t(x["text"])}' + (f' {links}' if links else ''))
    BM = B['benchmark']
    o += ['', f'## {t(BM["title"])} ({t(BM["badge"])})', '', t(BM['notice']), '', t(BM['intro']), '',
          f'Data: {t(BM["data_title"])}, {t(BM["data_source"])}. {t(BM["data_text"])} '
          + 'Split: ' + ', '.join(f'{t(x["label"])} {x["n"]} ({t(x["note"])})' for x in BM['split']) + '.', '',
          f'| Model | Kappa | Offset |', '|---|---|---|', f'| {t(BM["human_label"])} | {BM["human_kappa"]:.2f} | |']
    o += [f'| {m["name"]} | {float(m["kappa"]):.2f} | {float(m["offset"]):+.2f} |' for m in BM['models']]
    o += ['', t(BM['method']), ''] + [f'- {t(f)}' for f in BM['findings']] + ['', t(BM['next']), '', t(BM['note'])]
    o += ['', '## Contact', '', f'- Email: {S["email"]}', f'- ORCID: {S["orcid"]}', '']
    return '\n'.join(o)

def crawler_files(site, out):
    """robots.txt, sitemap.xml e llms.txt nella radice del sito."""
    base = C['site']['profile_url' if site == 'profile' else 'lab_url']
    (out / 'robots.txt').write_text(
        '# Tutti i crawler sono benvenuti: motori di ricerca (Googlebot, Bingbot...)\n'
        '# e crawler dei modelli linguistici (GPTBot, OAI-SearchBot, ClaudeBot, Claude-SearchBot,\n'
        '# PerplexityBot, Google-Extended, Applebot-Extended, CCBot...).\n'
        f'User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n', encoding='utf-8')
    urls = [(base, 'en-GB'), (base + 'it/', 'it')]
    alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for u, h in urls) + \
           f'<xhtml:link rel="alternate" hreflang="x-default" href="{base}"/>'
    (out / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod>{alts}</url>\n' for u, _ in urls) + '</urlset>\n', encoding='utf-8')
    (out / 'llms.txt').write_text(llms_profile() if site == 'profile' else llms_lab(), encoding='utf-8')

# ---------- RivenLabs ----------
def lab_page(c):
    u, L, B, S = c.u, c.lang, C['lab'], C['site']
    out = [head(c, tr(B['title'], L), tr(B['description'], L), S['lab_url'], 'lab'), '<body class="lab">',
           f'<a class="skip" href="#main">{u["skip"]}</a><header class="top"><div class="wrap">'
           f'<a class="brand" href="{c.root}{"" if L == "en" else "it/"}index.html"><img src="{c.root}assets/rivenlabs-mark.png" alt="" width="58" height="28">RivenLabs</a>'
           f'<nav aria-label="{u["nav"]}"><a href="#experiments">{u["experiments"]}</a><a href="#benchmark">{tr(C["lab"]["benchmark"]["nav"], L)}</a>'
           f'<a href="{c.cross("profile")}">{u["profile"]}</a><a class="lang" href="{c.other_lang()}" hreflang="{"it" if L == "en" else "en-GB"}">{u["other"]}</a></nav></div></header>']
    BM = B['benchmark']
    out.append(f'<main id="main"><section class="labhero"><div class="wrap"><div><img class="mark" src="{c.root}assets/rivenlabs-mark.png" alt="" width="330" height="161">'
               f'<h1>RivenLabs</h1><p class="claim">{tr(B["claim"], L)}</p><div class="actions"><a class="btn" href="#benchmark">{tr(BM["button"], L)}</a>'
               f'<a class="btn ghost" href="{c.cross("profile")}">{u["back"]}</a></div></div>'
               f'<div class="scene"><img src="{c.root}assets/rivenlabs-scene.jpg" alt="" width="1000" height="1000"></div></div></section>')
    out.append(f'<section class="band" id="experiments"><div class="wrap"><h2>{u["experiments"]}</h2><p class="lead">{tr(B["experiments_intro"], L)}</p><ul class="quests">')
    for x in C['experiments']:
        links = '<br>'.join((f'<a href="{E(l["url"])}">{tr(l["text"], L)}</a>' if l.get('url') else f'<span class="muted">{tr(l["text"], L)}</span>') for l in x.get('links', []))
        lev = int(x['stage'])
        bars = ''.join(f'<i class="{"on" if i < lev else ""}{" last" if i == lev - 1 else ""}"></i>' for i in range(4))
        word = tr(x['status'], L)
        out.append(f'<li class="quest">{icon(x["icon"], NIGHT)}<div><h3>{tr(x["title"], L)}</h3><p>{tr(x["text"], L)}</p><p>{links}</p></div>'
                   f'<div class="status">{u["status"]}: {word}<div class="meter" aria-hidden="true">{bars}</div>'
                   f'<div class="steps" aria-hidden="true">' + ''.join(f'<span>{s}</span>' for s in u['steps']) + '</div></div></li>')
    out.append('</ul></div></section>')
    out.append(benchmark_section(c))
    out.append('</main>' + footer(c, tr(C['profile']['address'], L)) + '</body></html>')
    return ''.join(out)

# ---------- primi risultati del benchmark: la gara a pixel ----------
ROBOT = ["..RRRRRRRR..", ".RRRRRRRRRR.", ".RSSSSSSSSR.", ".RSkSSSSkSR.", ".RSSSSSSSSR.", ".RSSSkkSSSR.",
         ".RRRRRRRRRR.", "...RRRRRR...", "..RRRRRRRR.."]
LEGS = {'a': [".RR.....RR..", ".RR.....RR.."], 'b': ["...RR..RR...", "....RR.RR..."]}
HATS = {'ball': [".....HH.....", "......H....."], 'double': ["..H......H..", "...H....H..."],
        'gem': ["....GwGG....", ".....GG....."], 'moon': ["....MMM.....", "...M...M...."],
        'fin': ["......FF....", ".....FFF...."], 'block': ["....BBBB....", ".....BB....."],
        'spark': ["..A..A..A...", "...A.A.A...."]}
HUMAN = ["....HHHH....", "...HHHHHH...", "...HFFFFH...", "...FkFFkF...", "...FFFFFF...", "....FFFF....",
         "..CCCCCCCC..", ".FCCCCCCCCF.", ".F.CCCCCC.F.", "...CCCCCC...", "...PP..PP...", "...PP..PP..."]
HUMAN_UP = ["F.CCCCCCCC.F", ".FCCCCCCCCF.", "...CCCCCC..."]
SPRITE = dict(S='#e9f7ff', k='#15123a', H='#c9b8ff', G='#ff6fa3', w='#ffffff', M='#f0b23b', F='#2fb6c9', B='#8a84b8',
              A='#f0b23b', P='#26206a')
BODY = {'small': '#2fb6c9', 'large': '#c9b8ff'}

def grid_svg(rows, pal, cls=''):
    h = len(rows); w = max(len(r) for r in rows)
    rects = ''.join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{pal[ch]}"/>'
                    for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.')
    return f'<svg class="px{(" " + cls) if cls else ""}" viewBox="0 0 {w} {h}" aria-hidden="true">{rects}</svg>'

def robot(m):
    pal = dict(SPRITE, R=BODY.get(m.get('size'), BODY['small']))
    hat = HATS.get(m.get('hat'), HATS['ball'])
    return ''.join(grid_svg(hat + ROBOT + LEGS[f], pal, f) for f in 'ab')

def human(shirt, hair):
    pal = dict(SPRITE, H=hair, F='#f0c39a', C=shirt, P='#0e0b29', k='#15123a')
    up = HUMAN[:6] + HUMAN_UP + HUMAN[9:]
    return grid_svg(HUMAN, pal, 'a') + grid_svg(up, pal, 'b')

def num(x, L, signed=False):
    t = f'{x:+.2f}' if signed else f'{x:.2f}'
    t = t.replace('-', '−')
    return t.replace('.', ',') if L == 'it' else t

def benchmark_section(c):
    L, BM = c.lang, C['lab']['benchmark']
    vmax = 0.6
    pct = lambda k: f'{max(0.0, k) / vmax * 100:.2f}%'
    hk = float(BM['human_kappa'])
    o = [f'<section class="band bench" id="benchmark"><div class="wrap"><h2>{tr(BM["title"], L)}</h2>'
         f'<div class="notice">{grid_svg(ICONS["barrier"], dict(A='#f0b23b', k='#ece9ff'))}<div><p class="badge"><span>{tr(BM["badge"], L)}</span> {tr(BM["updated"], L)}</p>'
         f'<p>{tr(BM["notice"], L)}</p></div></div><p class="lead">{tr(BM["intro"], L)}</p>']
    # dataset e divisione unica
    tot = sum(int(x['n']) for x in BM['split'])
    seg = ''.join(f'<span class="s{i}" style="flex:{x["n"]}">{grid_svg(ICONS["lock"], dict(L='#ece9ff', A='#f0b23b', k='#15123a')) if i == 2 else ""}</span>' for i, x in enumerate(BM['split']))
    leg = ''.join(f'<li><i class="s{i}"></i><b>{tr(x["label"], L)}</b> {x["n"]}, {tr(x["note"], L)}</li>' for i, x in enumerate(BM['split']))
    o.append(f'<div class="dataset"><div><h3>{tr(BM["data_title"], L)}</h3><p class="src">{tr(BM["data_source"], L)}</p><p>{tr(BM["data_text"], L)}</p></div>'
             f'<div><h3>{tr(BM["split_title"], L)}</h3><div class="split" aria-hidden="true">{seg}</div><ul class="splitleg">{leg}</ul></div></div>')
    # la gara
    o.append(f'<div class="arena" aria-hidden="true" style="--h:{pct(hk)}"><div class="hud">'
             + ''.join(f'<span>{tr(h, L)}</span>' for h in BM['hud']) + '</div>'
             f'<div class="lanes"><div class="lane head"><div class="lname"><b>{tr(BM["chart_title"], L)}</b></div><div class="rail">'
             f'<div class="goal"><span class="glabel">{tr(BM["human_label"], L)}: {num(hk, L)}</span>{grid_svg(ICONS["flag"], dict(P='#c9b8ff', w='#ffffff', k='#15123a', K='#ffffff'))}'
             f'<span class="hum h1">{human("#2fb6c9", "#13262b")}</span><span class="hum h2">{human("#f0b23b", "#7a4a2a")}</span>'
             '<i class="star st1"></i><i class="star st2"></i><i class="star st3"></i></div></div>'
             f'<div class="off"><b>{tr(BM["offset_title"], L)}</b></div></div>')
    for i, m in enumerate(BM['models']):
        k, off = float(m['kappa']), float(m['offset'])
        frac = max(0.0, k) / vmax
        dur = 0.5 + frac * 3.4
        n = max(2, round(frac * 26))
        tags = []
        if m.get('effort'): tags.append(f'{tr(BM["effort_label"], L)} {E(m["effort"])}')
        if m.get('essays'): tags.append(f'{m["essays"]} {tr(BM["essays_label"], L)}')
        sign = 'neg' if off < 0 else 'pos'
        o.append(f'<div class="lane {E(m.get("size", "small"))}" style="--x:{pct(k)};--t:{dur:.2f}s;--n:{n};--i:{i}">'
                 f'<div class="lname"><b>{E(m["name"])}</b>' + (f'<small>{" · ".join(tags)}</small>' if tags else '') + '</div>'
                 f'<div class="rail"><span class="trail"></span><span class="runner">{robot(m)}</span>'
                 f'<span class="score">{num(k, L)}</span><span class="dmg {sign}">{num(off, L, True)}</span></div>'
                 f'<div class="off {sign}">{num(off, L, True)}</div></div>')
    o.append(f'</div><div class="ready"><span></span></div><div class="dialog"><p data-t="{E(tr(BM["banner"], L))}">{tr(BM["banner"], L)}</p><p class="sub" data-t="{E(tr(BM["banner_sub"], L))}">{tr(BM["banner_sub"], L)}</p><i class="caret"></i></div></div>')
    o.append(f'<div class="arenafoot"><ul class="legend"><li><i class="small"></i>{tr(BM["legend"]["small"], L)}</li><li><i class="large"></i>{tr(BM["legend"]["large"], L)}</li>'
             f'<li><i class="goalkey"></i>{tr(BM["humans_label"], L)}</li></ul>'
             f'<button class="btn replay" type="button" hidden>▶ {tr(BM["replay"], L)}</button></div>')
    # tabella per lettori di schermo
    o.append(f'<table class="sr"><caption>{tr(BM["chart_title"], L)}</caption><thead><tr><th scope="col"></th><th scope="col">Kappa</th>'
             f'<th scope="col">{tr(BM["offset_title"], L)}</th></tr></thead><tbody>'
             f'<tr><th scope="row">{tr(BM["human_label"], L)}</th><td>{num(hk, L)}</td><td></td></tr>'
             + ''.join(f'<tr><th scope="row">{E(m["name"])}</th><td>{num(float(m["kappa"]), L)}</td><td>{num(float(m["offset"]), L, True)}</td></tr>' for m in BM['models'])
             + '</tbody></table>')
    o.append(f'<p class="note">{tr(BM["method"], L)}</p><div class="findings"><div><h3>{tr(BM["findings_title"], L)}</h3><ul>'
             + ''.join(f'<li>{tr(f, L)}</li>' for f in BM['findings']) + f'</ul></div><div><h3>{tr(BM["next_title"], L)}</h3><p>{tr(BM["next"], L)}</p></div></div>'
             f'<p class="note">{tr(BM["note"], L)}</p></div></section>')
    o.append('<script>{' + ARENA_JS.replace('READY', json.dumps(tr(BM['ready'], L))).replace('GOTXT', json.dumps(tr(BM['go'], L))) + '}</script>')
    return ''.join(o)

ARENA_JS = r"""const A=document.querySelector('.arena'),R=document.querySelector('.replay');
if(A&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
const lanes=[...A.querySelectorAll('.lane:not(.head)')],ps=[...A.querySelectorAll('.dialog p')],T=A.querySelector('.ready span');let timers=[],played=false;
const later=(f,ms)=>timers.push(setTimeout(f,ms));
function play(){timers.forEach(clearTimeout);timers=[];R.hidden=true;
 A.classList.remove('fin','go','said');lanes.forEach(l=>l.classList.remove('run','done'));void A.offsetWidth;
 A.classList.add('armed','intro');T.textContent=READY;
 later(()=>{T.textContent=GOTXT;A.classList.add('go')},1100);
 later(()=>{A.classList.remove('intro','go');let left=lanes.length;
  lanes.forEach((l,i)=>later(()=>{l.classList.add('run');const t=parseFloat(getComputedStyle(l).getPropertyValue('--t'))*1000;
   later(()=>{l.classList.replace('run','done');if(--left===0)later(finish,700)},t+60)},i*140))},1800)}
function finish(){A.classList.add('fin');let d=0;ps.forEach(p=>{const f=p.dataset.t;p.textContent='';[...f].forEach((ch,j)=>later(()=>{p.textContent+=ch},d+j*32));d+=f.length*32+250});
 later(()=>{A.classList.add('said');R.hidden=false},d)}
A.classList.add('armed');
new IntersectionObserver((es,ob)=>{es.forEach(e=>{if(e.isIntersecting&&!played){played=true;play();ob.disconnect()}})},{threshold:.35}).observe(A);
R.addEventListener('click',play)}"""

# ---------- scrittura ----------
def write_site(site, out, preview):
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERE / 'assets', out / 'assets', dirs_exist_ok=True)
    for L in LANGS:
        c = Ctx(site, L, preview)
        page = profile_page(c) if site == 'profile' else lab_page(c)
        dest = out / ('' if L == 'en' else 'it') / 'index.html'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding='utf-8')
    (out / '.nojekyll').write_text('')
    crawler_files(site, out)

if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--site', choices=['profile', 'lab'])
    a.add_argument('--out', default='_site')
    a.add_argument('--preview', action='store_true')
    args = a.parse_args()
    out = Path(args.out)
    if out.exists(): shutil.rmtree(out)
    if args.preview:
        write_site('profile', out, True); write_site('lab', out / 'lab', True)
    else:
        write_site(args.site, out, False)
    print('ok', out)
