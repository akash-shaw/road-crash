"""Building blocks for the game's sounds and music: oscillators, plucked strings, drums, filters and a room. Needs NumPy.

Everything is computed, so nothing here needs a licence. Loops are built on a ring: a note that rings past the end goes
on at the start, so there is no seam to hide.
"""
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
RATE = 32000
TAU = 2 * np.pi


def clock(length):
    return np.arange(int(round(length * RATE))) / RATE


def hz(note):
    """MIDI note number to frequency."""
    return 440. * 2 ** ((np.asarray(note) - 69) / 12)


def band(signal, low=0, high=1e9, order=3):
    """Keeps what lies between two frequencies. Works on a ring, along the first axis."""
    spectrum = np.fft.rfft(signal, axis=0)
    f = np.fft.rfftfreq(len(signal), 1 / RATE)
    gain = 1 / np.sqrt(1 + (f / high) ** (2 * order))
    if low > 0:
        gain = gain / np.sqrt(1 + (low / np.maximum(f, 1e-6)) ** (2 * order))
    return np.fft.irfft(spectrum * (gain if signal.ndim == 1 else gain[:, None]), len(signal), axis=0)


def env(t, attack=.005, decay=6., hold=None, release=.05):
    """Rises, falls exponentially, and ends softly after hold seconds."""
    e = np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t * decay)
    if hold is not None:
        e = e * np.clip(1 - (t - hold) / release, 0, 1)
    return e


def soft_ends(s, length=.004):
    n = min(int(length * RATE), len(s) // 2)
    ramp = np.linspace(0, 1, n) if s.ndim == 1 else np.linspace(0, 1, n)[:, None]
    s[:n] *= ramp
    s[-n:] *= ramp[::-1]
    return s


class Ring:
    """A stereo loop, or a stereo sound that simply ends."""

    def __init__(self, length, loop=True):
        self.data, self.loop = np.zeros((int(round(length * RATE)), 2)), loop

    def add(self, sound, at, level=1., pan=0.):
        """pan: -1 left, 1 right."""
        if sound.ndim == 1:
            a = (pan + 1) * np.pi / 4
            sound = np.stack([sound * np.cos(a), sound * np.sin(a)], axis=1) * 1.2
        start = int(round(at * RATE))
        if self.loop:
            place = (start + np.arange(len(sound))) % len(self.data)
            np.add.at(self.data, place, sound * level)
        else:
            end = min(len(self.data), start + len(sound))
            if end > start:
                self.data[start:end] += sound[:end - start] * level
        return self


def room(signal, seconds=1.1, wet=.18, dark=4200, seed=5):
    """A small bright room, made from fading noise that differs left and right. On a ring."""
    n = len(signal)
    r = np.random.default_rng(seed)
    m = min(n, int(seconds * RATE))
    t = np.arange(m) / RATE
    tail = np.zeros((n, 2))
    tail[:m] = r.normal(0, 1, (m, 2)) * np.exp(-t * 6.9 / seconds)[:, None]
    tail[:int(.012 * RATE)] = 0
    tail = band(tail, 220, dark)
    tail /= np.sqrt((tail ** 2).sum(axis=0))
    wet_part = np.fft.irfft(np.fft.rfft(signal, axis=0) * np.fft.rfft(tail, axis=0), n, axis=0)
    return signal + wet * wet_part


def echo(signal, delay, level=.28, times=3):
    """Repeats that jump from side to side. On a ring."""
    out = signal.copy()
    for i in range(1, times + 1):
        again = np.roll(signal, int(delay * i * RATE), axis=0)
        out += level ** i * (again[:, ::-1] if i % 2 else again)
    return out


def squeeze(signal, drive=1.):
    """Rounds off the peaks, as a tape does."""
    return np.tanh(signal * drive) / np.tanh(drive)


# ---- instruments ---------------------------------------------------------
def saw(f, t, voices=1, spread=.004, seed=1):
    """Several slightly mistuned saws with as many partials as fit."""
    r = np.random.default_rng(seed)
    out = np.zeros(len(t))
    for v in range(voices):
        g = f * (1 + spread * (v - (voices - 1) / 2))
        p = r.random()
        for k in range(1, min(28, int(RATE * .42 / g)) + 1):
            out += np.sin(TAU * k * (g * t + p)) / k
    return out / voices


def swept(f, length, partials, start, end, fall, square=False):
    """A note whose brightness falls: each partial has its own fade. Cheap, and free of harsh overtones."""
    t = clock(length)
    out = np.zeros(len(t))
    cut = end + (start - end) * np.exp(-t * fall)
    for k in range(1, partials + 1, 2 if square else 1):
        if f * k > RATE * .42:
            break
        out += np.sin(TAU * f * k * t) / k / np.sqrt(1 + (f * k / cut) ** 4)
    return t, out


def bass(note, length, bright=900):
    t, s = swept(hz(note), length + .06, 14, bright, 220, 9)
    s = .8 * s + .45 * np.sin(TAU * hz(note) * t)
    return s * env(t, .006, 1.6, length)


def pluck(note, length, bright=.5, seed=0):
    """A plucked string: noise that runs round a loop and loses its edge (Karplus and Strong)."""
    f = hz(note)
    period = RATE / f
    n = int(length * RATE)
    r = np.random.default_rng(int(note * 7 + seed))
    k = int(period)
    # Built from partials instead of a loop, so that it is exactly in tune
    t = np.arange(n) / RATE
    out = np.zeros(n)
    for h in range(1, min(24, int(RATE * .42 / f)) + 1):
        colour = np.abs(np.sin(np.pi * h * .19)) / h ** (1.5 - bright)
        out += colour * np.sin(TAU * f * h * (1 + .00012 * h * h) * t + r.random() * TAU) * np.exp(-t * (2.2 + h * (1.9 - bright)))
    del k
    return soft_ends(out, .002)


def marimba(note, length=.7):
    t = clock(length)
    f = hz(note)
    return (np.sin(TAU * f * t) * np.exp(-t * 7) + .38 * np.sin(TAU * 3.93 * f * t) * np.exp(-t * 22) + .12 * np.sin(TAU * 9.2 * f * t) * np.exp(-t * 60)) * env(t, .002, 0, length - .03, .03)


def bell(note, length=1.6):
    t = clock(length)
    f = hz(note)
    out = sum(a * np.sin(TAU * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 2.8), (2.0, .55, 3.6), (2.76, .28, 6), (5.4, .16, 11), (8.1, .06, 20)))
    return out * env(t, .002, 0, length - .1, .1)


def brass(note, length):
    """Rises into the note, like a small horn section."""
    t = clock(length + .09)
    f = hz(note) * (1 + .004 * np.sin(TAU * 5.2 * t) * np.clip(t * 4 - .6, 0, 1))
    phase = TAU * np.cumsum(f) / RATE
    cut = 500 + 2300 * np.clip(t / .05, 0, 1) * np.exp(-t * 3)
    out = sum(np.sin(k * phase + .3 * k) / k / np.sqrt(1 + (hz(note) * k / cut) ** 4) for k in range(1, 15) if hz(note) * k < RATE * .42)
    return out * env(t, .018, .8, length, .08)


def reed(note, length, bend=.6):
    """A nasal pipe that slides into the note."""
    t = clock(length + .08)
    slide = -bend * np.exp(-t * 26) + .16 * np.sin(TAU * 5.6 * t) * np.clip(t * 5 - .8, 0, 1)
    phase = TAU * np.cumsum(hz(note + slide)) / RATE
    shape = {1: .7, 2: .55, 3: 1., 4: .5, 5: .42, 6: .2, 7: .14, 8: .08}
    out = sum(a * np.sin(k * phase) for k, a in shape.items() if hz(note) * k < RATE * .42)
    return out * env(t, .016, .5, length, .07)


def pad(notes, length, seed=1):
    t = clock(length + .5)
    out = np.zeros((len(t), 2))
    for i, note in enumerate(notes):
        for side in (0, 1):
            f = hz(note) * (1 + .0022 * (1 if side else -1))
            out[:, side] += sum(np.sin(TAU * f * k * t + i + side) / k ** 1.8 for k in range(1, 7))
    e = np.clip(t / .25, 0, 1) * np.clip(1 - (t - length) / .5, 0, 1)
    return out * e[:, None] / len(notes)


def kick(length=.32, low=48, punch=1.):
    t = clock(length)
    return soft_ends(np.sin(TAU * (low * t + 3.1 * punch * (1 - np.exp(-t * 38)))) * np.exp(-t * 11) + .25 * np.sin(TAU * 1900 * t) * np.exp(-t * 330), .003)


def noise_hit(length, low, high, decay, seed=0):
    t = clock(length)
    return soft_ends(band(np.random.default_rng(seed).normal(0, .5, len(t)), low, high) * np.exp(-t * decay), .001)


def snare(seed=0):
    t = clock(.24)
    return .7 * np.sin(TAU * (182 * t + .5 * (1 - np.exp(-t * 60)))) * np.exp(-t * 24) + 1.2 * noise_hit(.24, 1100, 8500, 19, seed)


def clap(seed=0):
    out = np.zeros(int(.26 * RATE))
    for i, at in enumerate((0, .011, .023, .034)):
        h = noise_hit(.2, 900, 6200, 26 if i == 3 else 130, seed + i)
        s = int(at * RATE)
        out[s:s + len(h)] += h[:len(out) - s]
    return out


def hat(open_=False, seed=0):
    return noise_hit(.30 if open_ else .06, 6500, 14500, 13 if open_ else 75, seed)


def shaker(seed=0):
    t = clock(.09)
    return band(np.random.default_rng(seed).normal(0, .5, len(t)), 4200, 11000) * np.sin(np.pi * np.clip(t / .09, 0, 1)) ** 2


def clank(note=76, length=.4, seed=0):
    """A hammer on a steel pipe: the game's own percussion."""
    t = clock(length)
    f = hz(note)
    out = sum(a * np.sin(TAU * f * r * t + i) * np.exp(-t * d) for i, (r, a, d) in enumerate(((1, .8, 13), (1.483, .6, 17), (2.31, .5, 21), (3.17, .4, 30), (4.62, .25, 44))))
    return soft_ends(out + .5 * noise_hit(length, 2500, 9000, 160, seed), .001)


def woodblock(note=80):
    t = clock(.12)
    f = hz(note)
    return soft_ends((np.sin(TAU * f * t) + .5 * np.sin(TAU * f * 1.51 * t)) * np.exp(-t * 48), .001)


def hand_drum(low=95, slap=.4, seed=0):
    t = clock(.4)
    return soft_ends(np.sin(TAU * (low * t + 1.0 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11) + slap * noise_hit(.4, 700, 4200, 55, seed), .002)


def loudness(signal):
    """LUFS after ITU-R BS.1770, without the gate that skips silence."""
    two = signal if signal.ndim == 2 else signal[:, None]
    f = np.fft.rfftfreq(len(two), 1 / RATE)
    shelf = 10 ** (4 / 20 * 1 / (1 + (1500 / np.maximum(f, 1)) ** 4))
    low = 1 / np.sqrt(1 + (38 / np.maximum(f, 1e-3)) ** 4)
    heard = np.fft.irfft(np.fft.rfft(two, axis=0) * (shelf * low)[:, None], len(two), axis=0)
    return -.691 + 10 * np.log10((heard ** 2).mean(axis=0).sum() * (2 if signal.ndim == 1 else 1) + 1e-12)


def master(signal, target=-16., ceiling=.89):
    """Brings a sound to a loudness. Only the highest peaks are rounded, so drums keep their snap."""
    for _ in range(3):
        signal = signal * 10 ** ((target - loudness(signal)) / 20)
        over = np.abs(signal) > .6 * ceiling
        rounded = np.sign(signal) * ceiling * (.6 + .4 * np.tanh((np.abs(signal) / ceiling - .6) / .4))
        signal = np.where(over, rounded, signal)
    return signal


# ---- files ---------------------------------------------------------------
def save(name, signal, peak=None):
    """Mono or stereo, 16 bit. With a peak the sound is scaled to it."""
    signal = np.asarray(signal, float)
    if peak:
        signal = signal / np.max(np.abs(signal)) * peak
    path = ROOT / "SourceArt" / "Audio" / f"{name}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1 if signal.ndim == 1 else 2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(signal, -1, 1) * 32767).astype("<i2").tobytes())
    return path
