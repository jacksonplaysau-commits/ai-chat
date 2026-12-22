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
**Scripts first:** if `finished-scripts/` has `.md` scripts (not in `used/`), use them oldest first as
this run's stories: keep the rule, title idea and plot, and improve weak lines (hook, pacing, the 2b
playbook below), staying at 30–36 lines. After that video is pushed, `git mv` the script into
`finished-scripts/used/`. Only when none are waiting, pick premises as below.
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

## 2b. Engagement playbook (REQUIRED for every video: the goal is comments, rewatches and follows)
1. **Hook in the first 2 seconds.** Line 1 opens with the strangest fact, mid-action, never slow setup
   ("In this town, a number counts every lie you've ever told. Mine just hit ONE."). Shot 0 gets a
   `card` of 2–4 words teasing the twist ("MINE WAS ZERO", "MINE WAS FROZEN").
2. **Open loop by line 3.** Promise a payoff the viewer must stay for ("…and that's how I found out
   what Leo really was."). Pay it off in the last 20%.
3. **Debate question mid-video.** One shot about 40–60% through gets `"ask"`: a short question
   (≤ 32 characters) everyone has an answer to: "Would YOU have lied?", "What number would YOU have?",
   "Who's lying? Comment!". It shows as a bouncing comment bubble during that shot.
4. **One arguable choice.** Give a character a decision viewers will split on (lie or tell the
   truth, trust or not, forgive or not). Arguing in the comments is the best engagement there is.
5. **Twist in the final 20%, then a loop.** Make the last line flow back into the first line so a
   replay feels seamless (rewatches count heavily for Shorts).
6. **Outro = a binary question.** `outro[0]` is a one-tap answer like "YES OR NO?", "TEAM LEO OR
   TEAM JAY?" or "WHAT'S YOUR NUMBER?". `outro[1]` is "FOLLOW FOR PART 2" only when there is a real
   sequel hook, otherwise "FOLLOW FOR MORE".
7. **Pacing.** No line longer than ~12 words; every shot changes something (camera, character, badge).
8. **Packaging.** Title ≤ 60 characters before "#shorts": curiosity gap, no spoiler, starts with
   "In this town". Description's first line = the debate question; then 3–5 hashtags.
   Add a `pinned comment` line to the INDEX entry: a question from the creator to pin under the
   video, e.g. "What would YOUR number be? 👇 I'm replying to everyone today."
9. **Never:** misleading titles, fake giveaways, "like if…"/"subscribe or…" begging. YouTube
   demotes engagement bait that misleads; honest questions are fine.

## 3. Write `stories/NNN-slug.json` (copy `stories/002-lie-counter.json` as the model)
Top level: slug, title (≤100 chars, ends "#shorts"), description, tags, mood (sad|mystery|happy),
speed (0.95), outro [line1, line2], lines[], shots[] — **exactly one shot per line**.

Shot: `{"set", "args", "chars", "cam", "badges", optional "card", "ask" (comment bubble), "shake" (0–7), "tint" (sepia|dark)}`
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

- **More places and camera angles** (added 19 Dec):
- 20 more places (video-pipeline/places.py), each args [t, p]: t 0 day / 1 dusk (indoor: evening) / 2 night,
  p palette 0–2. Outdoor: park beach playground funfair snowstreet forest rooftop station harbour.
  Indoor: pool library bus classroom supermarket hospital kitchen livingroom cinema museum gym.
  video-pipeline/places.json lists 149 named versions (e.g. "funfair-night-2" = set funfair, args [2,1]).
  Keep characters in x -8..8, y -3..2 in these places.
- cam: either {"angle": NAME, "on": [x, y]} from the 616-angle library (video-pipeline/angles.json; frames the
  character standing at x,y), or [[loc],[target],lens]: close-up [[±1,-8.5,4.4],[x,0,4.4],45]; two-shot [[0,-12,4],[0,0,3.6],40];
  cafe pair [[0,-12,6],[0,0,3.8],38]; wide [[0,-16,5],[0,0,3.6],32]

- **Props, hats, paper boats, exposure** (added 21 Dec):
  - shot `"props": [{"type":"dining","at":[0,0,0],"xs":[0]}]`: types in props.py (dining, plate, broccoli, pea, carrot,
    cake, lamp, dog, pancakes, bell, paperboat, letter, cafe shop front, boxes, text, hat, tree, lighthouse).
    `dining` puts a table in front of people seated at y 0.2, z 0.1 (pose sit). A held prop goes at about [1.5,-2.2,3.5] with pose point.
  - outfit extras: `"locks":1` (long hair visible from the front), `"beanie":"e63946","beanie_h":1.7` (woolly hat).
    char `"badge_z"` raises that character's badge (default 6.1; use 7.2+ to stagger wide word badges or clear a hat).
  - badge `{"boat": level}` or `{"boat": [from, to]}` draws a paper boat in a pool (1 floats, 0 is under water).
  - badge `{"bulb": lit}` / `{"bulb": [from, to]}` draws a light bulb (0 dark dusty glass, 1 lit; `"color"` = glow colour,
    `"flicker": 1` makes it blink, `"at"`/`"over"` = when the change starts / how long it takes, as fractions of the shot).
    badge `{"balloon": size}` / `{"balloon": [from, to], "color": "red"}` draws a balloon tied above the head (0.35 grape, 3 huge).
    Big balloons need headroom: aim the camera ~1.5 higher so the head sits mid-frame. (added 22 Dec)
  - shot `"exposure"`: use -0.9 for street/playground/park/field/beach/funfair (they wash out at 0), about -1.7 for snowstreet.

## 3b. Shot bot: plan varied shots (REQUIRED before writing shots[])
Old videos reuse the same 3 framings (two-shot and ±close-up) for most lines. Before writing shots[],
plan them as a shot list (line → set, framing, angle, who, why) and follow these rules:
- Prefer library angles: {"angle":"CU-low-L30","on":[x,0]}. Names are FRAMING-HEIGHT-DIRECTION:
  framings ECU BADGE CU MCU MS FS WS EWS; heights worm low eye high bird; directions F, L15..L90, R15..R90
  (side views), L120 L150 R120 R150 B (from behind, close framings only). OTS-{wide|mid|tight}-{low|eye|high}-{L|R}
  is over the shoulder of a second character standing 3.6 to that side of "on", turned to face them
  (rz -90 on the left, 90 on the right; turn the subject ~45 toward them). In indoor places use only
  angles with "indoor": true in angles.json (others can end up behind a wall).
- cam is also free: [[x,y,z],[target x,y,z],lens], camera looks from -y toward +y. Use at least 7 different
  framings per video, and never the same framing (same cam) on more than 2 lines in a row.
- Framing menu: extreme close-up on a face or badge (lens 70–85, camera ~5 away); close-up; over-the-
  shoulder (camera behind one character's shoulder, e.g. [[x+1.2,y-3,4.6],[other x,0,4.2],50]);
  two-shot; wide establishing shot (lens 24–28, camera high z 7–9 looking down) at the start and when the
  set changes; low angle looking up (z 1.2–2, target 4.5) for brave or big moments; high angle looking
  down (z 9–12) for lonely or small moments; side view (camera at x ±10, y 0); top-down (z 16, target
  just below) for crowds or reveals.
- Match shot to story beat: hook = badge extreme close-up or strange wide; stakes = low angle; failed
  attempts = quick changes of angle plus shake; twist = slow push-in (close-up after a wide); payoff =
  pull back to wide.
- Use at least 4 different sets or place versions (the 20 extra places count), crowd outfits in wide shots, and
  tint or shake on 3–5 shots. Every 6–8 lines, cut to a reaction shot of a side character.
- Check before rendering: python3 -c "import json,sys;s=json.load(open(sys.argv[1]))['shots'];c=[str(x['cam']) for x in s];r=max(len(list(g)) for _,g in __import__('itertools').groupby(c));print(len(set(c)),'framings,',len(set(x['set'] for x in s)),'sets, longest repeat',r)" stories/NNN.json
  Aim for ≥7 framings, ≥4 sets, longest repeat ≤2. Fix and re-check if not.
- Known problems from earlier builds: BADGE-* angles on a seated character, at the cafe or in livingroom
  places came out as empty frames, and OTS-* angles sometimes hid the subject; use CU/MCU there.
  "bird" angles from the side come out rotated; prefer high-* for those.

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
- pinned comment: …
```
Also add the premise to the "Premises used" list at the top. End the run with a short summary
of the 3 videos made.
