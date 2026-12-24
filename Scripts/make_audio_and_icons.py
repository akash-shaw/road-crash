"""Creates the prototype's original sounds and icons. Needs NumPy and Pillow.

  python Scripts/make_audio_and_icons.py

Writes SourceArt/Audio/*.wav, SourceArt/UI/*.png and SourceArt/Materials/*.png. Everything is computed here, so there is
nothing to license. Import the files again in Unreal after changing them.
"""
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
    textures()
    print("Sounds, icons and textures written to SourceArt/")
