# Monk Media — daily Google Business Profile posts

Images for The Monk Media GBP (Sonipat), posted daily via Buffer.

- `tools/render.py` — renders a 1200x900 post image from a JSON spec (layouts: serp, maps, checklist, ads, website)
- `posts/YYYY-MM-DD.png` + `posts/YYYY-MM-DD.json` — each day's image, spec and caption
- `posts/log.md` — what was posted when
- `reels/` — daily Instagram reels (see `reels/RUNBOOK-reels.md`)

Render: `cd tools && npm i && python3 render.py ../posts/DATE.json ../posts/DATE.png`

Rules: no made-up client results or percentages; one office only (Sonipat).
