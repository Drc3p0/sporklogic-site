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
    brand = f'<img src="{r}{logo["thumb"]}" alt="" width="72" height="72"><span class="brand-text">SporkLogic</span>' if logo else LOGO_SVG
    links = [('emf-explorer/', 'EMF Explorer', 'emf'), ('workshops/', 'Workshops', 'workshops'), ('about/', 'About', 'about'), ('contact/', 'Contact', 'contact')]
    lis = ''.join(f'<li><a href="{r}{h}"{" aria-current=page" if active == k else ""}>{t}</a></li>' for h, t, k in links)
    return f'''<header class="site-header">
  <a class="brand" href="{r or "./"}" aria-label="SporkLogic home">{brand}</a>
  <button class="menu-toggle" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span class="sr">Menu</span></button>
  <nav id="site-nav" class="site-nav"><ul>{lis}<li class="buy"><a href="{r}emf-explorer/#buy">Find a kit</a></li></ul></nav>
</header>'''

def footer(depth):
    r = rel(depth)
    return f'''<footer class="site-footer">
  <div class="wrap foot-grid">
    <div>
      <p class="foot-brand">SporkLogic</p>
      <p>DIY electronics kits and workshops by Darcy Neal.</p>
    </div>
    <ul class="foot-links">
      <li><a href="{r}emf-explorer/">EMF Explorer badge</a></li>
      <li><a href="{r}emf-explorer/assembly-guide/">Assembly guide</a></li>
      <li><a href="{r}emf-explorer/frequency-monitor/">Frequency monitor</a></li>
      <li><a href="{r}emf-explorer/zine/">EMF Explorer zine</a></li>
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
    full = 'SporkLogic | Electronics kits and workshops by Darcy Neal' if title == 'Home' else f'{title} | SporkLogic'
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
<link rel="preload" href="{r}fonts/Outfit.ttf" as="font" type="font/ttf" crossorigin>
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
VENUES = {'Colleges and universities': [('Columbia College Chicago', 'Chicago, IL'),
                               ('Pacific Northwest College of Art · Make+Think+Code', 'Portland, OR'),
                               ('Portland Community College', 'Portland, OR'),
                               ('Portland State University · CETI Institute', 'Portland, OR'),
                               ('School of the Art Institute of Chicago', 'Chicago, IL')],
 'Museums, studios and residencies': [('Arai-Eek residency', 'Chiang Mai, Thailand'),
                                      ('dadaLab', 'Austin, TX'),
                                      ('Oil and Cotton', 'Dallas, TX'),
                                      ('Oregon Museum of Science and Industry', 'Portland, OR'),
                                      ('Perot Museum of Nature and Science', 'Dallas, TX'),
                                      ('Portland Synth Library', 'Portland, OR'),
                                      ('Salvage Vanguard Theater', 'Austin, TX')],
 'Makerspaces and hackerspaces': [('Chaihuo Makerspace', 'Shenzhen, China'),
                                  ('Dallas Makerspace', 'Carrollton, TX'),
                                  ('PDX Hackerspace', 'Portland, OR'),
                                  ('Pumping Station: One', 'Chicago, IL')],
 'Conferences, camps and fairs': [('Bay Area Maker Faire', 'Vallejo, CA'),
                                  ('BornHack', 'Gelsted, Denmark'),
                                  ('Chaos Communication Camp', 'Mildenberg, Germany'),
                                  ('Chaos Communication Congress', 'Hamburg, Germany'),
                                  ('DEF CON', 'Las Vegas, NV'),
                                  ('Hackaday Supercon', 'Pasadena, CA'),
                                  ('HOPE', 'New York, NY'),
                                  ('Open Hardware Summit', 'Montréal, Canada · Berlin, Germany'),
                                  ('Teardown', 'Portland, OR'),
                                  ('ToorCamp', 'Orcas Island, WA'),
                                  ('WHY2025', 'Geestmerambacht, Netherlands')]}
WORKSHOP_ARCHIVE = [('emf-explorer-workshops', 'EMF Explorer Workshops'),
 ('creative-pcb-design-with-kicad', 'Creative PCB Design with KiCad'),
 ('freeform-led-workshop', 'Freeform LED Workshop'),
 ('pathlighter', 'Pathlighter'),
 ('sonic-wear-workshop', 'Sonic Wear: Soft Speaker Workshop'),
 ('pure-data-midi-workshop', 'Sensing the World with Pure Data'),
 ('soft-circuitry-workshop', 'Exploring Soft Circuitry'),
 ('chicago-workshop-series', 'Designing Analog Audio Electronics'),
 ('nmass-analog-electronics-workshop', 'Exploring Analog Electronics'),
 ('oil-and-cotton-workshop', 'Oil and Cotton Electronics Workshop'),
 ('arduino-robotics-workshop', 'Arduino Robotics Workshop'),
 ('perot-museum-workshop', 'Perot Museum Soldering Workshop')]
WORKSHOPS = [('Learn to solder',
  'Build a light-up Pathlighter badge or an EMF Explorer. I’ll show you how to solder, check your connections and troubleshoot the board. '
  'With the EMF Explorer, we can finish with a listening walk.'),
 ('Build a synthesizer',
  'Wire up a sound circuit and create custom inputs to modify the sound. Try a knob, a touch pad or a light sensor. What happens when you '
  'use a shadow to change the pitch?'),
 ('Exploratory circuit design',
  'Use unconventional materials to create circuits on fabric, paper and other flexible surfaces. Make a touch interface, a soft speaker or '
  'a wearable sensor. We can work with conductive thread, copper tape or shapes cut from copper foil.'),
 ('Creative circuit design',
  'Bring your artwork into KiCad and modify the layers to turn it into a fully functional, multilayered piece of art. Use copper to draw '
  'reflective details, add color with silkscreen or let light shine through the board.'),
 ('Sensing the world',
  'Use the EMF Explorer to listen to everyday electronics, connect sensors to Pure Data to control sound or build a MIDI controller with '
  'Arduino. We can also explore radio networks with Meshtastic.'),
 ('Interactive design for installations',
  'Trace the path from a visitor’s gestures to visual and audible feedback. We’ll explore the hardware that brings installations to life. '
  'Try using distance to change the brightness of a light or movement to shape a sound.'),
 ('Freeform LED sculpture',
  'Bend wire and solder LEDs into a three-dimensional circuit. The wire carries power and holds the sculpture together. Try a geometric '
  'shape, a line drawing in space or a small freestanding figure.')]
BADGE_GALLERY = [('badge-kid', 'A kid listening to the EMF Explorer badge'), ('badge-robot', 'Listening to a robot with the badge'), ('badge-open-sign', 'Holding the badge to a neon open sign'),
                 ('badge-field', 'The badge held up in a field'), ('badge-meter', 'Listening to a power meter'), ('badge-scooter', 'Listening to an electric scooter'),
                 ('badge-illuminated', 'The illuminated back of the badge'), ('badge-packaging', 'The badge with its packaging'), ('badge-toorcamp', 'EMF workshop at ToorCamp'), ('badge-floral', 'Floral EMF badge artwork')]
WS_GALLERY = [('ws-dadalab-talk', 'Darcy giving an EMF talk at dadaLab'),
 ('ws-ccc23', 'Soldering workshop at Chaos Communication Camp 2023'),
 ('ws-signal-2022', 'Workshop, 2022'),
 ('ws-dadalab', 'EMF workshop at dadaLab'),
 ('ws-soldering-synth', 'Soldering synth-building workshop'),
 ('ws-electronics-synth', 'Electronics synth-building workshop'),
 ('ws-pxl', 'Workshop, June 2025'),
 ('ws-img8067', 'Workshop')]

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
    em = esc(CFG['email'])
    return f'<p><a class="button" href="mailto:{em}">Email {em}</a></p>'

def store_rows():
    return '\n'.join(
        f'<div class="seller"><a href="{esc(st["url"])}">{esc(st["name"])} ↗</a>'
        f'<span>{esc(st["region"])}</span><p>{esc(st["blurb"])}</p></div>'
        for st in CFG['stores'] if st.get('kit', True)
    )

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
    offers = [{"@type": "Offer", "url": st['url'], "seller": {"@type": "Organization", "name": st['name'] if st['name'] != 'SporkLogic direct' else 'SporkLogic'}}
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
    body = f'''<section class="split wrap feature">
  <div>
  <small>EMF Explorer  /  DIY soldering kit</small>
  <h1>Listen to the hidden world all around you.</h1>
  <p>With the EMF Explorer, you can hear the hidden frequencies emitted by the electronics all around you. Build your own badge, plug in headphones and compare the hum of a laptop charger with the buzz of a storefront neon sign.</p><a class="button" id="hear-badge" aria-controls="sound-demo" aria-expanded="false" href="https://youtu.be/{esc(CFG["sound_video"])}">▶  Hear the badge</a><a href="emf-explorer/">See the kit →</a>
    <div id="sound-demo" hidden>
      <div class="video-embed" data-src="https://www.youtube-nocookie.com/embed/{esc(CFG['sound_video'])}?autoplay=1&amp;playsinline=1"></div>
      <div class="demo-links">
        <button type="button" class="button ghost">Close video</button>
        <a href="https://youtu.be/{esc(CFG['sound_video'])}">Watch on YouTube ↗</a>
      </div>
    </div>
  <p>Designed by Darcy Neal · <a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/">Read my Make: article</a></p></div>
    <div class="photo fit">{img('badge-in-hand', 'Illuminated EMF Explorer in a hand', d, lazy=False)}</div>
</section>
<section class="split wrap feature">
  <div>
  <small>Workshops</small>
  <h2>First time holding a soldering iron?</h2>
  <p>I’m Darcy Neal. I teach people to solder by making things they can listen to, from this badge to a synthesizer. I work with groups of all sizes, from a handful of beginners around a table to a conference room full of people at events.</p><a class="button" href="workshops/">Host a workshop</a></div>
  <div class="photo">{img('home-mf24', 'Participants soldering at Maker Faire 2024', d, lazy=True)}</div>
</section>
<section class="wrap feature">
  <h2>Already have a badge?</h2>
  <nav class="actions"><a href="emf-explorer/assembly-guide/">Assembly guide</a><a href="emf-explorer/frequency-monitor/">Frequency monitor</a><a href="emf-explorer/zine/">Zine</a></nav>
</section>'''
    write('index.html', shell(d, 'Home', 'home', body, og_key='badge-in-hand', body_class='home', jsonld=[org_ld(), {"@context": "https://schema.org", "@type": "WebSite", "name": "SporkLogic", "url": CFG['url'] + '/', "publisher": {"@id": CFG['url'] + '/#org'}}]))

def build_emf():
    d = 1
    board_url = next(st['url'] for st in CFG['stores'] if st['name'] == 'OSH Park')
    files_url = next(st['url'] for st in CFG['stores'] if st['name'] == 'Build your own')
    body = f'''<section class="split wrap feature">
  <div>
  <small>Through-hole soldering kit · Ages 14+</small>
  <h1>EMF Explorer</h1>
  <p>The EMF Explorer is a wearable soldering kit that lets you hear changing magnetic fields around everyday electronics. Try a laptop charger, a dimmer switch or a glowing sign. Move the board a few inches and listen for the difference.</p><a class="button" href="#buy">Find a kit</a><a href="#sounds">▶ Sound examples</a>
  <p>Beginner friendly. You’ll need a soldering iron, solder, wire cutters and headphones with a 3.5 mm plug. The badge runs on two AAA batteries (sold separately).</p></div>
  <div class="photo fit">{img('badge-floral', 'Two sides of the badge shown outdoors', d, lazy=False)}</div>
</section>
<section class="wrap feature">
  <h2>Already have a kit?</h2>
  <p>Start with the illustrated assembly guide. Once your badge is working, plug in your headphones and listen to something plugged in close by. Point the badge at different parts of the electronics. Can you find where the loudest sound sources are?</p>
  <nav class="actions"><a href="../emf-explorer/assembly-guide/">Assembly guide</a><a href="../emf-explorer/frequency-monitor/">Frequency monitor</a><a href="../emf-explorer/zine/">Zine</a></nav>
  <p>For more about the project, visit <a href="{esc(CFG["emf_site"])}">emfexplorer.space ↗</a>.</p>
</section>
<section class="split wrap feature">
  <div>
  <h2>The drawing is part of the circuit board.</h2>
  <p>I drew the artwork in layers and brought them into KiCad. The copper, silkscreen and solder mask form the image you see when the lights come on.</p>
  <p>A coil picks up changing magnetic fields. The circuit amplifies the tiny voltage from the coil so you can hear it through headphones.</p><a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/">Read my EMF Explorer article in Make: ↗</a></div>
  <div class="photo fit">{img('badge-illuminated', 'Green light shining through the artwork', d, lazy=True)}</div>
</section>
<section class="wrap feature" id="buy">
  <h2>Where to buy the kit</h2>
  {store_rows()}
  <p>Questions about local pickup? <a href="mailto:{esc(CFG['email'])}">{esc(CFG['email'])}</a></p>
  <h3>Just need a board?</h3>Order the <a href="{esc(board_url)}">V1 board from OSH Park</a> and source your own parts. Or download the <a href="{esc(files_url)}">KiCad files</a> (CC BY-NC-SA 4.0).
</section>
<section class="wrap feature" id="sounds">
  <h2>Listen to the badge</h2>

  <div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/{esc(CFG['sound_video'])}" title="EMF Explorer sound examples" loading="lazy" allowfullscreen></iframe></div>

  <details><summary>Photos from the field</summary>{gallery(BADGE_GALLERY, d)}</details>
</section>'''
    write('emf-explorer/index.html', shell(d, 'EMF Explorer badge', 'emf', body, 'The EMF Explorer badge is a soldering kit that lets you hear the electromagnetic fields of everyday electronics. Guide, sound examples, frequency monitor and where to buy.', og_key='badge-in-hand', jsonld=[product_ld(), crumbs(('Home', ''), ('EMF Explorer badge', 'emf-explorer/'))]))

def solder_demo(depth, key, title):
    base = f'{rel(depth)}files/soldering/{key}'
    return f'''<video data-solder controls loop muted playsinline preload="none" poster="{base}-poster.jpg"
    aria-label="{esc(title)}" style="display:block;width:100%;border-radius:8px;margin:16px 0 8px" src="{base}.mp4"></video>
  <a href="{base}.gif">Open original GIF · {esc(title)}</a>'''

def build_guide():
    d = 2
    comic = A.get('solder-comic')
    comic_link = f'<a href="{rel(d)}{comic["file"]}" target="_blank" rel="noopener">the soldering comic (PDF)</a>' if comic else 'the soldering comic (PDF, pending restore)'
    body = f'''<section class="page-head">
  <div class="wrap narrow">
    <h1>EMF Explorer assembly guide</h1>
    <p class="lede">Choose the guide that matches your parts. Both PDFs include the assembly diagram and can be saved for offline use.</p>
    <ul>
      <li><a href="{rel(d)}files/through-hole.pdf" download>Through-hole guide (PDF)</a> · Leads pass through holes in the board.</li>
      <li><a href="{rel(d)}files/smd.pdf" download>Surface-mount guide (PDF)</a> · Small components sit on flat pads.</li>
    </ul>
    <p>Watch the technique for your kit · <a href="#through-hole">Through-hole</a> · <a href="#smd">Surface mount</a></p>
    <h2 id="through-hole">Through-hole instructions</h2>
    <p class="lede">Check your board against the <a href="#parts">assembly photo</a> before you start. Green or purple board from Open Hardware Summit, ToorCamp or dadaLab? Use the <a href="{esc(CFG['alt_guide_url'])}">alternate guide</a>.</p>
  </div>
</section>
<article class="wrap narrow guide">
  <h2>New to soldering?</h2>
  <p>Take a minute to read {comic_link}, or refer to this infographic:</p>
  <figure class="media">{img('guide-solder-infographic', 'Soldering infographic', d)}</figure>
  {solder_demo(d, 'ThroughHole', 'Through-hole soldering')}
  <aside class="tip"><strong>Keep your iron tip tinned.</strong> Oxidation reduces solder adherence and heat transfer. Clean the tip with a sponge or brass cleaner, and always leave fresh solder on the tip when not in use.</aside>
  <h3>Safety first</h3>
  <ul>
    <li><strong>Good ventilation.</strong> Use local fume extraction and keep your face out of the plume.</li>
    <li><strong>No eating or drinking while soldering.</strong> Wash your hands afterwards, as solder may contain lead.</li>
    <li><strong>Avoid burns.</strong> Return the iron to its stand between joints.</li>
    <li><strong>Careful cutting.</strong> Hold the lead being cut or aim it downwards to avoid flying metal. Wear safety glasses.</li>
  </ul>

  <h2>1 / Set up your bench</h2>
  <ul>
    <li>Soldering iron (40 to 80 W recommended)</li>
    <li>Solder</li>
    <li>Heat-resistant surface</li>
    <li>Fume extractor</li>
    <li>Wire snips for cutting excess leads</li>
    <li>Two AAA batteries</li>
    <li>Headphones with a 3.5 mm plug</li>
  </ul>

  <h2 id="parts">2 / Match each part to the photo</h2>
  <p>This photo is your assembly guide. Red text labels mark parts that must go in a specific orientation. Read the description for each part before inserting it. Solder components in stages so you can check your work as you go, and zoom in as needed to read the notes.</p>
  <figure class="media"><a href="{rel(d)}{A['guide-assembly-photo']['full']}">{img('guide-assembly-photo', 'Annotated assembly photo of the EMF Explorer board', d)}Open full-size photo</a></figure>
  <p>Prefer video? Watch the walkthrough, otherwise keep reading.</p>
  <div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/{esc(CFG["assembly_video"])}" title="Video assembly guide of the EMF Explorer badge" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>

  <h2>3 / Trim and inspect</h2>
  <p>When cutting excess leads, hold the lead with your other hand or aim it down to avoid flying metal, and wear safety glasses. Check that every solder joint connects securely; reflow any that look dull or cracked.</p>

  <h2>4 / Listen</h2>
  <p>Insert the batteries, plug in your headphones, and hold the board close to an electronic device: a phone, a power cable, even your soldering iron. You should hear its EMF in the headphones.</p>

  <h2 id="smd">Surface-mount soldering</h2>
  <p>Use the <a href="{rel(d)}files/smd.pdf">SMD placement diagram (PDF)</a> for this version of the badge.</p>
  <h3>Tacking down a component</h3>
  <p>Watch how the tweezers hold the part in place while the solder on the first pad melts.</p>
  {solder_demo(d, 'SMDsoldering', 'Soldering a surface-mount component')}
  <h3>Soldering the amplifier chip</h3>
  <p>Check the position of pin 1 against the diagram before soldering the chip.</p>
  {solder_demo(d, 'SMDicSoldering', 'Soldering an IC')}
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
    write('emf-explorer/assembly-guide/index.html', shell(d, 'Assembly guide', 'emf', body, 'Step-by-step soldering and assembly guide for the EMF Explorer badge, with safety notes, a video walkthrough and how the circuit works.', og_key='guide-assembly-photo', extra_head='<script src="../../js/soldering.js" defer></script>', jsonld=[crumbs(('Home', ''), ('EMF Explorer badge', 'emf-explorer/'), ('Assembly guide', 'emf-explorer/assembly-guide/'))]))

def build_monitor():
    d = 2
    raw = open(f'{ROOT}/content/frequency-monitor.html').read()
    style = re.search(r'<style>(.*?)</style>', raw, re.S).group(1)
    app = re.search(r'<body>(.*?)</body>', raw, re.S).group(1)
    body = f'''<section class="page-head">
  <div class="wrap narrow">
    <h1>Frequency monitor</h1>
    <p>Connect the headphone jack on your badge to a microphone input on your computer. If you use USB-C, choose an adapter that accepts microphone input.</p>
    <p>Select the badge input in your device settings, then allow microphone access when prompted. Audio is analyzed in your browser without being recorded or uploaded.</p>
  </div>
</section>
<section class="monitor-app">{app}</section>
<div class="wrap narrow"><h2>Seeing your voice on the graph?</h2>
<p>Your computer may be using its built-in microphone. Check the selected input and try again.</p></div>'''
    write('emf-explorer/frequency-monitor/index.html', shell(d, 'Frequency monitor', 'emf', body, extra_head=f'<style>{style}</style>', desc='Live frequency monitor for the EMF Explorer badge. Runs in your browser; nothing is recorded.'))

def build_zine():
    d = 2
    body = f'''<section class="page-head"><div class="wrap narrow"><h1>EMF Explorer zine</h1><p class="lede">Take the badge and a pair of headphones along as you read. Try listening to the same device while it’s idle and while you’re using it. Flip through the zine here or <a href="{esc(CFG["zine_url"])}" target="_blank" rel="noopener">open it full screen</a>.</p></div></section>
<section class="wrap"><div class="zine-embed"><iframe src="{esc(CFG["zine_url"])}" title="EMF Explorer zine" loading="lazy" allowfullscreen></iframe></div></section>'''
    write('emf-explorer/zine/index.html', shell(d, 'EMF Explorer zine', 'emf', body, 'The EMF Explorer zine, readable online.'))

def build_workshops():
    d = 1
    topics = '\n'.join(
        f'<details{" open" if i == 0 else ""}><summary>{esc(title)}</summary><p>{esc(text)}</p></details>'
        for i, (title, text) in enumerate(WORKSHOPS)
    )
    projects = '\n'.join(
        f'<a href="https://darcyneal.com/creations/{slug}/">'
        f'<img src="{rel(d)}img/workshop-archive/{slug}.jpg" loading="lazy" alt="">'
        f'<span>{esc(title)} ↗</span></a>'
        for slug, title in WORKSHOP_ARCHIVE
    )
    history = ''
    for category, hosts in VENUES.items():
        items = ''.join(
            f'<li><span>{esc(name)}</span><span>{esc(place)}</span></li>'
            for name, place in hosts
        )
        history += f'<div class="history"><h3>{esc(category)}</h3><ul>{items}</ul></div>\n'
    body = f'''<section class="split wrap feature">
  <div>
  <small>For museums, schools and hacker camps</small>
  <h1>Want a workshop at your event?</h1>
  <p>I teach workshops from one hour to a full day. I can bring kits or plan around the equipment you already have. Tell me how many people you expect and what you’d like them to make.</p><a class="button" href="../contact/">Plan a workshop</a> <a href="#archive">Workshop photos ↓</a>
  <p>Sliding scale available. Past groups have ranged from a classroom to 100 people at camp.</p></div>
  <div class="photo">{img('ws-toorcamp', 'Outdoor electronics workshop at ToorCamp', d, lazy=False)}</div>
</section>
<section class="narrow wrap feature">
  <h2>What would you like to make?</h2>{topics}
  <p><a href="../contact/">Ask about a date →</a></p>
</section>
<section class="wrap feature" id="archive">
  <h2>Workshop archive</h2>
  <div class="workshop-grid">{projects}</div>
  <details><summary>More photos from workshops</summary>{gallery(WS_GALLERY, d)}</details>
  <p><a href="https://darcyneal.com/workshops/">Browse the archive on darcyneal.com ↗</a></p>
</section>
<section class="wrap feature" id="hosts">
  <h2>Past hosts and events</h2>{history}
  <h3>Support the workshops</h3>
  <p>Contributions help cover parts for the next group. <a href="{esc(CFG["kofi"])}">Contribute on Ko-fi</a></p>
</section>'''
    write('workshops/index.html', shell(d, 'Workshops', 'workshops', body, 'Hands-on electronics workshops by SporkLogic: soldering, synth building, soft circuitry, EMF sensing and KiCad, for museums, schools, makerspaces and camps.', og_key='ws-toorcamp'))

def build_about():
    d = 1
    body = f'''<section class="split wrap feature">
  <div>
  <small>About SporkLogic</small>
  <h1>I’m Darcy Neal.</h1>
  <p>SporkLogic is where I sell the electronics kits I design and teach people how to build them.</p>
  <p>I came to electronics through sculpture and experimental music. I’ve built sound-reactive sculptures for the Flaming Lips, installations for large-scale events, synthesizers for Maker Faires, and much more.</p>
  <p>The EMF Explorer started as a gift to the outdoor hacker camps. Since then, thousands of people have used it to learn how to solder and how electricity works.</p><a href="https://makezine.com/projects/electromagnetic-symphony-explore-the-emf-universe/">Read the circuit story in Make:</a>
  <p><a href="https://darcyneal.com/">See my installations, art and music ↗</a></p></div>
  <div class="photo fit">{img('about-darcy-2023', 'Darcy working at the electronics bench', d, lazy=False)}</div>
</section>'''
    write('about/index.html', shell(d, 'About', 'about', body, 'SporkLogic is the electronics kit and workshop brand of Darcy Neal, new media artist and educator.', og_key='about-darcy-2023', jsonld=[{"@context": "https://schema.org", "@type": "Person", "name": "Darcy Neal", "url": "https://darcyneal.com", "jobTitle": "New media artist and educator", "worksFor": {"@id": CFG['url'] + '/#org'}, "sameAs": CFG.get('sameAs', [])}, crumbs(('Home', ''), ('About', 'about/'))]))

def build_contact():
    d = 1
    body = f'''<section class="narrow wrap feature">
  <small>Contact Darcy Neal</small>
  <h1>What are you working on?</h1>
  <p>For a workshop, include your city, possible dates, group size and experience level. For wholesale orders, tell me where you’re based and how many kits you need.</p>
  <h3>Stuck on a build?</h3>
  <p>Tell me which board you have, what you’ve tried and what you hear through the headphones. A clear photo of each side helps.</p>{contact_form(d, cta='Send to Darcy')}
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
- [Workshops]({CFG["url"]}/workshops/): Soldering, synth building, soft circuitry and signal-sensing workshops; past hosts and booking inquiries.
- [About]({CFG["url"]}/about/): Darcy Neal and the brand.
- [Contact]({CFG["url"]}/contact/): Kit, wholesale and workshop inquiries.

## Key facts

- Product: EMF Explorer badge, a beginner through-hole soldering kit that makes electromagnetic fields audible through headphones. The finished board is a wearable badge with illuminated PCB art.
- Needs: soldering iron and solder, two AAA batteries (not included), wired 3.5 mm headphones.
- Where to buy: {stores_txt}. Circuit board only from OSH Park. Design files on GitHub under CC BY-NC-SA 4.0.
- Darcy Neal wrote about the EMF Explorer in Make: Volume 90.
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
