"""Mountains: the last road, cut into a slope. Rock rises on the right, and the valley falls away on the left.

Grey-violet granite, deep green firs, white water and timber guardrails. The snow stays far away on the peaks: this is summer
high up, not a second Snow. Fronts face -X, towards the player.
"""
from buildings import chimney, door, gable, window
from env import *
from farm import upright
from foliage import crown, three, trunk
from pkit import PaletteKit, side
from props import cone

H = terrain.mountains
GRASS = ("#4E7550", "#7DA05C", "#B4C476")
ROCK = ("#5C5F75", "#8B8DA0", "#BDBCC4")
FIR = ("#23504A", "#3B7259", "#6E9E68")
WATER_, FOAM, STREAM = "#5DB4CC", "#EAF7FA", "#3F93B4"
WOOD, WOOD_LIGHT, WOOD_DARK = "#8E5F42", "#B98A60", "#5E3F30"
STONE, STONE_LIGHT, SLATE = "#9A958F", "#C4BDB0", "#4F5C74"
granite = lit(ROCK[0], ROCK[2], -.55, .9)


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Moss at the edge, needles, and stones that rolled down from the right."""
    for i in range({"A": 5, "B": 7, "C": 9}[style]):
        s = 1 if i % 3 == 0 else -1
        drift(k, 2.5 + 25 * (i + rnd.uniform(.2, .8)) / 9, s * rnd.uniform(4.0, 4.4), rnd.uniform(.5, 1.3), rnd.uniform(.14, .32), .03, mix("#5E7B52", "#8FA765", rnd.random()), seed=i * 5 + 2, n=6)
    for i in range({"A": 5, "B": 9, "C": 14}[style]):
        y = -4.35 + .5 * rnd.random() ** 2
        r = rnd.uniform(.05, .11)
        k.blob((r * 1.2, r, r * .8), (1 + 28 * rnd.random(), y, r * .3), mix(ROCK[0], ROCK[2], rnd.random()), 0, .1, i, ao=False)


ROAD = dict(asphalt="#6E6F7F", line="#FFF0D0", edge="#B7B2B4", gravel="#9C97A0", gravel_dry="#7E7C8A", stones=("#8B8DA0", "#BDBCC4"), wear=1.6,
            bed=("#6E5A58", "#604D4C", "#50403F", "#3A3034", "#24222B", "#A39CA4", "#7E8094"), bite=("#483A3A", "#8A736A"), slab=("#A5A4B2", "#74758A"), clods=("#7C6660", "#9C97A0"), pebbles=("#C4C2CA", "#8B8DA0"),
            rubble=dict(A=("#A5A4B2", "#7E7F92", "#5C5F75"), B=("#8B8DA0", "#BDBCC4", "#D6D4D8"), C=("#483A3A", "#6E5A58", "#9A837A"), D=("#C4BDB0", "#9A958F", "#6E6F7F")),
            gully=False, extra=on_road)
YS = [4.4, 4.75, 5.3, 6.2, 7.2, 8.2, 8.9, 9.6, 11.5, 13.5, 14.5, 15.5, 18, 23, 30, 40, 60]


def tone(x, y):
    a = abs(y)
    steep = abs(H(x, y + .3) - H(x, y - .3)) / .6
    q = .5 + .28 * math.sin(TAU * x / 30 * 2 + a * .6 + (0 if y > 0 else 1.7)) + .16 * math.sin(TAU * x / 30 * 5 - a)
    grass = three(GRASS, max(.06, min(.95, q)))
    if a < 5.4:
        grass = mix("#8E8A92", grass, smoothstep(4.6, 5.4, a))
    rock = three(ROCK, max(.05, min(.95, .25 + .5 * q)))
    return mix(grass, rock, smoothstep(.42, .95, steep) if y < 0 else .75 * smoothstep(.36, .60, steep))


def crags(k, seed):
    """Blocks of rock that stand out of the wall on the right."""
    rnd = random.Random(seed)
    for i in range(13):
        x, y = 1.3 + 27.4 * (i + .5) / 13 + rnd.uniform(-.4, .4), -rnd.uniform(8.6, 9.5)
        r = rnd.uniform(.7, 1.25)
        k.blob((r, r * .75, r * rnd.uniform(1.0, 1.7)), (x, y, H(x, y) + .1), granite, 1, .16, i + seed, flat=True, rot=(0, 0, rnd.uniform(0, 90)))
    for i in range(7):
        x, y = 2.5 + 25 * (i + .5) / 7, -rnd.uniform(13.8, 15.2)
        r = rnd.uniform(.9, 1.6)
        k.blob((r, r * .8, r * 1.2), (x, y, H(x, y)), granite, 1, .16, i + 40 + seed, flat=True, rot=(0, 0, rnd.uniform(0, 90)))


def meadow(k, seed, n=10):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = 1 + 28 * (i + .8 * rnd.random()) / n, rnd.choice((1, -1)) * rnd.uniform(5.6, 7.0)
        z = H(x, y)
        c = ("#F4F0E2", "#B79BE0", "#F2C6D4")[i % 3]
        for b in range(3):
            a = TAU * b / 3 + rnd.random()
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * .045
            o = Vector((x, y, z - .03))
            t = o + d * .16 + Vector((0, 0, rnd.uniform(.22, .36)))
            quad(k, [o - s, o + s, t], GRASS[1])
            quad(k, [o + s, o - s, t], GRASS[0])
            if i % 2:
                k.blob((.055, .055, .045), t, c, 0, ao=False)


def ground_slope():
    return ground("SM_Mountain_Ground_Slope", H, tone, YS, lambda k: (crags(k, 3), meadow(k, 5)))


def ground_wall():
    """Here the wall was built: blocks of stone with a rail of nets above."""
    def built(k):
        rnd = random.Random(7)
        for j in range(4):
            for i in range(10):
                x = 1.5 + 3 * i + (.75 if j % 2 else -.75)
                x0, x1 = max(0, x - 1.5), min(30, x + 1.5)
                y = 8.2 + .28 * j
                k.box((x1 - x0 - .06, .7, .86), ((x0 + x1) / 2, -y, .40 + .88 * j), mix(STONE, STONE_LIGHT, rnd.random()), bevel=0, drop="-y -z")
        k.box((30, .9, .22), (15, -9.35, 3.72), STONE_LIGHT, bevel=0, drop="-x +x -y")
        meadow(k, 9)
    return ground("SM_Mountain_Ground_Wall", H, tone, YS, built)


def ground_yard():
    """A level place beside the road, for a hut or a viewpoint. Only the left side has one."""
    def court(k):
        crags(k, 11)
        meadow(k, 2, 6)
        z = .02
        pts = [(6, 4.9), (24, 4.9), (25.5, 8), (24.5, 15.2), (15, 16.4), (5.5, 15.2), (4.5, 8)]
        bm = bmesh.new()
        top = [bm.verts.new((x, y, z)) for x, y in pts]
        low = [bm.verts.new((x + (.9 if x > 15 else -.9), y + (1.0 if y > 10 else 0), H(x, min(y + 1, 40)) - 1.2)) for x, y in pts]
        bm.faces.new(top)
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((top[j], top[i], low[i], low[j]))
        k.add(bm, lambda co, nn, f: mix("#A79C92", "#C4B8A6", .5 + .4 * math.sin(co.x + co.y)) if f == 0 else ROCK[1] if f % 2 else ROCK[0], outward=False, flat=True)
    return ground("SM_Mountain_Ground_Yard", H, tone, YS, court)


# ---- trees -------------------------------------------------------------------
def fir(name, tiers, height, seed, trunk_r=.2, colors=FIR):
    k = Kit(name)
    trunk(k, [(0, 0, -.5), (0, 0, .3), (0, 0, height * .3)], [trunk_r * 1.5, trunk_r, trunk_r * .8], 6, "#4E3A34", "#7A5C4C")
    rnd = random.Random(seed)
    for t, (z0, z1, r, n) in enumerate(tiers):
        ring = lambda q, z, w=0: [(r * q * (1 + (w if i % 2 else -w)) * math.cos(TAU * (i + .37 * t) / n), r * q * (1 + (w if i % 2 else -w)) * math.sin(TAU * (i + .37 * t) / n), z + (-.16 if i % 2 else .08) * r * (q > .7)) for i in range(n)]
        bm = bmesh.new()
        a, b = ([bm.verts.new(p) for p in ring(q, z, w)] for q, z, w in ((1, z0, .15), (.52, z0 + (z1 - z0) * .40, .08)))
        tip = bm.verts.new((rnd.uniform(-.03, .03), 0, z1))
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            bm.faces.new((b[i], b[(i + 1) % n], tip))
        k.add(bm, lambda co, nn, f, z0=z0, z1=z1, t=t: three(colors, .10 + .16 * t + .42 * smoothstep(z0 - .3, z1, co.z) + (.10 if f % 4 < 2 else 0)), outward=False)
        bm = bmesh.new()
        a, b = [bm.verts.new(p) for p in ring(1, z0, .15)], [bm.verts.new(p) for p in ring(.35, z0 + .2)]
        for i in range(n):
            bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
        k.add(bm, "#1C3F3E", outward=False)
    return done(k, ao=.35, sharp=60)


def fir_tall():
    return fir("SM_Mountain_Fir", ((.9, 3.0, 1.60, 12), (2.0, 4.4, 1.36, 12), (3.3, 5.8, 1.08, 10), (4.6, 7.2, .80, 10), (5.9, 8.6, .52, 8)), 8.6, 3)


def fir_small():
    return fir("SM_Mountain_Fir_Small", ((.25, 1.5, .95, 10), (.95, 2.3, .72, 10), (1.6, 3.2, .48, 8)), 3.2, 6, .10)


def larch():
    """Golden-green larch, thinner than the firs."""
    return fir("SM_Mountain_Larch", ((1.2, 3.1, 1.15, 10), (2.4, 4.4, .98, 10), (3.6, 5.7, .76, 8), (4.8, 7.0, .50, 8)), 7.0, 9, .16, ("#7E8A3C", "#B4AE4E", "#DBCB72"))


def dead_tree():
    k = Kit("SM_Mountain_Snag")
    grey = upright("#6E6468", "#B3A8A4", 0, 4)
    k.tube([(0, 0, -.4), (.02, 0, .4), (.15, .05, 2.4), (.05, .15, 4.4), (.18, .20, 5.4)], [.34, .22, .16, .10, .02], 6, grey, caps=False)
    rnd = random.Random(5)
    for i in range(8):
        a, z = i * 2.4, 1.7 + .42 * i
        d = Vector((math.cos(a), math.sin(a), 0))
        L = 1.35 - .11 * i
        o = Vector((.1, .08, z))
        k.tube([o, o + d * L * .55 + Vector((0, 0, .12)), o + d * L + Vector((0, 0, .55))], [.06, .04, .01], 4, grey, caps=False)
        k.tube([o + d * L * .55 + Vector((0, 0, .12)), o + d * L * .8 + Vector((-d.y * .35, d.x * .35, .05))], [.03, .008], 3, grey, caps=False)
    return done(k, ao=.2, sharp=70)


def shrub():
    """Alpine roses."""
    k = Kit("SM_Mountain_Shrub")
    crown(k, [((.62, .72, .42), (0, 0, .24), 1), ((.42, .46, .32), (-.15, .75, .16), 0), ((.40, .42, .28), (.05, -.70, .14), 0)], ("#33603F", "#5B8850", "#8FB065"), seed=3)
    rnd = random.Random(4)
    for i in range(15):
        a, b = rnd.uniform(0, TAU), rnd.uniform(.1, 1.15)
        k.blob((.075, .075, .06), (.60 * math.cos(a) * math.sin(b), 1.0 * math.sin(a) * math.sin(b), .26 + .42 * math.cos(b)), "#E06A9A" if i % 3 else "#F2A8C4", 0)
    return done(k, sharp=180)


# ---- rock and water --------------------------------------------------------------
def boulder_group():
    k = Kit("SM_Mountain_Boulders")
    for r, at, seed, sub in (((1.25, 1.05, 1.0), (.1, 0, .35), 3, 1), ((.75, .70, .62), (-.85, 1.15, .18), 12, 1), ((.60, .55, .44), (-.75, -1.1, .12), 7, 1), ((.32, .34, .26), (-1.5, .2, .08), 5, 0)):
        k.blob(r, at, lambda co, nn, f: mix(three(ROCK, .15 + .7 * smoothstep(-.5, .9, nn.z)), "#6E8C58", .55 * smoothstep(.75, .95, nn.z)), sub, .15, seed, flat=True, rot=(0, 0, seed * 37))
    return done(k, sharp=30)


def cliff():
    """A tall face of rock above the road. It stands on the slope to the right."""
    k = Kit("SM_Mountain_Cliff")
    rnd = random.Random(8)
    n = 12
    rows = []
    for z, out, w in ((-3.0, 1.6, 6.8), (1.5, .9, 6.4), (4.5, 1.1, 5.7), (7.5, .2, 5.2), (10.5, .4, 4.2), (13.0, -.6, 3.0), (14.6, -1.8, 1.4)):
        rows.append([Vector((-math.sin(math.pi * i / n) * 2.6 * (w / 6.8) - out - rnd.uniform(-.55, .55), -w + 2 * w * i / n + rnd.uniform(-.25, .25), z + rnd.uniform(-.5, .5))) for i in range(n + 1)])
    # The face looks to the road (towards +y in Blender) and to the player.
    m = xf((0, 0, 0), (0, 0, -48))
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            q = (a[i + 1], a[i], b[i], b[i + 1])
            bm.faces.new((q[0], q[1], q[2]))
            bm.faces.new((q[0], q[2], q[3]))
    back = [bm.verts.new((4.5, -1.2 + 2.4 * i / n, 14.4)) for i in range(n + 1)]
    for i in range(n):
        bm.faces.new((vs[-1][i + 1], vs[-1][i], back[i], back[i + 1]))
    for f in bm.faces:
        f.normal_update()
        if f.normal.x > .3 and f.normal.z < .3:
            f.normal_flip()
    k.add(bm, lambda co, nn, f: mix(three(ROCK, .12 + .55 * smoothstep(-.2, .9, nn.z) + .22 * smoothstep(0, 13, co.z) + (.08 if f % 5 == 0 else 0)), GRASS[1], .8 * smoothstep(.62, .85, nn.z)), m, outward=False, flat=True)
    return done(k, cull=False, sharp=20, ao=.3, ao_dist=1.3)


def waterfall():
    """Water falls over two steps of the wall beside the road into a pool. Origin: 11 m right of the middle of the road."""
    k = Kit("SM_Mountain_Waterfall")
    rnd = random.Random(3)
    for x, y, z, r, h in ((-2.6, .3, .4, 1.5, 2.6), (2.7, .2, .4, 1.6, 2.7), (-2.9, -3.0, 3.4, 1.9, 3.6), (3.0, -3.2, 3.4, 1.9, 3.8), (-2.3, -6.0, 7.0, 2.1, 3.0), (2.5, -6.2, 7.2, 2.0, 2.9), (0, -4.5, 2.4, 2.2, 2.4), (0, -7.6, 6.0, 2.4, 3.2)):
        k.blob((r, r * .85, h), (x, y, z), granite, 1, .15, int(x * 7 + y), flat=True, rot=(0, 0, rnd.uniform(0, 90)))
    prof = [(-7.4, 9.3), (-5.9, 9.2), (-5.3, 8.5), (-5.0, 5.2), (-4.8, 4.9), (-2.6, 4.75), (-1.9, 4.2), (-1.5, 1.0), (-1.3, .32)]
    n = 6
    bm = bmesh.new()
    rows = []
    for j, (y, z) in enumerate(prof):
        w = 1.15 + .06 * j
        rows.append([bm.verts.new((-w + 2 * w * i / n, y + (.14 if i % 2 else 0), z)) for i in range(n + 1)])
    tag = bm.faces.layers.int.new("tag")
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            f = bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
            f[tag] = i + 10 * j
            f.normal_update()
            if f.normal.y < 0 and f.normal.z < .5:
                f.normal_flip()
    k.add(bm, lambda co, nn, t: FOAM if (t % 10) % 2 == 0 or t // 10 in (1, 5, 7) else "#A5DCEA", outward=False, ao=False)
    pts = [(2.5 * math.cos(TAU * i / 12) * (1 + .1 * math.sin(i * 2)), .5 + 1.55 * math.sin(TAU * i / 12) * (1 + .1 * math.cos(i * 3))) for i in range(12)]
    bm = bmesh.new()
    ring, mid = [bm.verts.new((x, y, .22)) for x, y in pts], bm.verts.new((0, -.6, .24))
    for i in range(12):
        bm.faces.new((ring[i], ring[(i + 1) % 12], mid))
    k.add(bm, lambda co, nn, f: mix(FOAM, WATER_, smoothstep(.2, 1.7, (Vector((co.x, co.y + .8, 0))).length)), outward=False, ao=False)
    for i in range(9):
        a = TAU * i / 9 + .3
        r = rnd.uniform(.28, .5)
        k.blob((r, r, r * .7), (2.6 * math.cos(a), .5 + 1.7 * math.sin(a), .16), granite, 0, .12, i, flat=True)
    for i in range(7):
        k.blob(rnd.uniform(.16, .30), (rnd.uniform(-1.1, 1.1), -1.15 + rnd.uniform(-.2, .3), .34), FOAM, 0, .05, i, ao=False)
    for x, y, z in ((-2.7, .9, 2.5), (2.8, 1.0, 2.7), (-3.0, -2.2, 6.4)):
        k.blob((.7, .6, .35), (x, y, z), GRASS[1], 1, .1, int(x))
    return done(k, cull=False, sharp=30, ao=.28, ao_dist=.9)


def stream():
    """A brook that runs down the valley side over stones."""
    k = Kit("SM_Mountain_Stream")
    pts = [(0, 0), (.6, 2.4), (-.5, 5.0), (.4, 8.0), (-.3, 11.5), (.6, 15.5), (0, 20)]
    bm = bmesh.new()
    rows = []
    for i, (x, y) in enumerate(pts):
        w = .55 + .10 * i
        rows.append([bm.verts.new((x + q * w, y, H(15 + x + q * w, 7.0 + y) - H(15, 7.0) + (.10 if abs(q) < 1 else -.08))) for q in (-1, -.7, 0, .7, 1)])
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    k.add(bm, lambda co, nn, f: FOAM if f % 4 in (0, 3) else WATER_ if f % 8 < 4 else "#8FD3E2", outward=False, ao=False)
    rnd = random.Random(6)
    for i in range(16):
        x, y = pts[i % 7]
        y += rnd.uniform(-1, 1)
        x += rnd.choice((1, -1)) * rnd.uniform(.8, 1.5)
        y = max(y, .3)
        r = rnd.uniform(.25, .6)
        k.blob((r, r, r * .7), (x, y, H(15 + x, 7 + y) - H(15, 7.0) + .05), granite, 0, .14, i, flat=True)
    return done(k, cull=False, sharp=40, ao=.2)


# ---- things beside the road ---------------------------------------------------------
def rail():
    """3 m of guardrail: steel in front of timber posts."""
    k = Kit("SM_Mountain_Rail")
    for x in (-1.0, .5):
        k.box((.20, .22, .98), (x, .06, .36), upright(WOOD_DARK, WOOD, 0, .8), bevel=0, drop="-z")
    sec = [(-.10, .50), (-.03, .56), (-.10, .64), (-.03, .72), (-.10, .80)]
    bm = bmesh.new()
    a, b = ([bm.verts.new((x, y, z)) for y, z in sec] for x in (-1.5, 1.5))
    for j in range(4):
        bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    k.add(bm, lambda co, nn, f: "#D5D8DE" if f % 2 else "#A7ACB8", outward=False)
    bm = bmesh.new()
    a, b = ([bm.verts.new((x, y + .015, z)) for y, z in sec] for x in (-1.5, 1.5))
    for j in range(4):
        bm.faces.new((a[j + 1], b[j + 1], b[j], a[j]))
    k.add(bm, "#8A8F9C", outward=False)
    k.box((.02, .02, .10), (-1.0, -.115, .64), "#F2A24A", bevel=0, ao=False)
    return done(k, ao=.2, grade=0, cull=False)


def net():
    """Rockfall net on steel posts, 6 m wide."""
    k = Kit("SM_Mountain_Net")
    for x in (-2.9, 0, 2.9):
        k.tube([(x, 0, -.4), (x, .35, 2.9)], .08, 5, "#7E8694", caps=False)
        k.tube([(x, .35, 2.8), (x, -1.9, .2)], .02, 3, "#5C6270", caps=False)
    for i in range(7):
        t = i / 6
        k.tube([(-2.9, .35 * t, 2.8 * t + .05), (0, .35 * t + .10, 2.8 * t - .04), (2.9, .35 * t, 2.8 * t + .05)], .018, 3, "#A2A8B4", caps=False, ao=False)
    for i in range(12):
        x = -2.65 + .48 * i
        k.tube([(x, 0, .05), (x + .15, .35, 2.8)], .014, 3, "#A2A8B4", caps=False, ao=False)
    for x, z, r in ((-1.6, .35, .42), (-1.0, .25, .30), (1.7, .30, .36)):
        k.blob((r, r, r * .85), (x, -.35, z), granite, 1, .15, int(r * 30), flat=True)
    return done(k, cull=False, ao=.15, grade=0)


def sign():
    """Yellow diamond with falling stones."""
    k = Kit("SM_Mountain_Sign")
    k.revolve([(.045, -.3), (.045, 2.2)], 6, "z", (.05, 0, 0), color="#7F8794")
    k.box((.05, .86, .86), (0, 0, 2.0), "#3A3F4C", (45, 0, 0), bevel=.02)
    k.box((.03, .78, .78), (-.025, 0, 2.0), "#F0B040", (45, 0, 0), bevel=.01)
    quad(k, [(-.045, -.40, 1.92), (-.045, .02, 2.36), (-.045, .06, 1.92)][::-1], "#3A3F4C", ao=False)
    for y, z, r in ((.16, 2.18, .055), (.26, 2.02, .05), (.18, 1.92, .045), (.33, 1.93, .035)):
        k.revolve([(r, 0), (0, .008)], 6, "x", (-.042, y, z), "#3A3F4C", (0, 0, 180), ao=False)
    return done(k, ao=.25)


def cairn():
    k = Kit("SM_Mountain_Cairn")
    z = -.05
    for i, r in enumerate((.42, .36, .30, .24, .18, .12)):
        h = r * .42
        k.blob((r, r * .9, h), (.03 * (i % 2), .02 * (i % 3), z + h * .8), lambda co, nn, f, i=i: three(ROCK, .25 + .12 * i * .8 + .3 * smoothstep(-.4, .9, nn.z)), 1, .10, i + 3)
        z += h * 1.55
    k.tube([(.35, .35, -.1), (.35, .35, 1.7)], .03, 5, WOOD_LIGHT)
    for f in (0, 1):
        pts = [(.35, .35, 1.66), (.35, .85, 1.52), (.35, .35, 1.36)]
        quad(k, pts[::-1] if f else pts, "#3FA7A0")
    return done(k, cull=False)


def lamp():
    """Low stone post with a lantern."""
    k = Kit("SM_Mountain_Lamp")
    k.box((.42, .42, 1.15), (0, 0, .40), lambda co, nn, f: mix(STONE, STONE_LIGHT, .5 + .5 * smoothstep(0, .8, co.z)), bevel=.04, drop="-z", taper=(.85, .85))
    k.box((.50, .50, .10), (0, 0, 1.02), STONE_LIGHT, bevel=.02)
    k.box((.26, .26, .34), (0, 0, 1.25), "#FFE2A0", bevel=0, lit=True, ao=False)
    for x in (-.14, .14):
        for y in (-.14, .14):
            k.box((.035, .035, .36), (x, y, 1.25), "#3A3F4C", bevel=0)
    k.box((.42, .42, .16), (0, 0, 1.50), "#3A3F4C", bevel=0, taper=(.25, .25))
    return done(k, ao=.25)


def bench():
    """Viewpoint: bench, telescope and a map table."""
    k = Kit("SM_Mountain_Viewpoint")
    for i in range(3):
        k.box((.13, 2.2, .07), (-.2 + .17 * i, 0, .47), WOOD_LIGHT, bevel=.01)
    for y in (-.85, .85):
        k.box((.5, .18, .46), (0, y, .20), STONE, bevel=.02, drop="-z")
    k.tube([(.5, 1.9, -.1), (.5, 1.9, 1.15)], .06, 6, "#3A3F4C", caps=False)
    k.tube([(.25, 1.75, 1.18), (.85, 2.15, 1.42)], [.10, .13], 8, "#3FA7A0")
    k.box((.6, .9, .06), (.35, -1.9, 1.0), WOOD_LIGHT, (0, -28, 0), bevel=.02)
    k.box((.5, .78, .01), (.33, -1.9, 1.045), "#CFE3D8", (0, -28, 0), bevel=0)
    k.box((.16, .16, 1.0), (.4, -1.9, .45), WOOD, bevel=0, drop="-z")
    return done(k)


def goat():
    """An ibex on its rock."""
    k = Kit("SM_Mountain_Ibex")
    k.blob((.85, .70, .55), (0, 0, .05), granite, 1, .14, 4, flat=True)
    k.base = xf((0, 0, .50))
    fur, belly = "#8E6A52", "#C9AE92"
    skin = lambda co, nn, f: mix(belly, fur, smoothstep(.5, .85, co.z))
    k.blob((.50, .23, .27), (0, 0, .78), skin, 1)
    k.tube([(-.34, 0, .88), (-.52, 0, 1.16), (-.60, 0, 1.30)], [.17, .12, .10], 6, fur)
    k.tube([(-.55, 0, 1.32), (-.74, 0, 1.28), (-.86, 0, 1.20)], [.11, .085, .05], 6, fur)
    k.tube([(-.80, 0, 1.18), (-.78, 0, 1.02)], [.04, .01], 4, "#5E4638", caps=False)
    for s in (1, -1):
        k.tube([(-.56, s * .06, 1.40), (-.44, s * .10, 1.74), (-.16, s * .15, 1.86), (.06, s * .19, 1.70)], [.055, .05, .04, .012], 5, "#5C5048", caps=False)
        k.box((.05, .14, .05), (-.52, s * .13, 1.32), fur, (s * -25, 0, 0), bevel=0)
        for x in (-.28, .30):
            k.tube([(x, s * .12, .66), (x + .02, s * .13, .30), (x, s * .10, -.12)], [.075, .045, .04], 4, lambda co, nn, f: mix("#4A3A34", fur, smoothstep(.0, .3, co.z)), caps=False)
    k.base = xf()
    return done(k, sharp=60)


# ---- buildings -----------------------------------------------------------------
def slate_roof(co, nn, t):
    return "#3A4458" if t == 91 else "#8A98B0" if t in (90, 92) else mix("#4F5C74", "#74839E", (.15 if t % 2 else .75))


def chalet():
    """Stone below, dark timber above, a balcony full of flowers and a slate roof."""
    k = Kit("SM_Mountain_Chalet")
    timber = lambda co, nn, f: mix(WOOD_DARK, WOOD, smoothstep(2.4, 5.5, co.z))
    gable(k, 7.0, 6.6, 4.5, 6.9, timber, slate_roof, over=.95, gap=1.1, thick=.26, rows=5)
    k.box((7.15, 6.75, 3.2), (0, 0, .85), lambda co, nn, f: mix("#8E8A88", "#D0C8BA", smoothstep(-.4, 2.2, co.z)), bevel=0, drop="-z +z")
    k.box((1.2, 6.9, .15), (-4.1, 0, 2.62), WOOD_DARK, bevel=0)
    k.box((.10, 6.9, .10), (-4.65, 0, 3.55), WOOD_LIGHT, bevel=0)
    for i in range(13):
        k.box((.06, .22, .72), (-4.65, -3.24 + .54 * i, 3.12), WOOD_LIGHT, bevel=0, drop="-z +z")
    for i in range(12):
        k.blob((.20, .30, .17), (-4.78, -3.1 + .565 * i, 3.62), ("#E06A9A", "#F2C6D4", "#5E9A5C")[i % 3], 0, .1, i)
    for y in (-2.1, 0, 2.1):
        window(k, "-x", 3.52, y, 3.65, .80, 1.15, "#4F8F8C", frame="#F3E7D0")
    window(k, "-x", 3.52, 0, 5.55, .75, .75, frame="#F3E7D0")
    door(k, "-x", 3.60, 0, 1.15, 2.1, "#4F8F8C", .05, frame="#F3E7D0")
    for y in (-2.2, 2.2):
        window(k, "-x", 3.60, y, 1.35, .95, .95, frame="#F3E7D0")
    for d in ("+y", "-y"):
        for x in (-2, .2, 2.2):
            window(k, d, 3.32, x, 3.65, .75, 1.0, "#4F8F8C", frame="#F3E7D0")
    chimney(k, (1.6, 1.3, 5.2), 2.5, "#A7A098")
    for i in range(3):
        for j in range(5 - i):
            k.revolve([(0, -.4), (.15, -.4), (.15, .4), (0, .4)], 6, "x", (-4.0, -3.15 + .31 * j + .155 * i, .16 + .27 * i), bands=["#D9AE7C", WOOD, "#D9AE7C"])
    return done(k, ao_dist=1.0)


def shelter():
    """Open hut for hikers, with a map and firewood."""
    k = Kit("SM_Mountain_Shelter")
    for x in (-1.3, 1.3):
        for y in (-1.7, 1.7):
            k.box((.24, .24, 2.6), (x, y, 1.1), WOOD, bevel=.02, drop="-z")
    gable(k, 3.0, 3.8, 2.3, 3.7, lambda co, nn, f: WOOD_DARK, slate_roof, over=.55, gap=.5, thick=.20, rows=3)
    k.box((.14, 3.4, 1.9), (1.3, 0, 1.0), WOOD_DARK, bevel=0)
    k.box((.9, 2.6, .10), (.6, 0, .50), WOOD_LIGHT, bevel=.01)
    k.box((.05, 1.2, .85), (1.2, 0, 1.6), "#CFE3D8", bevel=0)
    return done(k)


def castle():
    """The old fortress over the pass: the landmark of the last level."""
    k = Kit("SM_Mountain_Castle")
    wall_ = wash("#7E7C8A", "#C9C2BA", -2, 9)
    k.blob((7.5, 8.5, 4.6), (0, 0, -1.6), granite, 2, .12, 5, flat=True)

    def tower_(x, y, r, z0, z1, roof, n=10):
        k.revolve([(r * 1.08, z0), (r, z0 + 1.2), (r * .96, z1), (r * 1.18, z1 + .35), (r * 1.18, z1 + 1.1)], n, "z", (x, y, 0), wall_, flat=False)
        k.revolve([(r * 1.35, z1 + 1.0), (r * .75, z1 + 1.0 + roof * .5), (0, z1 + 1.0 + roof)], n, "z", (x, y, 0), bands=["#4F6E86", "#6E90A6"])
        for z in (z0 + (z1 - z0) * .45, z0 + (z1 - z0) * .8):
            k.box((.08, .36, .85), (x - r * 1.0, y, z), "#FFE1A0", bevel=0, lit=True, ao=False)
    k.box((6.0, 7.0, 7.2), (.6, 0, 5.4), wall_, bevel=.05, drop="-z")
    k.box((6.6, 7.6, .4), (.6, 0, 8.9), STONE_LIGHT, bevel=0)
    k.prism([(-3.9, 0), (3.9, 0), (0, 3.4)], 6.4, "x", (.6, 0, 9.1), lambda co, nn, f: "#5F8098" if abs(nn.x) < .5 else STONE_LIGHT, bevel=0)
    tower_(-2.4, -3.8, 1.7, 1.0, 11.0, 4.6)
    tower_(-2.6, 3.7, 1.45, 1.0, 8.6, 3.8)
    tower_(2.4, 1.2, 1.9, 6.0, 15.2, 5.6)
    for y in (-1.8, 0, 1.8):
        for z in (4.4, 6.8):
            k.box((.08, .55, 1.0), (-2.44, y, z), "#FFE1A0" if (y + z) % 2 < 1.2 else "#3E4A60", bevel=0, lit=(y + z) % 2 < 1.2, ao=False)
    k.box((.10, 1.6, 2.3), (-2.45, 0, 2.6), WOOD_DARK, bevel=0)
    for i in range(7):
        k.box((.7, .7, .6), (-2.3, -3.0 + 1.0 * i, 9.35), STONE_LIGHT, bevel=0, drop="-z")
    k.tube([(2.4, 1.2, 21.4), (2.4, 1.2, 23.4)], .05, 4, "#3A3F4C", caps=False)
    for f in (0, 1):
        pts = [(2.4, 1.2, 23.3), (2.4, 2.9, 22.8), (2.4, 1.2, 22.2)]
        quad(k, pts[::-1] if f else pts, "#3FA7A0")
    return done(k, cull=False, ao_dist=1.3, sharp=40)


def bridge():
    """An old railway viaduct across the valley, seen from the road."""
    k = Kit("SM_Mountain_Viaduct")
    stone = wash("#7E7C8A", "#C9C2BA", -14, 1)
    n, span = 5, 7.0
    for i in range(n + 1):
        y = span * i
        k.box((2.6, 1.5, 17), (0, y, -9.4), stone, bevel=0, drop="-z", taper=(.85, .8))
    for i in range(n):
        y0 = span * i
        bm = bmesh.new()
        for x in (-1.12, 1.12):
            top = [(x, y0 + span * j / 8, 1.0) for j in range(9)]
            low = [(x, y0 + .6 + (span - 1.2) * j / 8, -4.4 + 4.2 * math.sin(math.pi * j / 8)) for j in range(9)]
            for j in range(8):
                f = [bm.verts.new(p) for p in (top[j], top[j + 1], low[j + 1], low[j])]
                bm.faces.new(f if x > 0 else f[::-1])
        for j in range(8):
            a = [(x, y0 + .6 + (span - 1.2) * (j + q) / 8, -4.4 + 4.2 * math.sin(math.pi * (j + q) / 8)) for q in (0, 1) for x in (-1.12, 1.12)]
            f = [bm.verts.new(p) for p in (a[0], a[1], a[3], a[2])]
            bm.faces.new(f[::-1])
        k.add(bm, stone, outward=False)
    k.box((2.7, span * n + 2, .35), (0, span * n / 2, 1.1), STONE_LIGHT, bevel=0)
    for x in (-1.2, 1.2):
        k.box((.22, span * n + 2, .55), (x, span * n / 2, 1.5), STONE_LIGHT, bevel=0, drop="-z")
    # a small train
    for i, c in enumerate(("#3FA7A0", "#F3E7D0", "#F3E7D0")):
        y = 9 + 5.6 * i
        k.box((1.5, 5.0, 2.0), (0, y, 2.7), c, bevel=.12)
        k.box((1.6, 5.1, .22), (0, y, 3.75), "#4F5C74", bevel=.05)
        for q in range(4):
            k.box((.04, .75, .7), (-.76, y - 1.8 + 1.2 * q, 3.0), "#FFE7B0", bevel=0, lit=True, ao=False)
    return done(k, cull=False, ao=.25, ao_dist=1.2)


# ---- backdrop --------------------------------------------------------------------
def hills():
    """High peaks with snow above ridges of forest, and a river in the valley on the left."""
    k = Kit("SM_Mountain_Hills")
    peaks(k, 242, [(-92, 84, 20), (-60, 100, 19), (-31, 82, 17), (-6, 112, 18), (22, 88, 17), (52, 104, 20), (86, 88, 21)], "#9A9EB8", "#777C9E", "#EDEFF5", "#B9C2DC", .62, seed=14, foot=-24, rough=1.15)
    peaks(k, 226, [(-78, 58, 15), (-46, 64, 16), (-17, 52, 13), (12, 60, 14), (38, 56, 14), (68, 62, 17)], "#868DA6", "#666D8C", "#A9B2C4", "#8A93AE", .80, seed=27, foot=-24, rough=1.2)
    left = lambda a: smoothstep(-.10, .45, a)
    far = lambda a: roll(27, 8, 1.7)(a) * (1 - .80 * left(a)) - 8 * left(a)
    near = lambda a: roll(17, 5, .6)(a) * (1 - 1.05 * left(a)) - 13 * left(a)
    band(k, 206, 48, far, "#5F8488", "#86A48E", foot=-26)
    band(k, 174, 50, near, "#4B7560", "#7DA068", foot=-28)
    rnd = random.Random(4)
    woods = [on(206, far, rnd.uniform(A0, A1), rnd.uniform(.35, .98)) for _ in range(150)]
    spires(k, woods, "#47707A", "#6F988E", 3.4, 1)
    woods = [on(174, near, rnd.uniform(A0, .25), rnd.uniform(.30, .98)) for _ in range(150)]
    spires(k, woods, "#2F5E54", "#5E8E66", 2.9, 2)
    # a long waterfall on the far slope, straight ahead
    for deg, w in ((-11, 1.5), (29, 1.1)):
        a = math.radians(deg)
        t = Vector((-math.sin(a), math.cos(a), 0))
        lines = [Vector((q * math.cos(a), q * math.sin(a), z)) for q, z in ((222, 46), (212, 40), (205, 22), (202, 8))]
        for p, q in zip(lines, lines[1:]):
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new(v) for v in (p - t * w, p + t * w, q + t * w * 1.3, q - t * w * 1.3)])
            f.normal_update()
            if f.normal.dot(p) > 0:
                f.normal_flip()
            k.add(bm, "#E3F1F6", outward=False)
    return finish_hills(k)


def leaf():
    """A golden needle cluster in the wind."""
    k = Kit("SM_FX_Leaf")
    for f in (0, 1):
        pts = [(-.07, 0, 0), (0, .035, .015), (.08, 0, 0), (0, -.035, .015)]
        quad(k, pts[::-1] if f else pts, "#E9BE5C")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


# ---- obstacles -------------------------------------------------------------------
LOGGER, ROCKS, SIGNS = 53, 56, 57


def obs_logger():
    """A timber truck. The ends of its logs face the player."""
    k = PaletteKit("SM_Mountain_Obs_Van", LOGGER)
    k.box((4.0, 1.20, .24), (0, 0, .62), "dark", bevel=.04)
    k.hull([(.92, 1.84, 1.62, 1.50, .14), (1.52, 1.84, 1.62, 1.50, .16), (1.88, 1.76, 1.24, 1.30, .16), (2.08, 1.70, .84, 1.06, .12)], "paint1", round_end=.05, seg=3)
    k.hull([(.95, 1.6, .20, 2.38, .08), (1.5, 1.52, .10, 2.34, .05)], "accent", round_end=.02, seg=2)
    k.box((.10, 1.86, 1.85), (.76, 0, 1.55), "steel", bevel=.02)
    for s in (1, -1):
        for x in (-1.75, -.40):
            k.box((.12, .10, 1.65), (x, s * .90, 1.50), "accent", bevel=.02)
        for x in (-1.45, -.62, 1.35):
            k.revolve([(.27, 0), (.42, .03), (.45, .22), (.40, .28), (.26, .28), (.20, .22), (0, .22)], 14, "z", (x, s * .66, .45), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["accent", "steel"])
        k.lamp((-2.03, s * .74, .86), .095, "red", rim="light", n=12)
        k.lamp((-2.03, s * .50, .86), .065, "amber", rim="light", n=10)
        k.prism([(-.24, -.26), (.26, -.26), (.12, .28), (-.24, .28)], .03, "y", (1.42, s * .915, 1.86), "glass", bevel=.01)
    for x in (-1.75, -.40):
        k.box((.14, 1.86, .12), (x, 0, .80), "accent", bevel=.02)
    rnd = random.Random(6)
    i = 0
    for z, ys in ((1.06, (-.60, -.20, .20, .60)), (1.40, (-.42, 0, .42)), (1.73, (-.22, .22)), (2.02, (0,))):
        for y in ys:
            r = .195 * rnd.uniform(.94, 1.06)
            a = -2.10 + rnd.uniform(0, .20)
            ring = lambda q, x: [(x, y + q * math.cos(TAU * j / 7), z + q * math.sin(TAU * j / 7)) for j in range(7)]
            k.loft([ring(.001, a), ring(r * .45, a), ring(r * .85, a), ring(r, a + .03), ring(r, .60), ring(.001, .60)], lambda co, nn, f, i=i: ("light", "extra", "light", "paint2", "paint2")[min(f, 4)] if f < 3 else ("paint2", 1 - .10 * (i % 2)), caps=False)
            i += 1
    for x in (-1.2, .1):
        k.tube([(x, -.82, .95), (x, -.66, 1.60), (x, -.24, 2.15), (x, .24, 2.15), (x, .66, 1.60), (x, .82, .95)], .026, 4, "accent", caps=False)
    k.stripes(1.80, .20, .08, 9, .20, ["amber", "dark"], .02, m=xf((-2.08, 0, .60)))
    k.box((.02, .34, .34), (-2.13, 0, 1.40), "red", (45, 0, 0), bevel=.01)
    for y in (-.45, .45):
        k.box((.12, .24, .08), (1.25, y, 2.52), "amber", bevel=.02)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_rockfall():
    """Boulders over two lanes, with boards that the road workers put in front."""
    k = PaletteKit("SM_Mountain_Obs_Pipes", ROCKS)
    grey = lambda co, nn, f: "light" if nn.z > .62 else "paint2" if nn.z > .10 else "paint1"
    for r, at, seed in (((.68, .72, .62), (.02, -1.42, .42), 3), ((.62, .66, .74), (.06, -.20, .50), 8), ((.66, .74, .56), (-.02, 1.05, .40), 5), ((.42, .42, .36), (.10, 1.78, .26), 11), ((.34, .36, .30), (-.36, -.78, .20), 14),
                        ((.36, .34, .28), (.40, .46, .20), 17), ((.40, .44, .32), (.10, .42, .92), 21)):
        k.blob(r, at, grey, 1, .13, seed, flat=True, floor=-at[2])
    for i in range(9):
        r = .06 + .02 * (i % 4)
        k.blob((r, r, r * .8), (-.62 + .15 * (i % 3), -1.9 + .47 * i, r * .5), "paint2", 0, .1, i, flat=True)
    k.blob((.34, .50, .10), (.02, 1.10, .93), "foam", 1, .06, 3)
    k.blob((.30, .36, .08), (.06, -1.45, 1.00), "foam", 1, .06, 4)
    for y in (-.92, .92):
        k.stripes(.84, .28, .05, 5, .22, ["red", "extra"], .01, m=xf((-.70, y, .62)))
        for s in (-.28, .28):
            k.box((.05, .07, .82), (-.66, y + s, .40), "dark", bevel=0)
        k.lamp((-.70, y, .90), .09, "amber", rim="dark", n=12)
    return fit_length(k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=30))


def obs_barrier():
    """Striped boards on timber, with stones to hold it."""
    k = PaletteKit("SM_Mountain_Obs_Barrier", SIGNS)
    for y in (-.76, .76):
        for x, t in ((-.14, 14), (.14, -14)):
            k.box((.09, .10, 1.12), (x, y, .54), "accent", (0, t, 0), bevel=.012)
        k.box((.44, .11, .09), (0, y, .30), "accent", bevel=.012)
        k.lamp((-.05, y, 1.22), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (-.01, y, 1.22), "dark")
        k.blob((.20, .22, .14), (.12, y, .08), "extra", 1, .12, int(y * 9) + 3, flat=True, floor=-.08)
    for z, h in ((.90, .32), (.52, .24)):
        k.stripes(2.06, h, .07, 7, h * .8, ["paint1", "light"], .02, m=xf((-.24, 0, z)))
    for y, r in ((-.25, .20), (.18, .16), (.42, .11)):
        k.blob((r, r, r * .8), (.05, y, r * .6), "extra", 1, .12, int(r * 50), flat=True, floor=-r * .6)
    cone(k, (-.22, .02, 0), .62)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "mountain_road": road_group("SM_Mountain", **ROAD),
    "mountain_ground": (lambda: [ground_slope(), ground_wall(), ground_yard()], [2900, 2200, 2900]),
    "mountain_plants": (lambda: [fir_tall(), fir_small(), larch(), dead_tree(), shrub()], [420, 260, 360, 340, 520]),
    "mountain_props": (lambda: [boulder_group(), rail(), net(), sign(), cairn(), lamp(), bench(), goat(), stream()], [320, 80, 460, 180, 560, 160, 340, 460, 420]),
    "mountain_landmarks": (lambda: [cliff(), waterfall(), chalet(), shelter(), castle(), bridge(), hills()], [260, 1350, 1800, 420, 1500, 1100, 3600]),
    "mountain_obstacles": (lambda: [obs_logger(), obs_rockfall(), obs_barrier(), leaf()], [3250, 1700, 1800, 10]),
}
