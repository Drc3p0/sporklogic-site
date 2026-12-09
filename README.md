# sporklogic.com (static site)

Static rebuild of [sporklogic.com](https://sporklogic.com), migrated off WordPress after the Hetzner lockdown of 2026-12-03 and redesigned at the same time. Plain HTML, CSS and a little JS; no server code. Hosts on GitHub Pages.

## Pages

```
index.html                            home: live-looking spectrum hero, badge intro, workshops strip
emf-explorer/                         EMF Explorer badge hub (buy links, specs, sound video, photo gallery)
emf-explorer/assembly-guide/          the full assembly guide, rewritten from the old /emfguide page
emf-explorer/frequency-monitor/       Darcy's browser spectrum analyzer, ported as-is from the old page
emf-explorer/zine/                    Heyzine flipbook embed
workshops/                            workshop catalog, venues, photo gallery, inquiry form, Ko-fi
about/   contact/
emfguide/ frequency-monitor/ emf-explorer-badge/ emf-explorer-zine/ shop/ store/ product/...
                                      redirect stubs for the old WordPress URLs
css/style.css   js/site.js (menu, lightbox)   js/field.js (home hero animation)
content/site.json        links, video ids, Formspree id, email
content/images.json      which upload file each image slot uses
content/assets.json      written by tools/assets.py; which images exist and their sizes
content/frequency-monitor.html   the original app markup, styles and script (source for the monitor page)
tools/assets.py          builds img/ from the salvaged uploads
tools/build.py           builds every page; all page copy lives in this file
```

All links are relative, so the site works at `https://sporklogic.com/` and under a GitHub Pages project URL.

## Design

Dark base kept from the old Storefront theme, warmed toward solder-mask purple. Display type Syne, text Albert Sans (Google Fonts). Copper-gold for actions, a phosphor blue for the signal visual. The home hero draws a synthetic spectrum in the spirit of the frequency monitor; it pauses off screen and is static under reduced motion. The portfolio posts that used to be duplicated here now point to darcyneal.com; the 12-lesson course was left out of this pass.

## Photos

All 43 image slots and the soldering comic PDF are present (restored from the Hetzner konsoleH backup of 2026-11-24 on 2026-12-08). To change a photo, point its key in `content/images.json` at a different upload path, rerun `python3 tools/assets.py "<salvaged uploads dir>"` and `python3 tools/build.py`. Slots whose file is missing render a labelled placeholder rather than a broken image.

## Contact forms

Set `formspreeId` in `content/site.json` (same Formspree setup as darcyneal.com) and rebuild; the forms on Contact, Workshops and the EMF page go live. With no id, the pages fall back to `email` from `site.json`, or a "coming soon" line if that is empty too.

## Deploying

Create a repo, copy this folder in, push; Settings > Pages > Deploy from branch `main`, folder `/`. Add a `CNAME` file containing `sporklogic.com`, set the custom domain in Pages settings, and point DNS at GitHub Pages as with emfexplorer.space.
