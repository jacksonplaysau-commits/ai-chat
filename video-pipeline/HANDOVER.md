# Handover: Jackson's "In this town…" Shorts series

You're taking over this project from another Claude session. This file is everything it learned:
what exists, how it works, how to run it, and the mistakes already made so you don't repeat them.

## 1. About Jackson and how to work with him
- Goes by Jacks. Developer and content creator, currently in Japan (Asia/Tokyo time).
- Direct and terse, and wants things done rather than explained. Do the work, report in a few lines.
- He writes fast with typos ("vidq" = vidIQ, "coet" = Code). Read for intent.
- His younger brother (9) wants to make videos too. Keep everything kid-safe. The brother uses a
  free-plan Claude with the skill described in section 8.

## 2. The series
- Vertical 1080×1920 YouTube Shorts, **about 2:20–2:30**, original blocky 3D "Roblox-style" avatars
  (no Roblox logo, name or default avatar, and never the words "Roblox"/"Robux" in the video itself).
- Format: "In this town, [strange rule shown ABOVE people's heads: number, word, timer]…". The narrator
  has an odd value, tries to change it, a twist reveals what the rule really meant, and it ends warm,
  funny or eerie.
- Recurring cast: narrator (blue hoodie, outfit `ME`), Leo (orange, spiky hair, `LEO`), Jayden (purple
  + yellow cap, loud, lies a lot, `JAY`), crowd kids.
- Goal: **25 videos** total, posted **one per day**, public, on his YouTube channel **P3RL_**
  (@p3rl_5347, vidIQ platformAccountId `UCprY8JIQ76jvXtNBMGsGKRA`).

## 3. Where everything lives: GitHub repo `jacksonplaysau-commits/ai-chat` (public)
| Path | What |
|---|---|
| `videos/INDEX.md` | **Source of truth.** Every video: file, status (`ready to publish` / `published <url>` / `skip …`), title, description, tags, pinned comment. Also the "Premises used" list. |
| `videos/NNN-slug.mp4` | Finished videos (raw URL: `https://raw.githubusercontent.com/jacksonplaysau-commits/ai-chat/main/videos/<file>`) |
| `videos/shots/<id>/` | 270×480 JPEG of every shot + `lines.json` (for the dashboard) |
| `videos/progress.json` | Live progress of the current batch (for the dashboard) |
| `video-pipeline/INSTRUCTIONS.md` | **Exact checklist for making a video, including the engagement playbook. Follow it.** |
| `video-pipeline/README.md` | Human guide + full technical reference (story JSON format, sets, poses, cameras, badges) |
| `video-pipeline/stories/*.json` | Every story so far (best models: `003`–`007`, `002L`) |
| `video-pipeline/*.py, setup.sh` | The pipeline code |
| branch `monitor` | The "ITT Studio" dashboard app (see section 7) |

Repo access: attach it with add_repo (owner `jacksonplaysau-commits`, repo `ai-chat`, access `push`).
Always `git pull --rebase origin main` before pushing; other scheduled tasks push to the same branch.

## 4. How a video is made (summary; INSTRUCTIONS.md has the detail)
1. `cd video-pipeline && ./setup.sh` installs Blender (`bpy`), Kokoro TTS + its model files, cairocffi
   and the font.
2. Write `stories/NNN-slug.json`: 30–36 lines, **exactly one shot per line**, each shot = set,
   characters, camera, badges, plus optional `card` (top title), `ask` (comment bubble), `shake`, `tint`.
3. `make_video.py tts` makes the voice (Kokoro "am_adam", speed 0.95). Aim for 135–147 s.
4. `sets.py … --low` gives a quick 216×384 preview of every shot. **Look at a contact sheet and fix
   framing before the full render.**
5. `sets.py` full render: Blender Cycles, 864×1536, 20 samples + denoise, about 40 s per shot, about
   25 min per video. Run it with `nohup` in the background and poll the log (a foreground command
   gets cut off at about 10 min).
6. `make_video.py music` makes a synth bed ducked under the voice. `stills` lets you check composited
   frames. `render` makes the final MP4 (about 8 min, also in the background).
7. Add the INDEX.md entry, then commit and push after **each** video.

## 5. Engagement playbook (Jackson asked for this; every new video must follow it)
Hook in the first 2 s (strangest fact first + a 2–4 word `card` teasing the twist) · open loop by
line 3 · `ask` comment bubble 40–60% through ("Would YOU have lied?") · one arguable choice ·
twist in the last 20% · ending that loops into the opening · binary outro question ("YES OR NO?",
"TEAM LEO OR TEAM JAY?") · lines ≤ 12 words · title ≤ 60 chars with a curiosity gap and no spoiler ·
description opens with the question · a `pinned comment` in INDEX.md. Never misleading titles, fake
giveaways or "like if…" begging.

## 6. Publishing
- Upload: `vidiq_video_upload` with the raw GitHub URL, then `vidiq_social_post_draft_create` (YouTube,
  the account above, title/description/tags from INDEX.md, **privacyStatus public**), show Jackson,
  and publish only after his yes. One per day, 24 h apart.
- vidIQ free plan limits: **3 YouTube uploads per day** (resets at midnight Pacific). Credits: only
  about 25 left until 14 Jan 2027, so don't spend credits on stats or captions.
- Don't add vidIQ's 10-credit captions: videos already have burned-in captions (it once got added by
  accident and had to be swapped back).
- After publishing, change that video's INDEX.md status to `published <youtube url>` and push.
- Pinned comment: vidIQ can't pin. Tell Jackson the text so he can pin it in the YouTube app.

## 7. Scheduled tasks and the dashboard
- **"In This Town video batch"** (trig_01WUxgsQiVrGrveUwFAGzYQK): daily 9:35 AM Tokyo, makes 3 videos
  (about 2 h), never publishes, stops at 25. If you replace it with your own, pause this one first so
  there aren't two makers.
- **"In This Town: line up new Shorts"** (yours): hourly 9–21, drafts new ready videos, asks for a yes.
- Dashboard app "ITT Studio": https://raw.githack.com/jacksonplaysau-commits/ai-chat/monitor/index.html
  (installable on his Android phone). It reads INDEX.md + progress.json + shots from the repo. Stats
  tab: live views/likes from `https://returnyoutubedislikeapi.com/votes?videoId=<id>` (free, no
  credits), with history stored on his phone.

## 8. Status as of 16 Dec 2026
- Published: 001 friend-number, 003 thinking-of-you, 004 question-marks, 005 frozen-timer.
- Ready to publish: 002L lie-counter-long (2:30 remake), 006 zero-percent, 007 secret-count.
- Skipped: 002 (50 s original, replaced by 002L).
- 8 of 25 made. At 3 per day, the batch finishes around 22 Dec.
- His brother has the skill `in-this-town-videos` (a packaged copy of this pipeline). On the free plan
  it falls back to a basic eSpeak voice (Kokoro's model download is blocked there) and offers a
  1-minute version because of usage limits.

## 9. Lessons learned (don't repeat these)
- Characters closer than about 3.2 units in x overlap their arms. Seated cafe characters hide behind
  the table if the camera is too high or far: use `[[0,-12,5],[0,0,4],34]` for a full table.
- The treehouse roof used to cut off heads; it's fixed (roof at z 14.9, characters on deck z 8.0,
  camera about `[[1.5,-13,11.5],[0,1.5,11.2],34]`).
- Badge positions come from each avatar's root object + 6.1 up, not the head mesh (that gave stale
  positions).
- Use the "Standard" view transform. AgX washed every colour out.
- 2:30 is long for Shorts. If retention is poor in the stats, suggest testing 60-second cuts.
- Claude-hosted artifacts can't call outside APIs, which is why the dashboard is hosted from the repo.
- Never push to main without `pull --rebase`, or a running batch's push will be rejected.
