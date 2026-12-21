# Setup
1. Install Python, then run: `pip install Pillow`
2. Make folders inside `photos/`, one per shoot or type, e.g. `photos/yosemite/`, and add JPGs or PNGs
3. Run `python build.py` from this folder
4. Open `docs/index.html`

# Where to change things
| I want to change...        | Go to                          |
|----------------------------|--------------------------------|
| colors, fonts, sizes       | KNOBS at the top of style.css  |
| title, menu words          | `page()` in build.py           |
| photo order and grouping   | YOUR CHALLENGES in build.py    |

Edit `style.css` in this folder, not the copy in docs/.
To use a new font, also swap it into the @import line.

# Publishing (GitHub Pages)
Push this folder to a public repo, then Settings > Pages > Deploy from a branch > main > /docs.
The .gitignore keeps your original photos off GitHub, so back them up elsewhere.
