# Rithwik Vardhan – Portfolio Website

A Quarto website in the same structure and style as the reference portfolio
(btjepkes.github.io): dark topographic hero, coloured emphasis cards, card-style
research listing, image-grid gallery, resource cards, and an offcanvas mobile menu.
The text, colours and artwork are all original to this project.

## Preview and edit

```bash
quarto preview          # live preview in your browser while you edit
quarto render           # rebuilds the static site into docs/
```

Install Quarto from https://quarto.org/docs/get-started/ (no R or Python needed).

## Publish on GitHub Pages

1. Create a public repo named `rithwik-vardhan.github.io` and push this folder (including `docs/`).
2. Repo **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/docs`**.
3. Your site appears at `https://rithwik-vardhan.github.io`.

Re-run `quarto render` and push whenever you change something.

## Add your own details later

The site already uses the GitHub username `rithwik-vardhan`. When you want to add more:

- **Email / LinkedIn:** open `contact.qmd` and follow the comment at the bottom.
- **More footer icons (LinkedIn, ORCID, Google Scholar):** copy the GitHub line in `shared-assets/template.html`
  (look for `aria-label="GitHub"`) and change the link and icon.
- **Name shown on the site:** search for "Rithwik Vardhan" across the `.qmd` files and `shared-assets/template.html`.

## Where things live

| To change… | Edit |
|---|---|
| Home page cards and hero | `index.qmd` (+ `index.css`) |
| About page | `about/index.qmd` |
| Research cards | `research/current.yml`, `research/horizon.yml`; project pages in `research/<project>/index.qmd` |
| Gallery items | `gallery/<item>/index.qmd` (category in `categories:` decides the section) |
| Resource cards | `resources/resources.yml` |
| Colours and fonts | `shared-assets/theme.scss` |
| Layout, nav, footer | `shared-assets/template.html`, `shared-assets/styles.css` |

### Add a real figure to a gallery item
Save the image in the item's folder, add `![Credit: Rithwik Vardhan](img-figure.png)` under *What It Shows*,
and set `image: img-figure.png` in the front matter so it becomes the thumbnail.

### Add a new gallery item or project
Copy any existing folder, rename it, and edit the front matter. For a new research card, add an entry to
`research/current.yml` (`href2` = paper link, `href3` = code link; leave blank to hide them).

## About the artwork

`assets/` holds generated SVG patterns and illustrative thumbnails (`python3 tools/make_assets.py`
regenerates them). They are decorative and contain **no real data**, so replace them with your own figures
as you produce them.
