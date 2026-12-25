"""Composes the soundtrack: one theme in five arrangements, and three short endings. All original.

  python Scripts/audio/music.py [name ...]

The theme is a work song: two short hammer blows and a long one, answered one step higher. Every loop has four parts of
eight bars (theme, theme with everyone, a wide middle part, a bare break), so a long run does not hear one idea all the time.
Notes are steps of a scale, so the same tune turns sunny, frosty, urban or dry with the scale, the band and the speed.
"""
import sys
from multiprocessing import Pool

import numpy as np

from synth import (Ring, band, bass, bell, brass, clank, clap, echo, hand_drum, hat, kick, loudness, marimba, master, pad, pluck, reed, room, save, shaker, snare, woodblock)

SCALES = {"mixolydian": (0, 2, 4, 5, 7, 9, 10), "major": (0, 2, 4, 5, 7, 9, 11), "dorian": (0, 2, 3, 5, 7, 9, 10), "dry": (0, 1, 4, 5, 7, 8, 10)}

# (sixteenth in the bar, length in sixteenths, step of the scale); steps above 6 are an octave higher
THEME = [
    [(0, 2, 4), (3, 2, 4), (6, 2, 5), (8, 4, 7), (12, 2, 5), (14, 2, 4)],
    [(0, 2, 3), (3, 2, 3), (6, 2, 4), (8, 6, 6)],
    [(0, 2, 5), (3, 2, 5), (6, 2, 7), (8, 4, 10), (12, 2, 9), (14, 2, 7)],
    [(0, 3, 4), (4, 2, 2), (6, 2, 4), (8, 7, 7)],
    [(0, 2, 4), (3, 2, 4), (6, 2, 5), (8, 4, 7), (12, 2, 5), (14, 2, 4)],
    [(0, 2, 3), (3, 2, 3), (6, 2, 4), (8, 4, 6), (12, 2, 7), (14, 2, 8)],
    [(0, 3, 9), (3, 3, 8), (6, 2, 7), (8, 3, 5), (11, 3, 7), (14, 2, 8)],
    [(0, 8, 7), (10, 2, 4), (12, 2, 5), (14, 2, 6)],
]
MIDDLE = [
    [(0, 6, 9), (6, 2, 8), (8, 8, 7)],
    [(0, 6, 8), (6, 2, 7), (8, 8, 5)],
    [(0, 6, 7), (6, 2, 8), (8, 4, 9), (12, 4, 11)],
    [(0, 14, 8)],
    [(0, 6, 9), (6, 2, 8), (8, 8, 7)],
    [(0, 6, 8), (6, 2, 7), (8, 4, 5), (12, 4, 7)],
    [(0, 4, 10), (4, 4, 9), (8, 4, 8), (12, 4, 7)],
    [(0, 4, 8), (4, 2, 7), (6, 2, 8), (8, 8, 4)],
]
# The answer of a second voice, where the theme rests
ANSWER = [[], [(12, 1, 9), (13, 1, 8), (14, 2, 7)], [], [(10, 1, 11), (11, 1, 9), (12, 2, 8), (14, 2, 7)], [], [], [], [(2, 1, 11), (4, 1, 11), (6, 2, 12)]]

STYLES = {
    "OpenRoad": dict(bpm=120, tonic=60, scale="mixolydian", roots=(0, 6, 3, 0, 0, 6, 3, 4), middle=(5, 3, 0, 4, 5, 3, 1, 4), lead="marimba", second="pluck", strum=(3, 6, 11, 14), drums="folk"),
    "HighGround": dict(bpm=114, tonic=62, scale="major", roots=(0, 4, 5, 3, 0, 4, 3, 4), middle=(3, 4, 5, 0, 3, 4, 1, 4), lead="bell", second="brass", strum=(2, 6, 10, 14), drums="march"),
    "CityWorks": dict(bpm=116, tonic=57, scale="dorian", roots=(0, 3, 0, 3, 0, 6, 3, 4), middle=(5, 6, 0, 3, 5, 6, 3, 4), lead="brass", second="pluck", strum=(2, 5, 10, 13), drums="funk"),
    "RedDust": dict(bpm=108, tonic=64, scale="dry", roots=(0, 1, 0, 0, 0, 1, 6, 0), middle=(3, 1, 0, 0, 3, 1, 6, 0), lead="reed", second="pluck", strum=(3, 6, 8, 14), drums="desert"),
    "Workshop": dict(bpm=96, tonic=60, scale="mixolydian", roots=(0, 6, 3, 0, 0, 6, 3, 4), middle=(5, 3, 0, 4, 5, 3, 1, 4), lead="pluck", second="marimba", strum=(4, 7, 12, 15), drums="workshop"),
}
LEVELS = {"marimba": .62, "bell": .40, "brass": .32, "reed": .21, "pluck": .56}


def note_of(style, step):
    scale = SCALES[style["scale"]]
    return style["tonic"] + scale[step % 7] + 12 * (step // 7)


def voice(kind, note, length, seed=0):
    if kind == "marimba":
        return marimba(note, max(.45, length + .25))
    if kind == "bell":
        return bell(note, max(.9, length + .6))
    if kind == "brass":
        return brass(note, length)
    if kind == "reed":
        return reed(note, length)
    return pluck(note, max(.5, length + .35), .55, seed)


def chord(style, root):
    """Root, fifth and octave, with the ninth or the third where the scale has a friendly one."""
    low = note_of(style, root)
    third = note_of(style, root + 2) - low
    return [low, low + 7, low + 12, low + (12 + third if third in (3, 4) else 14)]


def drums(ring, style, bar, at, sixteenth, part, r):
    """One bar. part: 0 theme, 1 everyone, 2 middle, 3 break."""
    kind, fill = style["drums"], bar % 8 == 7
    hit = lambda sound, step, level, pan=0: ring.add(sound, at + step * sixteenth + r.uniform(-.0025, .0025), level * r.uniform(.88, 1.06), pan)
    swing = .22 if kind in ("funk", "workshop") else 0
    if kind == "workshop":
        for s in (0, 7, 10) if part != 3 else (0, 10):
            hit(kick(), s, .55)
        for s in (4, 12):
            hit(clank(74, .35, bar), s, .20, .3), hit(clap(bar), s, .20)
        for s in range(0, 16, 2):
            hit(shaker(s), s + (swing if s % 4 else 0), .28 if s % 4 else .16, -.35)
        if part in (1, 2):
            for s in (6, 9, 14):
                hit(woodblock(83 - s % 3 * 3), s, .14, .5)
        return
    if part == 2:
        for s in (0, 10):
            hit(kick(), s, .72)
        hit(snare(bar) if kind != "desert" else clap(bar), 8, .42)
    elif part == 3:
        for s in (0, 4, 8, 12):
            hit(kick(), s, .66)
    elif kind == "desert":
        for s, low, level in ((0, 82, .8), (3, 150, .32), (6, 82, .62), (8, 150, .36), (10, 82, .5), (12, 150, .45), (14, 170, .25)):
            hit(hand_drum(low, .5, s), s, level, -.2 if low < 100 else .25)
        hit(kick(), 0, .6), hit(clap(bar), 12, .22, .15)
    else:
        for s in {"folk": (0, 6, 8), "march": (0, 8, 11), "funk": (0, 3, 7, 10)}[kind]:
            hit(kick(), s, .78)
        for s in (4, 12):
            hit(snare(bar + s), s, .46), hit(clap(bar + s), s, .20 if part else .10, .1)
    step = 1 if kind == "funk" and part == 1 else 2
    for s in range(0, 16, step):
        sound = shaker(s + bar) if kind in ("folk", "desert") else hat(False, s)
        hit(sound, s + (swing if s % 2 else 0), {0: .15, 2: .27}.get(s % 4, .11) * (.6 if part == 2 else 1), -.3)
    if kind != "desert" and part == 1 and bar % 2:
        hit(hat(True, bar), 14, .15, -.3)
    # The crew: a hammer on steel, never on the first beat
    if part in (1, 3):
        for s in ((6, 14) if bar % 2 else (10,)):
            hit(clank({"folk": 76, "march": 81, "funk": 71, "desert": 78}[kind], .4, s), s, .13, .55)
    if part == 3 or part == 0 and bar % 2:
        for s in (3, 7, 13):
            hit(woodblock(84 if s == 7 else 79), s, .12, -.55)
    if fill:
        for i, s in enumerate((10, 11, 12, 13, 14, 15)):
            hit(hand_drum(190 - 18 * i, .3, i), s, .30 + .05 * i, -.5 + .2 * i)


def tune(ring, style, notes, kind, at, sixteenth, octave, level, pan, seed):
    for s, long, step in notes:
        ring.add(voice(kind, note_of(style, step) + 12 * octave, long * sixteenth * .92, seed), at + s * sixteenth, level * LEVELS[kind], pan)


def loop(name):
    style = STYLES[name]
    sixteenth = 60 / style["bpm"] / 4
    r = np.random.default_rng(11)
    bars = 32
    length = bars * 16 * sixteenth
    beat, band_, lead = Ring(length), Ring(length), Ring(length)
    quiet = name == "Workshop"
    for bar in range(bars):
        part, inside, at = bar // 8, bar % 8, bar * 16 * sixteenth
        root = (style["middle"] if part == 2 else style["roots"])[inside]
        notes = chord(style, root)
        drums(beat, style, bar, at, sixteenth, part, r)
        # Bass: walks with the hammer rhythm, holds in the middle part, and leaves the break half empty
        low = notes[0] - 24 if notes[0] >= 60 else notes[0] - 12
        line = {2: ((0, 6, 0), (6, 2, 7), (8, 6, 0), (14, 2, 12)), 3: ((0, 2, 0), (3, 1, 0), (6, 2, 12))}.get(part, ((0, 3, 0), (3, 2, 0), (6, 2, 12), (8, 2, 0), (11, 2, 7), (14, 2, 12)))
        for s, long, up in line:
            band_.add(bass(low + up, long * sixteenth * .85, 700 if quiet else 1000), at + s * sixteenth, .19)
        # Rhythm: short plucked chords off the beat, spread like a strum
        if part != 2:
            for s in style["strum"]:
                for i, n in enumerate(notes[1:]):
                    band_.add(pluck(n + (0 if n > 58 else 12), .34, .45, i), at + s * sixteenth + i * .008, .085 if part else .10, -.45)
        if part == 2 or part == 1 and name in ("HighGround", "RedDust"):
            band_.add(pad([n if n >= 55 else n + 12 for n in notes], 16 * sixteenth - .02, bar), at, .20 if part == 2 else .10)
        if part in (2, 3):       # small running notes keep it moving
            order = (0, 1, 2, 3, 2, 1, 2, 3)
            for i in range(0, 16, 2):
                n = notes[order[i // 2]] + 12
                sound = bell(n, .5) if name == "HighGround" else marimba(n + (12 if n < 66 else 0), .4)
                band_.add(sound, at + i * sixteenth, .055 if part == 2 else .085, .45)
        # Tune
        up = 1 if style["tonic"] < 60 else 0
        if part < 2:
            tune(lead, style, THEME[inside], style["lead"], at, sixteenth, up, 1, .08, bar)
            if part == 1:
                tune(lead, style, ANSWER[inside], style["second"], at, sixteenth, up, .9, -.5, bar)
                if not quiet:
                    tune(lead, style, THEME[inside], style["second"], at, sixteenth, up - 1, .55, -.3, bar)
        elif part == 2:
            tune(lead, style, MIDDLE[inside], "brass" if name in ("HighGround", "CityWorks") else style["lead"], at, sixteenth, up, 1.05, 0, bar)
            if name in ("OpenRoad", "Workshop"):
                tune(lead, style, MIDDLE[inside], style["second"], at + sixteenth * 2, sixteenth, up, .4, .5, bar)
        elif inside in (1, 3, 5):
            tune(lead, style, ANSWER[1 if inside == 1 else 3], style["second"], at, sixteenth, up, .8, -.35, bar)
        elif inside >= 6:
            tune(lead, style, THEME[inside], style["lead"], at, sixteenth, up, .8, .1, bar)
    mixed = room(beat.data, .5, .10) + room(band_.data, .9, .14) + room(echo(lead.data, 3 * sixteenth, .22, 2), 1.3, .22)
    mixed = band(mixed, 42, 13500, 2)
    mixed = master(mixed)
    save(f"SW_Music_{name}", mixed)
    parts = np.array_split(np.arange(len(mixed)), 4)
    stems = " | ".join(" ".join(f"{loudness(x.data[p]):.0f}" for x in (beat, band_, lead)) for p in parts)
    crest = 20 * np.log10(np.abs(mixed).max() / np.sqrt((mixed ** 2).mean()))
    jump = np.abs(mixed[0] - mixed[-1]).max()
    return f"SW_Music_{name}: {length:.1f} s, {loudness(mixed):.1f} LUFS, crest {crest:.1f} dB, seam {jump:.3f}; drums band tune in each part: {stems}"


def ending(name):
    """Completed: the theme goes up and lands. Finale: the same with the whole crew. Failed: it runs down and gives up with a shrug."""
    style = dict(STYLES["OpenRoad"])
    s = 60 / {"Completed": 126, "Finale": 112, "Failed": 104}[name] / 4
    out = Ring({"Completed": 3.4, "Finale": 9.5, "Failed": 2.9}[name], loop=False)
    if name == "Failed":
        for i, (at, step) in enumerate(((0, 7), (3, 6), (6, 4), (10, 2))):
            out.add(marimba(note_of(style, step), .8), at * s, .5, -.1), out.add(brass(note_of(style, step) - 12, 2.2 * s), at * s, .22, .15)
        out.add(bass(36, .5), 10 * s, .5), out.add(clank(64, .6), 13 * s, .22, .4), out.add(clank(59, .6), 15 * s, .18, .5)
    else:
        rise = [(0, 2, 4), (2, 1, 4), (3, 3, 5), (6, 2, 7), (8, 2, 8), (10, 2, 9), (12, 12, 11)]
        full = name == "Finale"
        if full:
            rise = [(0, 2, 4), (3, 2, 4), (6, 2, 5), (8, 4, 7), (12, 2, 5), (14, 2, 4), (16, 2, 5), (19, 2, 5), (22, 2, 7), (24, 4, 9), (28, 2, 8), (30, 2, 7), (32, 4, 9), (36, 4, 10), (40, 4, 11), (44, 20, 14)]
        for at, long, step in rise:
            n = note_of(style, step)
            out.add(brass(n, long * s * .9), at * s, .26, -.15), out.add(marimba(n + 12, .7), at * s, .24, .2), out.add(brass(n - 12, long * s * .9), at * s, .14, .2)
            if full:
                out.add(bell(n + 12, 1.4), at * s, .12, .4)
        steps = [(0, 0), (6, 3), (8, 4), (12, 0)] if not full else [(0, 0), (8, 6), (16, 3), (24, 0), (32, 3), (36, 6), (40, 4), (44, 0)]
        for at, root in steps:
            notes = chord(style, root)
            out.add(bass(notes[0] - 24, 3.2 * s), at * s, .45), out.add(kick(), at * s, .7), out.add(clap(at), (at + 2) * s, .2)
            for i, n in enumerate(notes):
                out.add(pluck(n, 1.4, .5, i), at * s + i * .012, .16, -.4)
        last = steps[-1][0] * s
        out.add(pad([60, 64, 67, 72], 1.2 if not full else 3.2), last, .3), out.add(clank(76, .7), last, .25, .5)
        out.add(noise_swell(1.6 if not full else 3.), last, .16)
        for i in range(8 if full else 0):
            out.add(hand_drum(110 + 12 * i, .4, i), (40 + i / 2) * s, .4, -.4 + .1 * i)
    # The room needs empty space to ring into, or it would wrap round to the start
    padded = np.concatenate([out.data, np.zeros_like(out.data)])
    mixed = band(room(padded, 1.2, .2), 42, 13500, 2)[:len(out.data)]
    n = int(.35 * 32000)
    mixed[-n:] *= np.linspace(1, 0, n)[:, None]
    save(f"SW_{name}", master(mixed, -15))
    return f"SW_{name}"


def noise_swell(length):
    from synth import noise_hit
    return noise_hit(length, 5000, 13000, 2.2, 3)


def make(name):
    return loop(name) if name in STYLES else ending(name)


if __name__ == "__main__":
    wanted = sys.argv[1:] or [*STYLES, "Completed", "Finale", "Failed"]
    with Pool(4) as pool:
        for line in pool.imap(make, wanted):
            print(line, flush=True)
