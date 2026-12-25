"""Everything far away: hills all round the horizon, clouds, and the pond, which is seen from afar as well."""
import math
import random

from kit import *
from foliage import blade

TAU = 2 * math.pi
A0, A1 = math.radians(-105), math.radians(105)
HAZE = "#BFDCE2"


def ridge(a, h, amp, ph):
    return h + amp * (.55 * math.sin(a * 5 + ph) + .30 * math.sin(a * 11 + ph * 2.3) + .15 * math.sin(a * 19 + ph))


# radius, height, swell, phase, number of steps, colour of the meadow below and above, haze
NEAR = (172, 8.0, 3.0, 0.0, 80)
SECOND = (188, 12.5, 4.0, 1.7, 60)
FAR = ((206, 17.5, 5.2, 3.9, 38, "#86BBAA", "#9CCDB8"), (224, 23.5, 7.0, 5.6, 32, "#9FCBD2", "#B2D9DE"))


def slope_point(layer, a, t):
    """A point on a hill: t = 0 at its foot, 1 on the ridge. The slope leans away from the player."""
    r, h, amp, ph = layer[:4]
    z = ridge(a, h, amp, ph) * t
    q = r + 6 * t * t
    return Vector((q * math.cos(a), q * math.sin(a), z))


def patch_grid(layer, ts, seed):
    """Points of a hill with fields. The lines between the fields are uneven; its foot goes below the ground."""
    rnd = random.Random(seed)
    n = layer[4]
    step = (A1 - A0) / n
    out = []
    for i in range(n + 1):
        a = A0 + step * i
        row = [Vector((layer[0] * .985 * math.cos(a), layer[0] * .985 * math.sin(a), -6))]
        for j, t in enumerate(ts):
            inner = 0 < j < len(ts) - 1
            row.append(slope_point(layer, a + rnd.uniform(-.25, .25) * step * inner, t + .035 * math.sin(a * 23 + j * 2.1) * inner))
        out.append(row)
    return out


def fields(k, layer, seed, tones, haze, ts):
    """A hill as a patchwork: every field covers a few steps of one strip of the slope."""
    rnd = random.Random(seed + 1)
    grid = patch_grid(layer, ts, seed)
    n, m = layer[4], len(ts)
    paint = {}
    for j in range(1, m):
        i, last = 0, None
        while i < n:
            c = rnd.choice([t for t in tones if t != last])
            for _ in range(rnd.choice((2, 3, 3, 4, 5))):
                paint[i, j] = c
                i += 1
            last = c
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rows = [[bm.verts.new(p) for p in row] for row in grid]
    for i in range(n):
        for j in range(m):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))[tag] = i * 100 + j

    def color(co, nn, t):
        i, j = divmod(t, 100)
        c = rgb(paint[i, j] if j else tones[0]).lerp(rgb(HAZE), haze)
        return c * (.94 + .10 * smoothstep(0, layer[1] + layer[2], co.z))
    k.add(bm, color, outward=False)
    dark = mix("#6E9A58", HAZE, haze + .06)
    for j in range(2, m):                   # hedgerows along some of the lines between the fields
        for i in range(n):
            if (i // 7 * 5 + j * 3) % 7 < 3:       # in long runs
                hedge(k, grid[i][j], grid[i + 1][j], .55, dark)


def hedge(k, a, b, h, color):
    """A dark line between two fields: one upright quad that looks at the player."""
    inward = Vector((-a.x, -a.y, 0)).normalized() * .5
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in (a + inward - Vector((0, 0, .2)), a + inward + Vector((0, 0, h)), b + inward + Vector((0, 0, h)), b + inward - Vector((0, 0, .2)))]
    f = bm.faces.new(v)
    f.normal_update()
    if f.normal.dot(inward) < 0:
        f.normal_flip()
    k.add(bm, color, outward=False)


def clump(k, p, r, h, low, high, seed, n=5):
    """A far tree: a shallow dome that looks at the player. If it were deeper, its foot would hang over the slope."""
    rnd = random.Random(seed)
    inward = Vector((-p.x, -p.y, 0)).normalized()
    side = Vector((-inward.y, inward.x, 0))
    p = p + inward * .2
    bm = bmesh.new()
    top = bm.verts.new(p + Vector((0, 0, h)))
    rim, foot = [], []
    for i in range(n):
        a = math.pi * i / (n - 1)
        q = r * rnd.uniform(.85, 1.12)
        d = side * math.cos(a) * q + inward * math.sin(a) * r * .12
        rim.append(bm.verts.new(p + d + Vector((0, 0, h * rnd.uniform(.42, .56)))))
        foot.append(bm.verts.new(p + d * .92 - Vector((0, 0, 1.2))))
    for i in range(n - 1):
        for vs in ((rim[i], rim[i + 1], top), (foot[i], foot[i + 1], rim[i + 1], rim[i])):
            f = bm.faces.new(vs)
            f.normal_update()
            if f.normal.dot(inward + Vector((0, 0, .3))) < 0:
                f.normal_flip()
    z = p.z
    k.add(bm, lambda co, nn, f: mix(low, high, smoothstep(0, h, co.z - z)), outward=False)


def far_house(k, p, w, d, h, roof, wall, turn, spire=0.0):
    out = math.degrees(math.atan2(p.y, p.x)) + turn
    m = xf(p, (0, 0, out))
    k.prism([(-w / 2, -1), (w / 2, -1), (w / 2, h), (0, h + w * .5), (-w / 2, h)], d, "x", color=lambda co, nn, f: roof if .2 < nn.z < .95 else wall, m=m, drop="-z +x", flat=True)
    if spire:
        k.box((2.2, 2.2, spire * .55 + 1), (-d / 2, 0, spire * .275 - .5), wall, bevel=0, m=m, drop="-z +z +x")
        k.revolve([(1.75, spire * .54), (0, spire)], 4, "z", (-d / 2, 0, 0), roof, phase=.5, m=m, flat=True)


def hills():
    """Four layers ahead (+X) and to both sides: two with fields, hedges, woods and a village with its church, and two in
    the haze. Only the inner side has faces."""
    k = Kit("SM_Env_Hills")
    for r, h, amp, ph, n, low, high in FAR:
        bm = bmesh.new()
        rows = []
        for i in range(n + 1):
            a = A0 + (A1 - A0) * i / n
            z = ridge(a, h, amp, ph)
            rows.append([bm.verts.new(((r + q) * math.cos(a), (r + q) * math.sin(a), t if t < 0 else z * t)) for t, q in ((-6, -4), (.55, 0), (.90, 3), (1, 6))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        k.add(bm, lambda co, nn, f, lo=low, hi=high, h=h: mix(lo, hi, smoothstep(h * .3, h * 1.15, co.z)), outward=False)
    strips2, strips1 = (.30, .62, .84, 1.0), (.0, .30, .56, .80, 1.0)
    fields(k, SECOND, 5, ("#97C08A", "#A8CA90", "#8AB787", "#C9CB98", "#9DC48C"), .30, strips2)
    fields(k, NEAR, 11, ("#8DB96A", "#9BC374", "#83B066", "#D3C583", "#A7C97B", "#C2B98A", "#91BB70"), .12, strips1)
    rnd = random.Random(19)
    for layer, haze, count, size in ((SECOND, .34, 6, 2.3), (NEAR, .16, 11, 2.0)):       # small woods
        low, high = mix("#4F7D4A", HAZE, haze), mix("#86AE66", HAZE, haze)
        for w in range(count):
            a = A0 + (A1 - A0) * (w + rnd.uniform(.2, .8)) / count
            t = rnd.choice((.55, .8, .97))
            for q in range(rnd.choice((3, 4, 5))):
                p = slope_point(layer, a + rnd.uniform(-.034, .034), t + rnd.uniform(-.04, .02))
                r = size * rnd.uniform(.75, 1.25)
                clump(k, p, r, r * rnd.uniform(1.4, 2.0), low, high, w * 10 + q)
    # the village, a little to the left of the road
    a, wall, roof = math.radians(17), mix("#EFE3CB", HAZE, .10), mix("#B9705A", HAZE, .16)
    for da, t, w, d, h, turn in ((-.050, .40, 4.6, 6, 2.6, 70), (-.028, .56, 4.2, 6, 2.4, -20), (.024, .50, 4.8, 6, 2.8, 25), (.046, .38, 4.4, 5, 2.4, 80), (.066, .56, 4.0, 5, 2.4, 10), (-.074, .54, 4.2, 5, 2.4, 40)):
        far_house(k, slope_point(NEAR, a + da, t), w, d, h, roof, wall, turn)
    far_house(k, slope_point(NEAR, a, .66), 4.6, 8, 4.0, mix("#6E7886", HAZE, .18), wall, 12, spire=11.5)
    low, high = mix("#4F7D4A", HAZE, .16), mix("#86AE66", HAZE, .16)
    for i, (da, t) in enumerate(((-.062, .62), (-.014, .44), (.012, .74), (.036, .64), (.080, .46))):
        clump(k, slope_point(NEAR, a + da, t), 1.9, 3.4, low, high, 300 + i)
    for i, (deg, t) in enumerate(((-24, .60), (-27, .55), (58, .5), (-66, .55))):       # lonely farms
        far_house(k, slope_point(NEAR, math.radians(deg), t), 4.4, 6, 2.6, roof, wall, 60 * i)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=30)


# ---- clouds --------------------------------------------------------------------
def cumulus(name, lobes, seed):
    """Wide, with bold round tops and a flat blue base. lobes: (y, radius, height, x) in metres; y runs across the view."""
    k = Kit(name)
    rnd = random.Random(seed)
    top = max(h for _, _, h, _ in lobes)
    for i, (y, r, h, x) in enumerate(lobes):
        n = 10 if r > 1.5 else 8
        prof = [(0, 0), (r * .86, 0), (r * 1.02, h * .22), (r * .93, h * .58), (r * .58, h * .90), (0, h)]
        k.revolve(prof, n, "z", (x, y, 0), lambda co, nn, f: mix("#BFD3EA", "#FFFFFF", smoothstep(-.04, .52, co.z / top)), scale=(.72, 1, 1), phase=rnd.random(),
                  soft=(Vector((0, -y * .35, -.6)), .45))
    return k.finish(ground=False, ao=.10, ao_dist=1.0, top=0, grade=0, sharp=100)


def cloud():
    return cumulus("SM_Env_Cloud", ((0, 1.95, 2.6, 0), (-2.1, 1.55, 1.75, .15), (2.05, 1.60, 1.95, .1), (-3.75, 1.10, 1.0, 0), (3.70, 1.15, 1.1, .05)), 1)


def cloud_b():
    """Long and low."""
    return cumulus("SM_Env_Cloud_B", ((-1.4, 1.75, 1.85, 0), (1.0, 1.55, 1.45, .2), (-3.4, 1.30, 1.15, .1), (2.9, 1.25, 1.0, 0), (4.6, .85, .62, .1)), 2)


def cloud_c():
    """Small and tall."""
    return cumulus("SM_Env_Cloud_C", ((-.35, 1.55, 2.25, 0), (1.25, 1.20, 1.45, .1), (-1.75, 1.05, 1.15, .1), (.5, 1.1, 2.75, .25)), 3)


# ---- water ---------------------------------------------------------------------
def pond():
    """8 x 5 m with a sandy rim, lily pads and reeds. Flat: it lies a few centimetres above the grass."""
    k = Kit("SM_Env_Pond")
    n = 16
    rnd = random.Random(3)
    wob = [1 + .09 * math.sin(TAU * i / n * 2 + .8) + .06 * math.sin(TAU * i / n * 3) + rnd.uniform(-.02, .02) for i in range(n)]
    at = lambda i, q, z: (3.85 * q * wob[i] * math.cos(TAU * i / n) * .64, 3.85 * q * wob[i] * math.sin(TAU * i / n), z)
    rings = ((1.13, -.25), (1.05, .10), (.95, .13), (.88, .05), (.52, .05))
    cols = ("#86A854", "#9FB564", "#C4B384", "#6FA7B0", "#5C9CB4")
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    rows = [[bm.verts.new(at(i, q, z)) for i in range(n)] for q, z in rings]
    for t, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))[tag] = t
    bm.faces.new(rows[-1])[tag] = 9
    ring_of = {tuple(round(c, 4) for c in v.co): j for j, row in enumerate(rows) for v in row}

    def color(co, nn, t):
        j = ring_of[tuple(round(c, 4) for c in co)]
        if t == 9:
            return mix("#5C9CB4", "#8CC6D0", smoothstep(-1.5, 1.5, co.y + co.x))
        if t == 2:
            return cols[2] if j == 2 else "#9A9070"
        return cols[j]
    k.add(bm, color, outward=False)
    for x, y, r in ((-.7, 1.4, .30), (-.95, .85, .22), (.35, -1.7, .28), (.5, 1.9, .24)):        # lily pads
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x + r * math.cos(.5 + a * 5.2 / 5), y + r * math.sin(.5 + a * 5.2 / 5), .075)) for a in range(6)] + [bm.verts.new((x, y, .075))])
        k.add(bm, "#86AE5E", outward=False)
    for i in range(12):                                                                         # reeds in two groups
        a = (1.1 if i < 7 else 4.0) + (i % 7) * .17 + rnd.uniform(-.05, .05)
        q = 3.85 * .97
        x, y = q * .64 * math.cos(a), q * math.sin(a)
        blade(k, (x, y, 0), (x + rnd.uniform(-.15, .15), y + rnd.uniform(-.2, .2), rnd.uniform(.65, 1.2)), .055, "#5C8143", "#B3C46E")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=60)
