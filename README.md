# sporklogic.com (static site)

Static rebuild of [sporklogic.com](https://sporklogic.com), migrated off WordPress after the Hetzner lockdown of 2026-12-03 and redesigned at the same time. Plain HTML, CSS and a little JS; no server code. Hosts on GitHub Pages.

## Pages

```
index.html                            home: badge and workshop introductions, kit resources
emf-explorer/                         EMF Explorer badge hub (buy links, specs, sound video, photo gallery)
emf-explorer/assembly-guide/          the full assembly guide, rewritten from the old /emfguide page
emf-explorer/frequency-monitor/       Darcy's browser spectrum analyzer, with start and stop controls
emf-explorer/zine/                    Heyzine flipbook embed
workshops/                            workshop catalog, venues, photo gallery, contact link, Ko-fi
about/   contact/
emfguide/ frequency-monitor/ emf-explorer-badge/ emf-explorer-zine/ shop/ store/ product/...
                                      redirect stubs for the old WordPress URLs
css/style.css   js/site.js (menu, lightbox)
content/site.json        links, video ids, Formspree id, email
content/images.json      which upload file each image slot uses
content/assets.json      written by tools/assets.py; which images exist and their sizes
content/frequency-monitor.html   the original app markup, styles and script (source for the monitor page)
tools/assets.py          builds img/ from the salvaged uploads
tools/build.py           builds every page; all page copy lives in this file
```

All links are relative, so the site works at `https://sporklogic.com/` and under a GitHub Pages project URL.

## Design

Dark base kept from the old Storefront theme, warmed toward solder-mask purple. Outfit variable type is served locally from `fonts/` under the SIL Open Font License. Copper-gold for actions, a phosphor blue for the signal visual. The homepage pairs a badge photo with a sound demonstration link. The portfolio posts that used to be duplicated here now point to darcyneal.com; the 12-lesson course was left out of this pass.

## Photos

All 43 image slots and the soldering comic PDF are present (restored from the Hetzner konsoleH backup of 2026-11-24 on 2026-12-08). To change a photo, point its key in `content/images.json` at a different upload path, rerun `python3 tools/assets.py "<salvaged uploads dir>"` and `python3 tools/build.py`. Slots whose file is missing render a labelled placeholder rather than a broken image.

## Contact forms

Contact links to Darcy’s portfolio contact page by default. To use a direct email link or the built-in form instead, set `email` or `formspreeId` in `content/site.json` and rebuild. The form takes priority.

## Deploying

Run `python3 tools/build.py` and commit the source and generated pages together. The site uses GitHub Pages from the root of `main` with `sporklogic.com` in CNAME.
