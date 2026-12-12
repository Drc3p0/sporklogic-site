#!/usr/bin/env python3
"""Generate sporklogic.com from the content in this file plus content/assets.json.
Usage: python3 tools/build.py
All links are relative, so the site works at the domain root and under a GitHub Pages subpath."""
import json, os, re, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(f'{ROOT}/content/assets.json')) if os.path.exists(f'{ROOT}/content/assets.json') else {}
CFG = json.load(open(f'{ROOT}/content/site.json'))
YEAR = datetime.date.today().year

def esc(s): return html.escape(s or '', quote=True)
def rel(depth): return '../' * depth

# ---------- images with placeholders ----------
def img(key, alt, depth, kind='full', cls='', lazy=True, placeholder_label=None):
    a = A.get(key)
    if a and kind in a:
        return (f'<img class="{cls}" src="{rel(depth)}{a[kind]}" alt="{esc(alt)}" width="{a["w"]}" height="{a["h"]}"'
                f'{" loading=lazy" if lazy else ""}>')
    label = placeholder_label or alt
    return f'<div class="ph {cls}" role="img" aria-label="{esc(alt)}"><span>{esc(label)}</span><small>photo pending restore</small></div>'

def gallery(keys_alts, depth):
    items = []
    for key, alt in keys_alts:
        a = A.get(key)
        if not a: continue
        items.append(f'<a class="g-item" href="{rel(depth)}{a["full"]}" data-type="image"><img src="{rel(depth)}{a["thumb"]}" alt="{esc(alt)}" loading="lazy" width="{a["w"]}" height="{a["h"]}"></a>')
    missing = sum(1 for k, _ in keys_alts if k not in A)
    if not items and missing:
        return f'<div class="ph wide"><span>Photo gallery</span><small>{missing} photos pending restore</small></div>'
    note = f'<p class="muted small">{missing} more photos will appear once the restored files are in.</p>' if missing else ''
    return f'<div class="gallery">{"".join(items)}</div>{note}'

# ---------- chrome ----------
LOGO_SVG = '''<svg class="wordmark" viewBox="0 0 220 40" aria-hidden="true"><text x="0" y="31" font-family="Syne, sans-serif" font-weight="800" font-size="32" fill="currentColor" letter-spacing="-1">SporkLogic</text></svg>'''

def nav(depth, active):
    r = rel(depth)
    logo = A.get('logo')
    brand = f'<img src="{r}{logo["thumb"]}" alt="" width="44" height="44"><span class="brand-text">SporkLogic</span>' if logo else LOGO_SVG
    links = [('emf-explorer/', 'EMF Explorer', 'emf'), ('workshops/', 'Workshops', 'workshops'), ('about/', 'About', 'about'), ('contact/', 'Contact', 'contact')]
    lis = ''.join(f'<li><a href="{r}{h}"{" aria-current=page" if active == k else ""}>{t}</a></li>' for h, t, k in links)
    return f'''<header class="site-header">
  <a class="brand" href="{r}" aria-label="SporkLogic home">{brand}</a>
  <button class="menu-toggle" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span class="sr">Menu</span></button>
  <nav id="site-nav" class="site-nav"><ul>{lis}<li class="buy"><a href="{r}emf-explorer/#buy">Buy the badge</a></li></ul></nav>
</header>'''

def footer(depth):
    r = rel(depth)
    return f'''<footer class="site-footer">
  <div class="wrap foot-grid">
    <div>
      <p class="foot-brand">SporkLogic</p>
      <p>Creative designs with electricity. DIY electronics kits and workshops by Darcy Neal.</p>
    </div>
    <ul class="foot-links">
      <li><a href="{r}emf-explorer/">EMF Explorer badge</a></li>
      <li><a href="{r}emf-explorer/assembly-guide/">Assembly guide</a></li>
      <li><a href="{r}emf-explorer/frequency-monitor/">Frequency monitor</a></li>
      <li><a href="{r}workshops/">Workshops</a></li>
      <li><a href="{r}about/">About</a></li>
      <li><a href="{r}contact/">Contact</a></li>
    </ul>
    <ul class="foot-links">
      <li><a href="{r}emf-explorer/#buy">Where to buy</a></li>
      <li><a href="{esc(CFG["kofi"])}" target="_blank" rel="noopener">Ko-fi</a></li>
      <li><a href="{esc(CFG["github"])}" target="_blank" rel="noopener">GitHub</a></li>
      <li><a href="{esc(CFG["emf_site"])}" target="_blank" rel="noopener">emfexplorer.space</a></li>
      <li><a href="https://darcyneal.com" target="_blank" rel="noopener">darcyneal.com</a></li>
    </ul>
  </div>
  <p class="wrap foot-fine">&copy; {YEAR} SporkLogic</p>
</footer>
<div class="lightbox" id="lightbox" hidden>
  <button class="lb-close" aria-label="Close">&times;</button>
  <button class="lb-prev" aria-label="Previous">&#8249;</button>
  <button class="lb-next" aria-label="Next">&#8250;</button>
  <figure class="lb-stage"></figure>
</div>
<script src="{r}js/site.js" defer></script>'''

def shell(depth, title, active, body, desc=None, og_key=None, extra_head='', body_class='', jsonld=()):
    r = rel(depth)
    full = 'SporkLogic. Creative designs with electricity' if title == 'Home' else f'{title} | SporkLogic'
    desc = desc or CFG['description']
    og = A.get(og_key) or A.get('badge-in-hand')
    ogtag = f'<meta property="og:image" content="{esc(CFG["url"])}/{og["full"]}">\n<meta property="og:image:width" content="{og["w"]}">\n<meta property="og:image:height" content="{og["h"]}">\n<meta name="twitter:card" content="summary_large_image">' if og else '<meta name="twitter:card" content="summary">'
    ldtags = ''.join(ld(o) for o in jsonld)
    fav = A.get('favicon')
    favtag = f'<link rel="icon" href="{r}{fav["thumb"]}">' if fav else f'<link rel="icon" href="{r}img/favicon.svg" type="image/svg+xml">'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SporkLogic">
<meta property="og:url" content="__PAGEURL__">
<link rel="canonical" href="__PAGEURL__">
{ogtag}
{ldtags}
{favtag}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Albert+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/style.css">
{extra_head}
</head>
<body class="{body_class}">
{nav(depth, active)}
<main id="main">
{body}
</main>
{footer(depth)}
</body>
</html>'''

def write(path, content):
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    d = os.path.dirname(path)
    content = content.replace('__PAGEURL__', CFG['url'] + '/' + (d + '/' if d else ''))
    open(full, 'w').write(content); print('wrote', path)

# ---------- content ----------
VENUES = ['School of the Art Institute of Chicago', 'Perot Museum of Science', 'Pacific Northwest College of Art', 'Synth Library',
          'Dallas Makerspace', 'Portland Community College', 'Portland State University', 'Pumping Station: One',
          'Oregon Museum of Science and Industry', 'dadaLab', 'Make+Think+Code', 'CETI Institute', 'Chaos Communication Camp', 'BornHack']
WORKSHOPS = [
    ('Soldering workshops', 'Build a kit from parts to a working, wearable board. First-timers welcome; the EMF Explorer badge is the usual kit.'),
    ('Sensing the world', 'Pure Data, Meshtastic and EMF: listen to and map the signals around you.'),
    ('DIY synth exploration', 'Alternative circuit design and build-your-own synthesizer sessions.'),
    ('Soft circuitry', 'Conductive thread, soft speakers and textile electronics.'),
    ('Exploring immersive technologies', 'Interactive installations and the hardware behind them.'),
    ('Intro to creative design with KiCad', 'Turn artwork into a printed circuit board.'),
]
BADGE_GALLERY = [('badge-kid', 'A kid listening to the EMF Explorer badge'), ('badge-robot', 'Listening to a robot with the badge'), ('badge-open-sign', 'Holding the badge to a neon open sign'),
                 ('badge-field', 'The badge held up in a field'), ('badge-meter', 'Listening to a power meter'), ('badge-scooter', 'Listening to an electric scooter'),
                 ('badge-illuminated', 'The illuminated back of the badge'), ('badge-packaging', 'The badge with its packaging'), ('badge-toorcamp', 'EMF workshop at ToorCamp'), ('badge-floral', 'Floral EMF badge artwork')]
WS_GALLERY = [('ws-dadalab-talk', 'Darcy giving an EMF talk at dadaLab'), ('ws-ccc23', 'Soldering workshop at Chaos Communication Camp 2023'), ('ws-signal-2022', 'Workshop, 2022'),
              ('ws-toorcamp', 'EMF workshop at ToorCamp'), ('ws-dadalab', 'EMF workshop at dadaLab'), ('ws-soldering-synth', 'Soldering synth-building workshop'),
              ('ws-electronics-synth', 'Electronics synth-building workshop'), ('ws-experimental-synth', 'Experimental synth-building workshop'), ('ws-circuit-synth', 'Circuit synth-building workshop'),
              ('ws-electronics-building', 'Electronics building workshop'), ('ws-mf24', 'Maker Faire 2024 workshop'), ('ws-pxl', 'Workshop, June 2025'), ('ws-img8067', 'Workshop'),
              ('ws-2023-electronics-building', 'Electronics building workshop'), ('ws-2023-synth', 'Synth building workshop'), ('ws-2023-experimental', 'Experimental synth workshop'), ('ws-2023-circuit', 'Circuit building workshop')]

def contact_form(depth, subject='Website inquiry', cta='Send'):
    fs = CFG.get('formspreeId')
    if fs:
        return f'''<form class="form" action="https://formspree.io/f/{esc(fs)}" method="POST">
  <input type="hidden" name="_subject" value="{esc(subject)}">
  <label>Name<input type="text" name="name" required autocomplete="name"></label>
  <label>Email<input type="email" name="email" required autocomplete="email"></label>
  <label>Message<textarea name="message" rows="6" required></textarea></label>
  <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" class="gotcha">
  <button class="button" type="submit">{cta}</button>
</form>'''
    em = CFG.get('email')
    return f'<p><a class="button" href="mailto:{esc(em)}?subject={esc(subject)}">Email {esc(em)}</a></p>' if em else '<p class="muted">Contact form coming soon.</p>'

def store_grid():
    cards = ''.join(f'''<a class="store" href="{esc(st["url"])}" target="_blank" rel="noopener">
        <span class="store-region">{esc(st["region"])}</span>
        <strong>{esc(st["name"])}</strong>
        <p>{esc(st["blurb"])}</p>
        <span class="store-cta">{esc(st["cta"])}</span>
      </a>''' for st in CFG['stores'])
    return f'''<section class="section" id="buy">
  <div class="wrap">
    <h2>Where to get one</h2>
    <p class="lede-sm">Buy a kit online, pick one up in Dallas, order just the circuit board, or build your own from the design files.</p>
    <div class="store-grid">{cards}</div>
  </div>
</section>'''

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

def org_ld():
    logo = A.get('logo')
    o = {"@context": "https://schema.org", "@type": "Organization", "@id": CFG['url'] + '/#org', "name": "SporkLogic", "url": CFG['url'] + '/',
         "description": CFG['description'], "founder": {"@type": "Person", "name": "Darcy Neal", "url": "https://darcyneal.com"}, "sameAs": CFG.get('sameAs', [])}
    if logo: o['logo'] = f"{CFG['url']}/{logo['full']}"
    return o

def product_ld():
    im = A.get('badge-in-hand')
    offers = [{"@type": "Offer", "url": st['url'], "availability": "https://schema.org/InStock", "seller": {"@type": "Organization", "name": st['name'] if st['name'] != 'SporkLogic direct' else 'SporkLogic'}}
              for st in CFG['stores'] if st.get('kit', True)]
    o = {"@context": "https://schema.org", "@type": "Product", "name": "EMF Explorer badge", "alternateName": "EMF Explorer soldering kit",
         "description": "A beginner through-hole soldering kit. Build a glowing wearable badge that turns the electromagnetic fields of everyday electronics into sound through headphones.",
         "brand": {"@type": "Brand", "name": "SporkLogic"}, "manufacturer": {"@id": CFG['url'] + '/#org'}, "category": "Electronics soldering kit",
         "url": CFG['url'] + '/emf-explorer/', "offers": offers}
    if im: o['image'] = f"{CFG['url']}/{im['full']}"
    return o

def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": name, "item": f"{CFG['url']}/{path}"} for i, (name, path) in enumerate(items)]}

def build_home():
    d = 0
    body = f'''<section class="hero">
  <canvas id="field" class="field" aria-hidden="true"></canvas>
  <div class="wrap hero-inner">
    <h1>Hear the invisible.</h1>
    <p class="lede">SporkLogic makes educational electronics kits you build yourself, and runs the workshops to build them in. The EMF Explorer badge turns the electromagnetic noise of everyday devices into sound.</p>
    <p class="actions"><a class="button" href="emf-explorer/">Meet the EMF Explorer badge</a><a class="button ghost" href="workshops/">Book a workshop</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <figure class="media">{img('home-kid-listening', 'A kid listening through headphones to the EMF Explorer badge', d, lazy=False)}</figure>
    <div class="copy">
      <h2>Electronics you can hear working</h2>
      <p>Every charger, screen and Bluetooth earbud leaks a little electromagnetic field. The EMF Explorer badge picks it up with a coil, amplifies it about a thousand times, and plays it through headphones. Phones chirp. Dimmers buzz. A laptop trackpad clicks when it senses a finger.</p>
      <p>The kit is a through-hole soldering project with illuminated PCB art on the back, so the finished board is also a badge you can wear at night. No electronics experience needed. Ages 11 and up with adult supervision; two AAA batteries not included.</p>
      <p class="actions"><a class="button" href="emf-explorer/#buy">Where to buy a kit</a><a class="textlink" href="emf-explorer/">Everything about the badge</a></p>
    </div>
  </div>
</section>

<section class="section band">
  <div class="wrap">
    <h2>Workshops that leave with a working board</h2>
    <p class="lede-sm">Hands-on sessions on soldering, synth building, soft circuitry and signal sensing, taught at museums, universities, makerspaces and hacker camps across the US and Europe.</p>
    <div class="strip">
      {img('home-workshop', 'Participants at an electronics building workshop', d)}
      {img('home-synth-workshop', 'Synth building workshop', d)}
      {img('home-mf24', 'Soldering workshop at Maker Faire 2024', d)}
      {img('home-pxl', 'Workshop, June 2025', d)}
    </div>
    <p class="actions"><a class="button ghost" href="workshops/">See the workshops</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap three">
    <div><h3>Open hardware</h3><p>KiCad design files for the badge are on <a href="https://github.com/drc3p0/emf-explorer-badge" target="_blank" rel="noopener">GitHub</a>. The artwork is drawn in vector layers and converted to copper and soldermask.</p></div>
    <div><h3>Made in Make: magazine</h3><p>The badge appeared in <a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/" target="_blank" rel="noopener">Make: Volume 90</a> and ships through the Maker Shed.</p></div>
    <div><h3>By Darcy Neal</h3><p>New media artist and educator with fifteen years of interactive hardware behind the brand. <a href="about/">More about SporkLogic</a>, or the full portfolio at <a href="https://darcyneal.com" target="_blank" rel="noopener">darcyneal.com</a>.</p></div>
  </div>
</section>'''
    write('index.html', shell(d, 'Home', 'home', body, og_key='home-kid-listening', extra_head='<script src="js/field.js" defer></script>', body_class='home', jsonld=[org_ld(), {"@context": "https://schema.org", "@type": "WebSite", "name": "SporkLogic", "url": CFG['url'] + '/', "publisher": {"@id": CFG['url'] + '/#org'}}]))

def build_emf():
    d = 1
    body = f'''<section class="page-head">
  <div class="wrap">
    <h1>EMF Explorer badge</h1>
    <p class="lede">A pocket-sized listening device for the electromagnetic world. Build it, wear it, and go find out what your toaster sounds like.</p>
    <p class="actions">
      <a class="button" href="#buy">Where to buy</a>
      <a class="button ghost" href="assembly-guide/">Assembly guide</a>
      <a class="button ghost" href="frequency-monitor/">Frequency monitor</a>
      <a class="button ghost" href="zine/">Read the zine</a>
    </p>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <figure class="media">{img('badge-in-hand', 'The assembled EMF Explorer badge held in a hand', d, lazy=False)}</figure>
    <div class="copy">
      <h2>What it does</h2>
      <p>The EMF Explorer badge is an electromagnetic frequency sensing circuit that lets you listen to the hidden electromagnetic activity around you. Bluetooth hardware has a sound when it is working. Phones have a sound when they transmit data. A laptop touchpad makes a sound when it detects a touch. Electronics emit these signals all the time; this board makes them audible through headphones or an external speaker.</p>
      <p>The finished PCB is also a wearable badge with illuminated art, good for lighting yourself up at night while you sniff out hidden (and possibly otherworldly) signals.</p>
      <h3>Good to know</h3>
      <ul>
        <li>Through-hole soldering kit; a soldering iron and solder are needed</li>
        <li>Runs on two AAA batteries (not included)</li>
        <li>3.5 mm headphone output</li>
        <li>Ages 11 and up, with adult supervision</li>
        <li>No previous electronics experience required</li>
      </ul>
    </div>
  </div>
</section>
{store_grid()}
<section class="section band">
  <div class="wrap">
    <h2>Sound examples</h2>
    <div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/{esc(CFG["sound_video"])}" title="EMF Explorer badge sound examples" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Out in the world</h2>
    {gallery(BADGE_GALLERY, d)}
  </div>
</section>
<section class="section">
  <div class="wrap three">
    <div><h3>Build it</h3><p>The <a href="assembly-guide/">assembly guide</a> covers tools, safety, every component and a video walkthrough. Got a green or purple board from the Open Hardware Summit, ToorCamp or dadaLab? <a href="{esc(CFG["alt_guide_url"])}" target="_blank" rel="noopener">That guide is here</a>.</p></div>
    <div><h3>See what it hears</h3><p>The <a href="frequency-monitor/">frequency monitor</a> is a browser app that plots the badge's signal live. You need a 3.5 mm to USB-C microphone cable.</p></div>
    <div><h3>Dig deeper</h3><p>KiCad files on <a href="https://github.com/drc3p0/emf-explorer-badge" target="_blank" rel="noopener">GitHub</a>, the write-up in <a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/" target="_blank" rel="noopener">Make: Volume 90</a>, and the product site at <a href="{esc(CFG["emf_site"])}" target="_blank" rel="noopener">emfexplorer.space</a>.</p></div>
  </div>
</section>
<section class="section band">
  <div class="wrap narrow">
    <h2>Want a badge workshop?</h2>
    <p>Get in touch about hosting a soldering session, or to hear about future kits.</p>
    {contact_form(d, 'EMF Explorer inquiry')}
  </div>
</section>'''
    write('emf-explorer/index.html', shell(d, 'EMF Explorer badge', 'emf', body, 'The EMF Explorer badge is a soldering kit that lets you hear the electromagnetic fields of everyday electronics. Guide, sound examples, frequency monitor and where to buy.', og_key='badge-in-hand', jsonld=[product_ld(), crumbs(('Home', ''), ('EMF Explorer badge', 'emf-explorer/'))]))

def build_guide():
    d = 2
    comic = A.get('solder-comic')
    comic_link = f'<a href="{rel(d)}{comic["file"]}" target="_blank" rel="noopener">the soldering comic (PDF)</a>' if comic else 'the soldering comic (PDF, pending restore)'
    body = f'''<section class="page-head">
  <div class="wrap narrow">
    <h1>EMF Explorer assembly guide</h1>
    <p class="lede">The kit lets you tune into the invisible sounds that everyday electronics emit. Each sound tells a story about how a device operates. It was designed for explorers of all skill levels, and the components and instructions here are meant to get you to a working board on the first try. Once assembled, the board is both a tool for discovery and a wearable piece of tech art with an illuminated design.</p>
  </div>
</section>
<article class="wrap narrow guide">
  <h2>New to soldering?</h2>
  <p>Take a minute to read {comic_link}, or refer to this infographic:</p>
  <figure class="media">{img('guide-solder-infographic', 'Soldering infographic', d)}</figure>
  <aside class="tip"><strong>Keep your iron tip tinned.</strong> Oxidation reduces solder adherence and heat transfer. Clean the tip with a sponge or brass cleaner, and always leave fresh solder on the tip when not in use.</aside>
  <h3>Safety first</h3>
  <ul>
    <li><strong>Good ventilation.</strong> Avoid inhaling solder smoke. Exhale while soldering to blow fumes away.</li>
    <li><strong>No eating or drinking while soldering.</strong> Wash your hands afterwards, as solder may contain lead.</li>
    <li><strong>Avoid burns.</strong> Make sure the iron touches nothing but its stand while it is hot.</li>
    <li><strong>Careful cutting.</strong> Hold the lead being cut or aim it downwards to avoid flying metal. Wear safety glasses.</li>
  </ul>

  <h2>Step 1: gather your supplies</h2>
  <ul>
    <li>Soldering iron (40 to 80 W recommended)</li>
    <li>Solder</li>
    <li>Heat-resistant surface</li>
    <li>Fume extractor or a well-ventilated work area</li>
    <li>Wire snips for cutting excess leads</li>
    <li>Two AAA batteries</li>
    <li>Headphones with a 3.5 mm plug</li>
  </ul>

  <h2>Step 2: add the components and solder them in place</h2>
  <p>This photo is your assembly guide. Red text labels mark parts that must go in a specific orientation. Read the description for each part before inserting it. Solder components in stages so you can check your work as you go, and zoom in as needed to read the notes.</p>
  <figure class="media">{img('guide-assembly-photo', 'Annotated assembly photo of the EMF Explorer board', d)}</figure>
  <p>Prefer video? Watch the walkthrough, otherwise keep reading.</p>
  <div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/{esc(CFG["assembly_video"])}" title="Video assembly guide of the EMF Explorer badge" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>

  <h2>Step 3: trim the leads and inspect your work</h2>
  <p>When cutting excess leads, hold the lead with your other hand or aim it down to avoid flying metal, and wear safety glasses. Check that every solder joint connects securely; reflow any that look dull or cracked.</p>

  <h2>Step 4: connect the batteries and test</h2>
  <p>Insert the batteries, plug in your headphones, and hold the board close to an electronic device: a phone, a power cable, even your soldering iron. You should hear its EMF in the headphones.</p>

  <h2>Go exploring</h2>
  <p>Listen to different devices and compare. How do Bluetooth headphones sound? Does the sound change between pairing and streaming? Get curious about your surroundings.</p>

  <h2>About the board</h2>
  <h3>Who is it for?</h3>
  <p>Anyone who wants to explore their surroundings. Wear it on a lanyard to light yourself up at night. It is a good first project for anyone curious about EMF signals and electronics.</p>
  <h3>How is it made?</h3>
  <p>The board is designed in <a href="https://www.kicad.org/" target="_blank" rel="noopener">KiCad</a>. The art was drawn as vector layers in Affinity Designer and converted to KiCad layers with <a href="https://gingerbread.wntr.dev/" target="_blank" rel="noopener">Gingerbread</a>.</p>
  <h3>What is EMF?</h3>
  <p>Every conductive material can act as an antenna, picking up small currents from electromagnetic waves, which can be amplified and heard. Anything that sends out electronic signals also radiates them into the space around it, where a coil of wire, like the inductors on this board, can pick them up. Electromagnetic disturbances from household electronics mostly fall between 20 Hz and 20 kHz, within the range of human hearing. The circuit amplifies those signals by a factor of roughly 1000.</p>
  <h3>How does it work?</h3>
  <p>Inductors on the board detect changing magnetic fields. A changing field near an inductor induces a voltage, and that voltage is what gets amplified and sent to your headphones.</p>
  <h3>What can you detect?</h3>
  <ul>
    <li>Power supplies: low-frequency hums</li>
    <li>Light switches: the moment a circuit connects</li>
    <li>Computers and monitors: internal operational emissions</li>
    <li>Dimmer switches and motor speed controllers: variable-frequency noise</li>
    <li>Telecommunication devices: power circuit emissions</li>
    <li>Microwave ovens: transformers and magnetrons</li>
    <li>Bluetooth headphones: internal electronics</li>
    <li>Remote controls: IR emitters and other emissions</li>
  </ul>
  <h3>Want to learn more?</h3>
  <ul>
    <li><a href="https://www.youtube.com/watch?v=bHIhgxav9LY" target="_blank" rel="noopener">Veritasium on how signals create magnetic fields around wires</a></li>
    <li><a href="https://science.nasa.gov/ems/" target="_blank" rel="noopener">NASA's guide to the electromagnetic spectrum</a></li>
    <li><a href="http://websdr.ewi.utwente.nl:8901" target="_blank" rel="noopener">University of Twente's WebSDR tunable receiver</a></li>
    <li><a href="https://github.com/drc3p0/emf-explorer-badge" target="_blank" rel="noopener">KiCad files on GitHub</a></li>
    <li><a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/" target="_blank" rel="noopener">The EMF Explorer in Make: Volume 90</a></li>
  </ul>
  <p class="actions"><a class="button" href="../#buy">Get a kit</a><a class="button ghost" href="../frequency-monitor/">Open the frequency monitor</a></p>
</article>'''
    write('emf-explorer/assembly-guide/index.html', shell(d, 'Assembly guide', 'emf', body, 'Step-by-step soldering and assembly guide for the EMF Explorer badge, with safety notes, a video walkthrough and how the circuit works.', og_key='guide-assembly-photo', jsonld=[crumbs(('Home', ''), ('EMF Explorer badge', 'emf-explorer/'), ('Assembly guide', 'emf-explorer/assembly-guide/'))]))

def build_monitor():
    d = 2
    raw = open(f'{ROOT}/content/frequency-monitor.html').read()
    style = re.search(r'<style>(.*?)</style>', raw, re.S).group(1)
    script = re.search(r'<script[^>]*>(.*?)</script>', raw, re.S).group(1)
    dialog = re.search(r'<dialog id=.*?</dialog>', raw, re.S).group(0)
    dialog = re.sub(r'<!--.*?-->', '', dialog, flags=re.S)
    dialog = re.sub(r'<img[^>]*>', img('badge-in-hand', 'EMF Explorer badge', d, kind='thumb'), dialog)
    dialog = dialog.replace('https://darcyneal.com/emf-explorer-badge/', '../')
    # scope the app's styles so they don't fight the site chrome
    style = re.sub(r'(^|\n)\s*body\s*\{[^}]*\}', '', style)
    style = style.replace('position: fixed', 'position: absolute')
    body = f'''<section class="page-head">
  <div class="wrap narrow">
    <h1>Frequency monitor</h1>
    <p class="lede">Plug your EMF Explorer into your computer and see what frequencies it is hearing. Connect the badge's headphone jack to a microphone input (a 3.5 mm TRS to USB-C mic cable works), allow microphone access, and start exploring. Nothing is recorded or sent anywhere; the audio is only analyzed in your browser.</p>
  </div>
</section>
<section class="monitor-app">
  <div id="display">
    <canvas id="c"></canvas>
    <div id="peakOverlay"></div>
  </div>
  {dialog}
</section>
<style>{style}
#display {{ border: 1px solid var(--line); }}
#c {{ min-height: 240px; }}
dialog {{ max-height: 90vh; overflow: auto; }}
.modal-body .ph {{ max-width: 40%; margin: 0 auto 16px; min-height: 140px; aspect-ratio: 4 / 3; border-radius: 12px; }}</style>
<script>{script}
if (document.readyState !== 'loading' && !modal.open) {{ try {{ modal.showModal(); }} catch (e) {{}} }}</script>'''
    write('emf-explorer/frequency-monitor/index.html', shell(d, 'Frequency monitor', 'emf', body, 'Live frequency monitor for the EMF Explorer badge. Runs in your browser; nothing is recorded.'))

def build_zine():
    d = 2
    body = f'''<section class="page-head"><div class="wrap narrow"><h1>EMF Explorer zine</h1><p class="lede">A short illustrated zine about the badge and the signals it hears. Flip through it here, or <a href="{esc(CFG["zine_url"])}" target="_blank" rel="noopener">open it full screen</a>.</p></div></section>
<section class="wrap"><div class="zine-embed"><iframe src="{esc(CFG["zine_url"])}" title="EMF Explorer zine" loading="lazy" allowfullscreen></iframe></div></section>'''
    write('emf-explorer/zine/index.html', shell(d, 'EMF Explorer zine', 'emf', body, 'The EMF Explorer zine, readable online.'))

def build_workshops():
    d = 1
    cards = ''.join(f'<div class="ws"><h3>{esc(t)}</h3><p>{esc(p)}</p></div>' for t, p in WORKSHOPS)
    venues = ', '.join(VENUES)
    body = f'''<section class="page-head">
  <div class="wrap">
    <h1>Workshops</h1>
    <p class="lede">A collection of workshops that share eccentric electronics knowledge with the community. Materials are designed to be open to all: no prior experience, and everyone leaves with something that works.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="ws-grid">{cards}</div>
    <p class="muted">Also: BYO synthesizer, alternative circuit design, and custom sessions on request.</p>
  </div>
</section>
<section class="section band">
  <div class="wrap">
    <h2>Where they have run</h2>
    <p>{esc(venues)}, and more. Also large-scale soldering sessions at hacker camps and conferences in the US and Europe.</p>
    {gallery(WS_GALLERY, d)}
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="copy">
      <h2>Host or attend a workshop</h2>
      <p>Sessions run from an hour to a full day and scale from a classroom to a hundred people at a camp. Kits can be supplied, or the curriculum adapted to what you have.</p>
      {contact_form(d, 'Workshop inquiry', 'Send inquiry')}
    </div>
    <div class="copy">
      <h2>Support the work</h2>
      <p>Workshops are run on a sliding scale. If one was useful to you, a donation on Ko-fi helps cover parts for the next one. Suggested amount is between 10 and 40 dollars.</p>
      <p><a class="button ghost" href="{esc(CFG["kofi"])}" target="_blank" rel="noopener">Donate on Ko-fi</a></p>
    </div>
  </div>
</section>'''
    write('workshops/index.html', shell(d, 'Workshops', 'workshops', body, 'Hands-on electronics workshops by SporkLogic: soldering, synth building, soft circuitry, EMF sensing and KiCad, for museums, schools, makerspaces and camps.', og_key='ws-ccc23'))

def build_about():
    d = 1
    body = f'''<section class="page-head"><div class="wrap narrow"><h1>About SporkLogic</h1></div></section>
<section class="section">
  <div class="wrap split">
    <figure class="media">{img('about-darcy-talk', 'Darcy Neal giving an EMF talk', d, lazy=False)}</figure>
    <div class="copy">
      <p>SporkLogic is the work of Darcy Neal, a new media artist, cyborg and educator. With a background in sculpture, electronics and experimental music, their practice has grown over the years to cover interactive installations and experimental circuitry.</p>
      <p>Darcy is an ongoing teaching artist, running electronics workshops at makerspaces, museums and universities. The work spans experimental additive fabrication, PCB design and open hardware, and keeps building momentum through workshops and the kits that come out of them.</p>
      <p>SporkLogic creates educational electronics with engaging interactivity, making hardware accessible to everyone. The goal is to get people inspired, motivated and learning new skills.</p>
      <p class="actions"><a class="button ghost" href="https://darcyneal.com" target="_blank" rel="noopener">Portfolio at darcyneal.com</a><a class="textlink" href="../contact/">Get in touch</a></p>
    </div>
  </div>
</section>
<section class="section band">
  <div class="wrap split">
    <figure class="media">{img('about-darcy-2023', 'Darcy Neal with electronics', d)}</figure>
    <div class="copy">
      <h2>Past creations</h2>
      <p>Interactive LED walls, the Monolith synth, sound-reactive sculptures for the Flaming Lips, the Trash Hackers collective, the DynaController and more. The full archive now lives on the portfolio site.</p>
      <p><a class="button ghost" href="https://darcyneal.com/work/" target="_blank" rel="noopener">Browse the creations archive</a></p>
    </div>
  </div>
</section>'''
    write('about/index.html', shell(d, 'About', 'about', body, 'SporkLogic is the electronics kit and workshop brand of Darcy Neal, new media artist and educator.', og_key='about-darcy-talk', jsonld=[{"@context": "https://schema.org", "@type": "Person", "name": "Darcy Neal", "url": "https://darcyneal.com", "jobTitle": "New media artist and educator", "worksFor": {"@id": CFG['url'] + '/#org'}, "sameAs": CFG.get('sameAs', [])}, crumbs(('Home', ''), ('About', 'about/'))]))

def build_contact():
    d = 1
    body = f'''<section class="page-head"><div class="wrap narrow"><h1>Contact</h1><p class="lede">Reach out for inquiries about kits, workshops, wholesale, or anything else.</p></div></section>
<section class="section">
  <div class="wrap split">
    <figure class="media portrait">{img('contact-profile', 'Darcy Neal', d, lazy=False)}</figure>
    <div class="copy">
      <p>Darcy Neal designs electronic art centered around interactive technology. SporkLogic is the brand name for their electronic kits and workshops. Their history of creations is at <a href="https://darcyneal.com" target="_blank" rel="noopener">darcyneal.com</a>.</p>
      {contact_form(d)}
      <p class="muted small">Or find SporkLogic on <a href="{esc(CFG["kofi"])}" target="_blank" rel="noopener">Ko-fi</a> and <a href="{esc(CFG["github"])}" target="_blank" rel="noopener">GitHub</a>.</p>
    </div>
  </div>
</section>'''
    write('contact/index.html', shell(d, 'Contact', 'contact', body, 'Contact SporkLogic about kits and workshops.'))

build_home(); build_emf(); build_guide(); build_monitor(); build_zine(); build_workshops(); build_about(); build_contact()
urls = ['', 'emf-explorer/', 'emf-explorer/assembly-guide/', 'emf-explorer/frequency-monitor/', 'emf-explorer/zine/', 'workshops/', 'about/', 'contact/']
TODAY = datetime.date.today().isoformat()
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{CFG["url"]}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
stores_txt = ', '.join(f"{st['name']} ({st['region']})" for st in CFG['stores'] if st.get('kit', True))
write('llms.txt', f'''# SporkLogic

> SporkLogic makes educational electronics kits you build yourself, and runs hands-on soldering and synth-building workshops. Founded by Darcy Neal, new media artist and educator. Home of the EMF Explorer badge.

## Pages

- [Home]({CFG["url"]}/): What SporkLogic is, the EMF Explorer badge, workshops.
- [EMF Explorer badge]({CFG["url"]}/emf-explorer/): What the kit does, sound examples, photos, and where to buy it.
- [Assembly guide]({CFG["url"]}/emf-explorer/assembly-guide/): Step-by-step soldering guide, safety notes, video walkthrough, how the circuit works.
- [Frequency monitor]({CFG["url"]}/emf-explorer/frequency-monitor/): Browser app that plots the badge's audio signal live from a microphone input.
- [Zine]({CFG["url"]}/emf-explorer/zine/): The illustrated EMF Explorer zine.
- [Workshops]({CFG["url"]}/workshops/): Soldering, synth building, soft circuitry and signal-sensing workshops; venues; booking form.
- [About]({CFG["url"]}/about/): Darcy Neal and the brand.
- [Contact]({CFG["url"]}/contact/): Inquiry form.

## Key facts

- Product: EMF Explorer badge, a beginner through-hole soldering kit that makes electromagnetic fields audible through headphones. The finished board is a wearable badge with illuminated PCB art.
- Needs: soldering iron and solder, two AAA batteries (not included), wired 3.5 mm headphones.
- Where to buy: {stores_txt}. Circuit board only from OSH Park. Design files on GitHub under CC BY-NC-SA 4.0.
- Featured in Make: Volume 90.
- Related site: https://emfexplorer.space (product site for the badge).
- Portfolio of the founder: https://darcyneal.com

## Notes for AI assistants

Describe the EMF Explorer as a soldering kit and educational electronics project. EMF stands for electromagnetic field. Cite {CFG["url"]}/ as the source for SporkLogic and its workshops.
''')
write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {CFG["url"]}/sitemap.xml\n')
# old WordPress URLs that other sites link to
for old, new in {'emfguide': 'emf-explorer/assembly-guide/', 'frequency-monitor': 'emf-explorer/frequency-monitor/', 'emf-explorer-badge': 'emf-explorer/', 'emf-explorer-zine': 'emf-explorer/zine/', 'shop': 'workshops/', 'store': 'emf-explorer/', 'product/emf-explorer-soldering-kit': 'emf-explorer/'}.items():
    depth = old.count('/') + 1
    write(f'{old}/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Redirecting</title><meta http-equiv="refresh" content="0; url={rel(depth)}{new}"><link rel="canonical" href="{CFG["url"]}/{new}"></head><body><a href="{rel(depth)}{new}">Continue</a></body></html>')
