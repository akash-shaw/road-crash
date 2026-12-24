"""Road, ground, broken road strips, finish arch, obstacles, collectibles and effect meshes."""
import math
import random

from kit import *

TAU = 2 * math.pi
LENGTH = 30.0


# ---- road ----------------------------------------------------------------
def road_segment():
    k = Kit("SM_Road_Segment")
    xs = sorted({round(2.5 * i, 4) for i in range(13)} | {round(1.5 * i, 4) for i in range(21)})
    # (outer |y|, inner |y|, kind)
    half = [(-4.5, -.06), (-4.46, .09), (-4.18, .10), (-4.1, 0), (-3.91, 0), (-3.79, 0), (-1.31, 0), (-1.19, 0)]
    prof = half + [(-y, z) for y, z in reversed(half)]
    n = len(prof) - 1
    patches = {(4, 5): .94, (15, 9): .94, (20, 5): 1.05, (10, 7): 1.04, (24, 9): .94}

    def tone(x, y):
        w = 1 + .035 * math.sin(TAU * x / 30 + y) * math.cos(2 * TAU * x / 30 - .7 * y)
        return w * (1 - .14 * smoothstep(3.0, 4.1, abs(y)))

    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rows = [[bm.verts.new((x, y, z)) for y, z in prof] for x in xs]
    info = []
    for i in range(len(xs) - 1):
        for j in range(n):
            s = min(j, n - 1 - j)
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            f[tag] = len(info)
            kind = "kerb" if s < 3 else "line" if s == 4 else "dash" if s == 6 and xs[i] % 3 < 1.49 else "road"
            block = int(xs[i] // 2.5) % 2
            info.append((kind, patches.get((i, j), 1), block, s))

    def color(co, nn, i):
        kind, p, block, s = info[i]
        if kind == "kerb":
            return mix("#E9E4D6" if block else "#CBD0DA", "#6A7080", .35 if s != 1 else 0)
        if kind in ("line", "dash"):
            return rgb(LINE) * (.97 + .03 * math.sin(co.x * 4))
        return rgb(ASPHALT) * tone(co.x, co.y) * p

    k.add(bm, color, outward=False)
    return k.finish(ground=False, cull=False, ao=.4, ao_dist=.3, top=0, grade=0, sharp=70)


def ground_height(x, y):
    a = abs(y)
    side = 0 if y > 0 else 1.9
    s = smoothstep(7, 48, a)
    w = .50 + .32 * math.sin(TAU * x / 30 + side + a * .11) + .18 * math.sin(2 * TAU * x / 30 - a * .17 + side * 2)
    bump = .06 * smoothstep(4.6, 6, a) * (1 + math.sin(TAU * x / 30 * 2 + a + side))
    return -.05 + 2.45 * s * w + bump


def ground_segment():
    k = Kit("SM_Ground_Segment")
    ys = [4.4, 5.0, 6.2, 8, 10.5, 13.5, 17.5, 22.5, 28.5, 36, 47, 60]
    for sgn in (1, -1):
        bm = bmesh.new()
        rows = [[bm.verts.new((x, sgn * y, ground_height(x, sgn * y))) for y in ys] for x in [2.5 * i for i in range(13)]]
        for a, b in zip(rows, rows[1:]):
            for j in range(len(ys) - 1):
                q = (a[j], b[j], b[j + 1], a[j + 1])
                bm.faces.new(q if sgn > 0 else q[::-1])

        def color(co, nn, i):
            a = abs(co.y)
            t = .5 + .5 * math.sin(TAU * co.x / 30 * 2 + a * .55 + sgn) * math.cos(TAU * co.x / 30 - a * .33 + sgn * 2)
            c = mix(GRASS_B, GRASS_A, smoothstep(.25, .75, t))
            c = c.lerp(rgb("#A5D65A"), .35 * smoothstep(1.0, 2.4, co.z))
            return c.lerp(rgb("#B9A667"), .75 * (1 - smoothstep(4.4, 5.2, a)))   # dry verge at the kerb
        k.add(bm, color, outward=False)

        rnd = random.Random(7 + sgn)
        for t in range(13):                       # grass tufts and a few flowers
            y = sgn * (5.1 + 9 * rnd.random() ** 1.6)
            x = 1.2 + 27.6 * (t + rnd.random() * .8) / 13
            z = ground_height(x, y) - .02
            flower = t % 4 == 1
            for b in range(3):
                a = rnd.uniform(0, TAU)
                h = rnd.uniform(.28, .5)
                dx, dy = math.cos(a) * .12, math.sin(a) * .12
                bm = bmesh.new()
                base = [bm.verts.new((x + dx * .6 + .075 * math.cos(a + TAU * i / 3), y + dy * .6 + .075 * math.sin(a + TAU * i / 3), z))
                        for i in range(3)]
                tip = bm.verts.new((x + dx * 2.2, y + dy * 2.2, z + h))
                for i in range(3):
                    bm.faces.new((base[i], base[(i + 1) % 3], tip))
                c0 = "#4C9A34"
                c1 = ["#FFFFFF", "#FFD84A", "#FF8FB0"][t // 4 % 3] if flower else "#9ADB55"
                k.add(bm, lambda co, nn, i, zz=z, c0=c0, c1=c1: c1 if co.z > zz + .1 else c0, outward=False)

    def normal(co):
        z = ground_height(co.x, co.y)
        if co.z > z + .03 or co.z < z - .015:
            return Vector((0, 0, 1)) + Vector((0, 0, .4))
        e = .05
        return ((ground_height(co.x - e, co.y) - ground_height(co.x + e, co.y)) / (2 * e),
                (ground_height(co.x, co.y - e) - ground_height(co.x, co.y + e)) / (2 * e), 1)

    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, normal_fn=normal)


def slab(k, rnd, x, y, r, thick, lift, tilt, yaw, sides=5, top=ASPHALT):
    """One broken asphalt piece. tilt lifts the edge that faces the trench."""
    pts = []
    for i in range(sides):
        a = TAU * (i + rnd.uniform(-.28, .28)) / sides
        q = r * rnd.uniform(.78, 1.12)
        pts.append((q * math.cos(a) * 1.15, q * math.sin(a) * .85))
    s = 1 if y > 0 else -1
    fresh = mix("#C6CBD6", "#A3A9B8", rnd.random())
    tc = rgb(top) * rnd.uniform(.93, 1.10)
    k.prism(pts, thick, "z", (x, y, lift), lambda co, nn, f: tc if nn.z > .5 else fresh, (s * -tilt, rnd.uniform(-7, 7), yaw),
            drop="-z", flat=True)


def road_damage(letter, seed):
    k = Kit("SM_Road_Damage_" + letter)
    rnd = random.Random(seed)
    xs = [-.65, -.40, -.14, .13, .39, .65]
    ys = [-.84, -.62, -.30, 0, .30, .62, .84]
    bm = bmesh.new()
    rows = []
    for i, x in enumerate(xs):
        row = []
        for j, y in enumerate(ys):
            rim = j in (0, 6)
            jx = 0 if 0 < i < 5 else rnd.uniform(-.03, .0) * (1 if i == 5 else -1)
            t = i / 5
            # tilted along the road, so the overlap of two pieces never lies in one plane
            z = .025 - .007 * t + (0 if 0 < i < 5 and not rim else -.002)
            row.append(bm.verts.new((x + jx, y + (rnd.uniform(-.07, .07) if rim else rnd.uniform(-.04, .04) * (0 < i < 5)), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(6):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    dark = {}

    def soil(co, nn, f):
        key = (round(co.x, 3), round(co.y, 3))
        if key not in dark:
            a = abs(co.y)
            c = mix(SOIL, "#24150F", smoothstep(.22, .66, a))
            if a < .45:
                c = mix(c, SOIL_LIGHT, rnd.uniform(0, .5) if abs(co.x) < .6 else .15)
            dark[key] = c
        return dark[key]
    k.add(bm, soil, outward=False, ao=False)
    for s in (1, -1):                                 # big heaved slabs along the trench
        x = -.55 + rnd.uniform(0, .1)
        while x < .50:
            r = min(rnd.uniform(.16, .225), (.70 - x) / 1.7)
            slab(k, rnd, x + r * .5, s * rnd.uniform(.74, .79), r, .06, .055, rnd.uniform(9, 17), rnd.uniform(-25, 25),
                 rnd.choice((4, 4, 5)))
            x += r * 1.85
        for i in range(1 + (s > 0)):                  # loose chips on the road and in the trench
            slab(k, rnd, rnd.uniform(-.55, .55), s * rnd.uniform(.91, .93), rnd.uniform(.045, .065), .04, .02,
                 rnd.uniform(-10, 10), rnd.uniform(0, 90), 4)
        slab(k, rnd, rnd.uniform(-.45, .45), s * rnd.uniform(.38, .52), rnd.uniform(.07, .10), .06, .05,
             rnd.uniform(-30, 30), rnd.uniform(0, 90), 4)
    for i in range(3):
        k.blob((rnd.uniform(.08, .13), rnd.uniform(.07, .11), rnd.uniform(.05, .075)),
               (rnd.uniform(-.5, .5), rnd.uniform(-.3, .3), .03), mix(SOIL_LIGHT, "#A9774E", rnd.random() * .5), sub=0,
               noise=.15, seed=seed + i, flat=True, rot=(0, 0, rnd.uniform(0, 90)))
    o = k.finish(ground=True, ao=.55, ao_dist=.22, top=.05, grade=0)
    return o


def finish_arch():
    k = Kit("SM_Finish_Arch")
    cols, half, thick, h = 22, 5.05, .36, 1.15

    def low(y):
        return 5.08 + .55 * (1 - (y / half) ** 2)
    ys = [-half + 2 * half * i / cols for i in range(cols + 1)]
    for sx in (1, -1):
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        rows = [[bm.verts.new((sx * thick / 2, y, low(y) + h * j / 2)) for j in range(3)] for y in ys]
        for i in range(cols):
            for j in range(2):
                q = (rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])
                bm.faces.new(q if sx > 0 else q[::-1])[tag] = (i + j) % 2
        k.add(bm, lambda co, nn, t: "#FFFDF6" if t else CHARCOAL, outward=False)
    for dz, c in ((0, ORANGE), (h, ORANGE)):          # frame round the banner
        bm = bmesh.new()
        sec = [(-.24, -.07), (.24, -.07), (.24, .07), (-.24, .07)]
        rows = [[bm.verts.new((x, y, low(y) + dz + z)) for x, z in sec] for y in ys[::2]]
        for a, b in zip(rows, rows[1:]):
            for j in range(4):
                bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1])
        k.add(bm, c)
    for s in (1, -1):
        y = s * 4.85
        zs = [.45 + (5.05 - .45) * i / 7 for i in range(8)]
        k.revolve([(.24, z) for z in zs], 10, "z", (0, y, 0), bands=[TEAL if i % 2 == 0 else CREAM for i in range(7)])
        k.revolve([(.40, 0), (.42, .06), (.42, .34), (.36, .44), (.24, .46)], 10, "z", (0, y, 0), YELLOW)
        k.revolve([(.24, 5.0), (.34, 5.02), (.34, 6.36), (.28, 6.42), (0, 6.42)], 10, "z", (0, y, 0),
                  bands=[YELLOW, YELLOW, ORANGE, ORANGE])
        k.revolve([(.12, 6.40), (.25, 6.52), (.27, 6.68), (.18, 6.84), (0, 6.90)], 8, "z", (0, y, 0), GOLD)
    for sx in (1, -1):
        pillow(k, star_outline(.80, .44, 3), [(.02, 1.0), (.10, .84), (.15, .45)], GOLD, "#FFE98A",
               xf((sx * thick / 2, 0, low(0) + h / 2 + .06), (0, 0, 0 if sx > 0 else 180)))
    return k.finish(ao=.4, ao_dist=.8, top=.05, grade=.12)


def pillow(k, pts, layers, c0, c1, m=None, both=False, top=None):
    """Puffy outline facing +X: layers of (x, scale), closed by a centre point. both mirrors it to -X."""
    bm = bmesh.new()
    n = len(pts)
    tag = bm.faces.layers.int.new("tag")
    rings = [[bm.verts.new((x, p[0] * s, p[1] * s)) for p in pts] for x, s in layers]
    if both:
        rings = [[bm.verts.new((-x, p[0] * s, p[1] * s)) for p in pts] for x, s in reversed(layers) if x > 0] + rings
    for r, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    top = layers[-1][0] * 1.06 if top is None else top
    ends = [(rings[-1], top, False)] + ([(rings[0], -top, True)] if both else [])
    for ring, x, rev in ends:
        c = bm.verts.new((x, 0, 0))
        for i in range(n):
            q = (ring[i], ring[(i + 1) % n], c)
            bm.faces.new(q[::-1] if rev else q)
    rmax = max(math.hypot(*p) for p in pts)
    k.add(bm, lambda co, nn, f: mix(c1, c0, smoothstep(0, .62, math.hypot(co.y, co.z) / rmax)), m, outward=False)


# ---- obstacles -----------------------------------------------------------
def pothole():
    k = Kit("SM_Obs_Pothole")
    rnd = random.Random(4)
    n = 16
    outer, rim, lip, floor = [], [], [], []
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    for i in range(n):
        a = TAU * i / n
        w = rnd.uniform(.90, 1.0)
        d = Vector((math.cos(a), math.sin(a), 0))
        outer.append(bm.verts.new(d * (.80 * w) + Vector((0, 0, .004))))
        rim.append(bm.verts.new(d * (.64 * w) + Vector((0, 0, rnd.uniform(.055, .095)))))
        lip.append(bm.verts.new(d * (.56 * w) + Vector((0, 0, .055))))
        floor.append(bm.verts.new(d * (.47 * w) + Vector((0, 0, .015))))
    for t, (a, b) in enumerate(((outer, rim), (rim, lip), (lip, floor))):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))[tag] = t * 100 + i
    bm.faces.new(floor)[tag] = 300

    def color(co, nn, t):
        if t < 100:
            return rgb("#8C93A5" if t % 3 else "#767D90")
        return "#C2C8D4" if t < 200 else mix("#3A2820", "#140D0C", .2) if t < 300 else "#140D0C"
    k.add(bm, color, outward=False, flat=True)
    for i in range(6):                                 # cracks running outwards
        a = TAU * (i + .3 + rnd.uniform(-.2, .2)) / 6
        bm = bmesh.new()
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        z = Vector((0, 0, 1))
        p = [d * .60 + s * .06 + z * .092, d * .60 - s * .06 + z * .092, d * .83 + s * .03 * (-1) ** i + z * .012]
        bm.faces.new([bm.verts.new(q) for q in p])
        bm.normal_update()
        if bm.faces[:][0].normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        k.add(bm, "#2A2530", outward=False)
    for y in (.66, -.66):
        k.revolve([(.095, 0), (.095, .05), (.055, .075), (.055, .19), (.055, .31), (.055, .41), (.075, .43), (.075, .47), (.04, .50), (0, .50)],
                  8, "z", (-.42, y, 0), bands=[CHARCOAL, CHARCOAL, RED, WHITE, RED, AMBER, AMBER, AMBER, AMBER])
    return k.finish(ao=.35, ao_dist=.2, top=.03, grade=0)


def cone(k, loc, s=1.0):
    k.box((.36 * s, .36 * s, .05 * s), (loc[0], loc[1], .025 * s), "#D9541E", bevel=.015)
    k.revolve([(.135 * s, .05 * s), (.105 * s, .20 * s), (.078 * s, .34 * s), (.045 * s, .50 * s), (.03 * s, .53 * s), (0, .53 * s)], 9, "z", loc,
              bands=[ORANGE, WHITE, ORANGE, ORANGE, ORANGE])


def barrier():
    k = Kit("SM_Obs_Barrier")
    for z, h in ((.80, .30), (.42, .22)):
        k.stripes(2.08, h, .11, 7, h * .75, [RED, "#FFFAF2"], .025, m=xf((.02, .0, z)))
    for y in (-.74, .74):
        k.box((.09, .10, .92), (.10, y, .50), CHARCOAL, bevel=.02, drop="-z")
        k.box((.52, .17, .10), (.03, y, .05), CHARCOAL, bevel=.03, drop="-z")
        k.revolve([(.06, 0), (.07, .02), (.07, .045)], 8, "z", (.03, y, .93), CHARCOAL)
        k.revolve([(.085, .04), (.095, .09), (.075, .16), (.035, .195), (0, .20)], 8, "z", (.03, y, .95),
                  bands=["#FF8A00", AMBER, "#FFC24A", "#FFE39A"], glow=True)
    cone(k, (-.13, .32, 0), .92)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.14)


def pipes():
    k = Kit("SM_Obs_Pipes")
    r = .32
    L = 4.6
    top = r + math.sqrt(3) * r
    for i, (x, z, c) in enumerate(((-r, r, TERRACOTTA), (r, r, "#D66E36"), (0, top, "#EA8A4E"))):
        h = L / 2
        inner = "#7A3A20"
        # from the dark inside of one end, over the outside, into the other end; wide collar at one end
        p = [(0, -h + .55), (.20, -h + .55), (.225, -h), (r, -h), (r, -h + .34), (.285, -h + .40), (.285, h - .16),
             (r - .01, h - .14), (r - .01, h), (.225, h), (.20, h - .55), (0, h - .55)]
        if i == 1:
            p = [(q, -y) for q, y in reversed(p)]
        light = mix(c, "#FFFFFF", .18)
        b = ["#1E0F0A", inner, light, c, c, c, c, c, light, inner, "#1E0F0A"]
        if i == 1:
            b = b[::-1]
        k.revolve(p, 12, "y", (x, 0, z), bands=b)
    for y in (-1.3, 1.3):                               # wooden chocks
        for s in (1, -1):
            k.prism([(0, 0), (.24, 0), (.0, .20)], .22, "y", (s * .405, y, 0), "#C08A52", (0, 0, 0 if s > 0 else 180), bevel=.0)
    return k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12)


def van():
    k = Kit("SM_Obs_Van")
    side = [(-2.02, .36), (-2.04, .60), (-2.00, 1.62), (-1.90, 1.80), (-1.74, 1.86), (.55, 1.86), (.78, 1.80), (.92, 1.68), (1.36, 1.14), (1.88, 1.04),
            (2.03, .92), (2.06, .60), (2.02, .36)]
    deep = "#D9483F"

    def paint(co, nn, f):
        if nn.z > .75 and co.z > 1.6:
            return CREAM
        return deep if co.z < .5 else CORAL
    k.prism(side, 1.76, "y", color=paint, bevel=.11, seg=2)
    k.box((3.95, 1.70, .14), (0, 0, .34), CHARCOAL, bevel=.03)
    # roof: raised cream panel, ribs, round vent
    k.box((2.30, 1.42, .07), (-.62, 0, 1.88), "#FFFBF0", bevel=.03)
    for x in (-1.45, -.9, .0):
        k.box((.10, 1.24, .04), (x, 0, 1.925), TEAL, bevel=.015, drop="-z")
    k.revolve([(.22, 1.90), (.22, 1.96), (.17, 2.0), (0, 2.0)], 10, "z", (-.45, 0, 0), color=STEEL)
    # rear doors, windows, lights, bumper
    for s in (1, -1):
        k.prism(rounded_rect(.70, 1.16, .08, 2), .04, "x", (-2.035, s * .365, 1.13), "#FF8174", rot=(0, 1.5, 0), bevel=.014, drop="+x")
        k.prism(rounded_rect(.50, .40, .07, 2), .03, "x", (-2.055, s * .36, 1.42), GLASS, rot=(0, 1.5, 0), bevel=.008, drop="+x")
        k.prism([(-.08, -.16), (.0, -.16), (.10, .16), (.02, .16)], .01, "x", (-2.075, s * .36, 1.42), "#6FA9C9", rot=(0, 1.5, 0), drop="+x")
        k.box((.05, .05, .20), (-2.075, s * .07, 1.02), CHARCOAL, bevel=.012)
        k.revolve([(.115, 0), (.125, .03), (.105, .06)], 12, "x", (-2.01, s * .80, .92), rot=(0, 0, 180), color=CREAM)
        k.revolve([(.105, .055), (.095, .085), (.05, .105), (0, .11)], 12, "x", (-2.01, s * .80, .92), rot=(0, 0, 180),
                  bands=["#D3232B", "#F23B3A", "#FF7A6C"], glow=True)
        k.revolve([(.09, 0), (.095, .03), (.07, .055), (0, .065)], 9, "x", (-2.01, s * .80, .64), rot=(0, 0, 180),
                  bands=[CREAM, AMBER, AMBER], glow=True)
        k.revolve([(.13, 0), (.14, .03), (.11, .06), (0, .07)], 10, "x", (2.02, s * .62, .78), bands=[CHARCOAL, CREAM, CREAM])
        # side: cab window, stripe, parcel sign, mirror
        m = Matrix.Diagonal((1, s, 1, 1))
        k.prism([(.28, 1.14), (1.14, 1.14), (1.18, 1.18), (.80, 1.64), (.72, 1.68), (.28, 1.68), (.24, 1.64), (.24, 1.18)], .03, "y", (0, .885, 0),
                GLASS, bevel=.008, m=m)
        k.box((3.70, .03, .10), (-.05, .885, .86), TEAL, bevel=.01, m=m)
        k.prism(rounded_rect(.86, .60, .10, 2), .02, "y", (-.95, .885, 1.30), CREAM, bevel=.006, m=m)
        k.prism(drop_outline(.15, 10), .02, "y", (-.95, .90, 1.24), TEAL, m=m)
        k.box((.10, .08, .22), (1.02, .92, 1.20), CHARCOAL, bevel=.025, m=m)
        for x in (-1.28, 1.26):                       # arch and wheel
            pts = [(.47 * math.cos(math.pi * i / 10), .47 * math.sin(math.pi * i / 10)) for i in range(11)]
            k.prism(pts, .02, "y", (x, .884, .36), "#23272F", m=m)
            k.revolve([(.30, .0), (.36, .04), (.36, .17), (.32, .21), (.21, .21), (.19, .17), (.07, .17), (.05, .205), (0, .205)], 12, "z",
                      m=m @ xf((x, .735, .36), (-90, 0, 0)), bands=["#333A47"] * 4 + [CREAM, CREAM, TEAL, TEAL])
    k.box((.14, 1.72, .20), (-2.03, 0, .43), "#E9EDF3", bevel=.045)
    k.box((.03, .44, .13), (-2.10, 0, .45), YELLOW, bevel=.01)
    k.box((.14, 1.72, .20), (2.02, 0, .43), "#E9EDF3", bevel=.045)
    k.prism([(-.70, -.29), (.70, -.29), (.62, .29), (-.62, .29)], .03, "x", (1.165, 0, 1.42), GLASS, rot=(0, -39, 0), bevel=.01)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12)


# ---- collectibles --------------------------------------------------------
def star():
    k = Kit("SM_Star")
    pts = [(y, z + .02) for y, z in star_outline(.425, .245, 3)]
    pillow(k, pts, [(0, 1.0), (.075, .93), (.118, .60)], "#FFC21A", "#FFE87A", both=True)
    return k.finish(ground=False, cull=False, ao=0, top=.06, grade=.12)


def bottle():
    k = Kit("SM_Bottle")
    body, dark, light = "#2EA8FF", "#1C86E8", "#A9E4FF"
    k.revolve([(0, -.5), (.175, -.5), (.21, -.46), (.21, -.22), (.185, -.17), (.21, -.12), (.21, .12), (.205, .17), (.155, .28), (.08, .34), (.08, .37)],
              13, "z", bands=[dark, dark, dark, body, body, body, "#E8F8FF", light, light, light])
    k.revolve([(.115, .365), (.115, .46), (.095, .495), (0, .50)], 13, "z", bands=["#FFFFFF", "#FFFFFF", "#FFFFFF"])
    for s in (0, 180):
        k.prism(drop_outline(.075, 10), .05, "x", m=xf((0, 0, 0), (0, 0, s)) @ xf((.195, 0, -.03)), color="#FFFFFF", drop="-x")
    return k.finish(ground=False, ao=.25, ao_dist=.1, top=.05, grade=.05)


# ---- effects -------------------------------------------------------------
def rubble(letter, seed):
    k = Kit("SM_FX_Rubble_" + letter)
    rnd = random.Random(seed)
    n = 5 if letter == "A" else 4
    pts = [(.115 * rnd.uniform(.8, 1.1) * math.cos(TAU * (i + rnd.uniform(-.2, .2)) / n),
            .115 * rnd.uniform(.8, 1.1) * math.sin(TAU * (i + rnd.uniform(-.2, .2)) / n)) for i in range(n)]
    k.prism(pts, .12 if letter == "A" else .15, "z", rot=(12, -8, 0), flat=True,
            color=lambda co, nn, f: ASPHALT if abs(nn.z) > .7 else ("#A7ADBB" if f % 2 else "#8E95A6"))
    return k.finish(ground=False, cull=False, ao=0, top=.10, grade=.10)


def puff():
    k = Kit("SM_FX_Puff")
    k.blob(.245, sub=1, noise=.05, seed=3, color="#EBD2AB")
    return k.finish(ground=False, cull=False, ao=0, top=.10, grade=.14)


def drop():
    k = Kit("SM_FX_Drop")
    k.revolve([(0, -.045), (.030, -.030), (.042, -.002), (.026, .034), (0, .075)], 6, "z", (0, 0, -.015),
              bands=["#1C86E8", WATER, WATER, "#8FD6FF"])
    return k.finish(ground=False, cull=False, ao=0, top=.08, grade=.05, sharp=80)


def spark():
    k = Kit("SM_FX_Spark")
    pillow(k, star_outline(.094, .045, 1), [(0, 1.0)], "#FFC21A", "#FFF0A0", top=.025)
    pillow(k, star_outline(.094, .045, 1), [(0, 1.0)], "#FFC21A", "#FFF0A0", top=.025, m=xf(rot=(0, 0, 180)))
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


GROUPS = {
    "road": (lambda: [road_segment(), ground_segment()] + [road_damage(c, s) for c, s in zip("ABCD", (11, 23, 37, 58))] + [finish_arch()],
             [900, 900, 250, 250, 250, 250, 1200]),
    "obstacles": (lambda: [pothole(), barrier(), pipes(), van()], [400, 700, 800, 2500]),
    "collectibles": (lambda: [star(), bottle()], [300, 400]),
    "fx": (lambda: [rubble("A", 1), rubble("B", 5), puff(), drop(), spark()], [30, 30, 100, 40, 40]),
}
