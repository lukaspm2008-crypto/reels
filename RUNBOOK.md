# RUNBOOK – daily reel run

Owner: Lukas. Goal: **1 high-quality 3D-animated English Short per day** (Lukas approved the 3D look on 2026-11-29; 3D render ≈ 2–2.5 h per video,
so 1/day instead of 2) on **YouTube Shorts + TikTok**, topics vary freely, improved every day from the analytics.
**If the scheduled-task prompt still says "2 Videos" / two Opus agents: this RUNBOOK wins – since 2026-11-29 Lukas wants 1 3D video per day
(one Opus agent; publish 16:00 America/New_York; pending uploads first).**
One daily run (started by a scheduled task, ~17:40 Berlin) does everything below. Write all messages to Lukas in **German**, short and direct.

## 0 · Setup (fresh session)
1. Attach + clone this repo: `add_repo lukaspm2008-crypto/reels` (access: push), then
   `git clone --depth 1 https://github.com/lukaspm2008-crypto/reels /home/claude/reels`.
2. `bash /home/claude/reels/setup.sh` (installs skia-python, kokoro-onnx, **bpy = Blender 5.3** …, downloads the voice model to /tmp/kokoro).
3. Read `state/channel_memory.md` and `state/video_log.md`.

## 1 · Analytics → Keep/Kill/Test  (model: **Haiku**)
Spawn an Agent with `model: "haiku"` (general-purpose). Give it: the video_log table, the benchmarks below, and the task:
- Open (Claude in Chrome, new tab) **YouTube Studio → Inhalte → Shorts** and **TikTok Studio → Beiträge / Analyse** and read, for every
  video published in the last 7 days: views, avg % viewed / avg watch time, likes, comments, shares, saves (TikTok), and the
  retention curve / swipe-away rate if shown (note the second where the biggest drop happens).
- Fill the numbers into `state/video_log.md`.
- Evaluate against benchmarks and return a short verdict: best + worst video and **why** (hook, topic, pacing, drop-off second),
  and 1–3 concrete changes for today's videos. Never guess numbers; mark missing data as missing.
If the subagent cannot use the Chrome tools, collect the raw numbers yourself in Chrome and pass them to the Haiku agent only for the evaluation.

Benchmarks: 3 s hold < 60 % critical (rebuild hook) · 60–72 % solid · > 72 % strong.
Avg % viewed < 45 % mid-video drop (more visual changes, open loop by second 12) · 45–65 % good · > 65 % strong.
Shares/views < 1.5 % weak · saves/views < 2 % weak · comments/views < 0.5 % weak.

Then update `state/channel_memory.md` (move proven rules to KEEP/KILL, add/close TEST hypotheses). Each change must cite the numbers.
Videos younger than 24 h: don't judge them yet.

## 2 · Produce today's video in **3D**  (model: **Opus**)
Spawn one Agent with `model: "opus"` and this brief: today's Keep/Kill/Test rules + "follow RUNBOOK section 2 (3D)".
Reference episode: `episodes/004-gum-3d-pilot` (episode.py + scenes3d.py) – read both before writing a new one.

1. **Topic + script** – rules of 2a below (FORMAT V3: gripping/debatable, 10–12 lines, ~70–95 words, 25–32 s, hook ≤ 10 words, loop ending).
   Choose topics that work with **objects / cross-sections / simple physics** (body inside views, everyday objects, "could X stop Y",
   "what if"): these look great in clean 3D. Avoid topics that need realistic humans or faces.
2. `mkdir episodes/<NNN>-<slug>`; write `episode.py` (copy 004's structure: META incl. pinned_comment, VOICE, SPEED, LINES, CAPS, TAIL,
   BG per shot, optional `overlay()`, `sfx_cues()`), then `python3 engine/composite3d.py episodes/<id> timeline` → frames per shot.
3. Write `scenes3d.py` with `build_shot(SHOT, N)` – one block per line/shot, built with `engine/b3d.py` helpers: `blob()` (glossy lumpy
   sphere), `cutter()` + `cutaway()` (cross-section of any mesh), `tube_from_points()`, `path_curve()` + `follow()` (object moving along a
   path), `text3d()` (3D words, max 2 words), `camera(loc, look, lens)` + keyframes, `stomach()/acid()/bubbles()/intestine()` anatomy props,
   `pop_in()`, materials in `M` (or `mat()` for new ones), and **`bake()` every static object** (otherwise render time explodes).
   **Full, illustrative frames (Lukas 2026-11-29: "the videos were very empty – make them fuller"):** every shot has
   (a) the main subject big in the upper 2/3, (b) context around it – `pedestal()` under floating objects, a `figure()` for scale/
   story (the person whose stomach/arm/… it is), comparison objects (e.g. coin, hand, ruler, second version of the thing),
   (c) background depth – `particles()` + `dof(cam, subject)`, (d) 1–2 `label()` words naming parts, plus a 2D `overlay()`
   (counter, arrow, %, timer) in at least 3 shots. No shot may show just one object on a plain backdrop.
   Rules: object already moving in frame 1; camera always drifting/pushing; something changes every 1.5–2.5 s; big subject in the
   upper 2/3 (captions sit at y≈1330); vary camera angles between shots; ≤ 50 objects per shot; avoid big transparent/glass areas
   (they triple render time – 004's acid shots took ~20 s/frame vs ~6 s elsewhere).
4. `python3 engine/composite3d.py episodes/<id> stills` → look at `build/stills.png` (Read tool). Fix framing/overlaps, re-run stills.
5. **Render**: `python3 engine/composite3d.py episodes/<id> render` – takes ~1.5–2.5 h. Run it with Bash `run_in_background` (timeout max)
   and poll every ~10 min with `sleep 590`. A background command is killed after 2 h: just start the same command again – it resumes
   where it stopped. Never reply/finish while it is still running.
6. `python3 engine/composite3d.py episodes/<id> test 1@0 5@30` (check captions/overlays), then `... build` → `build/final.mp4`,
   `build/upload.mp4` (< 3.6 MB for the browser upload), `build/contact.png` – look at contact.png before uploading.
7. Copy `build/upload.mp4` to `videos/video-<NNN>-<slug>.mp4` and commit it (episode build/ folders are git-ignored).
If the 3D render fails twice, fall back to the 2D engine (legacy section below) so the day still gets a video.

## 2-legacy · 2D engine (episodes 001–003; fallback only)

### 2a Topic + script
- Pick a topic from any category (backlog in channel_memory or your own idea) – vary categories, never repeat a topic from video_log,
  and give the two daily videos different categories unless the analytics clearly favour one.
- Verify the core fact with WebSearch; note the source (author, year). If the fact is shaky, pick another topic.
- **FORMAT V3 (from episode 004 on – read "FORMAT V3" + "Topics V3" in channel_memory first).** Gripping/debatable topic,
  10–14 lines, ~70–100 words (25–38 s), hook = question or bold claim ≤ 10 words, payoff at the end, last line flows back into line 1
  (seamless loop). Short, spoken, no filler ("In this video…"). Pinned comment = debate question.

### 2b Episode code
- **V3 look:** set `CAPTION_STYLE = "pop"`; use `studio_bg()` (vary the two gradient colours per topic) and big shaded close-up objects /
  cross-sections that fill the frame; cut or cutaway every 1.5–2.5 s; no top `ost()` plate except optionally in the hook; Mika only small.
  Older notes below about cream rooms / headline plates apply only to episodes 001–003.
- `cp -r episodes/002-doorway-effect episodes/<NNN>-<slug>` (engine-v2 reference); delete its `build/`; edit `episode.py`:
  META (id, topic, source, youtube_title ≤ 70 chars incl. "#shorts", youtube_description, tiktok_caption, both with 4 hashtags and a
  "Send this to someone who…" line, `fact_comment` – see 3b), LINES, CAPS (2–4 words per block, `*word*` = yellow highlight), TAIL, **remove DESIGN_DUR**,
  write 12 new scene functions `sN(c, t, D)` (t = seconds into the scene, D = scene length) and `SCENES`, and `sfx_cues`.
- Reuse `engine/lib.py`: `mika()`, `person()`, `bust()`, `head()`, `beam()`, `room()`/`GRID`, `stage()`, `classroom_bg()`,
  `classmates_desks()`, `ost()` (top headline, max 3–4 words), easing `eout/eback/einout/ebounce`, `cam()` for zooms.
  Add new props as functions inside the episode (or in lib.py if reusable).
- Rules: a new visual impulse every ≤ 3.5 s (zoom, pop, cut, counter…), something moving in frame 0 (no static first frame),
  numbers shown on screen, no text/key info in the lower third (y > 1380) except captions (floor/props there are fine), last scene ends on the exact first frame of scene 1
  (see 001's `s12` crossfade) so the loop is seamless. No real people, brands, logos or copyrighted characters.
- **Quality bar – "Liebe im Detail" (Lukas, 2026-11-27: videos must look more premium, more love in the details).** Every scene must pass:
  1. *Full frame*: no big empty areas. The subject fills the upper 2/3 (y 180–1380); floors/walls carry detail (skirting board, tiles,
     posters, plants, shelf, rug, cables, light patches). Below the caption pill: ground/props continue, never a flat empty strip.
  2. *Depth*: soft contact shadow under every figure/object, 2-tone shading on big shapes (lighter top, darker side/bottom), subtle
     background gradient + vignette, foreground element out of focus or overlapping now and then (parallax layer that moves faster).
  3. *Life*: characters never freeze – blink every 2–4 s, breathing bob, hair/hoodie-string sway, eyes follow the action; ambient motion
     in every scene (dust motes, steam, flicker, clock hand, swaying lamp, drifting clouds).
  4. *Transitions*: no plain hard cuts between scenes – use match cuts, whip pans with motion blur, zoom-throughs or wipes in the
     palette colours (≈ 0.25 s). Pops use squash & stretch + small overshoot; counters tick with a tick SFX.
  5. *Typography*: headline plate with drop shadow, words pop in one by one; numbers count up; key numbers get a little sticker/badge.
  6. *Sound*: every visual event has an SFX (whoosh on transitions, pop, tick, ding, paper, footsteps); room tone/ambience fitting the
     scene (cafeteria murmur, birds, hum) under the voice; music ducked under VO.
  7. *Polish pass*: before the full build look at ≥ 8 test frames at full size and list for each one thing that could be nicer – fix
     the top 5. Charts/infographics are illustrated objects (paper card, whiteboard, phone screen), never bare shapes on cream.
- **Engine features (v2, 2026-11-27)** – use these instead of hand-drawing flat shapes; `episodes/002-doorway-effect` is the reference:
  - *Free, automatic*: `person()/mika()/bust()/head()` get contact shadow, 2-tone shading, blink every 2–4 s, breathing, sway, eye
    saccades (driven by the global clock `lib.NOW`, cycles quantised to the loop → seam stays seamless; `idle=False` freezes, `seed=`
    varies timing). `ost()` has a drop shadow, squash pop and per-word pop-in; `caption()` has a shadow. run.py adds a vignette +
    paper-grain post pass (`POST = False` / `{'vig':…, 'grain':…}`) and ~0.27 s transitions between scenes with an auto whoosh.
  - *Episode options*: `TRANSITIONS = [...]` (n-1 entries: `whip`, `whipv`, `zoom`, `wipe`, `cut`; never at the loop seam),
    `AMBIENCE = [...]` one bed per scene (`room`, `cafe`, `birds`, `hum`, `clock`, `projector`, or `(name, gain)`), `TRANSITION_SFX`.
  - *Time*: `osc(f, phase)` seamless idle oscillator, `loop_drift(speed, length)` seamless scrolling, `blink_amt(seed)`, `rnd(...)`.
    Don't read `NOW` via `from lib import *` (stale copy) – use `osc()` / `lib.NOW`.
  - *Depth*: `contact_shadow`, `box_shadow`, `shaded_rrect`, `shaded_circle`, `shaded_path` (2-tone + outline), `tint(col, f)`,
    `blurred(col, a, sigma)`, `glow`, `with defocus(c, sigma, bounds):` (out-of-focus foreground layer, ~20 ms – use sparingly).
  - *Backgrounds*: `bg(c, top, bot)` gradient, `radial_bg`, `sunburst(..., rot=t*10)`, `wall(c, x0,y0,x1,y1, col, 'panel'|'dots'|'stripes')`,
    `floor(c, y, col, 'wood'|'tiles'|'carpet'|'concrete', scroll=)` (perspective floor + skirting + AO down to the bottom edge –
    fills the lower third), `skirting`, `rug`, `light_patch`, `window(...)` (drifting clouds, curtains), `desk_top` (top-down desk).
  - *Props*: `picture`, `plant`, `shelf`, `wall_clock` (ticking), `pendant_lamp` (swaying), `mug` (with `steam`), `pencil`,
    `sticky_note`, `backpack`, `sneakers`, `stopwatch`, `front_door(..., open_k, number=)`, `cloud`.
  - *Ambient*: `motes` (dust in light), `sparkles`/`sparkle`, `steam`, `speed_lines`, `dust_puff(c, x, y, u)`.
  - *Infographics*: `with card(c, x0,y0,x1,y1, 'paper'|'whiteboard'|'phone'|'clipboard'|'blueprint'|'screen', sk=, title=) as inner:`
    (shadowed container, content clipped inside), `sticker(text, x, y, size, bg, fg, sk=squash(u), shape='pill'|'circle'|'burst'|'tag')`
    for key numbers, `count(t, t0, dur, v0, v1)` count-up + `count_ticks(...)` → put `fx.tick()` at those times, `squash(u)` for
    squash & stretch pops.
  - *SFX* (sfx.py): `swoosh`, `popm(step)` (pentatonic pops – use rising steps for series), `tick`, `ding`, `paper`, `footsteps(n)`,
    `typing`, `crickets`, `drawer`, `camera_flash`, `boing`, `sparkle_fx`, `transition_whoosh(kind)`, `ambience(name, d)`.
  - Render cost ≈ 2 min per episode (≈ 60 ms/frame + 2-pass upload encode). upload.mp4 is a 2-pass encode that lands at ~3.5 MB.
- Check frames before the full build: `python3 engine/run.py episodes/<id> test 1@0.5 1@2.5 5@1 9@2 12@2` and look at the PNGs
  in `build/` (Read tool). Fix overlaps/cut-off text.
- Build: `python3 engine/run.py episodes/<id>` → `build/final.mp4`, `build/upload.mp4` (< 3.6 MB for browser upload), `build/contact.png`.
- Look at `contact.png`. Fix anything broken and rebuild once.

## 3 · Upload (Claude in Chrome, Lukas' logged-in Chrome)
Load the chrome-browser skill first. Use **build/upload.mp4**.
**Publish at ENGLISH prime time, not German** (Lukas, 2026-11-27). Times are fixed in US Eastern time (`America/New_York`):
- Slot A → **16:00 ET** (US after-school + UK evening 21:00) = 22:00 Berlin in winter.
- Slot B → **20:00 ET** (US prime time East, 17:00 Pacific) = 02:00 Berlin next day in winter.
Convert with `TZ=America/New_York date -d '...'` → Berlin for the platform schedulers (they show the account's time zone – check which
zone the scheduler displays and convert to that). Mind DST: in March/Oct–Nov the US–Berlin gap is 5 h for a few weeks.
Both slots of a run are the next upcoming 16:00 / 20:00 ET; if a slot is < 20 min away, take the next day's slot. Pending uploads from
earlier runs take the earliest free slots first; today's new videos then take the following free slots (max 2 videos per slot-day).
Use each platform's own scheduler so Lukas' PC needn't be on at publish time.
- **YouTube Studio** (studio.youtube.com): upload icon top right → `find` the hidden file-input → `file_upload` → title field (ctrl+a, type
  youtube_title) → description → "Nein, es ist nicht speziell für Kinder" → Weiter ×3 → Sichtbarkeit: **Planen** (date + time) or
  Öffentlich → Planen/Veröffentlichen. Copy the Shorts link into video_log.
- **TikTok Studio** (tiktok.com/tiktokstudio/upload): `find` the hidden file-input → `file_upload` → description (ctrl+a, type
  tiktok_caption; click outside to close hashtag suggestions) → "Wann veröffentlichen": **Zeitplan** (date + time) → Planen/Veröffentlichen.
  If a "veröffentlichen, bevor die Prüfung abgeschlossen ist?" dialog appears, confirm.
- If Chrome is not reachable: still build + commit both episodes, mark them `pending upload` in video_log; the next run uploads them first.
- Never claim an upload happened without seeing the platform's confirmation.

## 3b · Comments (Claude in Chrome, every run, after uploads) – Lukas, 2026-11-27
- **Fact comment (one per video, English):** as soon as a video is public (scheduled videos can't be commented before), post one comment
  from the channel account and **pin it**: "📚 The facts:" + 2–4 short sentences: what the study actually found (numbers), its limits /
  replication status, and the source (author, year, journal). Honest, no hype; if a later study weakened the effect, say so.
  Store the text in META `fact_comment` (episode agent writes it) and mark `fact comment ✓ YT/TT` in video_log.
- **Auto-reply:** open YouTube Studio → Kommentare and TikTok Studio → Kommentare; reply to every new comment on our videos since the
  last run (track the last handled date in video_log notes). English (or the commenter's language), 1–2 sentences, friendly, a little
  witty, on-topic; answer questions with the fact + source; thank people who share their own experience; correct misunderstandings politely.
  Never argue, never promise things, no links except the source name, nothing personal about anyone, no replies to minors' personal info.
  Spam, scams, hate or sexual comments: no reply – report/hide if the platform offers it, and list them for Lukas.
  Max ~30 replies per run; if more, prioritise questions and the newest. Log `replied: N (YT n / TT n)` in the run report.

## 4 · Commit + report
- Add rows to `state/video_log.md` (id, topic, hook type, scheduled time, links/status).
- `git add -A && git commit -m "Run <date>: <ids>" && git -c push.negotiate=true push`.
- Send Lukas one short German message: what was analysed (1–2 key numbers + the change), the two topics, upload status + times
  (Berlin + ET), comments (fact comments posted, replies count, anything flagged), anything that needs him (e.g. Chrome was closed). No long reports.
