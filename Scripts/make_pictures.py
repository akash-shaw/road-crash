"""Creates the prototype's original sounds and icons. Needs NumPy and Pillow.

  python Scripts/make_audio_and_icons.py

Writes SourceArt/Audio/*.wav, SourceArt/UI/*.png and SourceArt/Materials/*.png. Everything is computed here, so there is
nothing to license. Import the files again in Unreal after changing them.
"""
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RATE = 32000
random = np.random.default_rng(7)


def seconds(length):
    return np.arange(int(length * RATE)) / RATE


def noise(length):
    return random.uniform(-1, 1, int(length * RATE))


def band(signal, low, high):
    """Keeps the frequencies between low and high. It treats the sound as a loop, so looped sounds stay seamless."""
    spectrum = np.fft.rfft(signal)
    f = np.fft.rfftfreq(len(signal), 1 / RATE)
    gain = 1 / np.sqrt(1 + (low / np.maximum(f, 1e-6)) ** 6) / np.sqrt(1 + (f / high) ** 6)
    return np.fft.irfft(spectrum * gain, len(signal))


def tone(t, frequency, decay, harmonics=(1, .35, .12)):
    return sum(a * np.sin(2 * np.pi * frequency * (i + 1) * t) for i, a in enumerate(harmonics)) * np.exp(-t * decay)


def place(target, sound, at):
    start = int(at * RATE)
    end = min(len(target), start + len(sound))
    target[start:end] += sound[:end - start]


def save(name, signal, peak):
    signal = signal / np.max(np.abs(signal)) * peak
    path = ROOT / "SourceArt" / "Audio" / f"{name}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((signal * 32767).astype("<i2").tobytes())


def fade_edges(signal, length=.004):
    n = int(length * RATE)
    signal[:n] *= np.linspace(0, 1, n)
    signal[-n:] *= np.linspace(1, 0, n)
    return signal


def drill_loop():
    """A soft diesel hum under a quick, uneven hammering. Every part repeats a whole number of times in the loop."""
    length = 4.0
    t = seconds(length)
    wobble = .12 * np.sin(2 * np.pi * .5 * t) + .07 * np.sin(2 * np.pi * 1.25 * t)
    hum = sum(a * np.sin(2 * np.pi * f * t + wobble * i) for i, (f, a) in enumerate(((55, 1), (82.5, .5), (110, .55), (165, .25)), 1))
    out = .38 * hum
    hits = 40   # ten a second
    for i in range(hits):
        n = int(.075 * RATE)
        k = np.arange(n) / RATE
        level = random.uniform(.65, 1)
        pitch = random.uniform(.94, 1.06)
        hit = np.sin(2 * np.pi * (120 * pitch * k + 1.1 * np.exp(-k * 60))) * np.exp(-k * 48)
        hit += .32 * random.uniform(-1, 1, n) * np.exp(-k * 110)
        start = int(i * length / hits * RATE)
        out[(start + np.arange(n)) % len(out)] += level * hit
    return band(out, 45, 2600)


def crumble_loop():
    """Gravel and cracking asphalt: many tiny grains over a low rumble."""
    length = 5.0
    out = .30 * band(noise(length), 60, 420)
    for _ in range(620):
        n = int(random.uniform(.006, .035) * RATE)
        k = np.arange(n) / RATE
        f = random.uniform(350, 2100)
        grain = np.sin(2 * np.pi * f * k) * .5 + random.uniform(-1, 1, n) * .7
        start = random.integers(len(out))
        out[(start + np.arange(n)) % len(out)] += random.uniform(.05, .5) ** 1.5 * grain * np.exp(-k * random.uniform(90, 260))
    return band(out, 60, 3800)


def star():
    t = seconds(.45)
    out = tone(t, 1046.5, 11)
    place(out, .8 * tone(seconds(.38), 1568, 11), .055)
    return fade_edges(out)


def water():
    out = np.zeros(int(.75 * RATE))
    for i, (at, f) in enumerate(((0, 330), (.09, 430), (.18, 560), (.27, 740))):
        k = seconds(.16)
        sweep = f * k + .5 * f * 1.6 * k ** 2 / .16
        place(out, np.sin(2 * np.pi * sweep) * np.exp(-k * 20) * (1 - np.exp(-k * 300)), at)
    splash = band(noise(.75), 900, 5200) * np.exp(-seconds(.75) * 7) * (1 - np.exp(-seconds(.75) * 40))
    return fade_edges(out + 1.1 * splash)


def crash():
    t = seconds(.8)
    out = 1.2 * np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9)
    out += 2.2 * band(noise(.8), 200, 3000) * np.exp(-t * 13)
    for f, d in ((417, 10), (703, 13), (1129, 17)):
        out += .22 * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
    for _ in range(16):
        place(out, random.uniform(.1, .3) * tone(seconds(.05), random.uniform(500, 1800), 70), random.uniform(.12, .6))
    return fade_edges(np.tanh(out * 1.3))


def melody(notes, length, decay=6, harmonics=(1, .4, .2, .08)):
    out = np.zeros(int(length * RATE))
    for at, f, level in notes:
        k = seconds(min(1.1, length - at))
        place(out, level * tone(k, f, decay, harmonics) * (1 - np.exp(-k * 400)), at)
    return fade_edges(out)


def repair():
    """Three turns of a ratchet, then a bright confirmation."""
    out = np.zeros(int(1.2 * RATE))
    for turn in range(3):
        for i in range(5):
            k = seconds(.03)
            place(out, (random.uniform(-1, 1, len(k)) * .5 + np.sin(2 * np.pi * (1500 + 90 * i) * k)) * np.exp(-k * 160), turn * .17 + i * .024)
    place(out, 1.2 * melody([(0, 659.3, 1), (.09, 987.8, 1)], .6, 7), .55)
    return fade_edges(out)


def click():
    k = seconds(.07)
    return fade_edges(np.sin(2 * np.pi * (240 * k + 1.5 * (1 - np.exp(-k * 90)))) * np.exp(-k * 70) + .25 * band(noise(.07), 800, 4000) * np.exp(-k * 150), .002)


def sounds():
    save("SW_Drill_Loop", drill_loop(), .72)
    save("SW_Crumble_Loop", crumble_loop(), .72)
    save("SW_Star", star(), .6)
    save("SW_Water", water(), .7)
    save("SW_Crash", crash(), .9)
    save("SW_LowHealth", melody([(0, 392, 1), (.16, 311.1, 1), (.42, 392, .8), (.58, 311.1, .8)], .95, 9), .6)
    save("SW_LowWater", melody([(0, 659.3, 1), (.15, 523.3, 1), (.30, 440, 1)], .8, 9, (1, .2, .05)), .55)
    save("SW_Failed", melody([(0, 392, 1), (.2, 349.2, 1), (.4, 311.1, 1), (.65, 196, 1.2), (.65, 246.9, .7)], 1.7, 4.5), .7)
    save("SW_Completed", melody([(0, 523.3, 1), (.13, 659.3, 1), (.26, 784, 1), (.42, 1046.5, 1.2), (.42, 659.3, .7), (.42, 784, .7),
                                 (.68, 1046.5, .6), (.80, 1318.5, .9)], 1.9, 4), .75)
    save("SW_PowerUp", melody([(0, 523.3, .8), (.06, 784, .9), (.12, 1046.5, 1), (.18, 1568, .8)], .8, 8, (1, .3, .12)), .65)
    save("SW_Repair", repair(), .75)
    save("SW_Click", click(), .5)
    save("SW_Unlock", melody([(0, 392, .8), (.1, 523.3, .8), (.2, 659.3, .9), (.32, 1046.5, 1.2), (.32, 784, .7), (.32, 1318.5, .5)], 1.5, 4), .7)


def star_points(cx, cy, outer, inner, turn=-90):
    return [(cx + (outer if i % 2 == 0 else inner) * math.cos(math.radians(turn + i * 36)),
             cy + (outer if i % 2 == 0 else inner) * math.sin(math.radians(turn + i * 36))) for i in range(10)]


def icon(name, draw_shape, fill, shine=None, size=128):
    """Draws a white mask four times larger, then adds the dark outline that all icons share."""
    big = size * 4
    mask = Image.new("L", (big, big), 0)
    draw_shape(ImageDraw.Draw(mask), big)
    mask = mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: 255 if v > 127 else 0)   # rounds the corners
    outline = mask.filter(ImageFilter.MaxFilter(33))
    out = Image.new("RGBA", (big, big), (27, 33, 48, 0))
    out.paste((27, 33, 48, 255), mask=outline)
    out.paste(fill + (255,), mask=mask)
    if shine:
        gloss = Image.new("L", (big, big), 0)
        shine(ImageDraw.Draw(gloss), big)
        gloss = Image.composite(gloss, Image.new("L", (big, big), 0), mask)
        out.paste((255, 255, 255, 255), mask=gloss.point(lambda v: v * 150 // 255))
    path = ROOT / "SourceArt" / "UI" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.resize((size, size), Image.LANCZOS).save(path)


def icons():
    icon("T_UI_Star", lambda d, s: d.polygon(star_points(s / 2, s * .53, s * .42, s * .22), fill=255), (255, 200, 40),
         lambda d, s: d.ellipse((s * .33, s * .28, s * .47, s * .42), fill=255))

    def drop(d, s):
        d.ellipse((s * .22, s * .38, s * .78, s * .92), fill=255)
        d.polygon([(s * .5, s * .06), (s * .245, s * .56), (s * .755, s * .56)], fill=255)
    icon("T_UI_Water", drop, (46, 168, 255), lambda d, s: d.ellipse((s * .32, s * .55, s * .43, s * .74), fill=255))

    def wrench(d, s):
        # A spanner from lower left to upper right
        d.line([(s * .24, s * .76), (s * .66, s * .34)], fill=255, width=int(s * .17))
        d.ellipse((s * .13, s * .65, s * .35, s * .87), fill=255)
        d.ellipse((s * .48, s * .08, s * .92, s * .52), fill=255)
        d.polygon([(s * .70, s * .30), (s * .80, s * .02), (s * .99, s * .20)], fill=0)
    icon("T_UI_Health", wrench, (40, 205, 180), lambda d, s: d.ellipse((s * .52, s * .16, s * .62, s * .27), fill=255))

    def pause(d, s):
        d.rounded_rectangle((s * .22, s * .18, s * .42, s * .82), s * .06, fill=255)
        d.rounded_rectangle((s * .58, s * .18, s * .78, s * .82), s * .06, fill=255)
    icon("T_UI_Pause", pause, (255, 244, 220))


    YELLOW, PAPER, TEAL, ORANGE, RED, BLUE = (255, 200, 40), (255, 244, 220), (40, 205, 180), (242, 113, 28), (232, 65, 60), (46, 168, 255)
    line = lambda d, s, points, width, fill=255: (d.line([(s * x, s * y) for x, y in points], fill=fill, width=int(s * width), joint="curve"),
                                                 [d.ellipse((s * (x - width / 2), s * (y - width / 2), s * (x + width / 2), s * (y + width / 2)), fill=fill) for x, y in points])
    shape = lambda *points: lambda d, s: d.polygon([(s * x, s * y) for x, y in points], fill=255)
    box = lambda d, s, a, b, c, e, r=.05, fill=255: d.rounded_rectangle((s * a, s * b, s * c, s * e), s * r, fill=fill)
    ring = lambda d, s, x, y, r, width, start=0, end=360: d.arc((s * (x - r), s * (y - r), s * (x + r), s * (y + r)), start, end, fill=255, width=int(s * width))

    def crown(d, s):
        shape((.1, .3), (.32, .52), (.5, .14), (.68, .52), (.9, .3), (.82, .84), (.18, .84))(d, s)
        for x, y in ((.1, .28), (.5, .15), (.9, .28)):
            d.ellipse((s * (x - .07), s * (y - .07), s * (x + .07), s * (y + .07)), fill=255)
    icon("T_UI_Crown", crown, YELLOW, lambda d, s: d.line([(s * .24, s * .74), (s * .76, s * .74)], fill=255, width=int(s * .05)))

    def lock(d, s):
        ring(d, s, .5, .36, .23, .1, 180, 360)
        box(d, s, .27, .34, .37, .5, .01), box(d, s, .63, .34, .73, .5, .01), box(d, s, .16, .44, .84, .9, .08)
        d.ellipse((s * .43, s * .56, s * .57, s * .7), fill=0), box(d, s, .465, .64, .535, .8, .02, 0)
    icon("T_UI_Lock", lock, PAPER)
    icon("T_UI_Check", lambda d, s: line(d, s, [(.17, .53), (.41, .77), (.84, .27)], .17), TEAL)
    icon("T_UI_Cross", lambda d, s: (line(d, s, [(.24, .24), (.76, .76)], .16), line(d, s, [(.76, .24), (.24, .76)], .16)), RED)
    icon("T_UI_Open", lambda d, s: ring(d, s, .5, .5, .34, .1), (182, 190, 208))
    icon("T_UI_Back", lambda d, s: (line(d, s, [(.5, .2), (.2, .5), (.5, .8)], .15), line(d, s, [(.24, .5), (.84, .5)], .15)), PAPER)
    icon("T_UI_Left", lambda d, s: line(d, s, [(.64, .18), (.32, .5), (.64, .82)], .18), PAPER)
    icon("T_UI_Right", lambda d, s: line(d, s, [(.36, .18), (.68, .5), (.36, .82)], .18), PAPER)
    play = shape((.24, .12), (.24, .88), (.88, .5))
    icon("T_UI_Play", play, (255, 255, 255))
    icon("T_UI_PlayDark", play, (24, 29, 42))

    def garage(d, s):
        shape((.5, .1), (.94, .38), (.94, .5), (.06, .5), (.06, .38))(d, s), box(d, s, .12, .4, .88, .9, .02), box(d, s, .24, .52, .76, .92, .01, 0)
        for y in (.58, .7, .82):
            box(d, s, .24, y, .76, y + .06, .01)
    icon("T_UI_Garage", garage, ORANGE)

    def gear(d, s):
        for i in range(8):
            a = math.tau * i / 8
            line(d, s, [(.5 + .2 * math.cos(a), .5 + .2 * math.sin(a)), (.5 + .35 * math.cos(a), .5 + .35 * math.sin(a))], .15)
        d.ellipse((s * .2, s * .2, s * .8, s * .8), fill=255), d.ellipse((s * .37, s * .37, s * .63, s * .63), fill=0)
    icon("T_UI_Gear", gear, PAPER)

    def toolbox(d, s):
        ring(d, s, .5, .36, .17, .08, 180, 360), box(d, s, .29, .34, .37, .44, .01), box(d, s, .63, .34, .71, .44, .01)
        box(d, s, .08, .4, .92, .84, .07), box(d, s, .08, .56, .4, .6, .01, 0), box(d, s, .6, .56, .92, .6, .01, 0), box(d, s, .44, .5, .56, .68, .02, 0)
    icon("T_UI_Toolbox", toolbox, RED)

    def magnet(d, s):
        ring(d, s, .5, .56, .38, .2, 0, 180), box(d, s, .12, .3, .32, .58, .01), box(d, s, .68, .3, .88, .58, .01)
        box(d, s, .12, .1, .32, .24, .01), box(d, s, .68, .1, .88, .24, .01)
    icon("T_UI_Magnet", magnet, RED)

    def jet(d, s):
        shape((.08, .4), (.4, .3), (.4, .7), (.08, .6))(d, s)
        for y, end in ((.22, .8), (.5, .92), (.78, .8)):
            line(d, s, [(.54, .5 + (y - .5) * .55), (end, y)], .11)
    icon("T_UI_Jet", jet, BLUE)

    def bumper(d, s):
        shape((.5, .08), (.86, .2), (.86, .52), (.74, .74), (.5, .92), (.26, .74), (.14, .52), (.14, .2))(d, s)
    icon("T_UI_Bumper", bumper, YELLOW, lambda d, s: d.polygon([(s * x, s * y) for x, y in ((.5, .2), (.25, .28), (.25, .5), (.34, .67), (.5, .8))], fill=255))

    def flag(d, s):
        box(d, s, .16, .08, .27, .92, .04), box(d, s, .27, .12, .88, .58, .01)
        for i in range(4):
            for j in range(3):
                if (i + j) % 2:
                    d.rectangle((s * (.29 + .145 * i), s * (.13 + .15 * j), s * (.29 + .145 * (i + 1)), s * (.13 + .15 * (j + 1))), fill=0)
    icon("T_UI_Flag", flag, PAPER)
    icon("T_UI_Endless", lambda d, s: line(d, s, [(.5 + .4 * math.sin(t) / (1 + math.cos(t) ** 2) * 1.0, .5 + .62 * math.sin(t) * math.cos(t) / (1 + math.cos(t) ** 2)) for t in np.linspace(0, math.tau, 90)], .13), YELLOW)

    def home(d, s):
        shape((.5, .1), (.93, .5), (.07, .5))(d, s), box(d, s, .19, .44, .81, .88, .02), box(d, s, .42, .6, .58, .9, .01, 0)
    icon("T_UI_Home", home, PAPER)

    def again(d, s):
        ring(d, s, .5, .52, .36, .14, -30, 250), shape((.62, .02), (.98, .2), (.66, .44))(d, s)
    icon("T_UI_Again", again, PAPER)
    icon("T_UI_Agility", lambda d, s: (line(d, s, [(.08, .5), (.92, .5)], .12), shape((.02, .5), (.32, .22), (.32, .78))(d, s), shape((.98, .5), (.68, .22), (.68, .78))(d, s)), ORANGE)

    def picture(d, s):
        box(d, s, .08, .16, .92, .84, .07), box(d, s, .17, .25, .83, .75, .02, 0)
        shape((.17, .75), (.4, .42), (.56, .62), (.66, .5), (.83, .75))(d, s), d.ellipse((s * .62, s * .3, s * .75, s * .43), fill=255)
    icon("T_UI_Picture", picture, PAPER)
    icon("T_UI_Sound", lambda d, s: (shape((.08, .36), (.26, .36), (.5, .14), (.5, .86), (.26, .64), (.08, .64))(d, s), ring(d, s, .5, .5, .22, .09, -50, 50), ring(d, s, .5, .5, .42, .09, -50, 50)), PAPER)
    icon("T_UI_Vibration", lambda d, s: (box(d, s, .32, .12, .68, .88, .07), box(d, s, .4, .2, .6, .7, .01, 0), line(d, s, [(.18, .34), (.18, .66)], .08), line(d, s, [(.82, .34), (.82, .66)], .08),
                                         line(d, s, [(.05, .42), (.05, .58)], .07), line(d, s, [(.95, .42), (.95, .58)], .07)), PAPER)


def branding():
    folder = ROOT / "SourceArt" / "UI"
    ink, yellow = (24, 29, 42, 255), (255, 192, 46, 255)
    size = 512
    stripes = Image.new("RGBA", (size * 2, size), yellow)
    draw = ImageDraw.Draw(stripes)
    for x in range(-size, 3 * size, size):       # repeats after 512, so it repeats sideways
        draw.polygon([(x, size), (x + size // 2, size), (x + size, 0), (x + size // 2, 0)], fill=ink)
    stripes.resize((128, 64), Image.LANCZOS).save(folder / "T_UI_Stripes.png")

    # Two lines of lettering on a road sign that the drill has split
    wide, high = 2048, 1024
    logo = Image.new("RGBA", (wide, high), (24, 29, 42, 0))
    font = lambda n: ImageFont.truetype(str(folder / "Fonts" / "Bungee-Regular.ttf"), n)
    lines = (("ROAD", 400, 300, (255, 244, 220, 255)), ("CRASH", 440, 690, yellow))
    text = Image.new("L", (wide, high), 0)
    for word, points, y, _ in lines:
        ImageDraw.Draw(text).text((wide / 2, y), word, font=font(points), fill=255, anchor="mm")
    outline = text.filter(ImageFilter.MaxFilter(45)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 110 else 0)
    for drop in range(0, 34, 4):                 # thickness, like a cut-out plate
        logo.paste(ink, (0, drop), outline)
    for word, points, y, fill in lines:
        draw = ImageDraw.Draw(logo)
        shade = tuple(int(v * .66) for v in fill[:3]) + (255,)
        draw.text((wide / 2, y + 14), word, font=font(points), fill=shade, anchor="mm")
        draw.text((wide / 2, y), word, font=font(points), fill=fill, anchor="mm")
    plate = logo.getchannel("A")
    crack = [(1120, 440), (1172, 540), (1118, 610), (1190, 700), (1138, 778), (1200, 930)]
    draw = ImageDraw.Draw(logo)
    for (a, b), (c, e), w in zip(crack, crack[1:], (10, 18, 24, 30, 36)):
        draw.line((a, b, c, e), fill=ink, width=w)
        draw.ellipse((c - w / 2, e - w / 2, c + w / 2, e + w / 2), fill=ink)
    for (x, y), (dx, dy) in (((1172, 540), (74, -34)), ((1118, 610), (-86, 22)), ((1190, 700), (92, 26)), ((1138, 778), (-78, 44))):
        draw.polygon([(x, y - 9), (x + dx, y + dy), (x, y + 9)], fill=ink)
    logo.putalpha(plate)      # the crack stays inside the lettering
    logo.rotate(3, Image.BICUBIC, expand=False).resize((1024, 512), Image.LANCZOS).save(folder / "T_UI_Logo.png")


def tiling_noise(size, cells, seed):
    """Smooth noise that repeats at the edges."""
    grid = np.random.default_rng(seed).random((cells, cells))
    x = np.arange(size) * cells / size
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    a, b = i % cells, (i + 1) % cells
    rows = grid[:, a] * (1 - f) + grid[:, b] * f
    return rows[a] * (1 - f)[:, None] + rows[b] * f[:, None]


def textures():
    folder = ROOT / "SourceArt" / "Materials"
    folder.mkdir(parents=True, exist_ok=True)
    size = 512
    # Surface detail. R: asphalt with small stones. G: painted grass strokes. B: soft patches. Mean is about 0.5.
    asphalt = .5 + .22 * (tiling_noise(size, 170, 1) - .5) + .28 * (tiling_noise(size, 24, 2) - .5)
    stones = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(stones)
    pick = np.random.default_rng(3)
    for _ in range(420):
        x, y, r = pick.integers(size), pick.integers(size), pick.uniform(1.2, 2.8)
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                draw.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=int(pick.uniform(90, 255)))
    asphalt += .16 * np.asarray(stones) / 255
    grass = Image.new("L", (size, size), 128)
    draw = ImageDraw.Draw(grass)
    for _ in range(1500):
        x, y = pick.integers(size), pick.integers(size)
        length, tilt, shade = pick.uniform(8, 20), pick.uniform(-6, 6), int(pick.uniform(95, 172))
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                draw.line((x + dx, y + dy, x + dx + tilt, y + dy - length), fill=shade, width=3)
    grass = np.asarray(grass.filter(ImageFilter.GaussianBlur(.8))) / 255
    patches = .55 * tiling_noise(size, 5, 5) + .3 * tiling_noise(size, 11, 6) + .15 * tiling_noise(size, 23, 8)
    rgb = np.stack([asphalt, grass, patches], axis=-1)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8")).save(folder / "T_Surface_Masks.png")


if __name__ == "__main__":
    sounds()
    icons()
    branding()
    textures()
    print("Sounds, icons and textures written to SourceArt/")
