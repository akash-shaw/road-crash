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

    def tone(x, y):
        w = 1 + .035 * math.sin(TAU * x / 30 + y) * math.cos(2 * TAU * x / 30 - .7 * y)
        # lighter where the wheels of other cars roll, darker at the edges
        lane = abs(((y + 3.75) % 2.5) - 1.25)
        return w * (1 + .05 * smoothstep(.35, .62, lane) * (1 - smoothstep(.75, 1.0, lane))) * (1 - .12 * smoothstep(3.0, 4.1, abs(y)))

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
            info.append((kind, 1, block, s))

    def color(co, nn, i):
        kind, p, block, s = info[i]
        if kind == "kerb":
            return mix("#E9E4D6" if block else "#CBD0DA", "#6A7080", .35 if s != 1 else 0)
        if kind in ("line", "dash"):
            return rgb(LINE) * (.97 + .03 * math.sin(co.x * 4))
        return rgb(ASPHALT) * tone(co.x, co.y) * p

    k.add(bm, color, outward=False)
    rnd = random.Random(3)
    for x, y, turn, n in ((3.2, -2.4, 8, 4), (8.6, .7, 80, 4), (14.1, -.5, 20, 6), (19.5, 3.2, 200, 4), (25.0, -2.6, 65, 5)):   # old cracks filled with tar
        a, path = math.radians(turn), [Vector((x, y, .005))]
        for i in range(n):
            a += rnd.uniform(-.7, .7)
            path.append(path[-1] + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(.35, .7))
        bm = bmesh.new()
        rows = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
            w = .035 * math.sin(math.pi * (i + .35) / (n + .7))
            rows.append([bm.verts.new(p + Vector((-d.y, d.x, 0)) * q) for q in (-w, w)])
        for p, q in zip(rows, rows[1:]):
            bm.faces.new((p[0], q[0], q[1], p[1]))
        k.add(bm, rgb(ASPHALT) * .74, outward=False, ao=False)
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


def plate(k, pts, z_in, z_out, thick, tone, inner):
    """One slab of broken asphalt. inner says which points belong to the lifted edge at the trench. Its sides show the
    light, freshly broken stone."""
    bm = bmesh.new()
    top = [bm.verts.new((x, y, z_in if f else z_out)) for (x, y), f in zip(pts, inner)]
    low = [bm.verts.new((x, y, max(v.co.z - thick, .004))) for (x, y), v in zip(pts, top)]
    bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if bm.faces[:][0].normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    k.add(bm, lambda co, nn, f: rgb(ASPHALT) * tone if nn.z > .6 else mix("#C9CEDA", "#9BA2B4", .5 * (tone > 1)), outward=False, flat=True)


BED = [(.0, "#8A5836"), (.20, "#7A4A2C"), (.36, "#94613C"), (.50, "#5E3822"), (.585, "#2A1814"), (.63, "#3A2A26"), (.66, "#A08D7C"), (.74, "#8B7C72"), (.80, "#5C524E")]


def road_damage(letter, seed):
    """1 m of broken road, 1.3 m with the overlap: a bed of earth, a wall in shadow, a light layer of gravel, and slabs of
    asphalt that the drills have lifted. Cracks run out into the road. The overlapping ends look the same on every piece."""
    k = Kit("SM_Road_Damage_" + letter)
    rnd = random.Random(seed)
    xs = [-.65, -.38, -.13, .13, .38, .65]
    half = [y for y, _ in BED]
    ys = [-y for y in reversed(half)] + half[1:]
    bm = bmesh.new()
    rows = []
    for i, x in enumerate(xs):
        middle = 1 < i < 4      # only where the next piece does not overlap
        t = i / 5
        rows.append([bm.verts.new((x, y + (rnd.uniform(-.035, .035) if middle and .3 < abs(y) < .7 else 0), .026 - .007 * t)) for y in ys])
    for a, b in zip(rows, rows[1:]):
        for j in range(len(ys) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    shades = {}

    def bed(co, nn, f):
        key = (round(co.x, 3), round(co.y, 3))
        if key not in shades:
            a = abs(co.y)
            for (y0, c0), (y1, c1) in zip(BED, BED[1:]):
                if a <= y1 + 1e-4 or y1 == BED[-1][0]:
                    c = mix(c0, c1, (a - y0) / (y1 - y0))
                    break
            shades[key] = c * (1 + (rnd.uniform(-.16, .16) if abs(co.x) < .3 else 0))
        return shades[key]
    k.add(bm, bed, outward=False, ao=False)

    for s in (1, -1):
        # a row of slabs beside the trench, with gaps between them that read as cracks
        cuts = [-.5, -.5 + rnd.uniform(.27, .40), .5 - rnd.uniform(.27, .40), .5]
        for a, b in zip(cuts, cuts[1:]):
            g = .014
            deep = rnd.uniform(.70, .755)
            out = rnd.uniform(.94, 1.10)
            mid = (a + b) / 2
            pts = [(a + g + rnd.uniform(0, .03), s * (deep + rnd.uniform(0, .05))), (mid + rnd.uniform(-.05, .05), s * (deep - rnd.uniform(.02, .06))),
                   (b - g - rnd.uniform(0, .03), s * (deep + rnd.uniform(0, .05))),
                   (b - g + rnd.uniform(-.03, .02), s * (out + rnd.uniform(-.05, .02))), (a + g + rnd.uniform(-.02, .03), s * (out + rnd.uniform(-.05, .02)))]
            plate(k, pts, rnd.uniform(.075, .150), .012, .055, rnd.uniform(.92, 1.12), (1, 1, 1, 0, 0))
        # a thin dark skirt under the slabs, for the cracks between them
        bm = bmesh.new()
        q = [(-.5, .74), (.5, .74), (.5, .93), (.2, .90), (-.1, .94), (-.5, .93)]
        bm.faces.new([bm.verts.new((x, s * y, .007)) for x, y in (q if s > 0 else q[::-1])])
        k.add(bm, "#1E212B", outward=False, ao=False)
        for i in range(2):                                      # cracks that run on into the road
            x = rnd.uniform(-.42, .42)
            y0, y1, y2 = .90, rnd.uniform(1.08, 1.16), rnd.uniform(1.22, 1.42)
            x1, x2 = x + rnd.uniform(-.10, .10), x + rnd.uniform(-.24, .24)
            w = rnd.uniform(.016, .026)
            bm = bmesh.new()
            v = [bm.verts.new((px, s * py, .006)) for px, py in ((x - w, y0), (x + w, y0), (x1 + w * .7, y1), (x1 - w * .7, y1), (x2, y2))]
            bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
            bm.normal_update()
            if bm.faces[:][0].normal.z < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            k.add(bm, "#262A36", outward=False, ao=False)
        # broken pieces lying in the trench and on the road
        for x, y, r, h in ((rnd.uniform(-.4, .4), rnd.uniform(.40, .52), rnd.uniform(.09, .13), .11), (rnd.uniform(-.4, .4), rnd.uniform(1.0, 1.2), rnd.uniform(.035, .055), .05)):
            pts = [(x + r * rnd.uniform(.8, 1.2) * math.cos(TAU * i / 4 + .5), s * y + r * rnd.uniform(.7, 1.1) * math.sin(TAU * i / 4 + .5)) for i in range(4)]
            plate(k, pts, h, h * .55, .05, rnd.uniform(.95, 1.15), (1, 0, 0, 1))
    for i in range(3):                                          # stones and clods in the bed
        stone = i == 0
        k.blob((rnd.uniform(.06, .10), rnd.uniform(.06, .09), rnd.uniform(.04, .065)), (rnd.uniform(-.42, .42), rnd.uniform(-.34, .34), .035),
               mix("#B9A48E", "#D2C2AE", rnd.random()) if stone else mix("#A06A41", "#6E432A", rnd.random()), sub=0, noise=.16, seed=seed + i, flat=True, rot=(0, 0, rnd.uniform(0, 90)))
    return k.finish(ground=True, cull=False, ao=.5, ao_dist=.2, top=.04, grade=0)


def road_impact():
    """Where the drills hit: slabs heaved up around them and cracks shooting ahead. It moves with the machine, which hides its back."""
    k = Kit("SM_Road_Impact")
    rnd = random.Random(12)
    n = 13
    cuts = [math.radians(-104 + 208 * i / n) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        g = .02
        r0, r1 = .60 + rnd.uniform(-.05, .05), 1.0 + rnd.uniform(-.10, .12) + .12 * (i % 2)
        at = lambda r, q: (r * math.cos(q) * .80, r * math.sin(q))
        m = (a + b) / 2
        plate(k, [at(r0, a + g), at(r0 * .93, m), at(r0, b - g), at(r1, b - g), at(r1, a + g)], rnd.uniform(.12, .21), .014, .06, rnd.uniform(.92, 1.14), (1, 1, 1, 0, 0))
    bm = bmesh.new()
    ring = [bm.verts.new((.98 * math.cos(a) * .80, .98 * math.sin(a), .009)) for a in cuts]
    bm.faces.new(ring)
    k.add(bm, "#1E1C22", outward=False, ao=False)
    for i in range(7):
        a = math.radians(-60 + 20 * i + rnd.uniform(-6, 6))
        far = rnd.uniform(1.35, 1.9)
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        w, bend = .028, rnd.uniform(-.10, .10)
        bm = bmesh.new()
        z = Vector((0, 0, .010))
        v = [bm.verts.new(q + z) for q in (d * .85 - s * w, d * .85 + s * w, d * 1.15 + s * (bend + w * .7), d * 1.15 + s * (bend - w * .7), d * far + s * bend * .3)]
        bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
        bm.normal_update()
        if bm.faces[:][0].normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        k.add(bm, "#1E212B", outward=False, ao=False)
    return k.finish(ground=True, cull=False, ao=.4, ao_dist=.2, top=.05, grade=0)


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


# ---- effects -------------------------------------------------------------
def rubble(letter, seed):
    """Loose bits of road. A: a chunk of asphalt on its light gravel layer. B: gravel. C: a clod of earth. D: a broken slab."""
    k = Kit("SM_FX_Rubble_" + letter)
    rnd = random.Random(seed)
    r, h, n = dict(A=(.115, .13, 5), B=(.075, .10, 4), C=(.095, .10, 5), D=(.21, .085, 5))[letter]
    ring = [((i + rnd.uniform(-.25, .25)) / n * TAU, r * rnd.uniform(.78, 1.12)) for i in range(n)]
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rows = [[bm.verts.new((q * f * math.cos(a), q * f * math.sin(a), z)) for a, q in ring] for f, z in ((.62, -h / 2), (.98, -h * .05), (.86, h / 2))]
    for t, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))[tag] = t
    bm.faces.new(rows[-1])[tag] = 2
    bm.faces.new(rows[0][::-1])[tag] = 0
    c = dict(A=("#A9A096", "#8A91A3", "#687088"), B=("#A08F7E", "#C6B8A6", "#D8CCBC"), C=("#5E3822", "#8A5836", "#A06A41"), D=("#A9A096", "#B9BFCD", "#687088"))[letter]
    k.add(bm, lambda co, nn, t: c[t], xf(rot=(10, -8, 0)), flat=True, outward=False)
    return k.finish(ground=False, cull=False, ao=0, top=.10, grade=.10)


def puff(name="SM_FX_Puff", low="#DDBB8A", high="#FFF2DA"):
    """A small cloud of several balls, light above and warm below."""
    k = Kit(name)
    rnd = random.Random(5)
    for i, (r, at) in enumerate(((.17, (0, 0, .02)), (.125, (.13, .05, -.03)), (.115, (-.12, .07, -.02)), (.11, (.01, -.13, -.03)), (.10, (.03, .06, .12)))):
        k.blob(r, at, lambda co, nn, f: mix(low, high, smoothstep(-.7, .8, co.z)), sub=1 if i == 0 else 0, noise=.04, seed=i)
    return k.finish(ground=False, cull=True, ao=0, top=0, grade=0, sharp=180)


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
    "road": (lambda: [road_segment(), ground_segment()] + [road_damage(c, s) for c, s in zip("ABCD", (11, 23, 37, 58))] + [road_impact(), finish_arch()],
             [1100, 900, 400, 400, 400, 400, 220, 1200]),
    "fx": (lambda: [rubble("A", 1), rubble("B", 5), rubble("C", 8), rubble("D", 3), puff(), puff("SM_FX_Smoke", "#2B2D36", "#6A6E7C"), drop(), spark()], [40, 40, 40, 40, 180, 180, 40, 40]),
}
