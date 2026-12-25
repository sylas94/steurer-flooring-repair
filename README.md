# Steurer Installations website

- `site.json`: business name, phone, email, web address, towns
- `pages.py`: wording for floors, problems, steps, questions and gallery captions
- `build.py`: page layouts; writes everything in `docs/`
- `docs/style.css`, `docs/site.js`: look and behavior (edited directly)
- `photos/` and `photos.json`: pictures, their descriptions and where they came from

## Swap in a real photo

1. Save the new picture over the old one in `photos/`, keeping the same file name (for example `photos/hero.jpg`).
2. In `photos.json`, change that entry's `alt` to say what the new picture shows and set `id` to `null`.
3. Run `python build.py`, then commit and push. The site updates in a minute or two.

Once the pictures are his own work, change the "stock images" line in `build.py` (footer) and the gallery intro.
Current sources and licence: `PHOTO-SOURCES.md`.
