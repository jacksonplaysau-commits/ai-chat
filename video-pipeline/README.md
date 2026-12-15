# How the "In this town…" videos are made

A guide for making these 3D story Shorts yourself, from an iPad, with no 3D software on your device.

---

## The short version

- **What they are:** vertical 1080×1920 story videos about 2½ minutes long. Blocky 3D characters live in a little town, and a narrator tells a strange-rule story ("In this town, everyone has a number above their head…") with captions, glowing number badges, music and a twist.
- **Who does the work:** Claude. You write (or pick) the idea, and Claude does the rest on its own cloud computer: it writes the script, builds the 3D scenes in Blender, records the voice, adds captions and music, and hands you the finished MP4.
- **What you need:**
  1. The **Claude app** on the iPad, signed in to a paid Claude plan.
  2. A **GitHub account**, plus Jackson's repo `jacksonplaysau-commits/ai-chat` (where all the code lives). Either:
     - **Fork it** (easiest): on github.com, open the repo and tap **Fork**. You get your own copy, and your videos won't mix with Jackson's.
     - Or ask Jackson to add you as a collaborator if you want to share one series.
  3. Connect GitHub to Claude: in the Claude app go to **Settings → Connectors → GitHub → Connect**, and allow your fork.

That's it. Nothing gets installed on the iPad.

---

## Making a video from the iPad (step by step)

1. Open the Claude app and start a new chat.
2. Paste this, changing the bits in CAPS:

> Use my GitHub repo **YOUR-NAME/ai-chat** (attach it with push access and clone it). Read `video-pipeline/README.md` and `video-pipeline/INSTRUCTIONS.md`, then run `video-pipeline/setup.sh`.
> Make ONE "In this town…" video, about 2:20–2:30 long, with this idea: **IN THIS TOWN, YOUR SHADOW SHOWS WHAT YOU'RE AFRAID OF** (or: "pick a new premise yourself").
> Show me the script and a low-res contact sheet of the shots before the full render. When it's done, send me the MP4 and push it to `videos/` with an entry in `videos/INDEX.md`.

3. Claude will show you the **script** first. Ask for changes ("make the twist darker", "add a dog character", "shorter").
4. Then it shows a **contact sheet**, a grid of every shot at low quality. Check that everyone is in frame and point out anything weird ("shot 7, the kid is cut off").
5. The full render takes **about 40–50 minutes** for a 2½-minute video. You can leave the app and come back.
6. You get the MP4 in the chat. Tap it to save it to Photos or Files, then upload it to YouTube or TikTok from the iPad.

**Tips**
- One video per chat works best. Long chats get slow.
- If Claude stops halfway (it can only run about 10 minutes at a time per step), just say **"keep going"**.
- If the iPad says it can't download the file, ask Claude to push the video to the repo and open the "raw" link in Safari.

---

## Writing a good story

Every video follows the same recipe:

1. **Hook (line 1):** "In this town, …" plus one strange rule that can be *shown above people's heads*: a number, a word, a timer, a colour. The app animates these as glowing badges.
2. **Setup:** who has a weird value (the narrator usually has a bad or odd one).
3. **Stakes:** an extra rule that makes it matter ("if it hits zero by your birthday, the town forgets you").
4. **Attempts:** 2–3 things the narrator tries. Each one fails or escalates.
5. **Turn:** a new character or discovery changes everything.
6. **Twist:** the rule wasn't what everyone thought.
7. **Payoff:** a warm, funny or eerie last line, then the outro ("Would you say hi? / Follow for more").

Rules: **30–36 short lines**, about **350 words**. Keep it kid-friendly: no violence, no real people, no brand names. Don't write "Roblox" or "Robux" anywhere, and no logos. The characters are original blocky avatars (a Roblox-*style* look is fine; their actual logo or default "noob" avatar is not).

Premises already used (don't repeat): friend count · lie counter · people thinking about you · future-job word · best-friend timer. The current list is in `videos/INDEX.md`.

---

## How it works under the hood (reference)

You don't need this to make videos, but it's what Claude follows. It's also handy if you ever run it on a PC or Mac.

### Pipeline
```
story.json ──► make_video.py tts    ──► voice.wav + lines.json   (Kokoro TTS, voice "am_adam")
           ──► sets.py              ──► shots/sNN.png + heads.json (Blender, one still per line)
           ──► make_video.py music  ──► mix.wav                   (synth music, ducked under voice)
           ──► make_video.py render ──► final .mp4                (camera moves, badges, captions)
```

### Files
| File | What it does |
|---|---|
| `avatar.py` | Builds the blocky characters, the street set and the lighting |
| `sets.py` | All the sets (street, school, cafe, bedroom, mirror, field, treehouse) and renders one shot per story line |
| `make_video.py` | Voice, music, compositing (zooms, shake, badges, captions, title cards, outro) and final encode |
| `setup.sh` | Installs everything on a fresh Linux machine |
| `INSTRUCTIONS.md` | The exact checklist the daily automatic run follows |
| `stories/*.json` | One file per video, the whole script and shot list |

### The characters
Each avatar is built from rounded boxes: legs, torso, arms with hands, a cube head and a hair block (styles `flat`, `spike`, `long`, `pony`, optional `cap`). Faces are small black spheres for eyes, plus a curved row of dots for the mouth. Expressions: `neutral`, `happy`, `sad`, `shock`.
Poses rotate the shoulders, hips and neck: `idle walk run wave cheer pose sad shock point hands_hips sit sitsad goalie`.
Ready-made outfits: `ME` (blue hoodie, the narrator), `LEO` (orange, spiky hair), `JAY` (purple + yellow cap), `COOL0`, `COOL1`, `CROWD0`–`CROWD6`. Make a new look with e.g. `{"base":"LEO","hair":"ff3df0","style":"long"}`.

### Rendering
Blender (Python module `bpy` 5.x), **Cycles** renderer, 864×1536, 20 samples with denoising, "Standard" colour. About 40 s per shot on a 2-core cloud CPU. Shots are still images. The motion (slow zoom, pan, camera shake, flash cuts) is added afterwards, which keeps it fast.

### Story file format (`stories/NNN-slug.json`)
```json
{
  "slug": "006-shadow-fears",
  "title": "In this town, your shadow shows your biggest fear… 😨 #shorts",
  "description": "…", "tags": ["roblox story", "in this town"],
  "mood": "mystery", "speed": 0.95,
  "outro": ["WHAT'S YOUR SHADOW?", "FOLLOW FOR MORE"],
  "lines": ["In this town, …", "…"],
  "shots": [
    {"set": "street", "args": [0.2],
     "chars": [{"key": "me", "outfit": "ME", "x": 0, "y": 0, "rz": 0, "face": "sad", "pose": "sad"}],
     "cam": [[0, -8.5, 4.4], [0, 0, 4.4], 45],
     "badges": {"me": {"label": "0", "color": "grey", "anim": "pop"}},
     "card": "DAY 1", "shake": 0, "tint": null}
  ]
}
```
- **Exactly one shot per line.**
- `set` args: street = dusk 0–1, school = dark 0–1, bedroom/treehouse = night true/false.
- Camera presets: close-up `[[±1,-8.5,4.4],[x,0,4.4],45]` · two-shot `[[0,-12,4],[0,0,3.6],40]` · cafe pair `[[0,-12,6],[0,0,3.8],38]` · wide `[[0,-16,5],[0,0,3.6],32]`.
- Keep characters at least 3.2 apart sideways. People seated at the cafe table use `y 0.2, z 0.1, pose sit`.
- Badge colours: `grey green gold red blue white purple pink`. Animations: `pop`, `pulse`, `fade`, `dashed`, `flicker:0:1`, `count:999:2`, `change:12:13`.
- `card` = a title at the top for about 2.5 s. `tint` = `sepia` (flashback) or `dark`.

### Commands
```bash
cd video-pipeline && ./setup.sh
W=~/work/006; mkdir -p $W
python3 make_video.py tts    stories/006-x.json $W
python3 sets.py              stories/006-x.json $W/shots --low      # quick preview (216×384)
python3 sets.py              stories/006-x.json $W/shots            # full quality
python3 make_video.py music  stories/006-x.json $W
python3 make_video.py stills stories/006-x.json $W 10 40 90         # check frames at those seconds
python3 make_video.py render stories/006-x.json $W ../videos/006-x.mp4
```

### Running on a real computer (optional, much faster)
On a PC or Mac with Python matching the `bpy` wheel (bpy 5.3 uses Python 3.13), ffmpeg, and the free "Archivo Black" font from Google Fonts:
`pip install bpy kokoro-onnx soundfile cairocffi numpy pillow`. Download the two Kokoro model files listed in `setup.sh` into `video-pipeline/models/`.
To render on a graphics card, set `GPU=HIP` (AMD), `GPU=CUDA`/`OPTIX` (NVIDIA) or `GPU=METAL` (Mac) before `python3 sets.py …`. This switch hasn't been tested yet.

### Publishing
Upload the MP4 as a YouTube Short (vertical and under 3 minutes counts as a Short) with the title, description and tags from the story file. It already has captions burned in, so don't add auto-captions on top.
