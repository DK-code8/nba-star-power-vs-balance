# Website: Star Power vs Balance

A scrolling story of the project for readers who don't follow basketball. Static HTML, CSS and JavaScript (charts drawn
with D3), so it can be hosted for free (e.g. GitHub Pages). No build tools needed.

| Path | What it is |
|---|---|
| `index.html` | The page: 14 chapters |
| `css/style.css` | Styles, with light and dark themes |
| `js/charts.js` | One function per chapter chart |
| `js/main.js` | Glossary pop-ups, "guess first" questions, scroll effects, theme |
| `js/explore.js` | Chapter 14: team, player and champion lookups |
| `data/*.json` | Built from `data/nba.db` by `build_data.py`; never edited by hand |
| `content/story.md` | The story script: what each chapter says and shows |
| `content/glossary.md` | Plain-language definitions; the source of `data/glossary.json` |
| `build_data.py` | Rebuilds `data/*.json` from the database |

## Update the data
After refreshing the database (see the main README), from the project root:
```powershell
python website/build_data.py
```
Model results are refitted with the same specifications as the notebooks, so every number on the site comes from
the database. The chapter 13 title odds update this way during the season.

## Preview locally
The page loads its data with `fetch`, so it needs a local web server (opening `index.html` directly won't work):
```powershell
python -m http.server 8765 --directory website
```
Then open http://127.0.0.1:8765.

## Editing the text
The chapter text lives in `index.html`, following `content/story.md`; keep the two in step. Numbers in the text
that come from the data are `<span data-fill="...">` elements, filled in from `data/site.json` when the page loads.
Glossary terms are `<button class="term" data-term="...">` elements; the key is the term's name in lowercase with
dashes (e.g. `defensive-rating`).
