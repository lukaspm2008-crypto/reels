import json, numpy as np
from kokoro_onnx import Kokoro
k = Kokoro('/tmp/kokoro/kokoro-v1.0.onnx', '/tmp/kokoro/voices-v1.0.bin')
LINES = [
"Swallowed gum stays in your stomach for seven years.",
"At least, that's what everyone told you.",
"So what really happens?",
"Your stomach acid attacks it... and nothing happens.",
"Gum base is basically rubber. Your body can't break it down.",
"Only the sugar and the flavor dissolve.",
"The rubbery blob just keeps sliding through your intestines,",
"pushed along like everything else.",
"About two days later, it's gone.",
"Only swallowing tons of gum, every single day, can cause a blockage.",
"So if anyone tells you:",
]
dur = []
for i, t in enumerate(LINES):
    a, sr = k.create(t, voice='af_heart', speed=1.12, lang='en-us')
    a = np.asarray(a, np.float32) * 32767
    idx = np.where(np.abs(a) > 400)[0]; a = a[max(idx[0]-int(.02*sr),0):idx[-1]+int(.06*sr)]
    np.save(f'vo/vo{i+1:02d}.npy', a); dur.append(len(a)/sr)
json.dump({'sr': sr, 'dur': dur, 'lines': LINES}, open('vo/info.json','w'))
print([round(d,2) for d in dur], round(sum(dur),2))
