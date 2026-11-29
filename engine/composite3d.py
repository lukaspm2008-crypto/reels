"""3D episode pipeline (voice, timeline, compositing, sound, export).

  python3 engine/composite3d.py episodes/<id> timeline     # TTS + shot lengths -> build/timeline.json (prints frames per shot)
  python3 engine/composite3d.py episodes/<id> render       # renders every shot with render3d.py (resumes; run in background, <2 h per call)
  python3 engine/composite3d.py episodes/<id> stills       # one still per shot (2/3 into the shot) + build/stills.png overview
  python3 engine/composite3d.py episodes/<id> test 3@40    # composite one frame (shot@frame) -> build/test_3_40.png
  python3 engine/composite3d.py episodes/<id> build        # composite all frames + captions + overlays, mix audio, export
                                                           # -> build/final.mp4, build/upload.mp4 (<3.6 MB), build/contact.png
episode.py provides: META, VOICE, SPEED, LINES, CAPS, TAIL, BG [(top, bottom) per shot], sfx_cues(put, START, d, fx),
optional overlay(c, shot_index, t, shot_len) and CAPTION_Y (default 1330).  scenes3d.py provides build_shot(shot, N) (see b3d.py).
"""
import sys, os, json, math, subprocess, wave, importlib.util
import numpy as np
ENGINE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENGINE)
FPS = 24
KOKORO_DIR = os.environ.get('KOKORO_DIR', '/tmp/kokoro')


def load_ep(d):
    spec = importlib.util.spec_from_file_location('episode', os.path.join(d, 'episode.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def timeline(ep, build):
    p = os.path.join(build, 'timeline.json'); key = json.dumps([ep.LINES, ep.VOICE, ep.SPEED, list(ep.TAIL)])
    if os.path.exists(p):
        t = json.load(open(p))
        if t.get('key') == key: return t
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(KOKORO_DIR, 'kokoro-v1.0.onnx'), os.path.join(KOKORO_DIR, 'voices-v1.0.bin'))
    vo = []
    for i, line in enumerate(ep.LINES):
        a, sr = k.create(line, voice=ep.VOICE, speed=ep.SPEED, lang='en-us')
        a = np.asarray(a, np.float32) * 32767; idx = np.where(np.abs(a) > 400)[0]
        a = a[max(idx[0] - int(.02 * sr), 0):idx[-1] + int(.06 * sr)]
        np.save(os.path.join(build, f'vo{i + 1:02d}.npy'), a); vo.append(len(a) / sr)
    n = len(ep.LINES); lead = [0.04] + [0.06] * (n - 1)
    D = [lead[i] + vo[i] + ep.TAIL[i] for i in range(n)]
    t = {'key': key, 'sr': sr, 'VO': vo, 'LEAD': lead, 'TAIL': list(ep.TAIL), 'F': [round(x * FPS) for x in D]}
    json.dump(t, open(p, 'w')); return t


def cap_times(caps, lead, vo):
    wts = []
    for b in caps:
        s = b.replace('*', ''); w = len(s) + 2
        if s.endswith(','): w += 4
        if s.endswith(('.', ':', '?', '!', '…')): w += 7
        wts.append(w)
    tot = sum(wts); t = lead; out = []
    for b, w in zip(caps, wts): out.append((t, b)); t += vo * w / tot
    return out


class Comp:
    def __init__(self, ep_dir):
        import skia, lib
        self.skia, self.lib = skia, lib
        self.d = ep_dir; self.build = os.path.join(ep_dir, 'build'); self.ep = load_ep(ep_dir)
        self.t = timeline(self.ep, self.build); F = self.t['F']; self.F = F; self.n = len(F)
        self.START = [sum(F[:i]) / FPS for i in range(self.n)]; self.TOTAL = sum(F) / FPS
        self.CAPT = [cap_times(self.ep.CAPS[i], self.t['LEAD'][i], self.t['VO'][i]) for i in range(self.n)]

    def compose(self, c, i, f):
        skia, lib, ep = self.skia, self.lib, self.ep; t = f / FPS
        top, bot = ep.BG[i]; lib.studio_bg(c, top, bot)
        p = os.path.join(self.build, 'frames', f'shot{i + 1:02d}', f'{f + 1:04d}.png')
        img = skia.Image.open(p)
        c.drawImageRect(img, skia.Rect.MakeWH(1080, 1920), skia.SamplingOptions(skia.FilterMode.kLinear))
        if hasattr(ep, 'overlay'): ep.overlay(c, i, t, self.F[i] / FPS)
        lib.caption_pop(c, self.CAPT[i], t, y0=getattr(ep, 'CAPTION_Y', 1330))

    def video(self, path):
        skia = self.skia
        pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
        surf = skia.Surface(1080, 1920); first = skia.Surface(1080, 1920); self.compose(first.getCanvas(), 0, 0)
        first_img = first.makeImageSnapshot()
        for i in range(self.n):
            for f in range(self.F[i]):
                c = surf.getCanvas(); c.clear(self.lib.C('#3A9BE0')); self.compose(c, i, f)
                if i == self.n - 1 and f >= self.F[i] - 9:  # seamless loop into frame 0
                    p = skia.Paint(); p.setAlphaf((f - (self.F[i] - 9)) / 8); c.drawImage(first_img, 0, 0, skia.SamplingOptions(), p)
                pr.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        pr.stdin.close(); assert pr.wait() == 0

    def mix(self, path):
        import sfx as fx
        from scipy.signal import resample_poly
        SR = fx.SR; N = int(round(self.TOTAL * SR)); v = np.zeros(N); s = np.zeros(N); g = math.gcd(SR, self.t['sr'])
        for i in range(self.n):
            a = np.load(os.path.join(self.build, f'vo{i + 1:02d}.npy')) / 32768.0
            fx.put(v, self.START[i] + self.t['LEAD'][i], resample_poly(a, SR // g, self.t['sr'] // g))
        self.ep.sfx_cues(lambda t, x, gain=1.0: fx.put(s, t, x, gain), self.START, lambda i: self.F[i] / FPS, fx)
        m = fx.duck(fx.music_bed(self.TOTAL + 1, getattr(self.ep, 'MUSIC_SEED', 0), bpm=118)[:N], v)
        full = fx.hp(v, 90) + s * 0.3 + m * 0.16; full = full / max(1e-9, np.max(np.abs(full))) * 0.89
        w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((full * 32767).astype(np.int16).tobytes()); w.close()

    def export(self):
        b = self.build; vid, wav, final, up = [os.path.join(b, x) for x in ('video_only.mp4', 'mix.wav', 'final.mp4', 'upload.mp4')]
        self.video(vid); self.mix(wav)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
        for crf in (26, 28, 30, 32, 34):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', up], check=True)
            if os.path.getsize(up) < 3.6e6: break
        from PIL import Image
        ts = [self.TOTAL * (k + 0.5) / 10 for k in range(10)]; sheet = Image.new('RGB', (216 * 5, 384 * 2))
        for k, t in enumerate(ts):
            q = os.path.join(b, f'qa{k}.png')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', final, '-frames:v', '1', '-vf', 'scale=216:384', q], check=True)
            sheet.paste(Image.open(q), ((k % 5) * 216, (k // 5) * 384)); os.remove(q)
        sheet.save(os.path.join(b, 'contact.png')); os.remove(vid)
        print('DONE', final, round(self.TOTAL, 2), 's | upload', round(os.path.getsize(up) / 1e6, 2), 'MB')


if __name__ == '__main__':
    ep_dir = os.path.abspath(sys.argv[1]); cmd = sys.argv[2]
    build = os.path.join(ep_dir, 'build'); os.makedirs(build, exist_ok=True)
    if cmd == 'timeline':
        t = timeline(load_ep(ep_dir), build); print('frames per shot', t['F'], 'total s', round(sum(t['F']) / FPS, 2))
    elif cmd in ('render', 'stills'):
        t = timeline(load_ep(ep_dir), build)
        for i, n in enumerate(t['F']):
            args = [sys.executable, os.path.join(ENGINE, 'render3d.py'), ep_dir, str(i + 1), str(n)] + ([str(max(1, n * 2 // 3))] if cmd == 'stills' else [])
            r = subprocess.run(args, capture_output=True, text=True)
            print(f'shot {i + 1}:', 'ok' if 'DONE' in r.stdout else 'FAILED\n' + r.stdout[-1500:] + r.stderr[-1500:], flush=True)
        if cmd == 'stills':
            from PIL import Image; import glob
            fs = sorted(glob.glob(os.path.join(build, 'frames', 'shot*', 'still_*.png')))
            s = Image.new('RGB', (180 * 6, 320 * math.ceil(len(fs) / 6)), (90, 170, 230))
            for k, f in enumerate(fs):
                im = Image.open(f).convert('RGBA').resize((180, 320)); bg = Image.new('RGBA', (180, 320), (110, 190, 240, 255)); bg.alpha_composite(im)
                s.paste(bg.convert('RGB'), ((k % 6) * 180, (k // 6) * 320))
            s.save(os.path.join(build, 'stills.png')); [os.remove(f) for f in fs]
    elif cmd == 'test':
        import skia
        C = Comp(ep_dir)
        for spec in sys.argv[3:]:
            i, f = map(int, spec.split('@')); surf = skia.Surface(1080, 1920); C.compose(surf.getCanvas(), i - 1, f)
            surf.makeImageSnapshot().save(os.path.join(build, f'test_{i}_{f}.png'), skia.kPNG)
    elif cmd == 'build':
        Comp(ep_dir).export()
