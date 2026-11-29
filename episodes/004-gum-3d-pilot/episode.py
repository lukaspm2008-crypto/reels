"""Episode 004 – What happens if you swallow gum? (3D reference episode, FORMAT V3)."""
import math, skia, lib

META = {
    "id": "004-gum-3d-pilot",
    "format": "3d",
    "topic": "Swallowed gum and the 7-year myth",
    "source": "David Milov (pediatric gastroenterologist) in Scientific American; Milov et al. 1998, Pediatrics (gum bezoars); Cleveland Clinic via Live Science (~40 h transit)",
    "youtube_title": "What happens if you swallow gum? 😳 #shorts",
    "youtube_description": "Does swallowed gum really stay in your stomach for 7 years? Nope – gum base is indigestible, but it passes in about 1–2 days (Scientific American / Cleveland Clinic). Only swallowing lots of gum every day can cause a blockage (Milov et al., 1998). Send this to the person who told you the 7-year myth. #science #humanbody #mythbusting #shorts",
    "tiktok_caption": "What happens if you swallow gum? 😳 The 7-year myth, debunked – it passes in about 1–2 days. Send this to whoever told you otherwise. #science #humanbody #mythbusting #fyp",
    "pinned_comment": "Be honest: how old were you when you found out the 7-year gum thing was a myth? 👀",
}
VOICE, SPEED = "af_heart", 1.12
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
TAIL = [0.3, 0.25, 0.25, 0.4, 0.3, 0.3, 0.05, 0.25, 0.35, 0.4, 0.3]
BG = [('#8FD8FF', '#3A9BE0')] * 6 + [('#8FE6E0', '#2E9EB5')] * 3 + [('#FFB3A8', '#D9534F'), ('#8FD8FF', '#3A9BE0')]
MUSIC_SEED = 4


def overlay(c, i, t, d):
    if i == 8:  # 0 -> 48 h counter
        hrs = int(48 * lib.clamp((t - 0.3) / 0.9)); font = skia.Font(lib.F_OST, 96); txt = f'{hrs} H'; w = font.measureText(txt)
        lib.rrect(c, 540 - w / 2 - 40, 210, 540 + w / 2 + 40, 350, 34, lib.P('#0B0F1C', 230))
        c.drawString(txt, 540 - w / 2, 315, font, lib.P(lib.YEL if hrs >= 48 else '#FFFFFF'))
    if i == 9 and t > 0.55 * d:  # red warning pulse
        a = 0.5 + 0.5 * math.sin(t * 7 * math.pi); v = skia.Paint(AntiAlias=True)
        v.setShader(skia.GradientShader.MakeRadial(skia.Point(540, 960), 1150, [lib.C('#FF0000', 0), lib.C('#FF0000', int(120 * a))], [0.55, 1]))
        c.drawRect(skia.Rect.MakeWH(1080, 1920), v)


def sfx_cues(put, S, d, fx):
    put(S[0], fx.whoosh(.5, 200, 2500), .5)
    put(S[0] + .62 * d(0), fx.thud(), 1.0); put(S[0] + .62 * d(0), fx.pop(300), .8); put(S[0] + .55 * d(0), fx.chime(), .7)
    put(S[1], fx.whoosh(.35, 300, 3000), .35)
    put(S[2], fx.whoosh(.45, 500, 6000), .6); put(S[2] + .3 * d(2), fx.pop(900), .6)
    for k in range(22): put(S[3] + k * d(3) / 22, fx.pop(300 + (k * 37) % 400), .35)
    put(S[3] + .62 * d(3), fx.cringe(), .6)
    put(S[4] + .05, fx.riser(.5), .5); put(S[4] + .3 * d(4), fx.cringe(), .7); put(S[4] + .82 * d(4), fx.riser(.4), .4)
    for k in range(6): put(S[5] + .1 + k * .25, fx.chime(), .25)
    put(S[6], fx.whoosh(1.2, 120, 900), .7); put(S[7], fx.whoosh(1.0, 120, 900), .6)
    put(S[8] + .62 * d(8), fx.pop(700), .9); put(S[8] + .66 * d(8), fx.chime(), .6)
    for k in range(10): put(S[9] + .25 * d(9) + k * .25, fx.thud(), .35)
    for k in range(4): put(S[9] + .6 * d(9) + k * .42, fx.click(), .9)
    put(S[10] + .2, fx.riser(d(10) - .2), .9)
