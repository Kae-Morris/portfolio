"""Builds your site into docs/.  Run:  python build.py"""
from datetime import datetime
from html import escape
from pathlib import Path
import shutil
import hashlib

from PIL import Image, ImageOps

PHOTOS = Path("photos")   # one folder per shoot (or per type)
OUT = Path("docs")        # GitHub Pages can publish this folder


def date_taken(img, path):
    """When the photo was taken, from the camera data (EXIF)."""
    raw = img.getexif().get_ifd(0x8769).get(36867)  # DateTimeOriginal
    if raw:
        try:
            return datetime.strptime(raw, "%Y:%m:%d %H:%M:%S")
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime)  # backup: file date

REAL_DATES = {
    "silouttes.jpeg": datetime(2026,6,30),
    "pantheonpuzzle.png": datetime(2026,6,10),
    "_mg_3786.png": datetime(2026,9,5),
    "_mg_3618.png": datetime(2026,8,28),
    "collagebest.jpeg": datetime(2026, 5, 20),
    "davissurrealbest.jpeg": datetime(2026, 5, 20),
    "physicsphotobest.jpeg": datetime(2026, 5, 20),
    "sdlibrary.jpeg": datetime(2026, 5, 20),
    "sdslow.png": datetime(2026, 5, 20),

    "blur.png": datetime(2026, 5, 20),
    "burglar.png": datetime(2026, 5, 20),
    "finalblur.jpeg": datetime(2026, 5, 20),
    "flagman.png": datetime(2026, 5, 20),
    "floweronebest.jpeg": datetime(2026, 5, 20),
    "lightpaint.jpeg": datetime(2026, 5, 20),
    "spgratebest.jpeg": datetime(2026, 5, 20),
    "sporange.jpeg": datetime(2026, 5, 20),
    "spstudying.jpeg": datetime(2026, 5, 20),
    "starebest.jpeg": datetime(2026, 5, 20),
        # mountains
    "_mg_2604.jpg": datetime(2026,6,17),
    "_mg_2616best.png": datetime(2026,6,17),
    "_mg_2617.jpg": datetime(2026,6,17),
    "_mg_2648.png": datetime(2026,6,17),
    "_mg_2673.png": datetime(2026,6,17),
    "_mg_2714.jpg": datetime(2026,6,17),
    "_mg_2780.jpg": datetime(2026,6,17),
    "_mg_2870.png": datetime(2026,6,17),
    "_mg_2875.jpg": datetime(2026,6,17),
    "_mg_2882.jpg": datetime(2026,6,17),
    "_mg_2883.jpg": datetime(2026,6,17),
    # florence
    "duomo.png": datetime(2026,6,18),
    "posiden.png": datetime(2026,6,18),
    "fishman.png": datetime(2026,6,18),
    "shepard.png": datetime(2026,6,18),
    "muscle.png": datetime(2026,6,18),
    "courtyard.png": datetime(2026,6,18),
    "painting.png": datetime(2026,6,18),
    # rome
    "colleseum.png": datetime(2026,6,19),
    "forumbest.png": datetime(2026,6,19),
    "fountainbest.png": datetime(2026,6,19),
    "design.png": datetime(2026,6,19),
    "sill.png": datetime(2026,6,19),
    "pantheonpuzzlebest.jpeg": datetime(2026,6,19),
}

def load_photos():
    """Makes web-sized copies (only for new/changed photos) and returns a list of dicts."""
    img_dir = OUT / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    photos, keep = [], set()
    for path in sorted(PHOTOS.rglob("*")):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        st = path.stat()
        key = f"{path}-{st.st_size}-{st.st_mtime_ns}-1600-80"
        name = hashlib.md5(key.encode()).hexdigest()[:12] + ".webp"
        keep.add(name)
        with Image.open(path) as img:
            taken = date_taken(img, path)
            taken = REAL_DATES.get(path.name.lower(), taken)
            if not (img_dir / name).exists():
                web = ImageOps.exif_transpose(img).convert("RGB")
                web.thumbnail((1600, 1600))
                web.save(img_dir / name, quality=80)
        with Image.open(img_dir / name) as out:
            ratio = out.width / out.height
        photos.append({"src": f"img/{name}", "file": path.name,
                       "group": path.parent.name, "date": taken,
                       "ratio": ratio})
    for f in img_dir.iterdir():          # delete copies of removed photos
        if f.name not in keep:
            f.unlink()
    return photos


def grid(photos):
    tags = "".join(
        f'<img src="{p["src"]}" style="--r:{p["ratio"]}" alt="{escape(p["group"])}" loading="lazy">'
        for p in photos
    )
    return f'<div class="grid">{tags}</div>'

def rows_grid(photos, per_row=3):
    rows = ""
    for i in range(0, len(photos), per_row):
        imgs = "".join(
            f'<img src="{p["src"]}" style="--r:{p["ratio"]}" alt="{escape(p["group"])}" loading="lazy">'
            for p in photos[i:i + per_row]
        )
        rows += f'<div class="row">{imgs}</div>'
    return f'<div class="rows">{rows}</div>'



def page(filename, body, heading=None, subtitle=None, bare=False, back=False):
    if bare:
        top = ""

    elif heading:
        sub = f"<p>{escape(subtitle)}</p>" if subtitle else ""
        back_link = (
            '<a class="home" href="index.html" onclick="if (history.length > 1) { history.back(); return false; }">← back</a>'
            if back or heading in ("Gallery", "Best", "Series") else ""
        )
        top = (
            f'{back_link}'
            f'<header><h2>{escape(heading)}</h2>{sub}</header>'
        )

    else:
        top = ""

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kaelin Morris</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  {top}
  <main>{body}</main>
</body>
</html>"""

    (OUT / filename).write_text(html, encoding="utf-8")

    


# ---------------- YOUR CHALLENGES ----------------

def home_body():
    src = Path("home.jpg")
    if src.exists():
        with Image.open(src) as img:
            web = ImageOps.exif_transpose(img).convert("RGB")
            web.thumbnail((2000, 2000))
            web.save(OUT / "home.webp", quality=80)
    return """<section class="hero">
  <div class="hero-bg"></div>
  <div class="hero-text"><h1>KAELIN MORRIS</h1><p>photography</p></div>
</section>
<section class="home-links">
  <a href="gallery.html">gallery</a>
  <a href="best.html">best</a>
  <a href="series.html">series</a>
</section>"""

def chronological(photos):
    return sorted(photos, key=lambda p: p["date"], reverse=True)


def best(photos):
    k = [p for p in photos if "best" in p["file"]]
    return sorted(k, key=lambda p: p["date"], reverse = True)


def pretty(folder):
    """'26-06-14_europe_cull' -> ('europe cull', '26/06/14')"""
    date, _, title = folder.partition("_")
    if title and all(x.isdigit() for x in date.split("-")):
        return title.replace("_", " ").replace("-", " "), date.replace("-", "/")
    return folder.replace("_", " ").replace("-", " "), ""

def series(photos):
    groups = {}
    for p in photos:
        groups.setdefault(p["group"], []).append(p)
    cards=[]
    for name, group_photos in sorted(groups.items(),reverse=True):
        thumb = None
        for p in group_photos:
            if p["ratio"]<1 and "best" in p["file"]:
                thumb = p
                break
        filename = "series-" + name.lower().replace(" ", "-") + ".html"
        title, date = pretty(name)
        page(filename, grid(sorted(group_photos, key=lambda p: p["date"],reverse=True)),
             heading=title, subtitle=date, back=True)

        cards.append(
            f'<a class="card" href="{filename}">'
            f'<img src="{thumb["src"]}" alt="{escape(title)}">'
            f'<span>{escape(title)}</span></a>'
        )


    return '<div class="series-grid">' + "".join(cards) + '</div>'


# -------------------------------------------------

photos = load_photos()
page("index.html", home_body(), bare=True)
page("gallery.html", grid(chronological(photos)), heading="Gallery")
page("best.html", rows_grid(best(photos)), heading="Best")
page("series.html", series(photos), heading="Series")
shutil.copy("style.css", OUT / "style.css")
print(f"Built {len(photos)} photos. Open docs/index.html")


