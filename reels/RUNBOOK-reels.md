# Daily Instagram reels — runbook (v2, from 19 Dec 2026)

Business: The Monk Media — digital marketing agency, Sonipat (only real office). Website: https://themonkmedia.in/
Services: SEO, AI SEO / GEO, Google Business Profile, Google Ads / PPC, Meta Ads, social media, website design & development, white label, free SEO audit.
Buffer: organization "My organization" (id 6b09854f49dfaac5874f0ed8). Instagram channel `themonkmedia` id 6b1664c45ead0a865d411509 (business). Facebook page: not connected yet — if `list_channels` shows a facebook page, post the same reel there too (`metadata.facebook.type: "reel"`).

## ★ 60-day plan (20 Dec 2026 → 17 Feb 2027) — ONE reel a day, 20:30 IST — overrides the slot sections below
- The owner stopped the LinkedIn/morning reel. Only the evening website + SEO reel runs.
- Scripts are fixed in advance: `reels/scripts60/dayNN.json` (day 1 = 2026-12-20; pick the file whose `date` = today IST). Voice lines are final — **never change their text** (they are already recorded). Index: `scripts60/INDEX.md`.
- Voice file: `reels/audio/days/dayNN.mp3` (owner's ElevenLabs Roger recording, uploaded by him). If it is missing: run `python3 tools/eleven.py check`; if key OK, use `"voice_engine": "elevenlabs"` with the same lines; otherwise PushNotification the owner asking for that day's MP3 ("Day NN.mp3") in the run's chat and wait (post only before 20:30, or on his yes after).
- Build `reels/YYYY-MM-DD-pm.json` (paper style) from the day file: one scene per `part` (hook, pain, twist, p1, p2, p3, ask, cta) — or merge p1–p3 into one `checklist` scene whose rows tick on each line (`step` ≈ line length) — choose scene types that SHOW the topic (search / chat / gbp / compare / checklist / phone / notes / comment / stat / compose / headline), 6–8 chapters, 1–2 Fluent 3D people. On-screen text = short Hinglish summary of each line (never contradict the voice).
- Optional real stat (on screen only, `stat` scene or as a stamp) when it directly supports what the voice says; same sourcing rules as the evening section; else no stat.
- `python3 tools/cuts.py SLOT.json audio/days/dayNN.mp3` → check plan → `--write`. Length must be 55–65 s: set `scene_pad` 0.45–1.0 and `end_hold` 1.2–2.5 as needed.
- Then Phase B steps 6–11 (stills, render, push, Buffer customScheduled 20:30, caption with the topic + fixed CTA lines + hashtags, get_post, log). Update the day's row in `scripts60/INDEX.md` to `scheduled <Buffer id>`.

## Owner's rules (updated 19 Dec 2026)
- **Style: "paper"** for every reel (`"style": "paper"` in the spec → `tools/paper.py`): cream graph-paper + dark plum scenes, serif title with magenta italic keyword, animated UI mock-ups, rubber stamps, chapter bar, line-art skyline. Approved example: `reels/2026-12-19-pm.json`.
- **Voice: the owner's ElevenLabs voice ("Roger", same settings he used: Stability 50, Similarity 75).** NOT the built-in piper AI voice — never fall back to piper or to a silent reel. The owner generates the MP3 from the script we send and replies with it in the run's chat.
- 55–65 sec. Structure: question HOOK in first 3 sec → pain points asked as questions → twist/insight → 2–3 points → a viewer QUESTION asking them to comment → CTA.
- CTA is the last voice line, always exactly: `और अगर free SEO audit चाहिए, तो comment करो AUDIT, या हमें DM करो।` The `cta` scene shows "Free SEO Audit · Comment karo AUDIT · ya humein DM karo · THE MONK MEDIA · themonkmedia.in" automatically. **Voice never says the brand name or tagline.**
- Script text for ElevenLabs: Hindi in Devanagari, English words in English letters (post, reel, Google, SEO, website, AUDIT, DM). Simple words. Each voice line 1 sentence-ish. Total ≈ 140–160 words (Roger reads ~150 words in ~52 s).
- On-screen text: Hinglish (Roman), short. Never invent client results, stats, prices or awards; real third-party stats only with a visible source (see evening section). Only Sonipat office. Mock-ups use generic names ("Aapki Dukaan", generic handles), never a real business.
- Add 1–2 Fluent 3D people/icons per reel with the `art` layer (`tools/art.py`, codes in `tools/art/`, skin tone `1f3fc`/`1f3fe`), only in free space (usually y 1250–1450 at the left/right edge, next to the stamp). Don't clutter.

## Slots (2 reels a day)
- **Morning** `YYYY-MM-DD-am` → post **09:00 IST**. Topic: **the same subject as today's LinkedIn post** (Nitin Sharma's LinkedIn, channel 6b0986638541f09ecbc19bd3, scheduled 09:30 IST by the LinkedIn task — usually the latest Google / SEO / AI-search update). See "Morning = LinkedIn post reel".
- **Evening** `YYYY-MM-DD-pm` → post **20:30 IST**. Topic: **why a business needs a good website / SEO** (soft-sell for web development + SEO services), from `reels/topics-evening.md`. See "Evening = website & SEO value reel".
Morning and evening reels on the same day must have different topics and hooks.

## Voice engine (check first, every run)
- Run `python3 tools/eleven.py check`. If it prints "key OK" → **automatic mode**: put `"voice_engine": "elevenlabs"` in the spec (Roger voice, Stability 50, Similarity 75, model eleven_multilingual_v2; one request per voice line; key only from the ELEVENLABS_API_KEY environment variable — never print/commit it). Skip the MP3 wait: write the spec, render stills, render the video, and continue at step 6 of Phase B (no `voice_file`/`cuts` needed). Send the owner a notification only after the reel is scheduled (or if something fails).
- If the check fails (key missing, 401, or api.elevenlabs.io blocked) → **manual mode**: Phase A + Phase B below (owner sends the MP3). Mention in the notification what the check said.

## Phase A — script (the scheduled run does this, then waits)
0. **Already done?** If `reels/SLOT.json` exists and `reels/log.md` shows it scheduled/sent, just `get_post` that Buffer id, confirm no error, finish.
1. Topic (morning: today's LinkedIn post; evening: topics-evening.md + stats research). Quick WebSearch for a fresh hook angle if useful.
2. Write `reels/SLOT.json`: `style: "paper"`, `chapters` (6–8 short labels, e.g. HOOK · SAWAAL · IDEA · 01 · 02 · 03 · BATAO · AUDIT), `scene_pad: 0.45`, scenes with `type`, `ch`, `dark` (mix 2–3 dark scenes), `title` [plain, magenta part], `wm` (one big watermark word), `voice` lines, scene fields, optional `art`, `stamp`. Last scene `{"type": "cta", "voice": [CTA line]}`.
   Scene types (`tools/paper.py`): `compose` (Instagram composer + stamp), `chat` (incoming customer messages), `convert` (questions → REEL tags), `notes` (typed list), `phone` (recording a reel), `gbp` (Google profile Q&A + website FAQ), `stat` (big real number counting up + label + source, optional `ring` 0–100), `comment` (comments typed), `search` (Google search box typing + optional AI Overview + results), `headline` (news card: tag, date, headline, points, source), `checklist` (rows ticked/crossed), `compare` (PEHLE vs AB), `cta`. Stamps: `stamp`, `stamp_kind` good|bad|tag|white, `stamp_line`/`stamp_at`. Vary the mix every day; don't reuse the same order as the last 2 reels.
3. Validate the JSON loads (`python3 -c "import json;json.load(open(...))"`).
4. Commit + push the JSON (draft). Then send the owner the ElevenLabs text with **SendUserMessage AND PushNotification** (the notification is how he sees it): slot + post time, the full script as one copy-paste block (one voice line per line, in order, CTA last), and: "ElevenLabs → Roger voice, same settings → MP3 yahin chat mein bhejo, HH:MM tak (30 min before post time)". Then **end the turn and wait** for his reply in this chat.

## Phase B — when the MP3 arrives in this chat
5. Copy it to `reels/audio/SLOT.mp3`. `cd reels && python3 tools/cuts.py SLOT.json audio/SLOT.mp3` — check the printed plan (every line, in order). If it looks right, run again with `--write`. If the voice clearly doesn't match the script (missing/extra lines), tell the owner and ask for a new MP3.
6. `pip install --break-system-packages -q pillow numpy` (ffmpeg must exist). `mkdir -p /tmp/st && python3 tools/reel.py SLOT.json /tmp/st/x --stills` → look at every still, fix overlaps/overflow. Total must be 55–65 s: if short, raise `scene_pad` (max 0.9); if long, lower it (min 0.25).
7. `python3 tools/reel.py SLOT.json SLOT.mp4`; check with ffprobe (duration, 1080x1920, audio present) and look at 3–4 frames.
8. Commit + push `SLOT.json`, `SLOT.mp4`, `audio/SLOT.mp3`. Check `https://raw.githubusercontent.com/nsnitin027/monkmedia-gbp/main/reels/SLOT.mp4` returns 200 (`curl -s -o /dev/null -w "%{http_code}"`).
9. Buffer: `upload_asset` with that raw URL (direct PUT to uploads.buffer.com is blocked here) → `create_post`: Instagram channel, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` = slot time `YYYY-MM-DDT09:00:00+05:30` / `T20:30:00+05:30`, video asset id (`metadata.thumbnailOffset: 3500`), `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: true}`. No `firstComment`.
   **If the slot time has already passed** when the MP3 arrives: the owner is in the chat, so ask him "abhi post kar doon?" and use `mode: shareNow` only on his yes.
10. Caption (Hinglish): hook line + emoji, 3–6 short value lines, the viewer question, then always:
   `🎯 FREE SEO Audit chahiye? Comment karo "AUDIT" ya humein DM karo.` / `🌐 themonkmedia.in (link bio mein)` / 6–9 hashtags (#DigitalMarketing #SEO #Sonipat …; news reels add #GoogleUpdate #SEONews).
11. `get_post` → `scheduled`/`sent`, no error. Mark topic `[done SLOT]` in topics-evening.md (evening) or note the LinkedIn post id (morning), add the log row (slot, topic, Buffer id, status), commit + push. Notify the owner: topic, hook line, scheduled time.

If no MP3 arrives, nothing is posted for that slot (no AI-voice or silent fallback). Log it as `skipped — no voice` when you next run.

## Morning = LinkedIn post reel
- Buffer `list_posts` (organization 6b09854f49dfaac5874f0ed8, channelIds [6b0986638541f09ecbc19bd3], status scheduled+sent, dueAt today 00:00–23:59 IST). Use today's post; if none, the most recent sent one from the last 2 days. Read its text.
- If it is about news, also open its source article (Search Engine Land / Search Engine Roundtable / Search Engine Journal / Google Search Central) to get the facts right. Never invent numbers, dates or quotes; label unconfirmed reports as "report".
- Turn it into a reel for local business owners in simple Hinglish: kya badla / kya baat hai → kisko farak padega → aaj kya karein (2–3 steps) → viewer question → CTA. Don't copy the LinkedIn wording; same topic, reel language.
- Good scene mix: `search` / `headline` hook → `compare` (pehle vs ab) → `checklist` → `comment` → `cta`. On-screen source: `"source": "<site name>"`, no logos.
- Log the LinkedIn post id/topic in the log row so the same post is not reused.

## Evening = website & SEO value reel (soft-sell)
- Goal: viewer should *feel* how important a good website + SEO is for HIS business. **Never say "hamari service lo" / "humse website banwao"** or similar in voice or on screen. The only ask is the fixed CTA line (free SEO audit → comment AUDIT / DM).
- Topic: first line in `reels/topics-evening.md` without `[done]` (add 10 new ones when all done: website trust, mobile speed, Google Maps/local search, reviews, AI search, WhatsApp/call buttons, landing pages, blog/FAQ, competitors online, etc.).
- **Real stats are welcome** (use 1–2 per reel, `stat` scene): only from reputable sources found today with WebSearch/WebFetch (e.g. Google / Think with Google, BrightLocal, HubSpot, Statista, Backlinko, Semrush, Ahrefs, Pew, government/industry reports). Open the source page, copy the number exactly as stated (with what it measures, country/sample if given, and year). Prefer India data when available. Show `"source": "<Name>, <Year>"` on screen and mention the source in the caption. If you can't verify a number on the source page, don't use it. Never present the agency's own results.
- Structure: pain question hook → stat that makes it real → what the customer does / what a business loses → 2–3 things a good website/SEO fixes (`checklist`/`compare`/`gbp`/`search`/`chat`) → viewer question → CTA.

## If something fails
Never post a broken or half-made video. If Buffer rejects, retry once; if still failing, stop and report the error. If anything fails twice, stop and report what failed.
