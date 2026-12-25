"""What every environment after the countryside is built with: ground, backdrop, tunnel mouths and small shared shapes."""
from mathutils import Matrix
import math
import random

import road
import terrain
from kit import *
from foliage import SINK

TAU = 2 * math.pi
XS = [2.5 * i for i in range(13)]
A0, A1 = math.radians(-105), math.radians(105)


def quad(k, pts, color, m=None, **kw):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    k.add(bm, color, m, outward=False, **kw)


def wash(low, high, z0, z1):
    return lambda co, nn, f: mix(low, high, smoothstep(z0, z1, co.z))


def lit(low, high, z0=-.4, z1=1.0):
    """Light on faces that look up."""
    return lambda co, nn, f: mix(low, high, smoothstep(z0, z1, nn.z))


def done(k, **kw):
    return k.finish(**{"ground": False, "ao": .42, "ao_dist": .6, "top": .05, "grade": .05, "sharp": 42, **kw})


# ---- ground ----------------------------------------------------------------
def ground(name, height, paint, ys, extra=None, sharp=40, xs=XS):
    """30 m of land on both sides. paint(x, y): its colour; it must be the same at both ends. extra(kit) adds to it."""
    k = Kit(name)
    for s in (1, -1):
        bm = bmesh.new()
        rows = [[bm.verts.new((x, s * y, height(x, s * y))) for y in ys] for x in xs]
        for a, b in zip(rows, rows[1:]):
            for j in range(len(ys) - 1):
                q = (a[j], b[j], b[j + 1], a[j + 1])
                bm.faces.new(q if s > 0 else q[::-1])
        k.add(bm, lambda co, nn, f: paint(co.x, co.y), outward=False)
    if extra:
        extra(k)

    def normal(co):
        """The land rolls the light softly. What stands on it keeps its own shape."""
        z = height(co.x, co.y)
        if abs(co.z - z) > .02:
            return None
        e = .05
        return ((height(co.x - e, co.y) - height(co.x + e, co.y)) / (2 * e), (height(co.x, co.y - e) - height(co.x, co.y + e)) / (2 * e), 1)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=sharp, normal_fn=normal if sharp < 90 else None)


def track(k, height, colors, seed=4, x0=15.0, far=24.0, sides=(1, -1), width=1.7, court=8.5):
    """A track from the road to a yard, for houses to stand on. colors: edge, middle, wheel marks."""
    ys = [y for y in (4.75, 5.4, 6.1, 7.0, 8.4, 10.2, 12.0, 14.0, 17.0, 20.5, 24.0, 26.2) if y <= far + 2.3]
    half = dict(zip((4.75, 5.4, 6.1, 7.0, 8.4, 10.2, 12.0, 14.0, 17.0, 20.5, 24.0, 26.2), (width + 1.1, width + .3, width, width, width, width + .2, court * .4, court * .8, court, court, court * .85, court * .5)))
    rnd = random.Random(seed)
    for s in sides:
        bm = bmesh.new()
        rows = []
        for y in ys:
            row = []
            for q in (-1.0, -.62, -.25, .25, .62, 1.0):
                edge = abs(q) == 1
                x = x0 + half[y] * q + (rnd.uniform(-.25, .25) if edge else 0)
                row.append(bm.verts.new((x, s * y, height(x, s * y) + (-.06 if edge else .05))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for j in range(5):
                q = (a[j], a[j + 1], b[j + 1], b[j])
                bm.faces.new(q if s > 0 else q[::-1])

        def paint(co, nn, f):
            if co.z < height(co.x, co.y):
                return colors[0]
            wheel = abs(abs(co.x - x0) - width * .5) < .55 and abs(co.y) < 12
            return mix(colors[1], colors[2], .95 if wheel else .25 + .30 * math.sin(co.x * .8 + abs(co.y)))
        k.add(bm, paint, outward=False)


def patch(k, height, spots, color, lift=.03, n=7, seed=0):
    """Flat uneven spots on the land: bare earth, leaves, wet sand. spots: (x, y, radius along x, radius along y)."""
    rnd = random.Random(seed)
    for x, y, rx, ry in spots:
        a0 = rnd.uniform(0, 6)
        pts = [(x + rx * rnd.uniform(.75, 1.15) * math.cos(a0 + TAU * i / n), y + ry * rnd.uniform(.75, 1.15) * math.sin(a0 + TAU * i / n)) for i in range(n)]
        bm = bmesh.new()
        ring = [bm.verts.new((p, q, height(p, q) + lift * .3)) for p, q in pts]
        mid = bm.verts.new((x, y, height(x, y) + lift * 1.5))
        for i in range(n):
            bm.faces.new((ring[i], ring[(i + 1) % n], mid))
        k.add(bm, color, outward=False)


# ---- backdrop ----------------------------------------------------------------
def roll(h, amp, ph):
    """Height of a line of hills at an angle."""
    return lambda a: h + amp * (.55 * math.sin(a * 5 + ph) + .30 * math.sin(a * 11 + ph * 2.3) + .15 * math.sin(a * 19 + ph))


def band(k, r, n, height, low, high, foot=-6, deep=6, a0=A0, a1=A1, rows=3):
    """One soft layer of hills round the horizon, seen from inside."""
    bm = bmesh.new()
    lines = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        z = height(a)
        line = [((r - 3) * math.cos(a), (r - 3) * math.sin(a), foot)]
        for j in range(1, rows + 1):
            t = j / rows
            q = r + deep * t * t
            line.append((q * math.cos(a), q * math.sin(a), z * (1 - (1 - t) ** 1.6)))
        lines.append([bm.verts.new(p) for p in line])
    top = max(height(a0 + (a1 - a0) * i / n) for i in range(n + 1))
    for a, b in zip(lines, lines[1:]):
        for j in range(rows):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    k.add(bm, lambda co, nn, f: mix(low, high, smoothstep(0, top, co.z)), outward=False)


def peaks(k, r, tops, light, shade, cap, cap_shade, snow_line=.55, foot=-4, seed=1, light_from=1, steps=12, rough=1.0):
    """Mountains of flat faces, painted as if the sun came from one side. tops: (degrees, height, half width in degrees).
    Each has a crooked ridge with shoulders, and a cap whose lower edge runs up and down."""
    rnd = random.Random(seed)
    at = lambda a, z, q=0: Vector(((r + q) * math.cos(a), (r + q) * math.sin(a), z))
    for deg, h, half in tops:
        a, w = math.radians(deg), math.radians(half)
        lean = rnd.uniform(-.18, .18)
        ridge = []
        for i in range(steps):
            q = -1 + 2 * i / (steps - 1)
            t = 1 - abs(q - lean) / (1 + lean * (1 if q < lean else -1))
            shoulder = rnd.uniform(-.10, .13) * rough if .1 < t < .9 else 0
            ridge.append((a + w * (q + rnd.uniform(-.03, .03)), max(.02, t ** 1.4 + shoulder * (1.3 - t)) * h))
        top = max(z for _, z in ridge)
        rows = []
        for i, (b, z) in enumerate(ridge):
            line = min(z * .97, top * (snow_line + rnd.uniform(-.10, .10) * rough))
            out = -7 if i % 2 else -2            # every second spur stands out, so the faces turn to and fro
            rows.append((at(b, foot, out * 1.6), at(b + rnd.uniform(-.1, .1) * w / steps, max(foot + 1, line), out), at(b, z, 6)))
        for i in range(steps - 1):
            sun = (i % 2 == 0) == (light_from > 0)
            for j, c in ((0, light if sun else shade), (1, cap if sun else cap_shade)):
                pts = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                bm = bmesh.new()
                f = bm.faces.new([bm.verts.new(p) for p in pts])
                f.normal_update()
                if f.normal.dot(-f.calc_center_median()) < 0:
                    f.normal_flip()
                k.add(bm, rgb(c) * (1 + rnd.uniform(-.03, .03)), outward=False, flat=True)


def on(r, height, a, t=0.0, back=2.0):
    """A place on a layer of hills, t = 0 at its foot and 1 at the top."""
    return Vector(((r + back * t) * math.cos(a), (r + back * t) * math.sin(a), height(a) * t))


def spires(k, places, low, high, size=2.2, seed=3):
    """Far fir trees: three-sided cones that look at the player. places: points."""
    rnd = random.Random(seed)
    for p in places:
        h, w = size * rnd.uniform(1.5, 2.4), size * rnd.uniform(.42, .6)
        inward = Vector((-p.x, -p.y, 0)).normalized()
        side = Vector((-inward.y, inward.x, 0))
        bm = bmesh.new()
        t = bm.verts.new(p + Vector((0, 0, h)))
        l, m, r = (bm.verts.new(q) for q in (p - side * w - Vector((0, 0, .8)), p + inward * w * .8 - Vector((0, 0, .8)), p + side * w - Vector((0, 0, .8))))
        for vs in ((l, m, t), (m, r, t)):
            f = bm.faces.new(vs)
            f.normal_update()
            if f.normal.dot(inward) < 0:
                f.normal_flip()
        z = p.z
        k.add(bm, lambda co, nn, f: mix(low, high, smoothstep(0, h, co.z - z)), outward=False)


def finish_hills(k):
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=30)


# ---- the road of an environment ------------------------------------------------
def road_group(prefix, seeds=(11, 23, 37, 58), **theme):
    """Three kinds of road, four pieces of broken road and four bits of rubble in the materials of an environment."""
    def make():
        road.use(**theme)
        out = [road.road_segment(f"{prefix}_Road" + ("" if s == "A" else "_" + s), s) for s in "ABC"]
        out += [road.road_damage(c, s, f"{prefix}_Damage_") for c, s in zip("ABCD", seeds)] + [road.rubble(c, s, f"{prefix}_Rubble_") for c, s in zip("ABCD", (1, 5, 8, 3))]
        road.use()
        return out
    return make, [1450] * 3 + [480] * 4 + [40] * 4


def drift(k, x, y, long, wide, tall, color, seed=0, n=7, base=0.0):
    """A low heap with thin edges, lying on the road or at its side."""
    rnd = random.Random(seed)
    a0 = rnd.uniform(0, 6)
    bm = bmesh.new()
    rows = []
    for q, z in ((1, .004), (.62, tall * .72), (0, tall)):
        if q:
            rows.append([bm.verts.new((x + long * q * rnd.uniform(.85, 1.12) * math.cos(a0 + TAU * i / n), y + wide * q * rnd.uniform(.85, 1.12) * math.sin(a0 + TAU * i / n), base + z)) for i in range(n)])
        else:
            rows.append(bm.verts.new((x, y, base + z)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
        bm.faces.new((rows[1][i], rows[1][j], rows[2]))
    k.add(bm, color, outward=False, ao=False)


def fit_length(obj, length=1.44):
    """Presses an obstacle to a length in metres along the road, so that it looks as long as its collision."""
    size = obj.dimensions.x or max(v.co.x for v in obj.data.vertices) - min(v.co.x for v in obj.data.vertices)
    obj.data.transform(Matrix.Diagonal((min(1, length / size), 1, 1, 1)))
    return obj
