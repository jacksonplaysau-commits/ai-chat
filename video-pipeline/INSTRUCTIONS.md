# "In this town…" Shorts pipeline — instructions for each scheduled run

Goal of a run: make **3 new ~2:20–2:30 vertical story videos**, put them in `videos/` with their
upload details in `videos/INDEX.md`, and push. **Do not publish anything** — the owner's Duet
publishes from `videos/INDEX.md`. Stop once the index lists 25 videos in total.

## 1. Setup (fresh machine every run)
```
# attach + clone the repo with push access (add_repo jacksonplaysau-commits/ai-chat, access push)
cd <clone>/video-pipeline && ./setup.sh
```
Font: captions use "Archivo Black" (check `fc-list | grep -i archivo`).

## 2. Pick the next numbers and premises
Read `videos/INDEX.md`. Next number = last + 1 (3 digits). Read the "Premises used" list there and
pick 3 **new** premises. Each one:
- opens with "In this town, …" + one strange rule (a number/label/timer/colour above heads works
  best because the pipeline animates badges);
- has a mid-story turn and a real twist in the last 3–4 lines, then a warm or eerie ending;
- 30–36 short narration lines, ~340–380 words total (≈ 2:20–2:30 at speed 0.95). Use the length for a
  real plot: setup, 2–3 escalating attempts or reveals, a mid-story turn, a twist, then a payoff.
  Check `voice seconds` after tts: aim for 135–147 s; add or trim lines if outside that;
- kid-safe: no violence, death, romance, real people, brands, "Roblox"/"Robux" words or logos.
  Characters are original blocky avatars.

## 3. Write `stories/NNN-slug.json` (copy `stories/002-lie-counter.json` as the model)
Top level: slug, title (≤100 chars, ends "#shorts"), description, tags, mood (sad|mystery|happy),
speed (0.95), outro [line1, line2], lines[], shots[] — **exactly one shot per line**.

Shot: `{"set", "args", "chars", "cam", "badges", optional "card", "shake" (0–7), "tint" (sepia|dark)}`
- sets: `street [dusk 0..1]`, `school [dark 0..1]`, `cafe []`, `bedroom [night true/false]`,
  `mirror []`, `field []`, `treehouse [night true/false]` (deck height z=8.0 for chars on it).
- char: `{"key","outfit","x","y","rz","face","pose","z"}` — outfits: ME, LEO, JAY, COOL0, COOL1,
  CROWD0..CROWD6 or a dict like `{"base":"LEO","hair":"ff3df0","style":"long","cap":"d62828"}`
  (style flat|spike|long|pony). faces: neutral happy sad shock. poses: idle walk run wave cheer pose
  sad shock point hands_hips sit sitsad goalie. rz 0 = facing camera. Keep chars ≥3.2 apart in x.
  Seated at the cafe table: y 0.2, z 0.1, pose sit/sitsad.
- cam `[[loc],[target],lens]`: close-up `[[±1,-8.5,4.4],[x,0,4.4],45]`; two-shot
  `[[0,-12,4],[0,0,3.6],40]`; cafe pair `[[0,-12,6],[0,0,3.8],38]`; wide `[[0,-16,5],[0,0,3.6],32]`.
- badges per char key: `{"label","color","glow","anim","color2"}`; colors grey green gold red blue
  white purple pink; anim none|pop|pulse|fade|dashed|flicker:A:B|count:A:B|change:A:B.
- card: short title text shown at the top for ~2.5 s ("DAY 3", "$40", "3 YEARS AGO").

## 4. Make it (W = /home/claude/work/NNN; keep each foreground command under 10 min)
```
python3 make_video.py tts   stories/NNN-slug.json $W
python3 sets.py             stories/NNN-slug.json $W/shots --low      # ~1 min preview
```
Paste the 216×384 previews into one contact sheet and LOOK at it: every speaker in frame,
nobody cut in half or overlapping, faces visible. Fix the JSON and re-preview until right.
```
nohup python3 sets.py stories/NNN-slug.json $W/shots > $W/render.log 2>&1 &   # ~40 s per shot, ~25 min total
# poll render.log until every shot is listed
python3 make_video.py music  stories/NNN-slug.json $W
python3 make_video.py stills stories/NNN-slug.json $W <3-4 times mid-shot>   # look at them
nohup python3 make_video.py render stories/NNN-slug.json $W ../videos/NNN-slug.mp4 > $W/final.log 2>&1 &  # ~8 min; poll final.log for 'wrote'
```

## 5. Record and push after EACH video
Append a section to `videos/INDEX.md` (format below), then
`git add -A && git commit -m "Add video NNN" && git -c push.negotiate=true push origin HEAD`.

```
## NNN — <slug>
- file: videos/NNN-slug.mp4  (raw: https://raw.githubusercontent.com/jacksonplaysau-commits/ai-chat/main/videos/NNN-slug.mp4)
- status: ready to publish
- title: …
- description: …
- tags: …
```
Also add the premise to the "Premises used" list at the top. End the run with a short summary
of the 3 videos made.
