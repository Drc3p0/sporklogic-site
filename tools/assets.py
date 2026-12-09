#!/usr/bin/env python3
"""Build optimized images for sporklogic-site from the salvaged WordPress uploads.
Usage: python3 tools/assets.py <salvaged-uploads-dir> [<raw-dir-with-resized-variants>]
Reads content/images.json (key -> uploads path), writes img/<key>-full.jpg (max 1800 px) and
img/<key>-thumb.jpg (max 720 px), and content/assets.json (what exists, with dimensions).
PNG logos keep transparency and are written as PNG. Idempotent; rerun after more uploads arrive."""
import sys, os, json, re
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1]; RAW = sys.argv[2] if len(sys.argv) > 2 else SRC
IMAGES = {k: v for k, v in json.load(open(f'{ROOT}/content/images.json')).items() if not k.startswith('_')}
os.makedirs(f'{ROOT}/img', exist_ok=True)
PDF_KEYS = {'solder-comic': '2025/11/FullSolderComic_EN.pdf'}

def find_src(rel):
    p = os.path.join(SRC, rel)
    if os.path.exists(p): return p
    d, name = os.path.split(rel); stem, ext = os.path.splitext(name)
    cands = []
    for base in (SRC, RAW):
        rd = os.path.join(base, d)
        if os.path.isdir(rd):
            for f in os.listdir(rd):
                m = re.match(re.escape(stem) + r'-(\d+)x(\d+)' + re.escape(ext) + '$', f)
                if m: cands.append((int(m.group(1)) * int(m.group(2)), os.path.join(rd, f)))
    return max(cands)[1] if cands else None

out = {}; missing = []
for key, rel in IMAGES.items():
    src = find_src(rel)
    if not src: missing.append((key, rel)); continue
    im = ImageOps.exif_transpose(Image.open(src))
    keep_alpha = key in ('logo', 'favicon') and im.mode in ('RGBA', 'LA', 'P')
    entry = {'key': key, 'src': rel, 'w': im.width, 'h': im.height}
    for kind, maxpx, q in (('full', 1800, 82), ('thumb', 720, 78)):
        ext = 'png' if keep_alpha else 'jpg'
        o = f'{ROOT}/img/{key}-{kind}.{ext}'
        if not os.path.exists(o):
            im2 = im.copy()
            if keep_alpha: im2 = im2.convert('RGBA')
            elif im2.mode not in ('RGB', 'L'): im2 = im2.convert('RGB')
            im2.thumbnail((maxpx, maxpx), Image.LANCZOS)
            im2.save(o, 'PNG', optimize=True) if keep_alpha else im2.save(o, 'JPEG', quality=q, optimize=True, progressive=True)
        entry[kind] = f'img/{key}-{kind}.{ext}'
    out[key] = entry
for key, rel in PDF_KEYS.items():
    p = os.path.join(SRC, rel)
    if os.path.exists(p):
        os.makedirs(f'{ROOT}/files', exist_ok=True)
        import shutil; shutil.copyfile(p, f'{ROOT}/files/{os.path.basename(rel)}')
        out[key] = {'key': key, 'file': f'files/{os.path.basename(rel)}'}
    else: missing.append((key, rel))
json.dump(out, open(f'{ROOT}/content/assets.json', 'w'), indent=1)
print(f'{len(out)} assets ready, {len(missing)} missing:')
for k, r in missing: print('  ', k, '<-', r)
