"""Computes every sound that is not music: machines, broken road, hits, rewards, buttons and the air of each environment.

  python Scripts/audio/effects.py [name ...]

Rules of the mix: machines and ambience are soft and have little above 3 kHz, so that they do not tire; rewards are bright
and short; warnings use a falling third. Each group is brought to one loudness, given at the bottom.
"""
import sys
from multiprocessing import Pool

import numpy as np

from synth import (RATE, TAU, Ring, band, bell, brass, clank, clock, echo, hand_drum, hat, loudness, marimba, master, noise_hit, pluck, room, save, soft_ends, woodblock)


def ring_noise(length, low, high, seed):
    return band(np.random.default_rng(seed).normal(0, .3, int(length * RATE)), low, high)


def whole(f, length):
    """The nearest frequency that fits a whole number of times into a loop."""
    return round(f * length) / length


def present(signal, more):
    """Lifts what a phone can play. Its speaker is almost silent below 300 Hz."""
    return signal + more * band(signal, 380, 4500, 2)


def level(signal):
    return signal / np.sqrt((signal ** 2).mean() + 1e-12)


# ---- machines: an engine under a tool, four seconds each --------------------
MACHINES = {
    # engine pitch, partials, uneven running, share of the engine; what the tool does and how often in a second
    "Badger": dict(engine=55, tone=(1, .5, .55, .25), wobble=.12, share=.55, tool="auger", rate=10, pitch=118, high=2300),
    "Jackrabbit": dict(engine=98, tone=(1, .75, .35, .3, .2, .12), wobble=.30, share=.42, tool="hammer", rate=16, pitch=176, high=3000),
    "Mammoth": dict(engine=36, tone=(.8, 1, .7, .6, .35, .25), wobble=.10, share=.62, tool="drum", rate=12, pitch=82, high=1700),
    "Camel": dict(engine=65, tone=(1, .25, .3, .08), wobble=.05, share=.45, tool="saw", rate=14, pitch=330, high=2600),
    "Rhino": dict(engine=44, tone=(1, .8, .65, .5, .42, .3, .2), wobble=.18, share=.6, tool="auger", rate=10, pitch=88, high=2000),
}


def machine(name):
    m, length = MACHINES[name], 4.
    r = np.random.default_rng(sum(map(ord, name)))
    t = clock(length)
    slow = m["wobble"] * (np.sin(TAU * .5 * t) + .6 * np.sin(TAU * 1.25 * t + 1) + .4 * np.sin(TAU * 2.75 * t + 2))
    engine = sum(a * np.sin(TAU * whole(m["engine"] * k, length) * t + slow * k + k) for k, a in enumerate(m["tone"], 1))
    # Cylinders fire: the hum pulses at half the pitch
    fire = whole(m["engine"] / 2, length)
    engine = np.tanh(engine * (1 + .35 * np.sin(TAU * fire * t + slow)) * 1.6)
    tool = np.zeros(len(t))
    hits = int(m["rate"] * length)
    for i in range(hits):
        n = int(.11 * RATE)
        k = np.arange(n) / RATE
        p = m["pitch"] * r.uniform(.94, 1.06)
        soft = r.uniform(.62, 1) * (1 if i % 2 else .84)
        if m["tool"] == "hammer":
            hit = np.sin(TAU * (p * k + .7 * np.exp(-k * 90))) * np.exp(-k * 62) + .5 * r.normal(0, .5, n) * np.exp(-k * 170)
        elif m["tool"] == "drum":
            hit = np.sin(TAU * (p * k + .5 * np.exp(-k * 40))) * np.exp(-k * 30) + .55 * r.normal(0, .5, n) * np.exp(-k * 52)
        elif m["tool"] == "saw":
            hit = .35 * r.normal(0, .5, n) * np.sin(np.pi * np.clip(k / .07, 0, 1)) ** 2
        else:
            hit = np.sin(TAU * (p * k + 1.1 * np.exp(-k * 60))) * np.exp(-k * 46) + .34 * r.normal(0, .5, n) * np.exp(-k * 105)
        at = int(i * length / hits * RATE + r.uniform(-.002, .002) * RATE)
        np.add.at(tool, (at + np.arange(n)) % len(tool), soft * hit)
    if m["tool"] == "saw":       # four blades, slightly apart, beat against each other
        for f in (331, 334.5, 497, 502):
            tool += .10 * np.sin(TAU * whole(f, length) * t + .8 * np.sin(TAU * 1.5 * t))
    elif m["tool"] == "drum":
        tool = level(tool) + .5 * level(ring_noise(length, 90, 700, 3)) * (1 + .4 * np.sin(TAU * 3 * t))
    out = m["share"] * level(engine) + (1 - m["share"]) * level(tool)
    save(f"SW_Drill_{name}", master(band(present(out, {"Camel": .6, "Jackrabbit": 3.2}.get(name, 5)), 60, m["high"], 2), -21))


# ---- the air of each environment, looped, stereo ----------------------------
def wind(length, low, high, speed, seed, gust=.55):
    t = clock(length)
    r = np.random.default_rng(seed)
    out = np.zeros((len(t), 2))
    for side in (0, 1):
        g = 1 + gust * sum(np.sin(TAU * whole(speed * k, length) * t + r.uniform(0, TAU)) / k for k in (1, 2, 3)) / 1.6
        out[:, side] = level(ring_noise(length, low, high, seed + side)) * np.clip(g, .1, None)
    return out


def bird(kind, r):
    """A few whistled syllables."""
    if kind == "tit":
        notes = [(0, .10, 4300, 4100), (.14, .10, 3300, 3250)] * 1 + [(.32, .10, 4300, 4100), (.46, .10, 3300, 3250)]
    elif kind == "thrush":
        notes = [(i * .11, .08, r.uniform(2300, 3600), r.uniform(2300, 3600)) for i in range(int(r.integers(3, 7)))]
    elif kind == "gull":
        notes = [(i * .30, .24, 1350 - 60 * i, 940 - 40 * i) for i in range(int(r.integers(2, 5)))]
    elif kind == "dove":
        notes = [(0, .22, 520, 560), (.28, .38, 600, 540), (.74, .22, 520, 500)]
    else:       # hawk
        notes = [(0, .75, 2700, 1900)]
    out = np.zeros(int((notes[-1][0] + notes[-1][1] + .02) * RATE))
    for at, long, a, b in notes:
        k = clock(long)
        f = a + (b - a) * k / long
        phase = TAU * np.cumsum(f) / RATE
        s = np.sin(phase) + (.5 * np.sin(2 * phase) + .4 * np.sin(3 * phase) if kind == "gull" else .12 * np.sin(2 * phase))
        i = int(at * RATE)
        out[i:i + len(k)] += (s * np.sin(np.pi * k / long) ** .8)[:len(out) - i]
    return out


def ambience(name):
    length = 16.
    r = np.random.default_rng(sum(map(ord, name)) + 4)
    t, out = clock(length), Ring(length)
    def birds(kind, count, loud, far=.8):
        for i in range(count):
            out.add(bird(kind, r), (i + r.uniform(.1, .9)) * length / count, loud * r.uniform(.4, 1), r.uniform(-far, far))
    if name == "Countryside":
        out.data += .11 * wind(length, 160, 900, .1, 3)
        birds("tit", 3, .10), birds("thrush", 5, .08), birds("dove", 1, .07)
    elif name == "Snow":
        out.data += .20 * wind(length, 220, 720, .125, 9, .8) + .05 * wind(length, 1800, 4200, .19, 12, 1)
        birds("tit", 1, .04)
    elif name == "Beachside":
        for i in range(3):       # waves roll in, break and run out
            n = int(7.2 * RATE)
            k = np.arange(n) / RATE
            swell = np.clip(k / 2.6, 0, 1) ** 2 * np.exp(-np.clip(k - 2.6, 0, None) * .9)
            for side, pan in enumerate((-.7, .7)):
                noise = np.random.default_rng(20 + i * 2 + side).normal(0, .5, n)
                wave_ = band(noise, 180, 1500) * swell + .55 * band(noise, 1500, 6000) * swell ** 2
                out.add(soft_ends(wave_), i * length / 3 + r.uniform(-.4, .4), .55, pan)
        out.data += .05 * wind(length, 200, 800, .1, 5)
        birds("gull", 3, .055)
    elif name == "Village":
        out.data += .07 * wind(length, 160, 800, .125, 14)
        birds("dove", 3, .10), birds("thrush", 3, .06)
        for i in range(7):       # bells of the grazing animals, far away
            out.add(clank(83 + int(r.integers(0, 3)) * 2, .5, i), r.uniform(0, length), .022, r.uniform(.2, .9))
        for i in range(5):       # somebody at work
            out.add(woodblock(66), 9 + i * .42 + r.uniform(-.02, .02), .07, -.7)
    elif name == "ModernCity":
        out.data += .26 * wind(length, 55, 330, .19, 7, .35) + .035 * wind(length, 600, 1800, .25, 8, .6)
        for at, pan in ((3.2, -.6), (10.6, .7)):       # horns, streets away
            k = clock(.34)
            horn = sum(np.sin(TAU * f * n * k) / n for f in (370, 466) for n in (1, 2, 3)) * np.clip(k / .03, 0, 1) * np.clip((.34 - k) / .08, 0, 1)
            out.add(horn, at, .016, pan), out.add(horn, at + .42, .012, pan)
        for at in (1., 6.5, 12.8):       # a car passes on a side street
            k = clock(3.)
            out.add(band(np.random.default_rng(int(at * 10)).normal(0, .5, len(k)), 120, 1100) * np.sin(np.pi * k / 3) ** 3, at, .22, r.uniform(-.8, .8))
    elif name == "Desert":
        out.data += .19 * wind(length, 170, 520, .125, 31, .9) + .06 * wind(length, 900, 3200, .19, 33, 1)
        f = 410 + 50 * np.sin(TAU * whole(.125, length) * t) + 26 * np.sin(TAU * whole(.3125, length) * t)
        turns = np.cumsum(f) / RATE
        whistle = np.sin(TAU * turns * round(turns[-1]) / turns[-1]) * np.clip(np.sin(TAU * whole(.125, length) * t), 0, 1) ** 2
        out.data += (.022 * whistle)[:, None]
        birds("hawk", 1, .03)
    elif name == "Mountains":
        out.data += .16 * wind(length, 200, 640, .1, 41, .8) + .10 * wind(length, 1300, 4200, .5, 43, .12)      # a stream below the road
        birds("hawk", 2, .045), birds("thrush", 2, .04)
    elif name == "Rain":
        out.data += .20 * wind(length, 900, 5200, .125, 51, .15)
        for i in range(700):
            out.add(noise_hit(.02, 1500, 7000, 260, i), r.uniform(0, length), r.uniform(.05, .32), r.uniform(-1, 1))
    elif name == "Night":
        for voice, (f, pan) in enumerate(((3900, -.7), (4350, .6), (3550, .1))):      # crickets, each in its own rhythm
            count = (14, 11, 9)[voice]
            for i in range(count):
                for j in range(4):
                    k = clock(.035)
                    out.add(np.sin(TAU * f * k) * np.sin(np.pi * k / .035), i * length / count + j * .055 + voice * .3, .09, pan)
        out.data += .05 * wind(length, 150, 600, .125, 61)
        out.add(np.concatenate([bird("dove", r) * .8]), 5.5, .05, -.9)
    elif name == "Storm":
        out.data += .30 * wind(length, 160, 900, .1875, 71, .95) + .05 * wind(length, 1500, 4000, .25, 73, 1)
    save(f"SW_Air_{name}", master(band(out.data, 60, 9000, 2), {"Rain": -24, "Night": -29, "Storm": -23}.get(name, -26)))


# ---- one-shots -------------------------------------------------------------
def crumble():
    """Gravel and cracking asphalt: many tiny grains over a low rumble."""
    length = 6.
    r = np.random.default_rng(7)
    out = .30 * level(ring_noise(length, 70, 420, 5))
    for i in range(760):
        n = int(r.uniform(.006, .04) * RATE)
        k = np.arange(n) / RATE
        grain = np.sin(TAU * r.uniform(300, 1900) * k) * .5 + r.uniform(-1, 1, n) * .7
        np.add.at(out, (r.integers(len(out)) + np.arange(n)) % len(out), 3.2 * r.uniform(.05, .5) ** 1.5 * grain * np.exp(-k * r.uniform(90, 240)))
    for i in range(14):       # now and then a whole piece breaks off
        n = int(.16 * RATE)
        k = np.arange(n) / RATE
        np.add.at(out, (r.integers(len(out)) + np.arange(n)) % len(out), 1.3 * r.uniform(.5, 1) * np.sin(TAU * (r.uniform(110, 170) * k + .8 * np.exp(-k * 60))) * np.exp(-k * 34))
    return band(out, 60, 3400), -22


def debris(length, count, low, high, seed, start=.08):
    r = np.random.default_rng(seed)
    out = np.zeros(int(length * RATE))
    for _ in range(count):
        k = clock(r.uniform(.03, .08))
        s = np.sin(TAU * r.uniform(low, high) * k) * np.exp(-k * 70) + .4 * r.normal(0, .5, len(k)) * np.exp(-k * 120)
        i = int((start + (length - start - .1) * r.random() ** 1.6) * RATE)
        out[i:i + len(s)] += r.uniform(.12, .5) * s[:len(out) - i]
    return out


def thump(length=.8, f=62, decay=9.):
    t = clock(length)
    return np.sin(TAU * (f * t + 1.7 * (1 - np.exp(-t * 26)))) * np.exp(-t * decay)


def lay(length, *parts):
    out = np.zeros(int(length * RATE))
    for at, s, loud in parts:
        i = int(at * RATE)
        out[i:i + len(s)] += loud * s[:max(0, len(out) - i)]
    return out


def tones(length, *notes, kind=marimba, long=None, double=None):
    parts = [(at, kind(n) if long is None else kind(n, long), loud) for at, n, loud in notes]
    if double:
        parts += [(at, double(n + 12), loud * .4) for at, n, loud in notes]
    return lay(length, *parts)


ONE_SHOTS = {
    "Crumble_Loop": crumble,
    # Hits: the same heavy base, and the material on top of it
    "Hit_Pothole": lambda: (lay(.8, (0, thump(.8, 50, 8), 1.4), (0, noise_hit(.5, 150, 1500, 12, 1), 1.0), (0, debris(.8, 18, 260, 900, 1), .8)), -13),
    "Hit_Barrier": lambda: (lay(.9, (0, thump(.7, 68), 1.0), (0, woodblock(62), .9), (.02, woodblock(57), .8), (0, noise_hit(.3, 700, 4200, 24, 2), 1.4), (0, debris(.9, 16, 500, 1700, 2), .9)), -13),
    "Hit_Pipes": lambda: (lay(1.1, (0, thump(.7, 58), 1.0), (0, clank(64, .9), .8), (.05, clank(59, .9, 1), .6), (.21, clank(66, .7, 2), .35), (.38, clank(61, .6, 3), .22), (0, noise_hit(.3, 400, 3000, 20, 3), .8)), -13),
    "Hit_Van": lambda: (lay(1.1, (0, thump(.9, 54, 7), 1.3), (0, noise_hit(.6, 200, 2600, 10, 4), 1.5), (0, clank(55, .5), .5), (.10, noise_hit(.4, 3500, 9000, 16, 5), .5), (.06, debris(1., 14, 1800, 4200, 4), .4), (0, debris(1.1, 14, 300, 1000, 5), .7)), -13),
    "Smash": lambda: (lay(.6, (0, thump(.4, 80, 14), .8), (0, noise_hit(.3, 500, 3500, 22, 6), 1.2), (0, debris(.6, 14, 400, 1500, 6), .9)), -17),
    "Star": lambda: (tones(.5, (0, 84, 1), (.05, 91, .8), kind=bell, long=.44), -20),
    "Water": lambda: (water(), -17),
    "PowerUp": lambda: (tones(.9, (0, 72, .8), (.06, 79, .9), (.12, 84, 1), (.18, 91, .9), kind=marimba, double=bell), -16),
    "PowerUpEnd": lambda: (tones(.5, (0, 79, .8), (.09, 72, .8)), -22),
    "Repair": lambda: (repair(), -15),
    "Bumper": lambda: (lay(.7, (0, thump(.5, 90, 12), .9), (0, spring(), 1.), (0, noise_hit(.2, 600, 3000, 30, 8), .6)), -15),
    "LowHealth": lambda: (tones(.95, (0, 67, 1), (.16, 63, 1), (.42, 67, .8), (.58, 63, .8), kind=lambda n: brass(n, .13)), -19),
    "LowWater": lambda: (tones(.85, (0, 76, 1), (.15, 72, 1), (.30, 69, 1), double=lambda n: marimba(n)), -19),
    "Lane": lambda: (lane(), -27),
    "Start": lambda: (start(), -17),
    "Tunnel": lambda: (tunnel(), -20),
    "Thunder": lambda: (thunder(), -19),
    "Click": lambda: (lay(.09, (0, woodblock(69)[:int(.09 * RATE)], 1), (0, noise_hit(.05, 900, 4200, 140, 9), .3)), -22),
    "Back": lambda: (lay(.1, (0, woodblock(62)[:int(.1 * RATE)], 1)), -23),
    "Tick": lambda: (lay(.05, (0, woodblock(86)[:int(.05 * RATE)], 1)), -28),
    "Stamp": lambda: (lay(.6, (0, thump(.35, 78, 15), 1.1), (0, clank(76, .5), .5), (.01, bell(84, .5), .5)), -16),
    "Crown": lambda: (tones(1.1, (0, 79, .8), (.08, 84, .9), (.16, 88, 1), kind=bell, long=.9), -17),
    "NewBest": lambda: (tones(1.3, (0, 72, .8), (.10, 72, .6), (.20, 79, .9), (.32, 84, 1), kind=lambda n: brass(n, .16), double=marimba), -16),
    "Unlock": lambda: (unlock(), -15),
}


def water():
    out = np.zeros(int(.8 * RATE))
    for at, f in ((0, 330), (.08, 430), (.16, 560), (.24, 740), (.33, 610)):
        k = clock(.15)
        s = np.sin(TAU * (f * k + .8 * f * k ** 2 / .15)) * np.exp(-k * 21) * (1 - np.exp(-k * 300))
        i = int(at * RATE)
        out[i:i + len(k)] += s
    t = clock(.8)
    return soft_ends(out + 1.3 * band(np.random.default_rng(3).normal(0, .5, len(t)), 900, 5200) * np.exp(-t * 7) * (1 - np.exp(-t * 40)))


def repair():
    """Three turns of a ratchet, then a bright confirmation."""
    parts = [(turn * .17 + i * .024, noise_hit(.03, 1200, 6000, 170, i) + .8 * woodblock(88 + i)[:int(.03 * RATE)], .8) for turn in range(3) for i in range(5)]
    return lay(1.4, *parts, (.55, marimba(76), .9), (.64, marimba(83), 1), (.64, bell(88, .7), .5), (.55, clank(76, .5), .3))


def spring():
    t = clock(.6)
    return np.sin(TAU * (240 * t + 3.2 * np.sin(TAU * 13 * t) * np.exp(-t * 6))) * np.exp(-t * 8)


def lane():
    """Tyres and air, very short."""
    t = clock(.22)
    return soft_ends(band(np.random.default_rng(12).normal(0, .5, len(t)), 350, 2100) * np.sin(np.pi * t / .22) ** 2)


def start():
    """The engine catches, then the tools drop onto the road."""
    t = clock(1.1)
    f = 42 + 70 * (1 - np.exp(-np.clip(t - .18, 0, None) * 6)) * np.exp(-np.clip(t - .5, 0, None) * 1.6)
    phase = TAU * np.cumsum(f) / RATE
    engine = np.tanh(sum(np.sin(k * phase) / k ** .7 for k in range(1, 7))) * np.clip(t / .05, 0, 1) * np.clip((1.1 - t) / .45, 0, 1)
    return lay(1.15, (0, band(engine, 50, 1900), .8), (0, noise_hit(.1, 300, 2400, 50, 14), .5), (.42, thump(.5, 70, 11), 1.1), (.42, noise_hit(.4, 300, 2600, 14, 15), .8), (.42, debris(.7, 12, 300, 1200, 15), .6))


def tunnel():
    """Air closes in and opens again, for the moment under the roof."""
    t = clock(2.6)
    s = band(np.random.default_rng(16).normal(0, .5, len(t)), 90, 900) * np.sin(np.pi * t / 2.6) ** 1.6
    return soft_ends(s + .25 * np.sin(TAU * 74 * t) * np.sin(np.pi * t / 2.6) ** 2, .05)


def thunder():
    t = clock(4.2)
    r = np.random.default_rng(17)
    s = np.zeros(len(t))
    for at, loud in ((0, 1), (.35, .7), (.9, .8), (1.7, .45), (2.4, .3)):
        k = np.clip(t - at, 0, None)
        s += loud * band(r.normal(0, .5, len(t)), 38, 260) * (1 - np.exp(-k * 14)) * np.exp(-k * 2.1) * (t >= at)
    return soft_ends(s, .05)


def unlock():
    """A chord that opens, with a lock falling away."""
    parts = [(0, clank(71, .4), .5), (.05, woodblock(60), .5)]
    for i, n in enumerate((60, 64, 67, 72, 76)):
        parts += [(.16 + .07 * i, pluck(n, 1.2, .6, i), .5), (.16 + .07 * i, bell(n + 12, 1.1), .35)]
    return lay(1.8, *parts, (.56, brass(72, .7), .6), (.56, brass(67, .7), .4), (.56, noise_hit(.9, 5000, 13000, 4, 18), .3))


def one_shot(name):
    signal, loud = ONE_SHOTS[name]()
    if name in ("Crown", "NewBest", "Unlock", "Repair", "Stamp", "PowerUp"):      # rewards ring in a small room
        n = len(signal)
        two = np.stack([np.concatenate([signal, np.zeros(n)])] * 2, axis=1)
        signal = room(two, .7, .16)[:int(n * 1.15)].mean(axis=1)
    if not name.endswith("Loop"):
        n = min(len(signal) // 3, int(.06 * RATE))
        signal[-n:] *= np.linspace(1, 0, n)
    if name.startswith(("Hit", "Smash", "Bumper", "Start", "Thunder", "Tunnel")):
        signal = present(signal, 1.6)
    save(f"SW_{name}", master(signal, loud))


AIR = ("Countryside", "Snow", "Beachside", "Village", "ModernCity", "Desert", "Mountains", "Rain", "Night", "Storm")


def make(job):
    kind, name = job
    {"machine": machine, "air": ambience, "shot": one_shot}[kind](name)
    return f"{kind} {name}"


if __name__ == "__main__":
    jobs = [("machine", n) for n in MACHINES] + [("air", n) for n in AIR] + [("shot", n) for n in ONE_SHOTS]
    wanted = sys.argv[1:]
    with Pool(4) as pool:
        print(*pool.map(make, [j for j in jobs if not wanted or j[1] in wanted], chunksize=1), sep="\n")
