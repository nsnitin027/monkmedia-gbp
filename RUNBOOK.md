# Daily GBP post — runbook

Business: The Monk Media — digital marketing agency, Sonipat (only real office). Website: https://themonkmedia.in/
Services: SEO, AI SEO / GEO, Google Business Profile optimisation, Google Ads / PPC, Meta Ads, social media (SMO), website design & development, white-label for agencies, free SEO audit.

Buffer: organization "My organization" (id 6b09854f49dfaac5874f0ed8), GBP channel id 6b1629c75ead0a865d3df5fe.

## Steps
1. Pick today's topic: the first line in `topics.md` without a `[done]` mark. If all are done, write 10 new varied topics at the end and use the first.
2. Write `posts/YYYY-MM-DD.json` (today's IST date) for `tools/render.py`:
   - `tag` (2–3 words), `headline` (max ~8 words, wrap 1–3 words in `<span>`), `sub` (max ~22 words), `cta` (2–4 words + " →")
   - `layout` from the topic line; `visual` fields as in `tools/render.py`. Keep queries/titles local (Sonipat).
   - Add a `caption` field (used for the post text, not the image).
3. Render: `cd tools && npm i --silent && python3 render.py ../posts/DATE.json ../posts/DATE.png`, then look at the PNG; fix overflow/overlap before continuing.
4. Commit + push to `main`. Check `https://raw.githubusercontent.com/nsnitin027/monkmedia-gbp/main/posts/DATE.png` returns 200.
5. Post with Buffer `create_post`: channel above, `schedulingType: automatic`, `mode: shareNow`, image asset with that raw URL and alt text, `metadata.google = {type: "whats_new", detailsWhatsNew: {button: "learn_more", link: <best themonkmedia.in page, default https://themonkmedia.in/>}}`.
6. Mark the topic `[done YYYY-MM-DD]` in `topics.md`, add a row to `posts/log.md` (date, topic, layout, Buffer post id), commit + push.

## Caption rules
- English, 120–220 words max 1500 chars, plain and helpful, one clear tip or point, mention Sonipat naturally once, end with a line like "👉 Click Learn more …".
- No phone numbers in text (Google may reject), no hashtags spam (0–2 max), no ALL CAPS.
- Never invent client results, numbers, awards or reviews. General, widely true facts only.
- Don't claim offices outside Sonipat.

## If something fails
Don't post a broken or half-made image. If Buffer rejects the post, retry once; if it still fails, stop and report the error.
