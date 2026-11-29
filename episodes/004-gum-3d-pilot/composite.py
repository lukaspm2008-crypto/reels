"""Composite Blender frames over a studio backdrop, add V3 captions + overlays, mix audio, export."""
import sys, os, json, math, subprocess, wave
import numpy as np, skia
sys.path.insert(0, '/home/claude/reels/engine')
import lib, sfx as fx
from scipy.signal import resample_poly

G = '/home/claude/gum'
FPS = 24
tlj = json.load(open(f'{G}/timeline.json')); vo = json.load(open(f'{G}/vo/info.json'))
LEAD, TAIL, F = tlj['LEAD'], tlj['TAIL'], tlj['F']
VO = vo['dur']; n = len(F)
START_F = [sum(F[:i]) for i in range(n)]; START = [s / FPS for s in START_F]; TOTAL = sum(F) / FPS

CAPS = [
    ["Swallowed *gum*", "stays in", "your stomach", "for *7 years*."],
    ["At least,", "that's what", "*everyone*", "told you."],
    ["So what", "*really*", "happens?"],
    ["Stomach *acid*", "attacks it…", "and *nothing*", "happens."],
    ["Gum base is", "basically *rubber*.", "Your body", "*can't* break", "it down."],
    ["Only the *sugar*", "and the *flavor*", "dissolve."],
    ["The rubbery blob", "keeps *sliding*", "through your", "*intestines*,"],
    ["pushed along", "like *everything*", "else."],
    ["About", "*two days* later,", "it's *gone*."],
    ["Only swallowing", "*tons* of gum", "every single day", "can cause", "a *blockage*."],
    ["So if anyone", "*tells you*:"],
]
BG = [('#8FD8FF', '#3A9BE0')] * 6 + [('#8FE6E0', '#2E9EB5')] * 3 + [('#FFB3A8', '#D9534F'), ('#8FD8FF', '#3A9BE0')]


def cap_times(i):
    wts = []
    for b in CAPS[i]:
        s = b.replace('*', ''); w = len(s) + 2
        if s.endswith(','): w += 4
        if s.endswith(('.', ':', '?', '!', '…')): w += 7
        wts.append(w)
    tot = sum(wts); t = LEAD[i]; out = []
    for b, w in zip(CAPS[i], wts):
        out.append((t, b)); t += VO[i] * w / tot
    return out


CAPT = [cap_times(i) for i in range(n)]


def load(i, f):
    p = f'{G}/frames/shot{i + 1:02d}/{f + 1:04d}.png'
    return skia.Image.open(p)


def compose(c, i, f):
    t = f / FPS
    top, bot = BG[i]
    lib.studio_bg(c, top, bot)
    img = load(i, f)
    c.drawImageRect(img, skia.Rect.MakeWH(1080, 1920), skia.SamplingOptions(skia.FilterMode.kLinear))
    if i == 8:  # day counter
        k = lib.clamp((t - 0.3) / 0.9)
        hrs = int(48 * k)
        font = skia.Font(lib.F_OST, 96); txt = f'{hrs} H'
        w = font.measureText(txt)
        lib.rrect(c, 540 - w / 2 - 40, 210, 540 + w / 2 + 40, 350, 34, lib.P('#0B0F1C', 230))
        c.drawString(txt, 540 - w / 2, 315, font, lib.P(lib.YEL if hrs >= 48 else '#FFFFFF'))
    if i == 9 and t > 0.55 * F[9] / FPS:  # warning pulse
        a = 0.5 + 0.5 * math.sin((t * 7) * math.pi)
        v = skia.Paint(AntiAlias=True)
        v.setShader(skia.GradientShader.MakeRadial(skia.Point(540, 960), 1150, [lib.C('#FF0000', 0), lib.C('#FF0000', int(120 * a))], [0.55, 1]))
        c.drawRect(skia.Rect.MakeWH(1080, 1920), v)
    lib.caption_pop(c, CAPT[i], t, y0=1330)


def render_video(path):
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    surf = skia.Surface(1080, 1920)
    first = skia.Surface(1080, 1920); compose(first.getCanvas(), 0, 0); first_img = first.makeImageSnapshot()
    for i in range(n):
        for f in range(F[i]):
            c = surf.getCanvas(); c.clear(lib.C('#3A9BE0')); compose(c, i, f)
            if i == n - 1 and f >= F[i] - 9:  # seamless loop: fade into frame 0 of shot 1
                p = skia.Paint(); p.setAlphaf((f - (F[i] - 9)) / 8); c.drawImage(first_img, 0, 0, skia.SamplingOptions(), p)
            pr.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    pr.stdin.close(); assert pr.wait() == 0


def mix(path):
    SR = fx.SR; N = int(round(TOTAL * SR))
    v = np.zeros(N); s = np.zeros(N)
    g = math.gcd(SR, vo['sr'])
    for i in range(n):
        a = np.load(f'{G}/vo/vo{i + 1:02d}.npy') / 32768.0
        fx.put(v, START[i] + LEAD[i], resample_poly(a, SR // g, vo['sr'] // g))
    put = lambda t, x, gain=1.0: fx.put(s, t, x, gain)
    d = lambda i: F[i] / FPS
    put(START[0], fx.whoosh(.5, 200, 2500), .5)
    put(START[0] + .62 * d(0), fx.thud(), 1.0); put(START[0] + .62 * d(0), fx.pop(300), .8)
    put(START[0] + .55 * d(0), fx.chime(), .7)
    put(START[1], fx.whoosh(.35, 300, 3000), .35)
    put(START[2], fx.whoosh(.45, 500, 6000), .6); put(START[2] + .3 * d(2), fx.pop(900), .6)
    for k in range(22): put(START[3] + k * d(3) / 22, fx.pop(300 + (k * 37) % 400), .35)
    put(START[3] + .62 * d(3), fx.cringe(), .6)
    put(START[4] + .05, fx.riser(.5), .5); put(START[4] + .3 * d(4), fx.cringe(), .7); put(START[4] + .82 * d(4), fx.riser(.4), .4)
    for k in range(6): put(START[5] + .1 + k * .25, fx.chime(), .25)
    put(START[6], fx.whoosh(1.2, 120, 900), .7); put(START[7], fx.whoosh(1.0, 120, 900), .6)
    put(START[8] + .62 * d(8), fx.pop(700), .9); put(START[8] + .66 * d(8), fx.chime(), .6)
    for k in range(10): put(START[9] + .25 * d(9) + k * .25, fx.thud(), .35)
    for k in range(4): put(START[9] + .6 * d(9) + k * .42, fx.click(), .9)
    put(START[10] + .2, fx.riser(d(10) - .2), .9)
    m = fx.duck(fx.music_bed(TOTAL + 1, 4, bpm=118)[:N], v)
    full = fx.hp(v, 90) + s * 0.3 + m * 0.16
    full = full / max(1e-9, np.max(np.abs(full))) * 0.89
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((full * 32767).astype(np.int16).tobytes()); w.close()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        for spec in sys.argv[2:]:
            i, f = map(int, spec.split('@')); surf = skia.Surface(1080, 1920); compose(surf.getCanvas(), i - 1, f)
            surf.makeImageSnapshot().save(f'{G}/test_{i}_{f}.png', skia.kPNG)
        raise SystemExit
    render_video(f'{G}/video.mp4'); mix(f'{G}/mix.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{G}/video.mp4', '-i', f'{G}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                    f'{G}/gum_3d_example.mp4'], check=True)
    for crf in (26, 28, 30, 32):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{G}/gum_3d_example.mp4', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', f'{G}/gum_3d_upload.mp4'], check=True)
        if os.path.getsize(f'{G}/gum_3d_upload.mp4') < 3.6e6: break
    print('DONE', round(TOTAL, 2))
