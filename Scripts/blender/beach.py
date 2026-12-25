"""Beachside: a coast road between the sea and the dunes. Turquoise water and pale sand, white wood and coral paint.

The sea is on the left. Its water is a mesh of its own, SM_Beach_Sea, because its material moves. Stars are yellow and danger
is red, so awnings and huts are coral, teal and white. Fronts face -X, towards the player.
"""
from buildings import door, gable, pane, window
from env import *
from farm import upright
from foliage import three, trunk
from pkit import PaletteKit, side
from props import cone

H = terrain.beach
SAND = ("#CDA874", "#EBCF9C", "#F9E6BF")
WET = "#B08F66"
WHITE, WHITE_SHADE = "#F7F3EA", "#CFD3D6"
CORAL, TEAL, NAVY, SKY = "#F28C78", "#3FB6AE", "#3B5B80", "#8CCBE0"
WOOD, WOOD_LIGHT, WOOD_DARK = "#B08A62", "#D3B187", "#7E5F45"
WATER = -1.62
sandy = lit(SAND[0], SAND[2], -.4, 1.0)
white = lambda co, nn, f: mix(WHITE_SHADE, WHITE, smoothstep(-.6, .5, nn.z + .35 * (nn.x < -.5)))


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Sand that the wind left on the asphalt."""
    count = {"A": 4, "B": 7, "C": 9}[style]
    for i in range(count):
        s = 1 if i % 3 == 0 else -1
        x = 3 + 24 * (i + rnd.uniform(.2, .8)) / count
        drift(k, x, s * rnd.uniform(3.9, 4.35), rnd.uniform(1.0, 2.3), rnd.uniform(.20, .55), .022, SAND[1], seed=i * 7 + count)
    if style != "A":
        for i in range(4):
            drift(k, 5 + 6 * i, rnd.choice((-1.25, 1.25)) + rnd.uniform(-.25, .25), rnd.uniform(1.0, 1.7), rnd.uniform(.05, .10), .008, mix("#8D8B8E", SAND[1], .30), seed=i * 13 + count)      # thin and pale, between the lanes


ROAD = dict(asphalt="#8B8A90", line="#FFF4DA", edge="#D9C7A0", gravel=SAND[1], gravel_dry=SAND[0], stones=("#D8BE92", "#F4E3C2"), wear=1.4,
            bed=("#C79A63", "#B78854", "#A57747", "#7D5835", "#4E3A2C", "#F0D9AC", "#8D7F78"), bite=("#94683E", "#D2A873"), slab=("#C2BDBB", "#8F8C93"), clods=("#CFA36B", "#F0D9AC"), pebbles=("#F3E2C2", "#C9B79A"),
            rubble=dict(A=("#BDB8B6", "#8B8A90", "#6C6B73"), B=("#D9B984", "#EBCF9C", "#F9E6BF"), C=("#8E6844", "#BF9058", "#E3C08A"), D=("#E9DCC4", "#C6B08C", "#8B8A90")),
            gully=False, extra=on_road)
YS = [4.4, 4.75, 5.2, 5.9, 7.0, 8.5, 10.5, 13, 16, 19, 22.5, 27, 36, 60]


def tone(x, y):
    a = abs(y)
    if y > 0:                                   # beach, wet at the water
        t = .62 + .20 * math.sin(TAU * x / 30 * 2 + a * .45)
        dry = three(SAND, max(.1, min(.95, t)))
        edge = 18.6 + .8 * math.sin(TAU * x / 30 * 2)
        return mix(dry, WET, smoothstep(edge - 1.6, edge + .4, a))
    slope = (H(x + .4, y) - H(x - .4, y)) / .8 - (H(x, y + .4) - H(x, y - .4)) / .8 * .5
    t = max(.08, min(.97, .60 + .20 * math.sin(TAU * x / 30 * 3 + a * .4) + 1.1 * max(-.4, min(.4, slope))))
    green = smoothstep(.15, .75, .5 + .5 * math.sin(TAU * x / 30 + a * .21 + 1)) * smoothstep(9, 17, a) * .8
    return mix(three(SAND, t), three(("#8E9C58", "#AEB66B", "#C8C983"), t), green)


def shells(k, seed, n=9):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = 1.5 + 27 * (i + .8 * rnd.random()) / n, rnd.choice((1, 1, -1)) * rnd.uniform(6, 11)
        c = ("#F7E9DA", "#EFA591", "#C9D6D8")[i % 3]
        k.blob((rnd.uniform(.07, .14), rnd.uniform(.07, .12), .06), (x, y, H(x, y) + .02), c, 0, .1, i)


def steps(k):
    """Boards over the sand to the water."""
    for i in range(13):
        y = 5.2 + .95 * i
        k.box((1.7, .80, .08), (15, y, H(15, y) + .07), WOOD_LIGHT if i % 2 else WOOD, (math.degrees(math.atan2(H(15, y + .4) - H(15, y - .4), .8)), 0, 0), bevel=0, drop="-z", ao=False)


def prints(k):
    """Footprints along the beach."""
    for i in range(24):
        x = 1 + 1.18 * i
        y = 12 + 1.2 * math.sin(TAU * x / 30) + (.16 if i % 2 else -.16)
        z = H(x, y) + .02
        quad(k, [(x - .16, y - .07, z), (x + .16, y - .07, z), (x + .16, y + .07, z), (x - .16, y + .07, z)], SAND[0])


def ground_beach():
    return ground("SM_Beach_Ground_Beach", H, tone, YS, lambda k: (shells(k, 3), prints(k)))


def ground_boards():
    return ground("SM_Beach_Ground_Boards", H, tone, YS, lambda k: (steps(k), shells(k, 8, 6)))


def ground_yard():
    return ground("SM_Beach_Ground_Yard", H, tone, YS, lambda k: (track(k, H, (SAND[0], "#D9BE92", "#C4A577"), sides=(-1,), far=20.5), shells(k, 5)))


def sea():
    """30 m of water. Its colour goes from the shallows to the deep; the material adds the waves. Origin: 30 m left of the road."""
    k = Kit("SM_Beach_Sea")
    rows = ((16.5, "#8FE0D6"), (21, "#6FD6CE"), (26, "#3FC1C8"), (34, "#25A3C2"), (48, "#1B86B4"), (62, "#1A7BAE"))
    bm = bmesh.new()
    grid = [[bm.verts.new((x, y - 30, WATER)) for y, _ in rows] for x in (0, 7.5, 15, 22.5, 30)]
    for a, b in zip(grid, grid[1:]):
        for j in range(len(rows) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    k.add(bm, lambda co, nn, f: next(c for y, c in rows if abs(y - 30 - co.y) < .01), outward=False)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


# ---- plants -------------------------------------------------------------------
def frond(k, top, a, L, rise, droop, rnd, low="#3E7E4C", high="#8FBF5C"):
    """One leaf of a palm: a folded blade with a jagged edge, seen from both sides."""
    d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    n = 5
    rows = []
    for i in range(n + 1):
        t = i / n
        p = top + d * L * (t - .12 * t * t) + Vector((0, 0, rise * math.sin(min(1, t * 1.5) * math.pi * .5) - droop * t * t))
        w = L * .17 * math.sin(math.pi * min(1, .12 + t * .92)) ** .7 * (1.18 if i % 2 else .82) if i < n else .01
        fold = Vector((0, 0, -w * .55))
        rows.append((p + s * w + fold, p, p - s * w + fold))
    for flip in (False, True):
        bm = bmesh.new()
        vs = [[bm.verts.new(q - Vector((0, 0, .015 if flip else 0))) for q in r] for r in rows]
        for i, (r, q) in enumerate(zip(vs, vs[1:])):
            for j in (0, 1):
                face = (r[j], r[j + 1], q[j + 1], q[j])
                bm.faces.new(face[::-1] if flip else face)
        o = top.copy()
        k.add(bm, (lambda co, nn, f: "#2F6844") if flip else lambda co, nn, f: mix(low, high, smoothstep(.1 * L, L, (co - o).length) * .8 + (.2 if f % 2 else 0)), outward=False)


def palm_tree(name, lean, height, count, L, seed):
    k = Kit(name)
    rnd = random.Random(seed)
    path = [Vector((0, lean * t ** 1.7, SINK + (height - SINK) * t)) for t in (0, .06, .25, .5, .75, 1)]
    k.tube(path, [.34, .23, .18, .155, .14, .15], 7, lambda co, nn, f: mix("#8A6B4C", "#C6A376", (.25 if int(co.z * 2.2) % 2 else .85)), caps=False)
    top = path[-1]
    for i in range(count):
        upper = i % 3 == 0
        frond(k, top + Vector((0, 0, .05)), TAU * i / count + rnd.uniform(-.15, .15), L * rnd.uniform(.88, 1.1) * (.8 if upper else 1), L * (.42 if upper else .22), L * (.35 if upper else .72), rnd)
    for i in range(4):
        a = TAU * i / 4 + .4
        k.blob(.15, (top.x + .2 * math.cos(a), top.y + .2 * math.sin(a), top.z - .16), "#8A5B3A", 0, .05, i)
    return done(k, ao=.3, sharp=60, grade=0)


def bush():
    """Sea grape with pink flowers."""
    from foliage import crown
    k = Kit("SM_Beach_Bush")
    crown(k, [(.62, (0, 0, .35), 1), (.45, (.35, .55, .25), 1), (.42, (-.3, -.55, .22), 0)], ("#3F7F58", "#63A468", "#98C878"), seed=5)
    rnd = random.Random(2)
    for i in range(12):
        a, b = rnd.uniform(0, TAU), rnd.uniform(.3, 1.1)
        k.blob(.075, (.60 * math.cos(a) * math.sin(b) - .05, .95 * math.sin(a) * math.sin(b), .32 + .62 * math.cos(b)), "#F59AAE", 0)
    return done(k, sharp=180)


def grass():
    """Dune grass."""
    k = Kit("SM_Beach_Grass")
    rnd = random.Random(6)
    for i in range(22):
        a, r = i * 2.4, .05 + .36 * math.sqrt(i / 22)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0)) * .035
        o, h = d * r + Vector((0, 0, -.12)), rnd.uniform(.55, .95)
        m, t = o + d * .10 + Vector((0, 0, h * .7)), o + d * rnd.uniform(.3, .5) + Vector((0, 0, h))
        for flip in (0, 1):
            pts = (o - s, o + s, m + s * .7, t, m - s * .7)
            quad(k, pts[::-1] if flip else pts, lambda co, nn, f: mix("#7F8D4E", "#D7CB86", smoothstep(0, .8, co.z)))
    return done(k, cull=False, ao=.15, sharp=180, grade=0)


# ---- small things ---------------------------------------------------------------
def rocks():
    k = Kit("SM_Beach_Rocks")
    for r, at, seed, sub in (((1.0, .85, .70), (.1, 0, .22), 3, 1), ((.62, .55, .45), (-.7, .75, .10), 12, 1), ((.48, .42, .30), (-.55, -.9, .08), 7, 0), ((.30, .32, .22), (.8, -1.0, .05), 5, 0)):
        k.blob(r, at, lambda co, nn, f: mix(mix("#7C7272", "#C9B79F", smoothstep(-.5, .8, nn.z)), "#6F8A66", .5 * smoothstep(.12, -.05, co.z)), sub, .12, seed, flat=True, rot=(0, 0, seed * 37))
    k.blob((.10, .12, .05), (-.55, -.55, .42), CORAL, 0)
    return done(k)


def rail():
    """3 m of the white barrier on the side of the sea."""
    k = Kit("SM_Beach_Rail")
    for x in (-1.0, .5):
        k.box((.24, .20, .95), (x, 0, .30), white, bevel=.03, drop="-z")
        k.box((.32, .28, .08), (x, 0, .80), WHITE, bevel=.02)
    k.box((3.0, .10, .16), (0, 0, .62), white, bevel=0, drop="-x +x")
    k.box((3.0, .10, .14), (0, 0, .32), TEAL, bevel=0, drop="-x +x")
    return done(k, ao_dist=.3, grade=0)


def fence():
    """3 m of the fence that holds the dunes: posts and thin slats."""
    k = Kit("SM_Beach_Fence")
    rnd = random.Random(1)
    for x in (-1.35, .15):
        k.tube([(x, 0, -.3), (x, rnd.uniform(-.05, .05), 1.15)], .055, 5, upright(WOOD_DARK, WOOD, 0, 1))
    for i in range(12):
        x = -1.32 + .25 * i
        k.box((.09, .025, .85), (x, .05, .45), mix(WOOD, WOOD_LIGHT, rnd.random()), (rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0), bevel=0, drop="-z")
    for z in (.30, .72):
        k.box((3.0, .02, .03), (0, .075, z), "#8C8A88", bevel=0)
    return done(k, ao=.2, grade=0)


def parasol():
    """Parasol, lounger and a towel."""
    k = Kit("SM_Beach_Parasol")
    m = xf((0, 0, 0), (0, 8, 0))
    k.tube([(0, 0, -.2), (0, 0, 2.35)], .035, 5, WHITE, m=m)
    n = 12
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        ring = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in (a, b)]
        c = CORAL if i % 2 else WHITE
        p, q, e = ring(.85, 2.24), ring(1.5, 1.86), ring(1.5, 1.70)
        quad(k, [p[0], p[1], (0, 0, 2.42)], c, m)
        quad(k, [q[0], q[1], p[1], p[0]], c, m)
        quad(k, [e[0], e[1], q[1], q[0]], c, m)
        quad(k, [q[1], q[0], (0, 0, 2.30)], "#D9A79C" if i % 2 else "#C4C6CA", m)
    k.box((.62, 1.75, .09), (.1, 1.55, .34), WHITE, bevel=.02)
    k.box((.62, .80, .09), (.1, 2.60, .58), TEAL, (38, 0, 0), bevel=.02)
    k.box((.56, 1.0, .04), (.1, 1.35, .405), TEAL, bevel=0)
    for x in (-.15, .35):
        for y in (.85, 2.2):
            k.box((.06, .06, .5), (x, y, .10), WOOD, bevel=0, drop="-z")
    k.box((.95, 1.8, .03), (.1, -1.5, .045), SKY, bevel=0, drop="-z")
    k.box((.95, .3, .034), (.1, -2.1, .046), WHITE, bevel=0, drop="-z")
    k.blob(.24, (-.75, -.9, .22), lambda co, nn, f: (CORAL, WHITE, TEAL)[f // 7 % 3], 1)
    return done(k, cull=False, ao=.2, sharp=45)


def boards():
    """Surfboards in a wooden stand."""
    k = Kit("SM_Beach_Boards")
    for z in (.45, 1.25):
        k.box((.10, 2.9, .10), (.22, 0, z), WOOD, bevel=.015)
    for y in (-1.4, 1.4):
        k.box((.12, .12, 1.75), (.25, y, .6), WOOD_DARK, bevel=.015, drop="-z")
    for i, (body_, line, h) in enumerate(((CORAL, WHITE, 2.3), (WHITE, TEAL, 2.6), (TEAL, WHITE, 2.15), ("#F3C9A0", NAVY, 2.45))):
        y = -1.02 + .68 * i
        m = xf((0, y, .02), (0, 10, 0))
        out = [(.26 * math.sin(math.pi * t) ** .55 * s, h * t) for s, ts in ((1, (.02, .15, .35, .6, .8, .93)), (-1, (.93, .8, .6, .35, .15, .02))) for t in ts]
        out.insert(6, (0, h))
        k.prism(out, .07, "x", (0, 0, 0), body_, m=m, bevel=.015)
        k.box((.012, .07, h * .86), (-.042, 0, h * .49), line, bevel=0, m=m, ao=False)
    return done(k, sharp=40)


def boat_shape(k, L, W, D, out, inner, rim, m=None, z0=0.0):
    """An open boat along X with its bow at +X."""
    n = 7
    rows = []
    for i in range(n + 1):
        t = i / n
        w = W / 2 * (1 - max(0, (t - .45) / .55) ** 2.2) * (.78 + .22 * smoothstep(0, .3, t))
        rise = .28 * D * max(0, (t - .5) / .5) ** 2
        x = -L / 2 + L * t
        rows.append([(x, max(w, .02), z0 + D + rise), (x, max(w * .82, .02), z0 + D * .45 + rise * .7), (x, max(w * .30, .01), z0 + rise * .4), (x, -max(w * .30, .01), z0 + rise * .4), (x, -max(w * .82, .02), z0 + D * .45 + rise * .7), (x, -max(w, .02), z0 + D + rise)])
    for inside in (False, True):
        bm = bmesh.new()
        q = .90 if inside else 1
        vs = [[bm.verts.new((x * (.97 if inside else 1), y * q, z + (.05 if inside and z < z0 + D * .4 else 0))) for x, y, z in r] for r in rows]
        for a, b in zip(vs, vs[1:]):
            for j in range(5):
                f = (a[j], a[j + 1], b[j + 1], b[j])
                bm.faces.new(f if inside else f[::-1])
        bm.faces.new(vs[0] if not inside else vs[0][::-1])
        k.add(bm, inner if inside else out, m, outward=False)
    for s in (0, 5):
        k.tube([r[s] for r in rows], .05, 4, rim, m=m, ao=False)
    return rows


def boat():
    """A rowing boat that was pulled up on the beach."""
    k = Kit("SM_Beach_Boat")
    m = xf((0, 0, .10), (6, 0, 0))
    boat_shape(k, 3.8, 1.5, .62, lambda co, nn, f: WHITE if co.z > .42 else TEAL, WOOD, WHITE, m)
    for x in (-1.1, .2):
        k.box((.30, 1.25, .06), (x, 0, .45), WOOD_LIGHT, bevel=0, m=m)
    for s in (1, -1):
        k.tube([(-1.3, s * .3, .56), (1.2, s * .5, .66)], .03, 4, WOOD_LIGHT, m=m)
    drift(k, .4, -.7, 1.8, .5, .22, SAND[1], 3)
    return done(k, cull=False, ao=.3)


def sailboat():
    """Stands on the water, so its origin is the water line."""
    k = Kit("SM_Beach_Sailboat")
    boat_shape(k, 6.4, 2.1, 1.0, lambda co, nn, f: WHITE if co.z > .35 else NAVY, WOOD_LIGHT, NAVY, z0=-.35)
    k.box((1.9, 1.3, .55), (.3, 0, .85), white, bevel=.08, taper=(.8, .8))
    k.tube([(.5, 0, .5), (.5, 0, 8.4)], [.07, .04], 5, WOOD)
    k.tube([(.5, 0, 1.55), (-2.6, 0, 1.6)], .05, 4, WOOD)
    for flip in (0, 1):
        for pts, c in (([(.42, 0, 1.7), (-2.5, .30, 1.75), (-.7, .32, 5.0), (.45, 0, 8.2)], WHITE), ([(.62, 0, 7.6), (1.4, -.25, 4.0), (3.0, 0, 1.2), (.65, 0, 1.4)], CORAL)):
            quad(k, pts[::-1] if flip else pts, c)
    return done(k, cull=False, ao=.15, sharp=40, grade=0)


def castle():
    """A sand castle with a bucket and a spade."""
    k = Kit("SM_Beach_Castle")
    drift(k, 0, 0, 1.3, 1.2, .16, SAND[1], 4, 9, .02)
    for x, y, r, h in ((-.4, .45, .22, .55), (-.4, -.45, .22, .55), (.4, .45, .22, .55), (.4, -.45, .22, .55), (0, 0, .30, .95)):
        k.revolve([(r, 0), (r * .85, h), (r * 1.02, h), (r * 1.02, h + .12), (0, h + .10)], 9, "z", (x, y, .05), sandy)
    for s in (1, -1):
        k.box((.62, .14, .36), (0, s * .45, .22), sandy, bevel=0, drop="-z")
        k.box((.14, .72, .36), (s * .4, 0, .22), sandy, bevel=0, drop="-z")
    k.tube([(0, 0, 1.0), (0, 0, 1.55)], .015, 3, WOOD)
    for f in (0, 1):
        pts = [(0, 0, 1.55), (0, .34, 1.45), (0, 0, 1.33)]
        quad(k, pts[::-1] if f else pts, CORAL)
    k.revolve([(.13, 0), (.19, .30), (.15, .30), (.10, .04)], 9, "z", (-.95, -.75, .02), TEAL)
    k.box((.03, .16, .24), (-.9, .75, .14), CORAL, (0, 24, 0), bevel=.01)
    k.tube([(-.86, .75, .24), (-.70, .75, .62)], .018, 4, WOOD_LIGHT)
    return done(k, cull=False)


def sign():
    """A driftwood signpost with a wave."""
    k = Kit("SM_Beach_Sign")
    k.tube([(.05, 0, SINK), (.05, .03, 2.45)], [.075, .055], 6, upright(WOOD_DARK, WOOD, 0, 2))
    for z, y, L, c, tip in ((2.10, .18, 1.35, TEAL, 1), (1.72, -.12, 1.20, WHITE, -1), (1.36, .10, 1.05, CORAL, 1)):
        k.prism([(-L / 2 * tip, -.13), (L / 2 * tip, -.13), ((L / 2 + .18) * tip, 0), (L / 2 * tip, .13), (-L / 2 * tip, .13)], .05, "x", (-.03, y, z), c, (tip * 3, 0, 0), bevel=.01)
        for i in range(3):
            k.box((.012, .18, .035), (-.062, y - .3 + .28 * i, z), WHITE if c != WHITE else NAVY, (tip * 3 + (18 if i % 2 else -18), 0, 0), bevel=0, ao=False)
    return done(k, ao=.25)


def lamp():
    """White promenade lamp with two globes."""
    k = Kit("SM_Beach_Lamp")
    k.revolve([(.17, SINK), (.17, .22), (.09, .32), (.055, .5), (.045, 3.5), (0, 3.55)], 7, "z", color=lambda co, nn, f: TEAL if co.z < .4 else WHITE)
    k.tube([(0, -.55, 3.18), (0, -.42, 3.42), (0, 0, 3.32), (0, .42, 3.42), (0, .55, 3.18)], .032, 5, WHITE, caps=False)
    for s in (1, -1):
        k.revolve([(0, 2.74), (.15, 2.82), (.19, 2.95), (.15, 3.10), (0, 3.18)], 8, "z", (0, s * .55, 0), "#FFF0CC", lit=True, ao=False)
        k.revolve([(.11, 3.11), (.06, 3.20), (0, 3.21)], 7, "z", (0, s * .55, 0), TEAL)
    return done(k, grade=0, ao=.2)


def coconuts():
    k = Kit("SM_Beach_Coconuts")
    for i, (x, y, z) in enumerate(((0, 0, .15), (.33, .12, .14), (.10, -.36, .14), (.15, .03, .40))):
        k.blob(.18, (x, y, z), lambda co, nn, f: mix("#6B4630", "#A5764C", smoothstep(-.6, .9, nn.z)), 1, .04, i)
    k.revolve([(0, .02), (.12, .05), (.17, .14), (.18, .19), (.15, .19), (.13, .12), (0, .09)], 9, "z", (-.45, .25, 0), bands=["#7A5236"] * 3 + ["#FFF6E4"] * 3, rot=(14, -20, 0))
    return done(k, ao_dist=.3)


# ---- buildings -----------------------------------------------------------------
def planks(k, x, W, eave, ridge, colors, n=8, z0=.05):
    """Striped front of a hut."""
    top = lambda y: ridge - (ridge - eave) * abs(y) / (W / 2)
    for i in range(n):
        a, b = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n
        quad(k, [(x, a, z0), (x, a, top(a)), (x, b, top(b)), (x, b, z0)], colors[i % 2])


def hut_of(name, colors, trim):
    k = Kit(name)
    roof = lambda co, nn, t: trim if t in (90, 92) else "#6F6A70" if t == 91 else mix("#9FA6AD", "#D5D8DA", smoothstep(2.2, 3.2, co.z))
    for y in (-.8, .8):
        for x in (-1.1, 1.1):
            k.box((.18, .18, .9), (x, y, -.05), WOOD_DARK, bevel=0, drop="-z")
    k.box((3.4, 2.2, .14), (-.35, 0, .42), WOOD_LIGHT, bevel=.02)
    k.base = xf((0, 0, .45))
    k.box((2.4, 2.0, 1.95), (0, 0, .97), colors[1], bevel=0, drop="-z +z")
    gable(k, 2.38, 1.98, 1.9, 2.85, lambda co, nn, f: colors[1], roof, over=.28, gap=.35, thick=.12)
    planks(k, -1.215, 2.0, 1.95, 2.88, colors)
    k.box((.06, .86, 1.62), (-1.24, 0, .84), trim, bevel=.01)
    k.box((.03, .70, 1.46), (-1.275, 0, .83), WHITE, bevel=0)
    k.box((.02, .34, .34), (-1.30, 0, 1.22), "#4E7E92", bevel=0, lit=True)
    k.base = xf()
    for i in range(2):
        k.box((.34, 1.0, .12), (-2.2 - .32 * i, 0, .28 - .17 * i), WOOD, bevel=0, drop="-z")
    return done(k, ao_dist=.8)


def lifeguard():
    """The tower of the lifeguards, on stilts, with a ramp."""
    k = Kit("SM_Beach_Lifeguard")
    for x in (-1.2, 1.2):
        for y in (-1.2, 1.2):
            k.tube([(x * 1.2, y * 1.2, -.4), (x, y, 2.1)], .10, 6, WOOD, caps=False)
    for y in (-1.3, 1.3):
        k.box((3.1, .08, .12), (0, y, 1.1), WOOD, (0, 28, 0), bevel=0)
        k.box((3.1, .08, .12), (0, y, 1.1), WOOD, (0, -28, 0), bevel=0)
    k.box((4.0, 3.4, .16), (-.3, 0, 2.12), WOOD_LIGHT, bevel=.02)
    k.box((2.3, 2.5, 2.0), (.3, 0, 3.2), lambda co, nn, f: mix("#D97A66", CORAL, smoothstep(2.2, 4, co.z)), bevel=.03, drop="-z")
    k.box((2.36, 2.56, .32), (.3, 0, 2.42), WHITE, bevel=0, drop="-z +z")
    window(k, "-x", .86, 0, 3.45, 1.5, .85, cross=True, frame=WHITE)
    for d in ("+y", "-y"):
        window(k, d, 1.27, .3, 3.45, 1.1, .75, frame=WHITE)
    k.box((3.3, 3.3, .14), (.1, 0, 4.30), WHITE, bevel=.03)
    k.box((2.9, 2.9, .30), (.1, 0, 4.50), TEAL, bevel=.03, taper=(.55, .55), drop="-z")
    for y in (-1.6, 1.6):
        for x in (-2.2, -1.2, 0):
            k.box((.07, .07, .85), (x, y, 2.6), WHITE, bevel=0, drop="-z")
        k.box((2.4, .08, .09), (-1.05, y, 3.02), WHITE, bevel=0)
    k.box((.08, 3.2, .09), (-2.2, 0, 3.02), WHITE, bevel=0)
    k.box((.05, 1.05, .55), (-2.24, 0, 2.62), TEAL, bevel=.01)
    k.tube([(.8, .8, 4.6), (.8, .8, 6.4)], .03, 4, WHITE)
    for f in (0, 1):
        pts = [(.8, .8, 6.35), (.8, 1.75, 6.15), (.8, 1.65, 5.75), (.8, .8, 5.65)]
        quad(k, pts[::-1] if f else pts, CORAL)
    return done(k, ao_dist=.9)


def shack():
    """Surf shop: an open counter under a big straw roof, with boards at the wall."""
    k = Kit("SM_Beach_Shack")
    straw = lambda co, nn, t: "#8D7048" if t == 91 else "#F0D79C" if t in (90, 92) else mix("#C8A566", "#E8CB8B", (.2 if t % 2 else .8))
    wood = wash("#8FC9C6", "#C5E6DF", 0, 3)
    k.box((6.0, 6.8, .30), (-.4, 0, .05), WOOD, bevel=.02, drop="-z")
    gable(k, 4.6, 5.6, 2.9, 5.0, wood, straw, over=.9, gap=1.2, thick=.36, rows=4)
    k.box((.08, 3.6, 1.25), (-2.32, -.6, 1.95), "#5A4438", bevel=0, drop="+x")
    k.box((.02, 3.4, 1.05), (-2.37, -.6, 1.98), "#FFD9A0", bevel=0, lit=True)
    k.box((.55, 3.9, .12), (-2.55, -.6, 1.32), WOOD_LIGHT, bevel=.02)
    for i in range(8):                       # striped awning
        y = -2.55 + .49 * i
        quad(k, [(-3.35, y, 2.45), (-2.34, y, 2.85), (-2.34, y + .49, 2.85), (-3.35, y + .49, 2.45)], CORAL if i % 2 else WHITE)
        quad(k, [(-3.35, y, 2.27), (-3.35, y, 2.45), (-3.35, y + .49, 2.45), (-3.35, y + .49, 2.27)], CORAL if i % 2 else WHITE)
        quad(k, [(-3.35, y + .49, 2.44), (-2.34, y + .49, 2.84), (-2.34, y, 2.84), (-3.35, y, 2.44)], "#B98A80")
    for i, (c, y) in enumerate(((SKY, -2.0), (CORAL, -1.3), (WHITE, -.6), (TEAL, .1))):       # things on the counter
        k.revolve([(.13, 1.38), (.16, 1.7), (.05, 1.78), (0, 1.80)], 7, "z", (-2.5, y, 0), c)
    door(k, "-x", 2.32, 1.95, .95, 2.0, TEAL, .2, frame=WHITE)
    k.box((.10, 3.0, .75), (-2.75, 0, 3.72), WHITE, bevel=.03)
    for i in range(5):                       # wave on the board
        k.box((.02, .50, .10), (-2.82, -1.0 + .5 * i, 3.72 + (.09 if i % 2 else -.09)), TEAL, (24 if i % 2 else -24, 0, 0), bevel=0, ao=False)
    for y in (-3.15, 3.15):
        for x in (-3.0,):
            k.tube([(x, y, -.2), (x, y, 2.55)], .09, 6, WOOD_DARK, caps=False)
    for i, c in enumerate((CORAL, SKY)):
        k.box((.09, .50, 2.2), (-2.55, 2.75 + .1 * i, 1.35), c, (0, 8, 0), bevel=.03, taper=(1, .4))
    return done(k, ao_dist=.9)


def villa():
    """White house by the sea, with blue shutters, a terrace on the roof and a bougainvillea."""
    k = Kit("SM_Beach_Villa")
    wall = wash("#D6D6D2", "#FBF7EE", 0, 4)
    k.box((7.0, 7.6, 3.5), (0, 0, 1.5), wall, bevel=.06, drop="-z")
    k.box((7.2, 7.8, .24), (0, 0, 3.3), "#FFFDF6", bevel=.04)
    k.box((4.6, 4.2, 2.7), (.9, 1.5, 4.7), wall, bevel=.06, drop="-z")
    k.box((4.9, 4.5, .22), (.9, 1.5, 6.05), "#FFFDF6", bevel=.04)
    for i in range(8):
        k.box((.09, .09, .72), (-3.42, -3.6 + 1.03 * i, 3.75), WHITE, bevel=0, drop="-z")
    k.box((.13, 7.5, .10), (-3.42, 0, 4.12), WHITE, bevel=0)
    k.box((6.9, .13, .10), (0, -3.7, 4.12), WHITE, bevel=0)
    for x in (-2, 0, 2, 3.3):
        k.box((.09, .09, .72), (x, -3.7, 3.75), WHITE, bevel=0, drop="-z")
    for y in (-2.4, 2.4):
        window(k, "-x", 3.52, y, 1.75, 1.05, 1.35, "#4E8FC0", frame=WHITE)
    door(k, "-x", 3.52, 0, 1.1, 2.25, "#4E8FC0", .05, frame=WHITE)
    for y in (.5, 2.5):
        window(k, "-x", 1.42, y, 4.75, .85, 1.25, "#4E8FC0", frame=WHITE)
    for d in ("+y", "-y"):
        for x in (-1.8, 1.4):
            window(k, d, 3.82, x, 1.75, .95, 1.25, "#4E8FC0", frame=WHITE)
    rnd = random.Random(4)
    for i in range(13):
        k.blob(rnd.uniform(.26, .42), (-3.55, 1.0 + .22 * i * (1 if i < 7 else 0) + (.0 if i < 7 else -.3 + .1 * (i - 7)), 2.72 if i < 7 else 2.5 - .34 * (i - 7)), "#E77AA0" if i % 3 else "#5E9A5C", 0, .1, i)
    for x, y in ((-3.9, -1.2), (-3.9, 1.2)):
        k.revolve([(.22, -.1), (.32, .45), (.26, .45), (0, .40)], 8, "z", (x, y, 0), "#D98C66")
        k.blob((.34, .34, .40), (x, y, .78), "#5E9A5C", 1, .08, 3)
    return done(k, ao_dist=1.1)


def lighthouse():
    k = Kit("SM_Beach_Lighthouse")
    k.blob((3.4, 3.4, 1.3), (0, 0, -.1), lambda co, nn, f: mix("#7C7272", "#C9B79F", smoothstep(-.4, .8, nn.z)), 2, .10, 4, flat=True)
    prof = [(2.0, .5), (1.85, 2.6), (1.68, 4.9), (1.52, 7.2), (1.36, 9.5), (1.24, 11.4)]
    k.revolve(prof, 14, "z", bands=[WHITE, "#4E8FC0", WHITE, "#4E8FC0", WHITE])
    k.revolve([(1.24, 11.4), (1.85, 11.6), (1.85, 11.8), (1.0, 11.82)], 14, "z", color=WHITE)
    for i in range(10):
        a = TAU * i / 10
        k.tube([(1.75 * math.cos(a), 1.75 * math.sin(a), 11.8), (1.75 * math.cos(a), 1.75 * math.sin(a), 12.55)], .035, 3, WHITE, caps=False)
    k.tube([(1.75 * math.cos(TAU * i / 10), 1.75 * math.sin(TAU * i / 10), 12.55) for i in range(10)], .045, 4, WHITE, closed=True, caps=False)
    k.revolve([(.95, 11.8), (.95, 13.4)], 10, "z", color="#FFEFC0", lit=True)
    for i in range(5):
        a = TAU * i / 5
        k.box((.07, .07, 1.6), (.97 * math.cos(a), .97 * math.sin(a), 12.6), NAVY, bevel=0)
    k.revolve([(1.25, 13.35), (1.15, 13.6), (.35, 14.5), (.12, 14.9), (0, 15.2)], 12, "z", color=CORAL)
    door(k, "-x", 1.95, 0, .9, 1.9, "#4E8FC0", .75, frame=WHITE)
    for z, r in ((4.6, 1.70), (8.3, 1.46)):
        window(k, "-x", r, 0, z, .5, .85, cross=False, frame=WHITE)
    k.box((3.2, 2.8, 2.4), (1.8, -3.0, 1.4), white, bevel=.04, drop="-z")
    k.box((3.7, 3.3, .8), (1.8, -3.0, 2.95), CORAL, bevel=.02, taper=(.35, .2), drop="-z")
    window(k, "-x", -.18, -3.0, 1.7, .8, .8, frame=WHITE)
    return done(k, ao_dist=1.0)


def jetty():
    """A pier from the beach over the water, with a small white pavilion. Its origin is on the beach, 15 m from the road."""
    k = Kit("SM_Beach_Jetty")
    L = 19.0
    k.box((2.3, L, .16), (0, L / 2, 1.0), lambda co, nn, f: mix(WOOD, WOOD_LIGHT, .6 if nn.z > .5 else 0), bevel=0)
    for i in range(9):
        k.box((2.34, .05, .02), (0, 1 + 2.1 * i, 1.09), WOOD_DARK, bevel=0, drop="-z", ao=False)
    for i in range(7):
        y = 1.2 + 2.8 * i
        for x in (-1.0, 1.0):
            k.tube([(x, y, -3.2), (x, y, 1.95 if i % 2 == 0 else 1.0)], .13, 5, upright("#5F4E42", WOOD, -2, 1), caps=True)
    for x in (-1.0, 1.0):
        k.box((.05, L - 1.5, .06), (x, L / 2, 1.75), WHITE, bevel=0)
    k.box((5.4, 5.4, .2), (0, L + 2.4, .98), WOOD_LIGHT, bevel=0)
    for x in (-2.2, 2.2):
        for y in (.3, 4.5):
            k.tube([(x, L + y, -3.2), (x, L + y, 3.5)], .11, 5, WHITE, caps=False)
    k.revolve([(3.9, 3.4), (3.8, 3.6), (1.2, 4.9), (.9, 5.0), (.8, 5.5), (0, 6.3)], 4, "z", (0, L + 2.4, 0), bands=[WHITE, TEAL, WHITE, WHITE, TEAL], phase=.5, flat=True)
    k.box((1.0, 2.0, .5), (.6, L + 2.6, 1.3), CORAL, bevel=.04)
    return done(k, ao_dist=.9, ao=.3)


# ---- backdrop --------------------------------------------------------------------
def hills():
    """Open sea with islands on the left, green headlands with white houses on the right."""
    k = Kit("SM_Beach_Hills")
    # the sea beyond the pieces of water beside the road
    bm = bmesh.new()
    inner = [(-90, 58), (0, 58), (75, 58), (150, 52), (205, 40), (232, 22)]
    outer = [(-90, 246), (40, 243), (120, 215), (180, 168), (222, 106), (244, 32)]
    lo, hi = ([bm.verts.new((x, y, WATER - .05)) for x, y in line] for line in (inner, outer))
    for i in range(len(inner) - 1):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    k.add(bm, lambda co, nn, f: mix("#1A7BAE", "#63B9D2", smoothstep(80, 235, co.length)), outward=False)
    left = math.radians(6)
    far = lambda a: roll(17, 8, 2.0)(a) * smoothstep(left, left - .35, a) - 5 * smoothstep(left - .1, left + .05, a)
    near = lambda a: roll(9, 4, .4)(a) * smoothstep(-.02, -.40, a) - 5 * smoothstep(-.12, 0, a)
    band(k, 222, 34, far, "#8FB9AE", "#B4CFB0", a1=left + .06)
    band(k, 186, 34, near, "#7FA886", "#B9C98C", a1=.02)
    rnd = random.Random(5)
    for deg, r, w, h in ((24, 225, 17, 13), (41, 235, 26, 21), (47, 225, 13, 9), (68, 238, 30, 14)):            # islands
        a = math.radians(deg)
        c = Vector((r * math.cos(a), r * math.sin(a), WATER - 1))
        t, d = Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))
        n = 8
        bm = bmesh.new()
        foot, mid = ([bm.verts.new(c + t * w * q * (-1 + 2 * i / n) - d * dq * math.sin(math.pi * i / n) + Vector((0, 0, z * (.3 + .7 * math.sin(math.pi * i / n)) * (1 + .25 * math.sin(i * 2.3 + deg)) if z else 0))) for i in range(n + 1)] for q, dq, z in ((1, 5, 0), (.92, 3, h * .55)))
        top = [bm.verts.new(c + t * w * .7 * (-1 + 2 * i / n) + Vector((0, 0, h * (.45 + .55 * math.sin(math.pi * i / n)) * (1 + .18 * math.sin(i * 1.9 + deg))))) for i in range(n + 1)]
        for a_, b_ in ((foot, mid), (mid, top)):
            for i in range(n):
                f = bm.faces.new((a_[i], b_[i], b_[i + 1], a_[i + 1]))
                f.normal_update()
                if f.normal.dot(d) > 0:
                    f.normal_flip()
        z0 = c.z
        k.add(bm, lambda co, nn, f: mix("#D8C6A2", "#8DB79A", smoothstep(.12 * h, .42 * h, co.z - z0)), outward=False)
    for i in range(16):                                                                                             # white village on the headland
        a = -.52 + .024 * i + rnd.uniform(-.008, .008)
        p = on(186, near, a, rnd.uniform(.35, .8))
        k.box((3, rnd.uniform(3.2, 5), rnd.uniform(3, 5)), p + Vector((-1.5, 0, .6)), WHITE if i % 3 else "#F2D9C4", (0, 0, math.degrees(a)), bevel=0, drop="+x -z")
    woods = [on(186, near, rnd.uniform(-1.7, -.14), rnd.uniform(.2, .95)) for _ in range(75)]
    spires(k, woods, "#5F9169", "#93B878", 2.0, 2)
    for deg, r in ((13, 190), (31, 170), (55, 175)):                                                               # sails
        a = math.radians(deg)
        p, t = Vector((r * math.cos(a), r * math.sin(a), WATER)), Vector((-math.sin(a), math.cos(a), 0))
        for q0, q1 in ((-2.6, -.2), (.2, 1.8)):
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new(v) for v in (p + t * q0 + Vector((0, 0, .8)), p + t * q1 + Vector((0, 0, .8)), p + t * (q1 if q0 < 0 else q0) + Vector((0, 0, 8 if q0 < 0 else 6)))])
            f.normal_update()
            if f.normal.dot(p) > 0:
                f.normal_flip()
            k.add(bm, WHITE, outward=False)
    return finish_hills(k)


# ---- obstacles -------------------------------------------------------------------
CAMPER, BOAT, SIGNS = 33, 36, 37


def ring_buoy(k, at, r=.30, thick=.09, rot=(0, 0, 0)):
    """Lifebuoy facing -X before rot."""
    prof = [(r - thick * math.cos(TAU * i / 7), thick * .8 * math.sin(TAU * i / 7)) for i in range(7)]
    for i in range(8):
        k.arc(prof, 45 * i, 45 * i + 45, 2, "light" if i % 2 else "red", m=xf(at, rot) @ xf((0, 0, 0), (0, 0, 90)))


def camper():
    """A holiday van with boards on its roof. Its back faces the player."""
    k = PaletteKit("SM_Beach_Obs_Van", CAMPER)
    k.box((3.9, 1.4, .22), (0, 0, .46), "dark", bevel=.04)
    k.hull([(-2.06, 1.74, .78, .88, .16), (-1.75, 1.90, .86, .88, .20), (1.35, 1.90, .86, .88, .20), (1.90, 1.80, .82, .86, .22), (2.06, 1.66, .70, .82, .2)], "paint1", round_end=.05, seg=3)
    k.hull([(-1.98, 1.60, .98, 1.72, .30), (-1.72, 1.76, 1.08, 1.75, .34), (1.05, 1.76, 1.08, 1.75, .34), (1.62, 1.66, .92, 1.66, .3), (1.92, 1.52, .5, 1.42, .2)], "light", round_end=.05, seg=3)
    k.box((3.7, 1.95, .07), (-.05, 0, 1.30), "accent", bevel=.02)
    k.prism(rounded_rect(1.18, .52, .14, 3), .03, "x", (-2.00, 0, 1.78), "glass", drop="+x", bevel=.01)
    for s in (1, -1):
        for x in (-1.25, -.35, .55):
            k.prism(rounded_rect(.74, .46, .12, 2), .03, "y", (x, s * .875, 1.80), "glass", bevel=.01)
        for x in (-1.22, 1.22):
            k.revolve([(.24, 0), (.38, .02), (.41, .20), (.38, .25), (.24, .25), (.20, .19), (0, .20)], 14, "z", (x, s * .74, .41), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["light", "steel"])
            k.fender((x, .93 if s > 0 else -.99, .41), .43, .06, 10, 170, "accent", thick=.05, n=8, lip=None, m=None)
        k.lamp((-2.07, s * .68, .98), .11, "red", rim="light", n=12)
        k.lamp((-2.07, s * .68, .70), .075, "amber", rim="light", n=10)
        k.box((.05, .10, .06), (-.35, s * .97, 1.12), "steel", bevel=.015)
    k.revolve([(.16, 0), (.33, .02), (.36, .10), (.33, .18), (.18, .20), (0, .20)], 14, "z", (-2.02, 0, .98), rot=(0, -90, 0), bands=["rubber"] * 3 + ["light", "accent"])
    k.stripes(1.74, .16, .10, 9, .16, ["amber", "dark"], .02, m=xf((-2.09, 0, .50)))
    for x in (-1.3, .7):
        k.box((.07, 1.7, .06), (x, 0, 2.36), "steel", bevel=0)
        for s in (1, -1):
            k.box((.07, .05, .14), (x, s * .78, 2.28), "steel", bevel=0)
    for y, c, line, L in ((-.40, "paint1", "light", 3.3), (.32, "accent", "light", 3.0)):
        out = [(L * (t - .5), .27 * math.sin(math.pi * t) ** .55 * s) for s, ts in ((1, (.02, .15, .4, .7, .92)), (-1, (.92, .7, .4, .15, .02))) for t in ts]
        k.prism(out, .07, "z", (-.25, y, 2.43), c, bevel=.02)
        k.box((L * .9, .05, .012), (-.25, y, 2.47), line, bevel=0, ao=False)
        k.box((.22, .025, .16), (-.25 - L * .40, y, 2.53), "dark", (0, 20, 0), bevel=0)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_boat():
    """An upturned boat on its trestles across two lanes."""
    k = PaletteKit("SM_Beach_Obs_Pipes", BOAT)
    half, n = 2.17, 10
    rows = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        w = .70 * (1 - abs(t) ** 2.6) + .03
        h = .62 * (1 - .35 * abs(t) ** 2.5)
        rows.append([(w * math.cos(math.pi * j / 8), half * t, .34 - .10 * abs(t) ** 3 + h * math.sin(math.pi * j / 8) ** .8) for j in range(9)] + [(-w * .8, half * t, .30), (w * .8, half * t, .30)])
    k.loft(rows, lambda co, nn, f: "dark" if nn.z < -.3 else "paint1" if nn.z < .30 else "light" if nn.z < .72 else "paint2")
    k.box((.09, 4.0, .10), (0, 0, .985), "accent", bevel=.02)
    for y in (-1.25, 1.25):
        for s in (1, -1):
            k.tube([(s * .60, y, 0), (s * .38, y, .42)], .05, 5, "extra")
        k.box((1.0, .12, .10), (0, y, .34), "extra", bevel=.02)
    for y in (-.95, .95):
        k.stripes(.70, .22, .03, 5, .18, ["red", "foam"], .006, m=xf((-.735, y, .30)))
    k.tube([(-.55, -1.9, .06), (.35, 1.5, 1.05)], .035, 5, "extra")
    k.box((.03, .20, .50), (.44, 1.75, 1.10), "extra", (68, 0, 0), bevel=.01)
    ring_buoy(k, (-.62, 0, .52), .24, .075, (0, 26, 0))
    k.blob((.30, .55, .13), (.35, -1.7, .02), "foam", 1, .06, 4, floor=0)
    return fit_length(k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12, sharp=40))


def obs_barrier():
    """The striped board with a lifebuoy and a little sand."""
    k = PaletteKit("SM_Beach_Obs_Barrier", SIGNS)
    for z, h in ((.84, .34), (.40, .26)):
        k.stripes(2.06, h, .10, 7, h * .8, ["paint1", "light"], .03, m=xf((0, 0, z)))
    for y in (-.72, .72):
        k.hull([(.02, .13, .10, .09, .03), (.98, .11, .09, .06, .03)], "accent", axis="z", m=xf((0, y, 0)), round_end=0, seg=1)
        k.hull([(-.34, .20, .11, .055, .04), (.30, .20, .11, .055, .04)], "accent", m=xf((0, y, 0)), round_end=.03, seg=1)
        k.blob((.30, .30, .13), (.03, y, .03), "foam", 1, .06, int(y * 9) + 3, floor=0)
        k.lamp((-.02, y, 1.20), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (.02, y, 1.20), "dark")
    ring_buoy(k, (-.13, .12, .62), .25, .075)
    cone(k, (-.20, -.36, 0), .80)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "beach_road": road_group("SM_Beach", **ROAD),
    "beach_ground": (lambda: [ground_beach(), ground_boards(), ground_yard(), sea()], [1050, 1050, 1050, 60]),
    "beach_plants": (lambda: [palm_tree("SM_Beach_Palm", -.9, 5.6, 9, 2.7, 3), palm_tree("SM_Beach_Palm_Tall", 1.6, 8.0, 10, 3.1, 7), bush(), grass()], [560, 600, 420, 220]),
    "beach_props": (lambda: [rocks(), rail(), fence(), parasol(), boards(), boat(), sailboat(), castle(), sign(), lamp(), coconuts()], [300, 200, 260, 460, 620, 460, 460, 520, 320, 420, 480]),
    "beach_landmarks": (lambda: [hut_of("SM_Beach_Hut", (CORAL, WHITE), WHITE), hut_of("SM_Beach_Hut_B", (TEAL, WHITE), NAVY), lifeguard(), shack(), villa(), lighthouse(), jetty(), hills()], [420, 420, 1000, 1200, 1500, 1200, 700, 2600]),
    "beach_obstacles": (lambda: [camper(), obs_boat(), obs_barrier()], [3000, 1500, 1700]),
}
