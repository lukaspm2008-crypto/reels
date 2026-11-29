# Channel memory (Keep / Kill / Test)

Read this before every run. Update it after every analytics review. Keep it short: rules that are backed by data move to KEEP or KILL; open ideas live in TEST.

## Fixed setup (owner: Lukas)
- Language: **English**. Niche: **educational "wait, what?" facts – topics vary freely** (Lukas, 2026-11-27: topic doesn't have to stay the same).
  Rotate categories: psychology, human body, science, space, history, animals, money, tech, everyday paradoxes. Audience: teens / young adults, 13–25.
  Let the analytics decide which categories get more slots (see TEST H4).
- Platforms: YouTube Shorts (channel "Mysteriöse Fakten") + TikTok (same account as in Lukas' Chrome).
  Note: the YouTube channel's older videos are German mystery content – mismatch with the new English psychology format.
- Posting: **1 video per day in 3D** from 2026-11-29 (Lukas approved the 3D look; ~2–2.5 h render each), at **English prime time**: publish at
  **16:00 America/New_York** (US after school, UK 21:00) via the platforms' scheduler. Backlog videos (pending upload) may use 20:00 New York as a second slot.
- **3D format (from 004 on):** Blender/Cycles via `engine/b3d.py` + `engine/composite3d.py` (see RUNBOOK 2). Reference: episodes/004-gum-3d-pilot.
  Frames must be FULL and illustrative (pedestal, figure for context, comparison objects, particles + depth of field, labels, 2D overlays) – Lukas 2026-11-29.
- Comments (Lukas, 2026-11-27): pinned English fact comment per video + auto-replies to new comments every run – see RUNBOOK 3b.
- Voice: Kokoro `af_heart`, speed 1.1 (Lukas approved this voice on 2026-11-27; earlier German TTS voices were rejected as "scheiße").
- **FORMAT V3 (Lukas, 2026-11-29 – applies to every video from 004 on; 002/003 stay as they are).** Reason: nothing went viral yet,
  topics not gripping enough, design too "cute explainer". Based on a look at the biggest animated fact channels on 2026-11-29
  (Zack D. Films, 29.9 M subs: "How stitches work" 255 M views, "How splinters come out" 216 M, "Why the McFlurry spoon…" 167 M,
  "How long are your blood vessels?" 158 M, "Could ancient armor stop bullets?" 157 M; FactoHolic "What if all mosquitoes disappear" 62 M,
  Master Mind "Slicing a bullet in half?" 63 M):
  - **Look:** big, close, shaded "almost-3D" objects that fill the frame (cross-sections, x-ray/cutaway views, slow-mo impacts, macro close-ups),
    clean `studio_bg()` gradient backdrop, soft shadows + highlights (`shaded_*`, `contact_shadow`, `glow`). Mika only as a small "scale" figure
    when needed – the OBJECT/BODY is the star, not a cartoon room. No top headline plate (`ost`) except optionally in the hook.
  - **Captions:** `CAPTION_STYLE = "pop"` → 1–3 words at a time, huge white Inter Black with thick dark outline, centred at y≈1180, one *yellow* word.
  - **Pacing:** visual change every 1.5–2.5 s (cut, zoom, cutaway, slow-mo); length **25–38 s**, ~70–100 words, 10–14 scenes.
  - **Title format:** short question or "How X works" + one emoji, e.g. "Could a bulletproof vest stop a sword? 🤔", "What happens if you swallow gum? 😳".
- Topics V3 – **gripping, debatable, "I need to know that"**: the viewer must have a reason to stay and to argue in the comments.
  Prefer: How does X work inside the body (non-graphic) · Could X stop/beat Y? · What if X disappeared/happened? · Why is X designed like this? ·
  Myths everyone believes (and the debate around them) · "Is it actually dangerous to…?" · Survival/extreme physics.
  Every video ends with a **debate question** in the pinned comment ("Would you try it?", "Team A or Team B?"). No gore, no medical advice,
  no misinformation – contested claims are presented with both sides and a source.
- Every factual claim needs a real, checkable source (study/author/year) – put it in the description.

## KEEP (confirmed by data)
- (none yet – first data expected ~2026-11-29)

- Premium look with love in the details (owner feedback 2026-11-27 on 002/003: "hochwertiger, mehr Liebe im Detail") → RUNBOOK 2b quality bar is mandatory.

## KILL (confirmed bad)
- Flat empty layouts: bare shapes on plain cream, empty lower half, frozen characters, hard cuts (owner feedback 2026-11-27).
- German robotic TTS voices (owner feedback, not analytics).

## TEST (current hypotheses)
- H1: Hook format "invisible mechanism" ("There's an invisible X following you…") vs. "hard number" hook – compare 3 s hold / swipe-away rate across the next videos.
- H2: Relatable school/social-embarrassment scenarios drive shares among 13–25.
- H3: Description line "Send this to someone who…" increases shares.
- H4: Which category performs best? Use a different category for the two daily videos until each category has ≥ 2 videos, then weight slots toward the winners.

- H1 status: 001 = invisible mechanism, 002 = relatable moment, 003 = hard number → compare once all three have ≥ 24 h data.

## Data access notes
- YouTube analytics are readable via the Windsor.ai connector (connector "youtube", account 126165) without Chrome; cache only, no on-demand refresh → same-day videos may not show yet. TikTok is not on Windsor → needs Chrome.
- Scheduled cloud runs have had no Chrome access (2026-11-27) → uploads stay "pending upload" until a run with Lukas' Chrome.

## Fact notes
- Doorway effect replicates weakly (McFadyen et al. 2021, BMC Psychology: mainly under cognitive load) – keep the "busy mind" caveat.
- Zeigarnik memory advantage has poor replication – avoid as a "fact" topic or frame it carefully.

- H4 note: 002 + 003 (both psychology) were built before the category rule arrived → next runs should pick non-psychology categories first.

## Topic backlog (not used yet – ideas, not a must; any category is fine)
- V3 ideas: What happens if you swallow gum? · Could a bulletproof vest stop a sword/arrow? · What if the Moon disappeared? ·
  Why your knuckles crack (and is it bad?) · How a tattoo needle actually works · Why airplane windows are round ·
  Could you survive falling into a black hole? · What happens to your body in space without a suit? · Why you shouldn't
  hold in a sneeze · Is the 5-second rule real? · Why the Titanic really sank (rivets vs. iceberg debate) ·
  Could a human outrun a T-rex? · Why your phone dies faster in the cold · How a seatbelt actually saves you
- Tip-of-the-tongue / "Treppenwitz" (l'esprit de l'escalier) – why the perfect comeback comes too late
- Zeigarnik effect – unfinished tasks keep you up at night (see fact note: weak replication)
- Baader-Meinhof (frequency illusion) – suddenly seeing it everywhere
- Pratfall effect – small mistakes make competent people more likable
- Ben Franklin effect – asking a favour makes people like you more
- Mere-exposure effect – why songs grow on you
- Peak-end rule – how you remember a whole day/holiday
- Hedonic adaptation – why new stuff stops feeling exciting
- Body: why you can't tickle yourself · why we yawn when others yawn · goosebumps are a leftover reflex
- Science/space: a day on Venus is longer than its year · bananas are slightly radioactive · you're made of star dust
- History: Cleopatra lived closer to the Moon landing than to the pyramids · the shortest war in history (38–45 min)
- Animals: octopuses have three hearts · crows remember faces and hold grudges
- Money/tech: why prices end in .99 · why your phone battery dies faster in the cold
