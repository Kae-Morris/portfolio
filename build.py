"""Builds your site into docs/.  Run:  python build.py"""
from datetime import datetime
from html import escape
from pathlib import Path
import shutil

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
    "Silouttes.jpeg": datetime(2026,6,30),
    "PantheonPuzzle.jpeg": datetime(2026,6,10)
}

def load_photos():
    """Makes web-sized copies and returns a list of dicts, one per photo."""
    shutil.rmtree(OUT / "img", ignore_errors=True)
    (OUT / "img").mkdir(parents=True)
    photos = []
    for path in sorted(PHOTOS.rglob("*")):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        group = path.parent.name
        with Image.open(path) as img:
            taken = date_taken(img, path)
            taken = REAL_DATES.get(path.name, taken)
            web = ImageOps.exif_transpose(img).convert("RGB")
        web.thumbnail((1800, 1800))
        name = f"{len(photos):04d}.webp"
        web.save(OUT / "img" / name, quality=80, optimize=True, progressive=True, exif=b"")
        photos.append({"src": f"img/{name}", "file": path.name,
               "group": group, "date": taken,
               "ratio": web.width / web.height})
    return photos


def grid(photos):
    tags = "".join(
        f'<img src="{p["src"]}" style="--r:{p["ratio"]}" alt="{escape(p["group"])}" loading="lazy">'
        for p in photos
    )
    return f'<div class="grid">{tags}</div>'


def page(filename, body):
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kaelin Morris</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header>
    <h1>KAELIN MORRIS</h1>
    <p>photographic art</p>
    <nav>
      <a href="index.html">gallery</a>
      <a href="best.html">best</a>
      <a href="series.html">series</a>
    </nav>
  </header>
  <main>{body}</main>
</body>
</html>"""
    (OUT / filename).write_text(html, encoding="utf-8")


# ---------------- YOUR CHALLENGES ----------------

def chronological(photos):
    return sorted(photos, key=lambda p: p["date"], reverse=True)

HIGHLIGHTS = ["Frolic.jpeg","godess.jpeg","bridgev2.jpeg","centaur.jpeg", "Acedemia.jpeg", "Duomo.jpeg"]

def best(photos):
    k = [p for p in photos if p["file"] in HIGHLIGHTS]
    return sorted(k, key=lambda p: HIGHLIGHTS.index(p["file"]))


def series(photos):
    # CHALLENGE 3: return HTML with a heading and a grid for each group.
    # Hint: build a dictionary {group name: [photos]}, loop over it,
    # and use f"<h2>{name}</h2>" + grid(group_photos)
    return grid(photos)


# -------------------------------------------------

photos = load_photos()
page("index.html", grid(chronological(photos)))
page("best.html", grid(best(photos)))
page("series.html", series(photos))
shutil.copy("style.css", OUT / "style.css")
print(f"Built {len(photos)} photos. Open docs/index.html")


