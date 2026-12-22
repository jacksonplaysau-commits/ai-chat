"""Story JSON -> finished vertical video.

Usage (run from this folder, WORK is a scratch folder for one video):
  python3 make_video.py tts    STORY.json WORK          # voice.wav + lines.json
  python3 make_video.py silent STORY.json WORK          # no-voice mode: captions timed to reading speed
  python3 sets.py              STORY.json WORK/shots [--low] [shot numbers]   # Blender shots
  python3 make_video.py music  STORY.json WORK          # mix.wav (music under voice)
  python3 make_video.py stills STORY.json WORK t1 t2 ...  # check frames -> WORK/check_*.png
  python3 make_video.py render STORY.json WORK OUT.mp4  # final video
"""
import json, math, os, subprocess, sys

W, H, FPS = 1080, 1920, 30
FONT = "Archivo Black"
HERE = os.path.dirname(os.path.abspath(__file__))
COL = dict(grey='7d7d8a', green='22c55e', gold='ffb703', red='ef3b3b', blue='3b82f6', white='f2f2f2', purple='8b5cf6', pink='ec4899')

def hexc(h): h = COL.get(h, h).lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(lerp(a, b, t) for a, b in zip(c1, c2))

# ---------------- voice ----------------
def tts(story, work):
    """Kokoro voice if its model files are present, otherwise the basic eSpeak voice (pip-only, works offline)."""
    import numpy as np, soundfile as sf
    have = os.path.exists(f"{HERE}/models/kokoro.onnx") and os.path.exists(f"{HERE}/models/voices.bin")
    if have:
        from kokoro_onnx import Kokoro
        k = Kokoro(f"{HERE}/models/kokoro.onnx", f"{HERE}/models/voices.bin")
        speak = lambda line: k.create(line, voice=story.get("voice", "am_adam"), speed=story.get("speed", 1.0), lang="en-us")
    else:
        sys.path.insert(0, HERE); import basic_voice
        rate = int(150 * story.get("speed", 1.0) / 0.95)
        speak = lambda line: basic_voice.say(line, rate=rate)
        print("Kokoro model missing -> using the basic voice")
    out, meta, t, sr = [], [], 0.3, None
    for i, line in enumerate(story["lines"]):
        a, sr = speak(line)
        if not out: out.append(np.zeros(int(sr * 0.3), dtype=np.float32))
        pad = np.zeros(int(sr * 0.5), dtype=np.float32)
        meta.append({"i": i, "text": line, "start": t, "dur": len(a) / sr})
        out += [a.astype(np.float32), pad]; t += (len(a) + len(pad)) / sr
    sf.write(f"{work}/voice.wav", np.concatenate(out), sr)
    json.dump(meta, open(f"{work}/lines.json", "w"), indent=1)
    print("voice seconds", round(t, 1))

def silent(story, work):
    """No narrator: time each line for comfortable reading, write a silent voice.wav."""
    import numpy as np, soundfile as sf
    sr = 24000; meta = []; t = 0.3
    for i, line in enumerate(story["lines"]):
        d = max(1.8, 0.36 * len(line.split()) + 0.8)
        meta.append({"i": i, "text": line, "start": t, "dur": d}); t += d + 0.5
    sf.write(f"{work}/voice.wav", np.zeros(int(t * sr), dtype=np.float32), sr)
    json.dump(meta, open(f"{work}/lines.json", "w"), indent=1)
    print("video seconds (no voice)", round(t, 1))

# ---------------- music ----------------
MOODS = {  # chord roots (midi) per bar
    'sad': [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]],
    'mystery': [[50, 53, 57], [46, 50, 53], [48, 51, 55], [45, 49, 52]],
    'happy': [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]],
}
def music(story, work):
    import numpy as np, soundfile as sf
    L = json.load(open(f"{work}/lines.json")); dur = L[-1]['start'] + L[-1]['dur'] + 3.2
    sr = 44100; t = np.arange(int(dur * sr)) / sr; out = np.zeros_like(t)
    n = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = MOODS.get(story.get("mood", "sad"), MOODS['sad']); bar = 4.0
    for bi in range(int(dur / bar) + 1):
        ch = prog[bi % 4]; s = int(bi * bar * sr); e = min(len(t), int((bi + 1) * bar * sr) + sr)
        if s >= len(t): break
        tt = t[s:e] - bi * bar
        env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) * 3)
        for m in ch:
            f = n(m); out[s:e] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(2 * np.pi * f * 1.003 * tt))
        out[s:e] += 0.06 * env * np.sin(2 * np.pi * n(ch[0] - 12) * tt)
        for k in range(8):
            a = int((bi * bar + k * 0.5) * sr); b = min(len(t), a + int(1.2 * sr))
            if a >= len(t): break
            x = np.arange(b - a) / sr
            out[a:b] += 0.035 * np.exp(-x * 4) * np.sin(2 * np.pi * n(ch[k % 3] + 12 + (12 if k % 4 == 3 else 0)) * x)
    d = int(0.23 * sr); wet = np.zeros_like(out); wet[d:] += out[:-d] * 0.35; wet[2 * d:] += out[:-2 * d] * 0.15
    mus = (out + wet) * np.minimum(1, t / 2) * np.minimum(1, (dur - t) / 2.5)
    v, vsr = sf.read(f"{work}/voice.wav")
    vr = np.interp(np.arange(int(len(v) / vsr * sr)) / sr, np.arange(len(v)) / vsr, v)
    voice = np.zeros_like(mus); m = min(len(vr), len(voice)); voice[:m] = vr[:m]
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, 'same'); duck = 1 - 0.45 * np.clip(env * 12, 0, 1)
    final = voice + mus * duck * 0.9; final /= max(1e-6, np.abs(final).max()) / 0.9
    sf.write(f"{work}/mix.wav", final.astype(np.float32), sr)

# ---------------- compositing ----------------
class Comp:
    def __init__(self, story, work):
        import cairocffi as cairo
        self.cairo = cairo
        self.S = story; self.work = work
        self.L = json.load(open(f"{work}/lines.json"))
        self.HEADS = json.load(open(f"{work}/shots/heads.json"))
        self.END = self.L[-1]["start"] + self.L[-1]["dur"] + 3.2
        self.IMG = {}

    def rpath(self, c, x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

    def text(self, c, s, x, y, size, col, stroke=None, sw=0, align='c', alpha=1):
        c.select_font_face(FONT); c.set_font_size(size)
        xb, yb, w, h, xa, ya = c.text_extents(s)
        c.move_to(x - (w / 2 + xb) if align == 'c' else x, y - (h / 2 + yb)); c.text_path(s)
        if stroke:
            c.set_source_rgba(*stroke, alpha); c.set_line_width(sw); c.set_line_join(self.cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgba(*col, alpha); c.fill()
        return xa

    def badge(self, c, x, y, s, lab, col, glow=0, scale=1, alpha=1, dashed=False):
        if scale <= 0.01 or alpha <= 0.01: return
        c.save(); c.translate(x, y); c.scale(s * scale, s * scale)
        lab = str(lab); c.select_font_face(FONT); c.set_font_size(50)
        w = max(c.text_extents(lab)[4] + 48, 92); h = 76
        if dashed:
            self.rpath(c, -w / 2, -h / 2, w, h, h / 2); c.set_dash([10, 8]); c.set_line_width(5)
            c.set_source_rgba(1, 1, 1, 0.85 * alpha); c.stroke(); c.set_dash([])
            self.text(c, lab, 0, 0, 50, (1, 1, 1), (0, 0, 0), 6, alpha=alpha); c.restore(); return
        if glow > 0:
            for i in range(7, 0, -1):
                self.rpath(c, -w / 2 - i * 7, -h / 2 - i * 7, w + i * 14, h + i * 14, h / 2 + i * 7)
                c.set_source_rgba(*col, 0.06 * glow * alpha); c.fill()
        self.rpath(c, -w / 2, -h / 2 + 7, w, h, h / 2); c.set_source_rgba(*[v * 0.55 for v in col], alpha); c.fill()
        self.rpath(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*col, alpha); c.fill()
        self.rpath(c, -w / 2 + 8, -h / 2 + 6, w - 16, h * 0.38, h * 0.19); c.set_source_rgba(1, 1, 1, 0.22 * alpha); c.fill()
        self.text(c, lab, 0, 1, 50, (1, 1, 1), tuple(v * 0.4 for v in col), 7, alpha=alpha)
        c.restore()

    def boat(self, c, x, y, s, lev, t, scale=1, alpha=1):
        """Paper boat in a little pool. lev 1 = floating high, 0 = completely under water."""
        c.save(); c.translate(x, y - 48 * s); c.scale(s * scale, s * scale)
        w, h, wl = 190, 190, -4 + math.sin(t * 2) * 2
        self.rpath(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(0.75, 0.9, 1, 0.55 * alpha); c.fill()
        c.save(); self.rpath(c, -w / 2, -h / 2, w, h, 34); c.clip()
        c.save(); c.translate(0, wl + (1 - lev) * 80); c.scale(0.86, 0.86); c.rotate(math.sin(t * 1.7) * 0.05)
        def poly(pts, col):
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
            c.set_source_rgba(*col, alpha); c.fill_preserve(); c.set_source_rgba(0.2, 0.25, 0.4, alpha); c.set_line_width(4); c.set_line_join(self.cairo.LINE_JOIN_ROUND); c.stroke()
        poly([(-34, -22), (0, -88), (0, -22)], (1, 1, 1)); poly([(34, -22), (0, -88), (0, -22)], (0.86, 0.9, 0.97))
        poly([(-70, -34), (0, -14), (70, -34), (42, 20), (-42, 20)], (1, 1, 1)); c.restore()
        c.move_to(-w / 2, h)
        for i in range(21): px = -w / 2 + w * i / 20; c.line_to(px, wl + math.sin(px * 0.07 + t * 3) * 4)
        c.line_to(w / 2, h); c.close_path(); c.set_source_rgba(0.1, 0.45, 0.9, 0.62 * alpha); c.fill(); c.restore()
        self.rpath(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(1, 1, 1, 0.95 * alpha); c.set_line_width(7); c.stroke(); c.restore()

    def bulb(self, c, x, y, s, lev, t, col=(1, 0.85, 0.35), scale=1, alpha=1):
        """Light bulb above the head. lev 0 = dark grey glass, 1 = fully lit (col = glow colour)."""
        c.save(); c.translate(x, y - 40 * s); c.scale(s * scale, s * scale)
        lev = max(0.0, min(1.0, lev)); fl = 1 + 0.04 * math.sin(t * 9) * lev
        if lev > 0.02:
            g = self.cairo.RadialGradient(0, -20, 10, 0, -20, 170 * fl)
            g.add_color_stop_rgba(0, *col, 0.75 * lev * alpha); g.add_color_stop_rgba(0.45, *col, 0.25 * lev * alpha); g.add_color_stop_rgba(1, *col, 0)
            c.set_source(g); c.arc(0, -20, 170 * fl, 0, 2 * math.pi); c.fill()
        dark = (0.42, 0.44, 0.5); glass = mix(dark, mix(col, (1, 1, 1), 0.45), lev)
        c.move_to(-24, 32); c.curve_to(-30, 10, -52, -2, -52, -30); c.arc(0, -30, 52, math.pi, 2 * math.pi)
        c.curve_to(52, -2, 30, 10, 24, 32); c.close_path()
        c.set_source_rgba(*glass, alpha); c.fill_preserve(); c.set_source_rgba(0.15, 0.15, 0.22, alpha); c.set_line_width(5); c.stroke()
        c.arc(-20, -46, 13, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, (0.35 + 0.45 * lev) * alpha); c.fill()
        c.move_to(-12, 30); c.line_to(-12, -2); c.line_to(-4, -14); c.line_to(4, -2); c.line_to(12, -14); c.line_to(12, 30)
        c.set_source_rgba(*mix((0.3, 0.3, 0.35), (1, 1, 0.9), lev), alpha); c.set_line_width(4); c.stroke()
        if lev < 0.1:  # a bit of dust
            for dx, dy in ((-30, -10), (18, -52), (30, -20), (-8, -62)):
                c.arc(dx, dy, 3, 0, 2 * math.pi); c.set_source_rgba(0.3, 0.3, 0.32, 0.7 * alpha); c.fill()
        for k in range(3):
            self.rpath(c, -26, 34 + k * 13, 52, 11, 5); c.set_source_rgba(*((0.78, 0.78, 0.82) if k % 2 == 0 else (0.6, 0.6, 0.66)), alpha); c.fill()
        c.arc(0, 76, 9, 0, math.pi); c.set_source_rgba(0.2, 0.2, 0.25, alpha); c.fill()
        c.restore()

    def balloon(self, c, x, y, s, size, t, col=(0.94, 0.23, 0.23), alpha=1):
        """Balloon tied above the head; size 0.3 = grape, 1 = normal, 3+ = huge."""
        if size <= 0.02: return
        c.save(); c.translate(x, y + 30 * s); c.scale(s, s)
        r = 60 * size; sway = math.sin(t * 1.6) * 0.06; c.rotate(sway)
        top = -min(40 + r * 0.3, 110)
        c.move_to(0, 0)
        c.curve_to(10, top * 0.35, -10, top * 0.7, 0, top); c.set_source_rgba(0.95, 0.95, 0.95, alpha); c.set_line_width(4); c.stroke()
        cy = top - r * 1.12
        c.move_to(-9, top + 2); c.line_to(9, top + 2); c.line_to(0, top - 12); c.close_path(); c.set_source_rgba(*[v * 0.7 for v in col], alpha); c.fill()
        c.save(); c.translate(0, cy); c.scale(1, 1.15); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*col, alpha); c.fill_preserve(); c.set_source_rgba(*[v * 0.5 for v in col], alpha); c.set_line_width(max(4, r * 0.06)); c.stroke()
        c.save(); c.translate(-r * 0.38, cy - r * 0.5); c.rotate(-0.6); c.scale(1, 1.7); c.arc(0, 0, r * 0.16, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1, 1, 1, 0.5 * alpha); c.fill()
        c.restore()

    def badge_state(self, b, lt, dur, t):
        """b: {label, color, glow, anim, color2}. anim: none|pop|pulse|fade|dashed|flicker:A:B|count:A:B|change:A:B"""
        p = lambda a, z: ease((lt - a) / max(z - a, 1e-3))
        lab, col = b.get("label", ""), hexc(b.get("color", "grey"))
        glow, scale, alpha, dashed, shake = b.get("glow", 0), 1, 1, False, 0
        an = b.get("anim", "none").split(":")
        kind = an[0]
        if kind == "pop":
            f = p(0.2, 0.7); scale = f * (1 + 0.3 * math.sin(f * math.pi))
        elif kind == "pulse":
            glow = 0.6 + 0.4 * math.sin(lt * 8); scale = 1 + 0.07 * math.sin(lt * 8)
        elif kind == "fade":
            alpha = 1 - 0.8 * p(dur * 0.3, dur * 0.8)
        elif kind == "dashed":
            dashed = True; alpha = p(0.3, 0.9)
        elif kind == "flicker":
            on = lt > dur * 0.35 and int(lt * 7) % 3 == 0
            lab = an[2] if on else an[1]
            if on: col = hexc(b.get("color2", "green")); glow = 0.8
        elif kind == "count":
            a, z = float(an[1]), float(an[2]); f = ease((lt - 0.5) / max(dur * 0.7, 0.5))
            lab = str(int(round(lerp(a, z, f)))); col = mix(col, hexc(b.get("color2", col)), f) if "color2" in b else col; shake = 1
        elif kind == "change":
            f = p(dur * 0.25, dur * 0.25 + 0.4)
            lab = an[2] if f > 0.5 else an[1]
            col = mix(col, hexc(b.get("color2", "green")), f); glow = max(glow, f * 0.8)
            scale = 1 + 0.4 * math.sin(f * math.pi)
        return lab, col, glow, scale, alpha, dashed, shake

    def caption(self, c, idx, lt, dur):
        words = self.L[idx]['text'].split()
        tot = sum(len(w) + 1 for w in words); acc = 0; cur = 0; st = 0
        for i, w in enumerate(words):
            if lt >= acc / tot * dur: cur = i; st = acc / tot * dur
            acc += len(w) + 1
        chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
        ci = cur // 3; chunk = chunks[ci]; size = 96
        c.select_font_face(FONT); c.set_font_size(size); ext = lambda s: c.text_extents(s)[4]
        sp = ext(' '); widths = [ext(w.upper()) for w in chunk]
        while sum(widths) + sp * (len(chunk) - 1) > W - 110:
            size -= 4; c.set_font_size(size); sp = ext(' '); widths = [ext(w.upper()) for w in chunk]
        x = (W - sum(widths) - sp * (len(chunk) - 1)) / 2; y = 1560; pop = ease((lt - st) / 0.12)
        for j, w in enumerate(chunk):
            active = ci * 3 + j == cur
            c.save()
            if active:
                cx = x + widths[j] / 2; c.translate(cx, y); s = 1.06 + 0.14 * (1 - pop); c.scale(s, s); c.translate(-cx, -y)
            self.text(c, w.upper(), x, y, size, hexc('ffe23d') if active else (1, 1, 1), (0, 0, 0), 18, align='l')
            c.restore(); x += widths[j] + sp

    def frame(self, t):
        cairo = self.cairo; L = self.L
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
        i = max([k for k in range(len(L)) if L[k]['start'] - 0.15 <= t] or [0])
        st = L[i]['start'] - 0.15 if i else 0; nxt = (L[i + 1]['start'] - 0.15) if i + 1 < len(L) else self.END
        lt = t - st; dur = nxt - st
        shot = self.S["shots"][i]
        z = 1.0 + 0.09 * ease(lt / dur) if i % 2 == 0 else 1.09 - 0.09 * ease(lt / dur)
        if lt < 0.25: z *= 1 + 0.05 * (1 - ease(lt / 0.25))
        sh = shot.get("shake", 0)
        ox = math.sin(t * 43) * sh + (8 if i % 3 == 0 else -8) * (lt / dur); oy = math.cos(t * 37) * sh
        if i not in self.IMG: self.IMG[i] = cairo.ImageSurface.create_from_png(f"{self.work}/shots/s{i:02d}.png")
        img = self.IMG[i]; k = W / img.get_width() * z
        c.save(); c.translate(W / 2 + ox, H / 2 + oy); c.scale(k, k); c.translate(-img.get_width() / 2, -img.get_height() / 2)
        c.set_source_surface(img, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
        tint = shot.get("tint")
        if tint:
            c.set_source_rgba(*((0.55, 0.38, 0.15, 0.35) if tint == "sepia" else (0.05, 0.05, 0.2, 0.35))); c.paint()
            g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1200); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7)
            c.set_source(g); c.paint()
        for key, b in shot.get("badges", {}).items():
            if key not in self.HEADS.get(str(i), {}): continue
            hx, hy, d = self.HEADS[str(i)][key]
            if "bulb" in b or "balloon" in b:  # {"bulb": lit 0..1 or [from, to], "color": glow} / {"balloon": size or [from, to], "color": ...}
                kk = "bulb" if "bulb" in b else "balloon"
                a, z2 = b[kk] if isinstance(b[kk], list) else (b[kk], b[kk])
                f = lerp(a, z2, ease((lt - dur * float(b.get("at", 0.2))) / (dur * float(b.get("over", 0.6)))))
                if "flicker" in b and lt > dur * 0.3: f = f * (0.25 if int(lt * 9) % 3 == 0 else 1)
                bx, by, bs = W / 2 + ox + (hx - W / 2) * z, H / 2 + oy + (hy - H / 2) * z, max(0.75, min(1.7, 14 / d)) * z
                if kk == "bulb": self.bulb(c, bx, by, bs, f, t, hexc(b.get("color", "ffd84a")))
                else: self.balloon(c, bx, by, min(bs, 1.15 * z), f, t, hexc(b.get("color", "red")))
                continue
            if "boat" in b:  # {"boat": level} or {"boat": [from, to]}
                a, z2 = b["boat"] if isinstance(b["boat"], list) else (b["boat"], b["boat"])
                self.boat(c, W / 2 + ox + (hx - W / 2) * z, H / 2 + oy + (hy - H / 2) * z, max(0.75, min(1.7, 14 / d)) * z, lerp(a, z2, ease((lt - dur * 0.2) / (dur * 0.6))), t)
                continue
            lab, col, glow, scale, alpha, dashed, shake = self.badge_state(b, lt, dur, t)
            bx = W / 2 + ox + (hx - W / 2) * z + (math.sin(t * 50) * 6 if shake else 0)
            by = H / 2 + oy + (hy - H / 2) * z + math.sin(t * 2.4 + hx) * 6
            if 0 <= hx <= W:  # keep wide word badges fully in frame
                c.select_font_face(FONT); c.set_font_size(50)
                half = max(c.text_extents(str(lab))[4] + 48, 92) / 2 * max(0.75, min(1.7, 14 / d)) * z + 14
                if half < W / 2: bx = max(half, min(W - half, bx))
            self.badge(c, bx, by, max(0.75, min(1.7, 14 / d)) * z, lab, col, glow, scale, alpha, dashed)
        g = cairo.LinearGradient(0, H * 0.68, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
        c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
        if shot.get("card"):
            a = ease(lt / 0.3) * (1 - ease((lt - 2.2) / 0.4))
            if a > 0:
                c.save(); c.translate(W / 2, 250); sc = 0.8 + 0.2 * ease(lt / 0.3); c.scale(sc, sc)
                lab = shot["card"]; c.select_font_face(FONT); c.set_font_size(84); w = c.text_extents(lab)[4] + 80
                self.rpath(c, -w / 2, -70, w, 140, 26); c.set_source_rgba(0.06, 0.06, 0.1, 0.85 * a); c.fill()
                self.text(c, lab, 0, 0, 84, hexc('ffe23d'), alpha=a); c.restore()
        if shot.get("ask"):  # comment prompt bubble, e.g. "What number would YOU have? 👇"
            a2 = ease((lt - 0.3) / 0.35)
            if a2 > 0:
                lab = shot["ask"]; c.select_font_face(FONT); c.set_font_size(54)
                tw = min(c.text_extents(lab)[4], W - 200); sz = 54 * tw / max(1, c.text_extents(lab)[4])
                bw, bh = tw + 150, 120; bob = math.sin(t * 5) * 6; sc = 0.6 + 0.4 * a2 + 0.06 * math.sin(math.pi * min(1, a2))
                c.save(); c.translate(W / 2, 430 + bob); c.scale(sc, sc)
                self.rpath(c, -bw / 2, -bh / 2 + 8, bw, bh, 34); c.set_source_rgba(0, 0, 0, 0.35 * a2); c.fill()
                self.rpath(c, -bw / 2, -bh / 2, bw, bh, 34); c.set_source_rgba(1, 1, 1, a2); c.fill()
                c.move_to(-bw / 2 + 60, bh / 2 - 2); c.line_to(-bw / 2 + 40, bh / 2 + 34); c.line_to(-bw / 2 + 100, bh / 2 - 2); c.fill()
                c.arc(-bw / 2 + 62, 0, 30, 0, 2 * math.pi); c.set_source_rgba(*hexc('ef3b3b'), a2); c.fill()
                self.text(c, "?", -bw / 2 + 62, 2, 40, (1, 1, 1), alpha=a2)
                self.text(c, lab, -bw / 2 + 110, 0, sz, hexc('101326'), align='l', alpha=a2)
                c.restore()
        if 0.12 <= lt <= L[i]['dur'] + 0.45: self.caption(c, i, lt - 0.15, L[i]['dur'])
        if lt < 0.1 and i > 0:
            c.set_source_rgba(1, 1, 1, 0.3 * (1 - lt / 0.1)); c.paint()
        if t > self.END - 2.6:
            a = ease((t - (self.END - 2.6)) / 0.5)
            c.set_source_rgba(0, 0, 0, self.S.get("outro_dim", 0.6) * a); c.paint()
            o1, o2 = self.S.get("outro", ["WHAT WOULD YOU DO?", "FOLLOW FOR MORE"])
            c.save(); c.translate(W / 2, 820); sc = 0.85 + 0.15 * a; c.scale(sc, sc)
            self.text(c, o1, 0, -70, 82 if len(o1) < 20 else 64, (1, 1, 1), (0, 0, 0), 14, alpha=a)
            self.text(c, o2, 0, 70, 104 if len(o2) < 14 else 84, hexc('ffe23d'), (0, 0, 0), 16, alpha=a); c.restore()
        if t < 0.4:
            c.set_source_rgba(0, 0, 0, 1 - t / 0.4); c.paint()
        return s

    def encode(self, a, b, out):
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b):
            sf = self.frame(f / FPS); sf.flush()  # keep the surface alive while copying (avoids a cairocffi segfault)
            p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); return p.wait()

def render(story_path, work, out):
    story = json.load(open(story_path)); comp = Comp(story, work)
    n = int(comp.END * FPS); h = n // 2
    procs = [subprocess.Popen([sys.executable, __file__, '_part', story_path, work, str(a), str(b), f"{work}/part{k}_tmp.mp4"])
             for k, (a, b) in enumerate(((0, h), (h, n)))]
    if any(p.wait() for p in procs): sys.exit("part render failed")
    for k in range(2): os.replace(f"{work}/part{k}_tmp.mp4", f"{work}/part{k}.mp4")
    open(f"{work}/list.txt", "w").write("file part0.mp4\nfile part1.mp4\n")
    tmp = out[:-4] + "_tmp.mp4"
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f"{work}/list.txt", '-i', f"{work}/mix.wav",
                           '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp])
    os.replace(tmp, out); print("wrote", out)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'tts': tts(json.load(open(sys.argv[2])), sys.argv[3])
    elif cmd == 'silent': silent(json.load(open(sys.argv[2])), sys.argv[3])
    elif cmd == 'music': music(json.load(open(sys.argv[2])), sys.argv[3])
    elif cmd == 'stills':
        comp = Comp(json.load(open(sys.argv[2])), sys.argv[3])
        for tt in map(float, sys.argv[4:]): comp.frame(tt).write_to_png(f"{sys.argv[3]}/check_{tt:06.2f}.png")
    elif cmd == 'render': render(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == '_part':
        comp = Comp(json.load(open(sys.argv[2])), sys.argv[3]); sys.exit(comp.encode(int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]))
