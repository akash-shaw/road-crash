"""Road, ground, broken road strips, finish arch, obstacles, collectibles and effect meshes."""
import math
import random

from kit import *
from terrain import countryside as ground_height   # noqa: F401  (used by the ground of the countryside)

TAU = 2 * math.pi
LENGTH = 30.0


# ---- road ----------------------------------------------------------------
def ribbon(k, path, width, color, z=.006, ends=.35):
    """A thin painted line on the road, narrower at both ends. path: (x, y) points."""
    p = [Vector((x, y, z)) for x, y in path]
    n = len(p) - 1
    bm = bmesh.new()
    rows = []
    for i, q in enumerate(p):
        d = (p[min(i + 1, n)] - p[max(i - 1, 0)]).normalized()
        w = width / 2 * (ends + (1 - ends) * math.sin(math.pi * i / n))
        rows.append([bm.verts.new(q + Vector((-d.y, d.x, 0)) * s) for s in (-w, w)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    k.add(bm, color, outward=False, ao=False)


def decal(k, pts, color, z=.005):
    """A flat painted shape, counter-clockwise from above."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    k.add(bm, color, outward=False, ao=False)


def wander(rnd, x, y, turn, n, bend=.6, step=(.35, .7)):
    a, path = math.radians(turn), [(x, y)]
    for _ in range(n):
        a += rnd.uniform(-bend, bend)
        s = rnd.uniform(*step)
        path.append((path[-1][0] + math.cos(a) * s, path[-1][1] + math.sin(a) * s))
    return path


# What a road is made of. An environment changes some of it with use(), and the shapes stay the same.
COUNTRY = dict(
    asphalt=ASPHALT, line=LINE, edge="#A6A6A8", gravel="#B9AC95", gravel_dry="#A89E7C", stones=("#A79C8B", "#D2C8B8"), wear=1.0,
    # Colours across the trench: trodden earth, a wall in shadow, the light layer of gravel, and the underside of the asphalt.
    bed=("#8C5B3A", "#7C4D30", "#6B4029", "#452A1E", "#2E1E19", "#9C8973", "#5E5551"),
    bite=("#5A3827", "#94643F"), slab=("#C9CEDA", "#9BA2B4"), clods=("#9C6641", "#6A412B"), pebbles=("#C2AF98", "#A8937C"),
    rubble=dict(A=("#A9A096", "#8A91A3", "#687088"), B=("#A08F7E", "#C6B8A6", "#D8CCBC"), C=("#5E3822", "#8A5836", "#A06A41"), D=("#A9A096", "#B9BFCD", "#687088")),
    lines=True, gully=True,
    extra=None)         # extra(kit, random, style): more on the road, such as snow
T = dict(COUNTRY)


def use(**changes):
    T.clear()
    T.update(COUNTRY, **changes)


def road_segment(name="SM_Road_Segment", style="A"):
    """30 m of country road: asphalt with a crumbling edge, and a gravel shoulder that dips under the ground mesh.
    Both ends are the same in every style."""
    k = Kit(name)
    rnd = random.Random({"A": 3, "B": 17, "C": 29}[style])
    xs = [1.5 * i for i in range(21)]
    wear = {"A": .10, "B": .16, "C": .30}[style] * T["wear"]
    ragged = {"A": .10, "B": .10, "C": .20}[style]

    def inside(x):          # 0 at both ends, where the pieces meet
        return smoothstep(0, 2.5, x) * smoothstep(0, 2.5, 30 - x)

    def tone(x, y):
        return 1 + .03 * math.sin(TAU * x / 30 + y) * math.cos(2 * TAU * x / 30 - .7 * y)
    prof = [-4.05, -3.91, -3.79, -1.31, -1.19, 1.19, 1.31, 3.79, 3.91, 4.05]
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rows = [[bm.verts.new((x, y, 0)) for y in prof] for x in xs]
    info = []
    for i in range(20):
        for j in range(9):
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            f[tag] = len(info)
            line = T["lines"] and (j in (1, 7) or (j in (3, 5) and i % 2 == 0))
            info.append((line, rnd.random() ** 3 * wear * (2.2 if 1 < i < 18 else 0)))

    def paint(co, nn, i):
        line, fade = info[i]
        base = rgb(T["asphalt"]) * tone(co.x, co.y)
        return mix(rgb(T["line"]) * .98, base, .06 + fade) if line else base
    k.add(bm, paint, outward=False)

    for s in (1, -1):
        edge = [4.25 + (rnd.uniform(-ragged, ragged * .7)) * inside(.75 * i) for i in range(41)]
        bm = bmesh.new()        # the outermost asphalt breaks off in an uneven line
        for i in range(20):
            x = xs[i]
            q = [(x, 4.05), (x, edge[2 * i]), (x + .75 + rnd.uniform(-.25, .25) * inside(x), edge[2 * i + 1]), (x + 1.5, edge[2 * i + 2]), (x + 1.5, 4.05)]
            f = bm.faces.new([bm.verts.new((a, s * b, 0)) for a, b in q])
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        k.add(bm, lambda co, nn, f: rgb(T["asphalt"]) * tone(co.x, co.y) if abs(co.y) < 4.06 else mix(T["asphalt"], T["edge"], .55), outward=False)
        bm = bmesh.new()        # gravel
        rows = []
        for i, x in enumerate(xs):
            w = inside(x)
            rows.append([bm.verts.new((x, s * y, z)) for y, z in ((3.98, -.014), (4.60 + rnd.uniform(-.08, .08) * w, -.012), (4.98 + rnd.uniform(-.16, .14) * w, -.03), (5.25, -.30))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                q = (a[j], b[j], b[j + 1], a[j + 1])
                bm.faces.new(q if s > 0 else q[::-1])
        k.add(bm, lambda co, nn, f: mix(T["gravel"], T["gravel_dry"], smoothstep(4.5, 5.0, abs(co.y))) * (1 + .07 * math.sin(co.x * TAU * 5 / 30 + s) + (-.06 if abs(co.y) < 4.1 else 0)), outward=False)
        for i in range(8):      # loose stones
            x, y, r = 2.5 + 25 * (i + rnd.random()) / 8, s * rnd.uniform(4.32, 4.92), rnd.uniform(.04, .085)
            a0 = rnd.uniform(0, 6)
            bm = bmesh.new()
            ring = [bm.verts.new((x + r * math.cos(a0 + TAU * j / 4), y + r * math.sin(a0 + TAU * j / 4), -.02)) for j in range(4)]
            top = bm.verts.new((x + r * .2, y, r * .75))
            for j in range(4):
                bm.faces.new((ring[j], ring[(j + 1) % 4], top))
            k.add(bm, mix(*T["stones"], rnd.random()), outward=False, flat=True)

    tar = rgb(T["asphalt"]) * .80
    if style == "A":
        for x, y, turn, n in ((4.2, -2.6, 12, 5), (13.6, .4, 70, 4), (22.0, 3.1, 195, 5)):
            ribbon(k, wander(rnd, x, y, turn, n), .06, tar)
        for x, y, turn in ((9.0, 4.2, -120), (18.4, -4.2, 70), (26.0, 4.2, -100)):
            ribbon(k, wander(rnd, x, y, turn, 3, .5, (.25, .5)), .05, tar, ends=.25)
    if style == "B":
        def patch(x, y, w, h, t):
            j = lambda: rnd.uniform(-.07, .07)
            pts = [(x + j(), y + j()), (x + w / 2, y + j() * .5), (x + w + j(), y + j()), (x + w + j(), y + h + j()), (x + w * .45, y + h + j() * .5), (x + j(), y + h + j())]
            mid = Vector((x + w / 2, y + h / 2))
            decal(k, [tuple(mid + (Vector(p) - mid) * (1 + .10 / (Vector(p) - mid).length)) for p in pts], tar, .004)
            decal(k, pts, rgb(T["asphalt"]) * t, .008)
        patch(5.4, -3.55, 3.3, 1.9, .93)
        patch(16.2, 1.55, 2.2, 1.6, 1.07)
        patch(20.6, -1.0, 4.2, 1.9, .94)
        patch(11.0, 2.6, 1.3, 1.0, .92)
        for x in (3.0, 11.9, 25.6):
            ribbon(k, [(x + rnd.uniform(-.06, .06), y) for y in (-4.15, -2.6, -1.0, .6, 2.3, 4.15)], .075, tar, .010, ends=.8)
        ribbon(k, wander(rnd, 25.6, 1.5, 170, 4), .05, tar)
    if style == "C":
        for s, x in ((1, 5.0), (-1, 10.2), (1, 16.5), (-1, 22.4)):     # the edge has cracked into pieces
            main = [(x + 1.0 * i, s * (4.05 - .5 * math.sin(math.pi * i / 4) + rnd.uniform(-.06, .06))) for i in range(5)]
            ribbon(k, main, .055, tar, ends=.6)
            for i in (1, 2, 3):
                ribbon(k, [main[i], (main[i][0] + rnd.uniform(-.2, .2), s * 4.22)], .045, tar, ends=1)
            decal(k, [(x + .5, s * 4.4), (x + .8, s * rnd.uniform(3.98, 4.08)), (x + 1.4, s * rnd.uniform(3.99, 4.06)), (x + 1.9, s * 4.12), (x + 2.3, s * 4.4)], rgb(T["gravel"]) * .93, .005)
        for x, y, turn, n in ((7.0, -.6, 35, 5), (13.5, 2.9, 200, 4), (19.6, .3, 100, 4), (26.2, -2.9, 25, 3)):
            path = wander(rnd, x, y, turn, n)
            ribbon(k, path, .065, tar)
            ribbon(k, wander(rnd, *path[2], turn + 65, 2), .045, tar, ends=.3)
    if style == "C" and T["gully"]:         # beside the asphalt
        x, y = 14.3, -4.42
        decal(k, [(x - .52, y - .34), (x + .52, y - .34), (x + .52, y + .32), (x - .52, y + .32)], "#9B9FA9", .008)
        decal(k, [(x - .42, y - .24), (x + .42, y - .24), (x + .42, y + .22), (x - .42, y + .22)], "#333944", .014)
        for i in range(5):
            decal(k, [(x - .34 + .17 * i - .035, y - .24), (x - .34 + .17 * i + .035, y - .24), (x - .34 + .17 * i + .035, y + .22), (x - .34 + .17 * i - .035, y + .22)], "#7D8594", .020)
    if T["extra"]:
        T["extra"](k, rnd, style)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=70)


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
    k.add(bm, lambda co, nn, f: rgb(T["asphalt"]) * tone if nn.z > .6 else mix(*T["slab"], .5 * (tone > 1)), outward=False, flat=True)


# Distances across the trench. Their colours are T["bed"].
BED = (.0, .22, .42, .555, .625, .70, .82)


def lump(k, at, r, h, color, rnd, n=5):
    """A clod or stone with a broad foot, light above and dark below."""
    a0 = rnd.uniform(0, TAU)
    ring = [(a0 + (i + rnd.uniform(-.22, .22)) / n * TAU, rnd.uniform(.78, 1.15)) for i in range(n)]
    lean = Vector((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25))) * r
    bm = bmesh.new()
    low = [bm.verts.new((at[0] + r * q * math.cos(a), at[1] + r * q * math.sin(a), .012)) for a, q in ring]
    top = [bm.verts.new((at[0] + lean.x + r * .62 * q * math.cos(a), at[1] + lean.y + r * .62 * q * math.sin(a), h * rnd.uniform(.8, 1.15))) for a, q in ring]
    for i in range(n):
        bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    bm.faces.new(top)
    c = rgb(color)
    k.add(bm, lambda co, nn, f: c * (1.10 if nn.z > .75 else .55 if co.z < .02 else .92), flat=True, outward=False, ao=False)


def road_damage(letter, seed, name="SM_Road_Damage_"):
    """1 m of broken road, 1.3 m with the overlap: two furrows with a crumbling ridge between them, an edge that is bitten
    out here and juts in there, its layers, and slabs of asphalt of different sizes. The overlapping ends are the same on
    every piece, also turned round."""
    k = Kit(name + letter)
    rnd = random.Random(seed)
    xs = [-.65, -.35, -.21, -.07, .07, .21, .35, .65]
    half = list(BED)
    ys = [-y for y in reversed(half)] + half[1:]
    m = len(half) - 1
    # How far the edge is broken away (more) or still stands (less), in metres, for each side
    bay = {1: {"A": .13, "B": -.15, "C": .05, "D": -.04}[letter], -1: {"A": -.07, "B": .06, "C": -.17, "D": .14}[letter]}
    centre = {t: rnd.uniform(-.10, .10) for t in (1, -1)}
    broken = lambda x, t: bay[t] * max(0, 1 - ((x - centre[t]) / .36) ** 2)
    bm = bmesh.new()
    tag = bm.verts.layers.int.new("i")
    rows, shades = [], []
    patch = [(rnd.uniform(-.22, .22), rnd.uniform(-.4, .4), rnd.uniform(.16, .28), t) for t in (.30, -.26, .22)]
    for i, x in enumerate(xs):
        middle = 1 < i < 6      # only where the next piece does not overlap
        row = []
        for j, y in enumerate(ys):
            q = abs(j - m)
            dy = 0
            if middle and q:
                dy = rnd.uniform(-.055, .055) if q in (3, 4) else rnd.uniform(-.05, .05) if q == 5 else rnd.uniform(-.04, .04) if q < 3 else 0
                dy += broken(x, 1 if y > 0 else -1) * (y / abs(y)) * {2: .5, 6: .8}.get(q, 1 if q > 2 else 0)
            v = bm.verts.new((x + (rnd.uniform(-.03, .03) if middle and q < 5 else 0), y + dy, .026 - .006 * i / 7 + (rnd.uniform(-.004, .004) if middle else 0)))
            c = rgb(T["bed"][q]) * {0: 1.16, 1: 1.0, 2: .84}.get(q, 1)
            if middle and q < 4:
                c = c * (1 + rnd.uniform(-.10, .10) + sum(t * max(0, 1 - math.hypot(x - px, y - py) / r) for px, py, r, t in patch))
            elif middle:
                c = c * (1 + rnd.uniform(-.14, .10))
            v[tag] = len(shades)
            shades.append(c)
            row.append(v)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(len(ys) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    look = {tuple(round(q, 5) for q in v.co): shades[v[tag]] for v in bm.verts}
    k.add(bm, lambda co, nn, f: look[tuple(round(q, 5) for q in co)], outward=False, ao=False)

    for i in range(6):          # bites of the two drills: short dark gouges, each with a lip of pushed-up earth
        side = 1 if i % 2 else -1
        x0, y0 = -.40 + .15 * i + rnd.uniform(-.06, .06), side * rnd.uniform(.26, .40)
        wide, bow, yaw = rnd.uniform(.08, .17), rnd.uniform(.02, .07), rnd.uniform(-.40, .40)
        deep = rnd.uniform(.03, .055)
        bm = bmesh.new()
        strip = []
        for t, fat in ((-1, deep * .35), (-.4, deep), (.35, deep * .9), (1, deep * .3)):
            x, y = x0 - bow * t * t + yaw * wide * t, y0 + wide * t
            strip.append([bm.verts.new((x + d * fat, y, z)) for d, z in ((-.7, .036), (.6, .036), (1.25, .046))])
        for a, b in zip(strip, strip[1:]):
            for j in range(2):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        k.add(bm, lambda co, nn, f: T["bite"][0] if co.z < .04 else T["bite"][1], outward=False, ao=False)

    for s in (1, -1):
        # slabs beside the trench: one large, the others smaller, with gaps that read as cracks
        big = rnd.uniform(.38, .50)
        small = rnd.uniform(.14, .20)
        cuts = [big, small, 1 - big - small]
        push = [0, rnd.uniform(.05, .11), 0, rnd.uniform(-.02, .05)]          # some have slid away from the trench
        if cuts[2] > .40 and rnd.random() < .6:
            cuts[2:] = [cuts[2] * .42, cuts[2] * .58]
        rnd.shuffle(cuts)
        x = -.5
        for c, w in enumerate(cuts):
            a, b, g = x, x + w, .013
            x = b
            size = smoothstep(.12, .45, w)
            deep = rnd.uniform(.61, .70) + .05 * (1 - size) + push[c] + broken((a + b) / 2, s)
            out = deep + .19 + .27 * size + rnd.uniform(-.03, .05)
            mid = a + w * rnd.uniform(.35, .65)
            pts = [(a + g + rnd.uniform(0, .02), s * (deep + rnd.uniform(0, .07))), (mid, s * (deep + rnd.uniform(-.11, .02) * (.4 + size))), (b - g - rnd.uniform(0, .02), s * (deep + rnd.uniform(0, .07))),
                   (b - g + rnd.uniform(-.03, .01), s * (out + rnd.uniform(-.08, .02)))]
            pts += [(a + w * rnd.uniform(.35, .6), s * (out + rnd.uniform(.03, .08)))] if w > .3 else []
            pts += [(a + g + rnd.uniform(-.01, .03), s * (out + rnd.uniform(-.08, .02)))]
            plate(k, pts, rnd.choice((.055, .085, .13)) + rnd.uniform(-.01, .02), .012, .05, rnd.uniform(.86, 1.12), (1, 1, 1) + (0,) * (len(pts) - 3))
        decal(k, [(-.5, s * .76), (.5, s * .76), (.5, s * .90), (.2, s * .88), (-.1, s * .93), (-.5, s * .90)], "#2A2D37", .007)      # the dark of the gaps
        for i in range(2):                                      # cracks that run on into the road
            x = rnd.uniform(-.42, .42)
            y0, y1, y2 = .88, rnd.uniform(1.08, 1.16), rnd.uniform(1.22, 1.42)
            ribbon(k, [(x, s * y0), (x + rnd.uniform(-.10, .10), s * y1), (x + rnd.uniform(-.24, .24), s * y2)], .038, "#3A3F4D", .006, ends=.15)
        # a broken piece in the trench and one on the road
        for x, y, r, h in ((rnd.uniform(-.4, 0), rnd.uniform(.34, .54), rnd.uniform(.09, .165), .12), (rnd.uniform(.1, .45), rnd.uniform(.16, .50), rnd.uniform(.04, .08), .08), (rnd.uniform(-.4, .4), rnd.uniform(1.02, 1.24), rnd.uniform(.03, .055), .045)):
            pts = [(x + r * rnd.uniform(.8, 1.2) * math.cos(TAU * i / 4 + .5), s * y + r * rnd.uniform(.7, 1.1) * math.sin(TAU * i / 4 + .5)) for i in range(4)]
            plate(k, pts, h, h * .55, .05, rnd.uniform(.95, 1.15), (1, 0, 0, 1))
    for x in (-.34, .02, .36):                                  # what is left standing between the drills
        r = rnd.uniform(.08, .14)
        lump(k, (x + rnd.uniform(-.09, .09), rnd.uniform(-.09, .09)), r, r * .6, mix(*T["clods"], rnd.uniform(0, .5)), rnd, 6)
    spots = [(-.52, .30), (.50, -.28), (-.12, -.46), (.20, .12), (.05, .50), (-.30, -.08), (.34, .42)]
    for i, (x, y) in enumerate(spots):                          # clods of earth and a few stones
        big = i < 3
        r = rnd.uniform(.075, .115) if big else rnd.uniform(.035, .06)
        c = mix(*T["pebbles"], rnd.random()) if i in (3, 6) else mix(*T["clods"], rnd.random())
        lump(k, (x + rnd.uniform(-.07, .07), y + rnd.uniform(-.08, .08)), r, r * rnd.uniform(.55, .75), c, rnd, 5 if big else 4)
    return k.finish(ground=True, cull=False, ao=.45, ao_dist=.2, top=.04, grade=0)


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
    # The way to it is dressed up too: pennants on both sides, and balloons at the posts
    colors = (YELLOW, TEAL, ORANGE, CREAM)
    for s in (1, -1):
        for i in range(4):
            x = -5.5 - 6.5 * i
            k.tube([(x, s * 5.75, -1.2), (x, s * 5.75, 3.1)], .055, 6, CREAM)
            k.revolve([(0, 3.05), (.11, 3.12), (.11, 3.22), (0, 3.30)], 8, "z", (x, s * 5.75, 0), GOLD)
            x1 = x + (6.5 if i else 5.3)
            y1, z1 = (5.75, 3.05) if i else (4.85, 4.6)
            line = [(x + (x1 - x) * t, s * (5.75 + (y1 - 5.75) * t), 3.05 + (z1 - 3.05) * t - 1.8 * t * (1 - t)) for t in (0, .2, .4, .6, .8, 1)]
            k.tube(line, .014, 3, CREAM, ao=False)
            for j in range(5):
                (xa, ya, za), (xb, yb, zb) = line[j], line[j + 1]
                xm, ym, zm = (xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2
                bm = bmesh.new()
                f = bm.faces.new([bm.verts.new(p) for p in ((xm - .30, ym, zm + .02), (xm + .02, ym - s * .30, zm + .02), (xm - .10, ym - s * .10, zm - .62))])
                f.normal_update()
                if f.normal.x > 0:              # towards the player
                    f.normal_flip()
                k.add(bm, colors[(i + j) % 4], outward=False, ao=False)
        for i, (dy, z, r) in enumerate(((.05, 7.75, .42), (-.55, 7.35, .36), (.60, 7.30, .38), (.10, 8.45, .34))):
            y = s * (4.85 + dy)
            k.revolve([(0, -r * 1.12), (r * .55, -r * .78), (r * .94, -r * .15), (r * .92, r * .40), (r * .52, r * .86), (0, r)], 10, "z", (0, y, z), (ORANGE, TEAL, YELLOW, CREAM)[i])
            k.tube([(0, y, z - r), (0, s * 4.85, 6.85)], .012, 3, CREAM, ao=False)
    return k.finish(ao=.4, ao_dist=.8, top=.05, grade=.12)


def tunnel():
    """60 m of tunnel through a hill, for the change from one environment to the next. Its middle is at the origin. Neutral
    rock and trees at the top, because it stands between two very different places. Lamps mark the way."""
    k = Kit("SM_Road_Tunnel")
    rnd = random.Random(8)
    half, side_, top = 30.0, 5.6, 8.2
    arch = [(side_, -.3), (side_, 4.2)] + [(side_ * math.cos(math.radians(a)), 4.2 + (top - 4.2) * math.sin(math.radians(a))) for a in (22, 45, 68, 90, 112, 135, 158)] + [(-side_, 4.2), (-side_, -.3)]
    n = 12
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    bm = bmesh.new()            # the lining, seen from inside
    rows = [[bm.verts.new((x, y, z)) for y, z in arch] for x in xs]
    for a, b in zip(rows, rows[1:]):
        for j in range(len(arch) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.normal_update()
    if bm.faces[:][0].normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    tag = lambda co: int(round((co.x + half) / (2 * half / n)))
    k.add(bm, lambda co, nn, f: mix("#4E5668", "#747E92", smoothstep(0, 5, co.z)) * (.93 if tag(co) % 2 else 1.06), outward=False)
    for i in range(n):          # lamps along both walls, and arrows of light on the kerb
        x = xs[i] + half / n
        for s in (1, -1):
            k.box((1.7, .10, .30), (x, s * (side_ - .10), 4.0), "#FFE2A6", bevel=0, ao=False, lit=True, glow=True)
            k.box((1.9, .06, .46), (x, s * (side_ - .03), 4.0), "#3A4150", bevel=0, ao=False)
    for s in (1, -1):           # a strip of tiles
        k.box((2 * half, .05, .7), (0, s * (side_ - .03), 1.5), "#D9A94A", bevel=0, ao=False)
        # a walkway, high enough to hide the verge of every environment, also the bank of snow
        walk = [(4.50, -.30), (4.58, .62), (side_ + .02, .88)]
        bm = bmesh.new()
        ends = [[bm.verts.new((x, s * y, z)) for y, z in walk + [(side_ + .02, -.30)]] for x in (.3 - half, half - .3)]
        for face in [(ends[0][j], ends[0][j + 1], ends[1][j + 1], ends[1][j]) for j in range(2)] + ends:
            f = bm.faces.new(face)
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - Vector((0, s * 5.2, .1))) < 0:
                f.normal_flip()
        k.add(bm, lambda co, nn, f: mix("#7C8496", "#A9AFBC", smoothstep(.2, .9, nn.z)), flat=True, outward=False, ao=False)
    # the hill, a skin of rock that comes down on both sides
    ys = [-74, -58, -44, -32, -22, -14, -8.6]
    ys = ys + [-y for y in reversed(ys)]
    crest = lambda y: 19 - 17 * smoothstep(20, 74, abs(y)) + 1.8 * math.sin(y * .23)
    col = [(-1.0, 0.0), (-.93, .42), (-.72, .84), (-.25, 1.0), (.25, .98), (.72, .82), (.93, .40), (1.0, 0.0)]
    bm = bmesh.new()
    grid = []
    for y in ys:
        line = []
        for c, (q, h) in enumerate(col):
            j = lambda w: rnd.uniform(-w, w) if 0 < c < 7 else 0
            z = max(-4 if abs(y) > 12 and h == 0 else -.4, crest(y) * h + j(.9))
            if abs(y) < 9:
                z = max(z, top + 1.6) if h > .3 else z
            line.append(bm.verts.new((half * q + j(1.0), y + j(.8), z)))
        grid.append(line)
    for r, (a, b) in enumerate(zip(grid, grid[1:])):
        for c in range(7):
            if r == len(ys) // 2 - 1 and c in (0, 6):
                continue            # the mouths
            f = bm.faces.new((a[c], b[c], b[c + 1], a[c + 1]))
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
    k.add(bm, lambda co, nn, f: mix(mix("#6E7484", "#A2A7B0", .5 + .5 * math.sin(f * 2.3)), "#7F9A6A", smoothstep(.62, .92, nn.z)), flat=True, outward=False, ao=False)
    for s in (1, -1):           # a stone portal on both ends
        x = s * (half - .2)
        out = [(q * (1.24 if abs(q) > 5 else 1.20), z if z < 0 else z * 1.13 + .25) for q, z in arch]
        bm = bmesh.new()
        ring = lambda pts, dx: [bm.verts.new((x + dx, y, z)) for y, z in pts]
        a, b, c = ring(arch, s * .5), ring(out, s * .5), ring(out, -s * 2.4)
        for i in range(len(arch) - 1):
            for u, v in ((a, b), (b, c)):
                f = bm.faces.new((u[i], u[i + 1], v[i + 1], v[i]))
                f.normal_update()
                want = Vector((s, 0, 0)) if u is a else Vector((0, f.calc_center_median().y, f.calc_center_median().z - 2))
                if f.normal.dot(want) < 0:
                    f.normal_flip()
        k.add(bm, lambda co, nn, f: ("#C9C4B6", "#B5B0A4")[(f // 2) % 2], flat=True, outward=False, ao=False)
        # rock that fills the gap between the portal and the hill
        wall = [(y, z) for y, z in out]
        for i in range(len(wall) - 1):
            (y0, z0), (y1, z1) = wall[i], wall[i + 1]
            grow = lambda y, z: (y * 1.55 + (1.2 if y > 0 else -1.2), z if z < 0 else z * 1.5 + 1.5)
            (y2, z2), (y3, z3) = grow(y1, z1), grow(y0, z0)
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new(p) for p in ((x - s * .8, y0, z0), (x - s * .8, y1, z1), (x - s * 5.5, y2, z2), (x - s * 5.5, y3, z3))])
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
            k.add(bm, ("#7E8492", "#8F95A1", "#878D98")[i % 3], flat=True, outward=False, ao=False)
        k.box((.20, 3.6, 1.0), (x + s * .62, 0, top + 1.55), "#3B4252", bevel=.05, ao=False)        # a plate with a star over the way in
        for sy in (-1.2, 0, 1.2):
            pillow(k, star_outline(.34, .17, 1), [(0, 1.0)], "#C99A3C", "#EBC873", xf((x + s * .73, sy, top + 1.55), (0, 0, 0 if s > 0 else 180)), top=.08)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=40)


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
def rubble(letter, seed, name="SM_FX_Rubble_"):
    """Loose bits of road. A: a chunk of asphalt on its light gravel layer. B: gravel. C: a clod of earth. D: a broken slab."""
    k = Kit(name + letter)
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
    c = T["rubble"][letter]
    k.add(bm, lambda co, nn, t: c[t], xf(rot=(10, -8, 0)), flat=True, outward=False)
    return k.finish(ground=False, cull=False, ao=0, top=.10, grade=.10)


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
    "road": (lambda: [road_segment(), road_segment("SM_Road_Segment_B", "B"), road_segment("SM_Road_Segment_C", "C")] + [road_damage(c, s) for c, s in zip("ABCD", (11, 23, 37, 58))] + [road_impact(), finish_arch(), tunnel()],
             [1100, 1100, 1100, 680, 680, 680, 680, 220, 2600, 1800]),
    "fx": (lambda: [rubble("A", 1), rubble("B", 5), rubble("C", 8), rubble("D", 3)] + [drop(), spark()], [40, 40, 40, 40, 40, 40]),
}
