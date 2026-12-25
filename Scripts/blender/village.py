"""Village: a road of packed earth through an Indian farming village. Lime-washed and ochre walls, clay tiles, thatch, blue
doors, flooded paddies and a banyan. No hedges, red barns or windmills: those belong to the countryside.

Fronts face -X, towards the player.
"""
from buildings import chimney, door, gable, pane, window
from env import *
from farm import upright, wheel
from foliage import crown, three, trunk
from pkit import PaletteKit, side
from props import cone

H = terrain.village
EARTH = ("#A06E48", "#C39262", "#DDB483")
GREEN = ("#5F8A3E", "#8DB04E", "#BACB69")
LIME, LIME_SHADE, OCHRE, OCHRE_DARK, TERRACOTTA = "#F6EBD6", "#D9C6AA", "#DDA15E", "#B57A45", "#C2643F"
BLUE, BLUE_DARK, PINK, LEAF, MARIGOLD = "#3C7FB5", "#2B5C88", "#D9709A", "#4F8F4A", "#F2913A"
WOOD, WOOD_LIGHT, WOOD_DARK = "#8C6443", "#B78A5C", "#5E422F"
BAMBOO, BAMBOO_DARK = "#CDB06A", "#9A7F45"
earthy = lit(EARTH[0], EARTH[2], -.4, 1.0)
clay = lit("#9C4B31", "#D9805A", -.6, .9)


# ---- road and ground --------------------------------------------------------
def on_road(k, rnd, style):
    """Patches of old concrete, and grass that grows in from the side."""
    for i in range({"A": 2, "B": 4, "C": 3}[style]):
        x, y = 5 + 6.5 * i + rnd.uniform(-1, 1), rnd.choice((-2.5, 0, 2.5))
        n = 8
        pts = [(x + rnd.uniform(.9, 1.5) * math.cos(TAU * j / n), y + rnd.uniform(.55, .85) * math.sin(TAU * j / n)) for j in range(n)]
        road.decal(k, pts, "#A9947F" if style == "B" else "#927E6D", .005)
    for i in range(9):
        s = 1 if i % 2 else -1
        drift(k, 2 + 3.1 * i + rnd.uniform(-.5, .5), s * rnd.uniform(4.15, 4.4), rnd.uniform(.5, 1.2), rnd.uniform(.12, .28), .05, mix(GREEN[0], GREEN[1], rnd.random()), seed=i * 5 + 1, n=6)
    for s in (1, -1):                   # tracks of cart wheels
        road.ribbon(k, [(3, s * 3.1), (10, s * 3.25), (20, s * 3.0), (27, s * 3.1)], .16, "#937A66", .004)


ROAD = dict(asphalt="#9C8878", line="#F3E3C4", edge="#D9BE98", gravel=EARTH[1], gravel_dry=EARTH[0], stones=("#C9A67C", "#E3CBA4"), wear=2.0,
            bed=("#80523C", "#734734", "#623B2B", "#46291E", "#2C1B16", "#D6A878", "#8E6B50"), bite=("#5E2F1E", "#A05F3E"), slab=("#D3A678", "#A67850"), clods=("#96543A", "#C08A5E"), pebbles=("#DDBE96", "#B08C66"),
            rubble=dict(A=("#C99A6C", "#A87850", "#8A5C3C"), B=("#A86A46", "#C48A60", "#DDB483"), C=("#5E2F1E", "#8A4B30", "#B06C48"), D=("#E0C49C", "#C0986C", "#96684A")),
            gully=False, extra=on_road)
YS = [4.4, 4.75, 5.2, 5.9, 7.0, 8.5, 10.5, 13, 14.5, 16, 20, 25, 27, 29, 36, 60]


def tone(x, y):
    """Trodden earth beside the road, green behind it."""
    a = abs(y)
    q = .5 + .30 * math.sin(TAU * x / 30 * 2 + a * .5 + (0 if y > 0 else 2)) + .15 * math.sin(TAU * x / 30 * 5 + a)
    green = smoothstep(6.4 + 1.6 * q, 9.0 + 1.6 * q, a)
    return mix(three(EARTH, max(.1, min(.95, q))), three(GREEN, max(.1, min(.95, q))), green)


def weeds(k, seed, n=12):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = 1 + 28 * (i + .8 * rnd.random()) / n, rnd.choice((1, -1)) * rnd.uniform(5.5, 8.5)
        z = H(x, y)
        for b in range(4):
            a = TAU * b / 4 + rnd.random()
            d = Vector((math.cos(a), math.sin(a), 0))
            o, s = Vector((x, y, z - .03)) + d * .05, Vector((-d.y, d.x, 0)) * .05
            t = o + d * .18 + Vector((0, 0, rnd.uniform(.22, .40)))
            quad(k, [o - s, o + s, t], lambda co, nn, f, z=z: mix(GREEN[0], GREEN[2], smoothstep(0, .35, co.z - z)))
            quad(k, [o + s, o - s, t], GREEN[0])


def ground_lane():
    return ground("SM_Village_Ground_Lane", H, tone, YS, lambda k: weeds(k, 3))


def ground_yard():
    return ground("SM_Village_Ground_Yard", H, tone, YS, lambda k: (track(k, H, (EARTH[0], "#CFA071", "#B9865A"), court=9.5, far=20.5), weeds(k, 5, 7)))


def ground_paddy():
    """Flooded rice fields behind low banks."""
    def fields(k):
        weeds(k, 8, 8)
        rnd = random.Random(2)
        for s in (1, -1):
            for x0, x1 in ((1.2, 14.2), (15.6, 28.8)):
                y0, y1 = 9.6, 23.8
                z = .30
                quad(k, [(x0, s * y0, z), (x1, s * y0, z), (x1, s * y1, z), (x0, s * y1, z)][::s], "#7FB4B8")
                for pts in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):       # banks
                    (ax, ay), (bx, by) = pts
                    mid, L = ((ax + bx) / 2, s * (ay + by) / 2, z), max(abs(bx - ax), abs(by - ay)) + .6
                    size = (L, .8, .75) if abs(bx - ax) > 1 else (.8, L, .75)
                    k.box(size, mid, lambda co, nn, f: GREEN[1] if nn.z > .5 else mix(EARTH[0], GREEN[0], .6), bevel=0, taper=(.96, .5) if size[0] > size[1] else (.5, .96), drop="-z")
                for i in range(6):
                    for j in range(5):
                        x, y = x0 + 1.4 + (x1 - x0 - 2.8) * i / 5, y0 + 1.5 + (y1 - y0 - 3) * j / 4
                        for b in range(3):
                            a = TAU * b / 3 + rnd.random()
                            d = Vector((math.cos(a), math.sin(a), 0))
                            q = Vector((-d.y, d.x, 0)) * .10
                            o = Vector((x, s * y, z - .02))
                            t = o + d * .30 + Vector((0, 0, rnd.uniform(.55, .75)))
                            quad(k, [o - q, o + q, t], lambda co, nn, f: mix("#5E9A3C", "#C6DB6E", smoothstep(.3, .95, co.z)))
    return ground("SM_Village_Ground_Paddy", H, tone, YS, fields)


# ---- trees -------------------------------------------------------------------
def banyan():
    """The meeting place: a wide crown, hanging roots and a round platform to sit on."""
    k = Kit("SM_Village_Banyan")
    k.revolve([(2.9, -.4), (2.9, .62), (2.75, .72), (0, .74)], 16, "z", bands=[LIME, "#D98A5A", "#D9BE98"])
    rnd = random.Random(4)
    trunk(k, [(0, 0, .4), (0, .05, 1.6), (.1, -.1, 3.4)], [1.05, .70, .62], 9, "#6B5344", "#9A7D66")
    for i in range(5):
        a = TAU * i / 5 + .3
        d = Vector((math.cos(a), math.sin(a), 0))
        trunk(k, [d * .55 + Vector((0, 0, .55)), d * .60 + Vector((0, 0, 1.9)), d * 1.4 + Vector((0, 0, 3.3)), d * 2.7 + Vector((0, 0, 4.4))], [.34, .30, .26, .14], 5, "#6B5344", "#9A7D66")
    for i in range(9):
        a, r = TAU * i / 9 + .2, rnd.uniform(1.7, 2.6)
        x, y = r * math.cos(a), r * math.sin(a)
        k.tube([(x * 1.15, y * 1.15, 4.4), (x, y, 2.5), (x, y, .72 if i % 2 else 1.7)], [.07, .05, .07 if i % 2 else .02], 4, "#8A6F58", caps=False)
    crown(k, [((3.1, 3.3, 1.7), (0, 0, 5.6), 1), ((2.0, 2.1, 1.35), (-1.7, 2.4, 4.9), 1), ((2.1, 2.0, 1.35), (-1.5, -2.5, 4.8), 1), ((2.0, 2.2, 1.3), (2.2, 1.0, 5.0), 1), ((1.8, 1.8, 1.2), (.3, 0, 6.9), 1)],
          ("#3F6B36", "#6C9A45", "#A6C162"), seed=3, marks=10, mark=.45)
    k.tube([(.72 * math.cos(TAU * i / 10), .05 + .72 * math.sin(TAU * i / 10), 1.35) for i in range(10)], .05, 4, "#E4577A", closed=True, caps=False, ao=False)
    return done(k, sharp=60, ao_dist=1.2)


def tree():
    """Mango: a dense round crown with yellow-orange fruit."""
    k = Kit("SM_Village_Tree")
    trunk(k, [(0, 0, SINK - .1), (0, 0, .7), (.08, 0, 2.2)], [.36, .22, .20], 6, "#6B5344", "#97775C")
    crown(k, [((1.75, 1.85, 1.5), (0, 0, 3.7), 1), ((1.1, 1.1, .95), (-.7, 1.1, 3.0), 1), ((1.0, 1.15, .9), (-.5, -1.2, 3.1), 1)], ("#3B6E3A", "#639A48", "#A1C465"), seed=8, marks=7, mark=.30)
    rnd = random.Random(3)
    for i in range(8):
        a, z = rnd.uniform(2.0, 4.3), rnd.uniform(2.6, 3.9)
        k.blob((.10, .10, .14), (1.65 * math.cos(a), 1.75 * math.sin(a), z), "#F0A848", 0)
    return done(k, sharp=180)


def palmyra():
    """Tall fan palm of the fields."""
    k = Kit("SM_Village_Palmyra")
    k.tube([(0, 0, SINK - .1), (0, 0, .5), (.05, 0, 4), (.12, .05, 7.6)], [.40, .27, .20, .22], 7, lambda co, nn, f: "#6E5A4C" if int(co.z * 1.7) % 2 else "#8F7662", caps=False)
    top = Vector((.12, .05, 7.7))
    rnd = random.Random(6)
    k.blob((.42, .42, .50), top, "#6F7F45", ao=False)       # the heart, so that no leaf seems to float
    for i in range(16):
        a, up = i * 2.4, (-.45, .10, .55, 1.0)[i % 4]
        d = Vector((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)))
        s = Vector((-math.sin(a), math.cos(a), 0))
        n = s.cross(d)
        o, L = top + d * .42, rnd.uniform(1.05, 1.3)
        k.tube([top - d * .1, o], .075, 4, "#8DA050", caps=False, ao=False)
        fan = [o + (d * math.cos(t) + s * math.sin(t)) * L * (1 if j % 2 == 0 else .72) + n * (.12 if j % 2 else 0) for j, t in enumerate([-1.5 + 3.0 * j / 8 for j in range(9)])]
        for j in range(8):
            c = lambda co, nn, f, j=j: mix("#456E38", "#9DB95C", .35 + .5 * smoothstep(-.4, 1.2, co.z - top.z) + (.12 if j % 2 else 0))
            quad(k, [o, fan[j], fan[j + 1]], c)
            quad(k, [o, fan[j + 1], fan[j]], "#3F6636")
    return done(k, sharp=60, ao=.2, grade=0, cull=False)


def banana():
    """A clump of banana plants with broad leaves."""
    k = Kit("SM_Village_Banana")
    rnd = random.Random(9)
    for n_, (x, y, h) in enumerate(((0, 0, 2.3), (.75, .8, 1.7), (.4, -.85, 1.5))):
        k.tube([(x, y, -.2), (x, y, h * .5), (x, y, h)], [.17, .14, .09], 6, lambda co, nn, f: mix("#8A7A48", "#A9BC62", smoothstep(0, 1.6, co.z)), caps=False)
        for i in range(6):
            a = TAU * i / 6 + n_ * .5
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            L, up = h * rnd.uniform(.62, .80), h * .34
            rows = []
            for j in range(4):
                t = j / 3
                p = Vector((x, y, h - .06)) + d * L * t + Vector((0, 0, up * math.sin(t * 2.5)))
                w = (.05, .24, .26, .05)[j] * (.8 + h * .16)
                rows.append((p + s * w - Vector((0, 0, w * .4)), p, p - s * w - Vector((0, 0, w * .4))))
            for q, r in zip(rows, rows[1:]):
                for m_ in (0, 1):
                    f = [q[m_], q[m_ + 1], r[m_ + 1], r[m_]]
                    quad(k, f, "#86B94C" if m_ else "#6DA63F")
                    quad(k, f[::-1], "#4B7F38")
    return done(k, cull=False, sharp=60, ao=.25)


def flowers():
    """Marigolds."""
    k = Kit("SM_Village_Flowers")
    crown(k, [((.52, .62, .34), (0, 0, .22), 1), ((.36, .36, .26), (-.1, .62, .16), 0)], ("#4B7B38", "#6E9E46", "#9DBF5C"), seed=4)
    rnd = random.Random(1)
    for i in range(14):
        a, b = rnd.uniform(0, TAU), rnd.uniform(.1, 1.0)
        k.blob((.085, .085, .06), (.50 * math.cos(a) * math.sin(b), .10 + .72 * math.sin(a) * math.sin(b), .24 + .34 * math.cos(b)), MARIGOLD if i % 3 else "#E8662F", 0)
    return done(k, sharp=180)


def crop():
    """A square of sugar cane, 3 m wide."""
    k = Kit("SM_Village_Crop")
    rnd = random.Random(5)
    for i in range(20):
        x, y, h = -1.2 + .8 * (i % 4) + rnd.uniform(-.2, .2), -1.2 + .6 * (i // 4) + rnd.uniform(-.15, .15), rnd.uniform(1.7, 2.3)
        k.tube([(x, y, -.1), (x + rnd.uniform(-.1, .1), y, h * .75)], .045, 3, "#A9A85A", caps=False, ao=False)
        for b in range(4):
            a = b * 2.1 + i
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * .07
            o = Vector((x, y, h * (.45 + .1 * b)))
            m, t = o + d * .30 + Vector((0, 0, .45)), o + d * .75 + Vector((0, 0, .25))
            quad(k, [o, m - s, t, m + s], "#8FB850" if b % 2 else "#74A043")
            quad(k, [o, m + s, t, m - s], "#5C8A3A")
    return done(k, cull=False, sharp=180, ao=.3)


# ---- small things ---------------------------------------------------------------
def pot(k, x, y, z=0., r=.24, color=None):
    k.revolve([(r * .5, 0), (r * .95, r * .55), (r, r * .95), (r * .80, r * 1.45), (r * .46, r * 1.70), (r * .62, r * 1.95), (r * .42, r * 1.85), (0, r * 1.5)], 9, "z", (x, y, z), color or clay)


def pots():
    """The potter's stack of water jars."""
    k = Kit("SM_Village_Pots")
    for x, y, z, r in ((0, 0, 0, .27), (.05, .56, 0, .25), (-.02, -.55, 0, .26), (-.48, .28, 0, .21), (.02, .28, .42, .22), (.02, -.27, .42, .21), (-.45, -.30, 0, .18)):
        pot(k, x, y, z, r)
    return done(k, ao=.5, ao_dist=.4)


def wall():
    """3 m of mud wall with a white border and painted figures."""
    k = Kit("SM_Village_Wall")
    k.box((3.0, .30, 1.15), (0, 0, .42), lambda co, nn, f: mix(OCHRE_DARK, OCHRE, smoothstep(-.1, .8, co.z)), bevel=0, drop="-z -x +x")
    k.box((3.0, .42, .14), (0, 0, 1.03), TERRACOTTA, bevel=0, drop="-x +x", taper=(1, .5))
    for s in (1, -1):
        y = s * .155
        k.box((3.0, .01, .10), (0, y, .16), LIME, bevel=0, drop="-x +x", ao=False)
        for i in range(6):                   # triangles, as in the wall paintings of the region
            x = -1.25 + .5 * i
            pts = [(x - .17, y * 1.03, .36), (x + .17, y * 1.03, .36), (x, y * 1.03, .70)]
            quad(k, pts if s < 0 else pts[::-1], LIME)
            pts = [(x + .08, y * 1.03, .86), (x + .42, y * 1.03, .86), (x + .25, y * 1.03, .60)]
            quad(k, pts[::-1] if s < 0 else pts, LIME)
    return done(k, ao=.3, ao_dist=.3, grade=0)


def fence():
    """3 m of bamboo."""
    k = Kit("SM_Village_Fence")
    rnd = random.Random(2)
    for i in range(8):
        x = -1.3 + .375 * i
        k.tube([(x, 0, -.2), (x + rnd.uniform(-.05, .05), 0, rnd.uniform(.85, 1.15))], .045, 4, mix(BAMBOO_DARK, BAMBOO, rnd.random()), caps=False)
    for z in (.32, .78):
        k.tube([(-1.5, .05, z), (1.5, .05, z + .02)], .04, 4, BAMBOO, caps=False)
    return done(k, ao=.2, grade=0)


def lamp():
    """Concrete pole with a street light and a string of small flags."""
    k = Kit("SM_Village_Lamp")
    k.box((.22, .18, 5.4), (0, 0, 2.5), wash("#9C968C", "#D2CBBE", 0, 3), bevel=.02, taper=(.6, .7), drop="-z")
    k.tube([(0, 0, 4.9), (0, -.6, 5.15), (0, -1.1, 5.1)], .035, 4, "#6E7480", caps=False)
    k.box((.22, .50, .10), (0, -1.25, 5.08), "#6E7480", bevel=.02)
    k.box((.16, .40, .04), (0, -1.25, 5.01), "#FFE9B8", bevel=0, lit=True, ao=False)
    k.box((.08, 1.1, .08), (0, .1, 5.0), WOOD_DARK, bevel=0)
    for y in (-.35, .55):
        k.revolve([(.05, 0), (.07, .06), (.03, .14)], 5, "z", (0, y, 5.04), "#E8E2D4")
    return done(k, grade=0, ao=.2)


def pump():
    """Hand pump on its platform, with jars beside it."""
    k = Kit("SM_Village_Pump")
    k.box((1.7, 1.7, .22), (0, 0, .02), "#C9C1B2", bevel=.03, drop="-z")
    k.revolve([(.16, .12), (.10, .2), (.09, 1.15), (.15, 1.18), (.15, 1.38), (0, 1.42)], 8, "z", color=BLUE)
    k.tube([(0, 0, .85), (-.35, 0, .85), (-.42, 0, .72)], .055, 5, BLUE)
    k.tube([(-.10, 0, 1.33), (.45, 0, 1.42), (.95, 0, .95)], .035, 5, "#5B6472")
    pot(k, -.45, .02, .13, .20)
    pot(k, -.35, .58, .13, .20, lit("#A98B48", "#EBCB7E", -.5, .9))
    return done(k)


def well():
    """Round brick well with a pulley."""
    k = Kit("SM_Village_Well")
    k.revolve([(1.75, -.3), (1.70, .16), (1.15, .18)], 14, "z", color="#C9C1B2")
    k.revolve([(1.15, .1), (1.13, .85), (1.20, .86), (1.20, 1.0), (.85, 1.02), (.85, .25)], 14, "z", bands=["#CB7A54", LIME, LIME, LIME, "#6E4030"])
    k.revolve([(.86, .42), (0, .42)], 14, "z", color="#4C8494")
    for y in (-1.05, 1.05):
        k.box((.16, .16, 2.1), (0, y, 1.85), upright(WOOD_DARK, WOOD, .8, 2.8), bevel=.02, drop="-z")
    k.tube([(0, -1.3, 2.75), (0, 1.3, 2.75)], .07, 6, WOOD_LIGHT)
    k.revolve([(.20, -.05), (.14, 0), (.20, .05)], 10, "y", (0, 0, 2.52), "#5B6472", closed=True)
    k.tube([(-.18, 0, 2.52), (-.18, 0, 1.45)], .015, 3, "#D9C9A2", caps=False)
    k.revolve([(.13, 0), (.18, .30), (.15, .30), (.10, .05)], 8, "z", (-.18, 0, 1.12), "#8E97A3")
    pot(k, -1.35, .75, .17, .23)
    pot(k, -1.45, .22, .17, .20)
    return done(k, ao_dist=.8)


def cart():
    """Bullock cart with sacks, its shaft resting on the ground."""
    k = Kit("SM_Village_Cart")
    for s in (1, -1):
        y = s * .85
        k.revolve([(.62, -.06), (.72, -.06), (.72, .06), (.62, .06)], 16, "y", (0, y, .72), WOOD_DARK, closed=True)
        k.revolve([(.0, -.12), (.13, -.12), (.13, .12), (0, .12)], 8, "y", (0, y, .72), MARIGOLD)
        for i in range(4):
            k.box((.07, .05, 1.28), (0, y, .72), WOOD_LIGHT, (0, 45 * i, 0), bevel=0)
    m = xf((0, 0, .86), (0, 9, 0))
    k.box((2.7, 1.35, .10), (0, 0, 0), WOOD_LIGHT, bevel=.015, m=m)
    for s in (1, -1):
        k.box((2.6, .06, .08), (0, s * .65, .46), BLUE, bevel=0, m=m)
        for i in range(6):
            k.box((.06, .05, .45), (-1.2 + .48 * i, s * .65, .23), WOOD, bevel=0, m=m)
        k.tube([(1.2, s * .5, .84 - .2), (2.9, s * .08, .10)], .06, 5, WOOD)
    k.base = m
    for i, (x, y, z) in enumerate(((-.7, .28, .26), (-.7, -.30, .26), (.05, 0, .28), (-.4, 0, .62))):
        k.blob((.42, .28, .23), (x, y, z), lambda co, nn, f: mix("#BFA377", "#EBD8AE", smoothstep(-.4, .9, nn.z)), 1, .05, i)
    k.base = xf()
    return done(k)


def haystack():
    """Straw heaped round a pole."""
    k = Kit("SM_Village_Haystack")
    straw = lambda co, nn, f: mix("#B98F47", "#F0D285", .25 + .45 * smoothstep(0, 3, co.z) + (.22 if f % 3 == 0 else 0))
    k.revolve([(1.45, -.2), (1.62, .7), (1.50, 1.5), (1.12, 2.25), (.55, 2.95), (.12, 3.35), (0, 3.4)], 13, "z", color=straw, flat=True)
    k.tube([(0, 0, 3.2), (.03, 0, 3.95)], .045, 4, WOOD_DARK)
    k.revolve([(1.60, 1.02), (1.66, 1.08), (1.58, 1.14)], 13, "z", color=WOOD_LIGHT)
    return done(k, sharp=30)


def bed():
    """A rope bed in the shade, with a cushion."""
    k = Kit("SM_Village_Bed")
    for x in (-.85, .85):
        for y in (-.42, .42):
            k.revolve([(.04, -.05), (.05, .5), (.06, .56), (0, .58)], 6, "z", (x, y, 0), BLUE)
    for i in range(7):
        k.box((.20, .82, .03), (-.72 + .24 * i, 0, .42), "#E9D8B4" if i % 2 else "#D98A5A", bevel=0)
    for y in (-.42, .42):
        k.tube([(-.85, y, .42), (.85, y, .42)], .045, 5, WOOD_LIGHT)
    k.box((.40, .62, .16), (.55, 0, .52), PINK, bevel=.06, seg=2)
    return done(k, ao_dist=.35)


def laundry():
    """Coloured cloth on a line, 4 m wide."""
    k = Kit("SM_Village_Laundry")
    for y in (-2.1, 2.1):
        k.tube([(0, y, -.2), (0, y, 2.25)], .05, 5, BAMBOO_DARK, caps=False)
    k.tube([(0, -2.1, 2.15), (0, 0, 1.98), (0, 2.1, 2.15)], .015, 3, "#6E6258", caps=False)
    for y, w, h, c, e in ((-1.45, .85, 1.25, PINK, "#F2C14E"), (-.45, .80, .85, "#3FA79B", LIME), (.45, .72, 1.05, "#7A5BB5", MARIGOLD), (1.35, .85, 1.3, "#E98540", BLUE)):
        n, top = 4, lambda q: 2.0 + .035 * abs(q) ** 1.5
        for i in range(n):
            a, b = y - w / 2 + w * i / n, y - w / 2 + w * (i + 1) / n
            xa, xb = (.06 if i % 2 else -.06), (-.06 if i % 2 else .06)
            for z0, z1, col in ((top(a) - h, top(a) - h + .16, e), (top(a) - h + .16, top(a), c)):
                f = [(xa * (1 if z0 < 1.2 else .3), a, z0), (0 if z1 > 1.9 else xa, a, z1), (0 if z1 > 1.9 else xb, b, z1), (xb, b, z0)]
                quad(k, f, rgb(col) * (.93 if i % 2 else 1.03))
                quad(k, f[::-1], rgb(col) * .8)
    return done(k, cull=False, ao=.1, grade=0)


def sign():
    """A milestone: yellow top on white stone."""
    k = Kit("SM_Village_Milestone")
    pts = [(-.24, -.2), (.24, -.2), (.24, .52)] + [(.24 * math.cos(math.radians(a)), .52 + .24 * math.sin(math.radians(a))) for a in (45, 90, 135)] + [(-.24, .52)]
    k.prism(pts, .20, "x", color=lambda co, nn, f: LIME, bevel=.02)
    k.prism([(q[0] * 1.02, max(.44, q[1] * 1.01)) for q in pts[2:]], .215, "x", color="#E7A83C")
    for z, w in ((.33, .26), (.22, .18)):
        k.box((.012, w, .05), (-.106, 0, z), "#4A4640", bevel=0, ao=False)
    return done(k)


# ---- animals ------------------------------------------------------------------
def cattle(name, fur, belly, horn, hump, big=1.0):
    k = Kit(name)
    skin = lambda co, nn, f: mix(belly, fur, smoothstep(.55 * big, .95 * big, co.z))
    b = big
    k.blob((.82 * b, .40 * b, .42 * b), (.1, 0, 1.0 * b), skin, 1)
    if hump:
        k.blob((.24, .18, .22), (-.42, 0, 1.42 * b), fur, 1)
    k.tube([(-.55 * b, 0, 1.08 * b), (-.88 * b, 0, 1.22 * b), (-1.02 * b, 0, 1.24 * b)], [.26 * b, .19 * b, .17 * b], 7, fur)
    k.tube([(-.96 * b, 0, 1.28 * b), (-1.22 * b, 0, 1.12 * b), (-1.40 * b, 0, 1.0 * b)], [.19 * b, .14 * b, .10 * b], 7, skin if hump else fur)
    k.blob((.08, .12 * b, .09), (-1.42 * b, 0, .99 * b), "#4A3C3A", 0)
    for s in (1, -1):
        if hump:
            k.tube([(-.98 * b, s * .12, 1.42 * b), (-1.0 * b, s * .24, 1.62 * b), (-.95 * b, s * .20, 1.84 * b)], [.05, .04, .012], 5, horn, caps=False)
        else:
            k.tube([(-.95 * b, s * .14, 1.40 * b), (-.78 * b, s * .42, 1.46 * b), (-.50 * b, s * .50, 1.58 * b)], [.06, .05, .015], 5, horn, caps=False)
        k.blob((.05, .15, .07), (-.92 * b, s * .28, 1.30 * b), fur, 0)
        for x in (-.42, .62):
            k.tube([(x * b, s * .22 * b, .85 * b), (x * b + .02, s * .23 * b, .42 * b), (x * b, s * .23 * b, -.06)], [.14 * b, .085 * b, .075 * b], 5, lambda co, nn, f: mix("#4A3C3A", fur, smoothstep(.06, .2, co.z)), caps=False)
    k.tube([(.90 * b, 0, 1.15 * b), (1.02 * b, .04, .75 * b), (1.0 * b, .05, .42 * b)], [.035, .025, .05], 4, fur, caps=False)
    return k


def bullock():
    k = cattle("SM_Village_Bullock", "#EFE4D2", "#CDBBA4", "#6E5A4C", True)
    k.tube([(-.72 + .02 * math.sin(a), .25 * math.sin(a), 1.18 + .27 * math.cos(a)) for a in [TAU * i / 9 for i in range(9)]], .04, 4, "#E4577A", closed=True, caps=False)
    k.blob(.07, (-.74, 0, .86), "#E9B13B", 0)
    return done(k, sharp=70)


def buffalo():
    return done(cattle("SM_Village_Buffalo", "#4B4650", "#5E5862", "#8A8078", False, 1.08), sharp=70)


def goats():
    """Two goats."""
    k = Kit("SM_Village_Goats")
    for x0, y0, turn, c, d in ((0, 0, 0, "#C98F5E", "#F1E2CC"), (.5, 1.1, 40, "#F1E9DC", "#8E6A4E")):
        k.base = xf((x0, y0, 0), (0, 0, turn))
        k.blob((.42, .19, .22), (0, 0, .58), lambda co, nn, f: d if co.x > .12 else c, 1)
        k.tube([(-.30, 0, .66), (-.46, 0, .92), (-.64, 0, .88)], [.13, .095, .05], 6, c)
        for s in (1, -1):
            k.tube([(-.44, s * .05, .98), (-.36, s * .08, 1.14)], [.028, .008], 4, "#6E5A4C", caps=False)
            k.box((.05, .16, .05), (-.43, s * .14, .88), d, (s * -30, 0, 0), bevel=0)
            for x in (-.24, .26):
                k.tube([(x, s * .10, .5), (x, s * .10, -.05)], [.055, .035], 4, c if x < 0 else d, caps=False)
        k.tube([(.38, 0, .68), (.48, 0, .80)], [.04, .015], 4, d, caps=False)
    k.base = xf()
    return done(k, sharp=70)


def hens():
    k = Kit("SM_Village_Hens")
    for x, y, turn, c in ((0, 0, 10, "#C96E3C"), (.55, .5, 120, "#F1E6D2"), (-.4, .7, -60, "#8A4B34")):
        k.base = xf((x, y, 0), (0, 0, turn))
        k.blob((.20, .13, .14), (0, 0, .24), c, 1)
        k.tube([(-.10, 0, .28), (-.18, 0, .44)], [.08, .05], 5, c)
        k.revolve([(.028, 0), (0, .07)], 4, "x", (-.21, 0, .43), "#F2B33C", (0, 0, 180))
        k.box((.09, .02, .07), (-.17, 0, .51), "#D9603F", bevel=0)
        k.blob((.10, .03, .13), (.20, 0, .36), rgb(c) * .75, 0)
        for s in (1, -1):
            k.box((.02, .02, .16), (0, s * .05, .07), "#E0A23C", bevel=0)
    k.base = xf()
    return done(k, sharp=80)


# ---- buildings -----------------------------------------------------------------
def clay_roof(co, nn, t):
    return "#8A4128" if t == 91 else "#E29468" if t in (90, 92) else mix("#AD5534", "#D27A50", (.15 if t % 2 else .75))


def border(k, x, W, z, h=.34, n=14):
    """A painted band along the front."""
    k.box((.02, W, h), (x, 0, z), TERRACOTTA, bevel=0, drop="+x", ao=False)
    for i in range(n):
        y = -W / 2 + W * (i + .5) / n
        q = W / n * .42
        quad(k, [(x - .015, y - q, z - h * .36), (x - .015, y, z + h * .36), (x - .015, y + q, z - h * .36)], LIME)


def house():
    """Lime-washed house with a clay-tile roof and a veranda on carved posts."""
    k = Kit("SM_Village_House")
    wall = wash(LIME_SHADE, LIME, 0, 2.4)
    k.box((7.2, 7.4, .42), (-.5, 0, .02), mix(TERRACOTTA, "#B98A62", .5), bevel=.03, drop="-z")
    gable(k, 5.0, 6.6, 2.9, 4.7, wall, clay_roof, over=.55, gap=.55, thick=.20, rows=5)
    bm = bmesh.new()                    # roof of the veranda, in courses
    rows = [[bm.verts.new((x, y, z)) for y in (-3.75, 3.75)] for x, z in ((-2.45, 3.05), (-3.05, 2.86), (-3.65, 2.67), (-4.25, 2.48))]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    k.add(bm, lambda co, nn, f: "#D27A50" if f % 2 else "#B45A38", outward=False)
    k.box((.10, 7.5, .14), (-4.24, 0, 2.42), "#E29468", bevel=0)
    quad(k, [(-2.45, -3.7, 2.95), (-4.2, -3.7, 2.38), (-4.2, 3.7, 2.38), (-2.45, 3.7, 2.95)], "#8A4128")
    for y in (-3.4, -1.15, 1.15, 3.4):
        k.box((.20, .20, 2.25), (-3.95, y, 1.3), BLUE, bevel=.03, drop="-z")
        k.box((.30, .30, .22), (-3.95, y, .32), LIME, bevel=.02)
        k.box((.16, .62, .16), (-3.95, y, 2.30), BLUE_DARK, bevel=.02)
    door(k, "-x", 2.52, 0, 1.05, 1.95, BLUE, .24, frame="#E7A83C", step=False)
    for y in (-2.2, 2.2):
        window(k, "-x", 2.52, y, 1.55, .78, .90, BLUE, frame="#E7A83C")
    border(k, -2.52, 6.5, .46)
    for d in ("+y", "-y"):
        for x in (-1.2, 1.2):
            window(k, d, 3.32, x, 1.6, .75, .85, BLUE, frame="#E7A83C")
    pot(k, -3.9, 2.2, .22, .22)
    pot(k, -3.6, 2.7, .22, .19)
    return done(k, ao_dist=1.0)


def hut():
    """Round mud hut under a deep thatched roof, with white patterns."""
    k = Kit("SM_Village_Hut")
    k.revolve([(2.5, -.3), (2.45, .18), (2.0, .20)], 16, "z", color=mix(OCHRE_DARK, OCHRE, .4))
    k.revolve([(2.0, 0), (1.98, .5), (1.98, .72), (1.94, 2.3)], 16, "z", bands=[OCHRE_DARK, LIME, OCHRE])
    straw = lambda co, nn, f: mix("#A27C40", "#E6C67C", .2 + .4 * smoothstep(2, 5, co.z) + (.25 if f % 2 else 0))
    k.revolve([(1.8, 2.25), (2.85, 1.85), (2.9, 2.02), (2.05, 2.95), (2.12, 3.08), (1.15, 4.05), (1.2, 4.18), (.2, 5.0), (0, 5.1)], 16, "z", color=straw, flat=True)
    k.blob((.26, .26, .22), (0, 0, 5.05), "#8C6A38", 0)
    k.box((.30, 1.0, 1.75), (-1.92, 0, 1.05), "#E7A83C", bevel=.03)
    k.box((.06, .78, 1.6), (-2.07, 0, 1.0), BLUE, bevel=0)
    for i in range(9):
        a = math.pi + (-1.3 + 2.6 * i / 8)
        if abs(a - math.pi) < .35:
            continue
        c, d = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        for z, h in ((1.05, .42), (1.55, -.42)):
            p = c * 2.0
            quad(k, [p - d * .17 + Vector((0, 0, z)), p + d * .17 + Vector((0, 0, z)), p + Vector((0, 0, z + h))][::1 if h < 0 else -1], LIME)
    return done(k, sharp=40, ao_dist=.9)


def pukka():
    """Painted brick house with a flat roof, an outside stair and a water tank."""
    k = Kit("SM_Village_Pukka")
    aqua, aqua_dark, trim = "#7CC6BB", "#5AA89F", "#F7E9CF"
    k.box((6.2, 6.8, 3.4), (0, 0, 1.5), wash(aqua_dark, aqua, 0, 2.6), bevel=.03, drop="-z")
    k.box((6.6, 7.2, .22), (-.1, 0, 3.25), trim, bevel=.03)
    k.box((3.6, 3.9, 2.8), (1.2, 1.4, 4.7), wash("#D97C93", "#F2A4B0", 3.2, 6), bevel=.03, drop="-z")
    k.box((4.0, 4.3, .2), (1.2, 1.4, 6.15), trim, bevel=.03)
    for y in [-3.4 + 1.13 * i for i in range(7)]:
        k.box((.14, .14, .72), (-3.2, y, 3.7), trim, bevel=0, drop="-z")
    k.box((.18, 7.0, .14), (-3.2, 0, 4.1), "#D97C93", bevel=0)
    for x in (-1.6, 0, 1.6):
        k.box((.14, .14, .72), (x, -3.45, 3.7), trim, bevel=0, drop="-z")
    k.box((6.4, .18, .14), (0, -3.45, 4.1), "#D97C93", bevel=0)
    door(k, "-x", 3.12, -.6, 1.15, 2.2, "#9C4B62", .08, frame=trim)
    for y in (-2.5, 1.6):
        window(k, "-x", 3.12, y, 1.75, 1.05, 1.15, "#9C4B62", frame=trim)
        k.box((.62, 1.5, .10), (-3.4, y, 2.58), trim, bevel=.01)
    for y in (.6, 2.3):
        window(k, "-x", .62, y, 4.8, .8, 1.1, BLUE, frame=trim)
    for d in ("+y", "-y"):
        window(k, d, 3.42, 1.2, 1.75, 1.0, 1.1, "#9C4B62", frame=trim)
    for i in range(9):
        k.box((.34, .95, .36 * (i + 1)), (-2.6 + .34 * i, 3.85, .18 * (i + 1) - .1), aqua_dark if i % 2 else aqua, bevel=0, drop="-z +x")
    k.revolve([(.62, 6.25), (.66, 6.5), (.66, 7.2), (.5, 7.42), (.2, 7.5), (0, 7.5)], 10, "z", (1.9, 1.8, 0), "#3B4254")
    return done(k, ao_dist=1.0)


def shop():
    """General store: open front, rows of goods, a striped awning and strings of packets."""
    k = Kit("SM_Village_Shop")
    k.box((4.6, 5.4, .40), (-.3, 0, .02), "#C9C1B2", bevel=.03, drop="-z")
    k.box((3.6, 5.0, 3.3), (.1, 0, 1.65), wash("#D98F3F", "#F2B65C", 0, 3), bevel=.03, drop="-z")
    k.box((3.9, 5.3, .2), (.05, 0, 3.35), LIME, bevel=.03)
    k.box((.04, 4.0, 2.1), (-1.71, 0, 1.45), "#4A3628", bevel=0, drop="+x")
    for z in (1.05, 1.65, 2.2):
        k.box((.14, 3.9, .05), (-1.76, 0, z), WOOD_LIGHT, bevel=0)
        for i in range(9):
            c = (PINK, "#3FA79B", MARIGOLD, BLUE, LIME, LEAF)[(i * 5 + int(z * 7)) % 6]
            k.box((.12, .26, .22 + .10 * ((i * 3) % 3) / 2), (-1.79, -1.68 + .42 * i, z + .18), c, bevel=0, drop="+x -z", lit=i % 4 == 0)
    k.box((.65, 4.2, .85), (-2.05, 0, .62), BLUE, bevel=.03, drop="-z")
    k.box((.75, 4.3, .08), (-2.07, 0, 1.06), WOOD_LIGHT, bevel=.02)
    for i, c in enumerate((TERRACOTTA, "#E9C46A", "#F3E6CC", LEAF)):        # sacks and jars in front
        k.revolve([(.26, .15), (.32, .45), (.26, .62), (0, .70)], 8, "z", (-2.75, -1.65 + .62 * i, 0), bands=["#BFA377", "#D9C298", c])
    for i in range(3):
        k.revolve([(.11, 1.10), (.13, 1.30), (.10, 1.40), (0, 1.42)], 7, "z", (-2.1, .7 + .32 * i, 0), (PINK, MARIGOLD, "#8CCBE0")[i])
    n = 9
    for i in range(n):
        y0, y1 = -2.6 + 5.2 * i / n, -2.6 + 5.2 * (i + 1) / n
        c = "#3FA79B" if i % 2 else LIME
        quad(k, [(-3.25, y0, 2.55), (-1.68, y0, 3.05), (-1.68, y1, 3.05), (-3.25, y1, 2.55)], c)
        quad(k, [(-3.25, y0, 2.34), (-3.25, y0, 2.55), (-3.25, y1, 2.55), (-3.25, y1, 2.34)], c)
        quad(k, [(-3.25, y1, 2.54), (-1.68, y1, 3.04), (-1.68, y0, 3.04), (-3.25, y0, 2.54)], "#8FA89A")
    for y in (-2.45, 2.45):
        k.tube([(-3.15, y, .1), (-3.15, y, 2.5)], .05, 5, WOOD_DARK, caps=False)
    k.box((.10, 4.4, .85), (-1.85, 0, 3.85), BLUE_DARK, bevel=.02)
    k.box((.03, 4.1, .60), (-1.91, 0, 3.85), "#F2C14E", bevel=0)
    for i in range(7):
        k.box((.02, .28, .28), (-1.935, -1.6 + .53 * i, 3.85), (PINK, BLUE_DARK, LEAF)[i % 3], (45, 0, 0), bevel=0, ao=False)
    return done(k, ao_dist=.8)


def stall():
    """Tea stall: a stove with a kettle under a bamboo roof, and a bench."""
    k = Kit("SM_Village_Stall")
    for x, z in ((-1.1, 2.15), (1.1, 2.55)):
        for y in (-1.5, 1.5):
            k.tube([(x, y, -.2), (x, y, z)], .06, 5, BAMBOO_DARK, caps=False)
    m = xf((0, 0, 2.42), (0, -11, 0))
    for i in range(7):
        k.box((.42, 3.7, .10), (-1.3 + .43 * i, 0, 0), mix("#B98F47", "#E6C67C", .3 + .5 * (i % 2)), bevel=0, m=m)
    k.box((.95, 2.7, .95), (.1, 0, .42), lambda co, nn, f: mix(OCHRE_DARK, OCHRE, smoothstep(0, .8, co.z)), bevel=.05, drop="-z")
    k.box((.02, 2.5, .14), (-.39, 0, .68), LIME, bevel=0, drop="+x", ao=False)
    k.revolve([(.22, .90), (.27, 1.05), (.20, 1.22), (.08, 1.30), (0, 1.36)], 9, "z", (0, -.6, 0), "#A9B0B8")
    k.tube([(-.2, -.6, 1.05), (-.42, -.6, 1.22)], [.05, .03], 5, "#A9B0B8")
    k.box((.30, .30, .03), (0, -.6, .91), "#F08A3C", bevel=0, lit=True, ao=False)
    for i in range(6):
        k.revolve([(.045, .90), (.06, 1.02), (0, 1.0)], 6, "z", (-.15 + .16 * (i % 2), .25 + .16 * i, 0), "#D98A5A")
    k.box((.40, 2.2, .08), (-1.75, .1, .45), WOOD_LIGHT, bevel=.015)
    for y in (-.8, 1.0):
        k.box((.32, .08, .5), (-1.75, y, .18), WOOD, bevel=0, drop="-z")
    for i in range(7):
        k.blob(.07, (-1.22, -1.4 + .46 * i, 2.02 - .07 * math.sin(i * 1.05)), MARIGOLD if i % 2 else "#E4577A", 0)
    return done(k)


def tank():
    """The village pond with stone steps and lotus flowers."""
    k = Kit("SM_Village_Tank")
    for i, (hx, hy, z) in enumerate(((3.6, 5.2, .34), (3.1, 4.7, .20), (2.6, 4.2, .06))):
        c, d = "#D8CDB8" if i % 2 == 0 else "#C4B69E", "#A79A84"
        nx, ny = hx - .5, hy - .5
        for a, b, p, q in (((-hx, -hy), (hx, -hy), (nx, -ny), (-nx, -ny)), ((hx, -hy), (hx, hy), (nx, ny), (nx, -ny)), ((hx, hy), (-hx, hy), (-nx, ny), (nx, ny)), ((-hx, hy), (-hx, -hy), (-nx, -ny), (-nx, ny))):
            quad(k, [(*a, z), (*b, z), (*p, z), (*q, z)], c)
            quad(k, [(*q, z), (*p, z), (*p, z - .16), (*q, z - .16)], d)
            if i == 0:
                quad(k, [(*b, z), (*a, z), (*a, z - .8), (*b, z - .8)], d)
    quad(k, [(-2.2, -3.8, -.06), (2.2, -3.8, -.06), (2.2, 3.8, -.06), (-2.2, 3.8, -.06)], "#4E9AA0")
    rnd = random.Random(7)
    for i in range(12):
        x, y, r = rnd.uniform(-1.7, 1.7), rnd.uniform(-3.3, 3.3), rnd.uniform(.22, .38)
        pts = [(x + r * math.cos(t), y + r * math.sin(t), -.035) for t in [.35 + (TAU - .7) * j / 6 for j in range(7)]] + [(x, y, -.035)]
        quad(k, pts, "#5E9A4C" if i % 2 else "#7DB35A")
        if i % 3 == 0:
            k.revolve([(.05, 0), (.17, .14), (.09, .24), (0, .16)], 6, "z", (x + .1, y, -.02), "#F2A4C0")
    for x in (-3.4, 3.4):
        for y in (-5.0, 5.0):
            k.box((.45, .45, .95), (x, y, .55), LIME, bevel=.04, drop="-z")
            k.blob((.20, .20, .22), (x, y, 1.15), TERRACOTTA, 1)
    return done(k, cull=False, ao=.25, sharp=40)


def water_tower():
    """The concrete tank on legs that every village has. Seen from far away."""
    k = Kit("SM_Village_WaterTower")
    for i in range(6):
        a = TAU * i / 6
        c, s = math.cos(a), math.sin(a)
        k.tube([(2.0 * c, 2.0 * s, -.3), (1.75 * c, 1.75 * s, 8.4)], .20, 5, wash("#B9AE9C", "#E3D9C6", 0, 7), caps=False)
    for z in (2.8, 5.6):
        k.tube([(1.9 * math.cos(TAU * i / 6), 1.9 * math.sin(TAU * i / 6), z) for i in range(6)], .12, 4, "#CFC4B0", closed=True, caps=False)
    k.revolve([(0, 8.1), (1.2, 8.15), (2.6, 9.1), (2.7, 9.3), (2.7, 9.9), (2.7, 10.5), (2.7, 11.3), (2.85, 11.35), (2.85, 11.55), (1.4, 12.3), (.3, 12.55), (0, 12.6)], 14, "z",
              bands=["#CFC4B0", "#CFC4B0", LIME, LIME, "#3C7FB5", LIME, LIME, "#D98A5A", "#D98A5A", LIME, LIME])
    k.tube([(0, 0, -.2), (0, 0, 8.2)], .16, 6, "#3C7FB5", caps=False)
    for y in (-.22, .22):
        k.tube([(-2.05, y, 0), (-2.0, y, 8.6), (-2.9, y, 11.2)], .03, 3, "#6E7480", caps=False)
    return done(k, ao_dist=1.0, sharp=50)


# ---- backdrop --------------------------------------------------------------------
def hills():
    """A wide plain with lines of palms, the chimney of a brick kiln, and low blue hills."""
    k = Kit("SM_Village_Hills")
    ridge = lambda a: 16 + 9 * math.sin(a * 2.1 + .6) + 4 * math.sin(a * 6.3 + 1) + 2 * math.sin(a * 13)
    far, near = roll(9, 2.2, 1.4), roll(4.6, 1.3, .3)
    band(k, 238, 46, ridge, "#A9BFC9", "#8CA9BC")
    band(k, 210, 40, far, "#A7BE92", "#C3CD96")
    band(k, 178, 44, near, "#9DB868", "#CBCB7A")
    rnd = random.Random(3)
    for r, h, n, low, high, s in ((210, far, 46, "#7DA081", "#A5BC90", 2.6), (178, near, 40, "#58874C", "#8FB061", 2.4)):
        for i in range(n):                   # round trees in groups
            a = A0 + (A1 - A0) * (i + rnd.random()) / n + .03 * math.sin(i)
            p = on(r, h, a, rnd.uniform(.3, .95))
            w = s * rnd.uniform(.8, 1.4)
            k.blob((w * .7, w * 1.2, w), p + Vector((0, 0, w * .5)), lambda co, nn, f: mix(low, high, smoothstep(-.6, .9, nn.z)), 0, .10, i, rot=(0, 0, math.degrees(a)))
        for i in range(n // 2):              # palms above them
            a = A0 + (A1 - A0) * (i + rnd.random()) / (n // 2)
            p = on(r, h, a, rnd.uniform(.4, .9))
            t = p + Vector((0, 0, rnd.uniform(7, 10)))
            k.tube([p, t], [.28, .22], 3, low, caps=False)
            k.blob((1.5, 1.9, 1.1), t, high, 0, .15, i)
    for deg, r, h in ((-24, 176, near), (19, 176, near)):          # brick kilns
        p = on(r, h, math.radians(deg), .8)
        k.tube([p, p + Vector((0, 0, 17))], [1.7, 1.0], 7, wash("#B06A4A", "#D9936A", 0, 16), caps=False)
        k.tube([p + Vector((0, 0, 14.6)), p + Vector((0, 0, 15.8))], [1.25, 1.18], 7, LIME, caps=False)
    for i in range(12):                      # far houses
        a = -.5 + .085 * i + rnd.uniform(-.03, .03)
        p = on(178, near, a, rnd.uniform(.4, .8))
        k.box((3, rnd.uniform(4, 6), 2.6), p + Vector((0, 0, .8)), LIME if i % 3 else "#8CCBC2", (0, 0, math.degrees(a)), bevel=0, drop="+x -z")
        k.box((3.6, 6.4, 1.7), p + Vector((0, 0, 2.9)), "#C9734C", (0, 0, math.degrees(a)), bevel=0, taper=(1, .15), drop="+x -z")
    return finish_hills(k)


# ---- obstacles -------------------------------------------------------------------
TRAILER, STACK, SIGNS = 38, 41, 42


def obs_trailer():
    """A tractor with a painted trailer full of hay. The trailer faces the player."""
    k = PaletteKit("SM_Village_Obs_Van", TRAILER)
    k.box((2.45, 1.62, .14), (-.92, 0, .72), "dark", bevel=.03)
    for s in (1, -1):
        k.box((2.50, .08, .74), (-.92, s * .92, 1.12), "paint1", bevel=.02)
        for x in (-2.0, -1.2, -.4, .2):
            k.box((.09, .06, .84), (x, s * .97, 1.12), "accent", bevel=.012)
        k.box((2.5, .10, .08), (-.92, s * .93, 1.50), "light", bevel=.015)
    k.box((.09, 1.90, .76), (-2.12, 0, 1.12), "paint1", bevel=.02)
    k.box((.03, 1.62, .50), (-2.175, 0, 1.16), "light", bevel=.01)
    for i in range(5):                       # painted diamonds
        k.box((.02, .20, .20), (-2.20, -.62 + .31 * i, 1.16), ("accent", "paint2")[i % 2], (45, 0, 0), bevel=0)
    k.stripes(1.86, .16, .08, 9, .16, ["amber", "dark"], .02, m=xf((-2.14, 0, .66)))
    for r, at, seed in (((1.12, .92, .58), (-.92, 0, 1.55), 2), ((.62, .70, .46), (-1.5, .10, 1.86), 5), ((.55, .62, .42), (-.45, -.1, 1.88), 7)):
        k.blob(r, at, lambda co, nn, f: ("foam", 1.05 if f % 3 == 0 else .92), 1, .09, seed, flat=True)
    for x in (-1.55, -.3):
        k.tube([(x, -.96, 1.5), (x, -.6, 2.12), (x, 0, 2.30), (x, .6, 2.12), (x, .96, 1.5)], .022, 4, "dark", caps=False)
    for s in (1, -1):
        k.revolve([(.24, 0), (.42, .03), (.45, .20), (.41, .26), (.26, .26), (.20, .20), (0, .20)], 14, "z", (-.95, s * .62, .45), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["accent", "light"])
        k.lamp((-2.17, s * .78, .92), .085, "red", rim="light", n=12)
        # tractor
        k.revolve([(.30, 0), (.56, .03), (.60, .26), (.55, .33), (.36, .33), (.28, .24), (0, .24)], 16, "z", (.95, s * .62, .60), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["accent", "light"])
        k.revolve([(.18, 0), (.31, .02), (.33, .16), (.30, .20), (.18, .20), (.14, .15), (0, .15)], 12, "z", (1.80, s * .50, .33), rot=(-90 * s, 0, 0), bands=["rubber"] * 4 + ["accent", "light"])
        k.fender((.95, .60 if s > 0 else -.94, .60), .63, .34, 25, 165, "paint2", thick=.06, n=8, lip=None)
    k.hull([(1.05, .66, .62, .98, .10), (1.95, .60, .56, .96, .12), (2.08, .54, .48, .95, .12)], "paint2", round_end=.04, seg=2)
    k.box((.5, .62, .4), (.70, 0, .80), "dark", bevel=.03)
    k.box((.42, .46, .10), (.72, 0, 1.12), "dark", bevel=.03)
    k.box((.08, .46, .42), (.52, 0, 1.34), "dark", bevel=.03)
    k.tube([(1.15, 0, 1.25), (.98, 0, 1.58)], .025, 5, "steel")
    k.tube([(.96 + .16 * math.cos(TAU * i / 8), .20 * math.sin(TAU * i / 8), 1.58 + .08 * math.cos(TAU * i / 8)) for i in range(8)], .025, 4, "dark", closed=True, caps=False)
    k.tube([(1.62, .16, 1.2), (1.62, .16, 1.75)], .04, 6, "iron")
    k.box((.7, .10, .10), (.42, 0, .52), "dark", bevel=.02)
    return k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12, sharp=40)


def obs_bamboo():
    """Bundles of bamboo that slid from a cart, across two lanes."""
    k = PaletteKit("SM_Village_Obs_Pipes", STACK)
    rnd = random.Random(3)
    r = .115
    rows = ((.12, 5), (.33, 5), (.54, 4), (.75, 3), (.95, 2))
    n = 0
    for z, count in rows:
        for i in range(count):
            x = (i - (count - 1) / 2) * .245 + rnd.uniform(-.015, .015)
            a, b = -2.17 + rnd.uniform(0, .18), 2.17 - rnd.uniform(0, .18)
            q = r * rnd.uniform(.9, 1.04)
            k.tube([(x, a, z), (x, (a + b) / 2, z), (x, b, z)], q, 7, ("paint1", "paint2", "light")[n % 3])
            for y in (-1.5 + .2 * (n % 4), -.2 + .15 * (n % 3), 1.2 - .2 * (n % 4)):
                k.tube([(x, y - .02, z), (x, y + .02, z)], q * 1.12, 7, "extra", caps=False)
            for s, y in ((-1, a), (1, b)):
                k.revolve([(q * .62, 0), (0, .004)], 7, "y", (x, y + s * .004, z), "dark", rot=(0, 0, 180 if s < 0 else 0))
            n += 1
    for y in (-1.25, 1.25):                 # ropes, wedges and red cloth
        k.tube([(-.66, y, .10), (-.60, y, .55), (-.26, y, 1.08), (.26, y, 1.08), (.60, y, .55), (.66, y, .10)], .04, 5, "light", caps=False)
        for s in (1, -1):
            k.prism([(0, 0), (.16, 0), (.0, .24)], .30, "y", (s * .60, y, 0), "accent", (0, 0, 0 if s > 0 else 180), bevel=.012)
    for y in (-.62, .62):
        k.stripes(.66, .24, .03, 5, .18, ["red", "foam"], .006, m=xf((-.70, y, .40)))
    return fit_length(k.finish(ao=.5, ao_dist=.5, top=.06, grade=.12, sharp=50))


def obs_barrier():
    """Striped bars on clay-filled drums, the way a village closes a road."""
    k = PaletteKit("SM_Village_Obs_Barrier", SIGNS)
    for y in (-.74, .74):
        k.revolve([(.24, 0), (.26, .03), (.25, .30), (.27, .33), (.25, .36), (.25, .62), (.26, .66), (.22, .67), (0, .64)], 14, "z", (.02, y, 0), bands=["accent", "accent", "accent", "dark", "accent", "accent", "dark", "extra"])
        k.tube([(.02, y, .6), (.02, y, 1.10)], .035, 6, "extra")
        k.lamp((-.02, y, 1.20), .10, "amber", rim="dark", n=12)
        k.revolve([(.10, 0), (.12, .02), (.09, .05), (0, .055)], 10, "x", (.02, y, 1.20), "dark")
    for z, h in ((.90, .30), (.50, .24)):
        k.stripes(2.06, h, .08, 7, h * .8, ["paint1", "light"], .025, m=xf((-.27, 0, z)))
    for i in range(4):
        k.box((.012, .13, .13), (-.29, -.54 + .36 * i, 1.10), "paint1" if i % 2 else "accent", (45, 0, 0), bevel=0)
    cone(k, (-.18, .0, 0), .62)
    return k.finish(ao=.45, ao_dist=.35, top=.05, grade=.12, sharp=42)


GROUPS = {
    "village_road": road_group("SM_Village", **ROAD),
    "village_ground": (lambda: [ground_lane(), ground_yard(), ground_paddy()], [1150, 1200, 1500]),
    "village_plants": (lambda: [banyan(), tree(), palmyra(), banana(), flowers(), crop()], [1500, 620, 760, 620, 380, 520]),
    "village_props": (lambda: [pots(), wall(), fence(), lamp(), pump(), well(), cart(), haystack(), bed(), laundry(), sign(), bullock(), buffalo(), goats(), hens()],
                      [1000, 90, 200, 260, 520, 620, 900, 260, 420, 220, 160, 620, 560, 620, 460]),
    "village_landmarks": (lambda: [house(), hut(), pukka(), shop(), stall(), tank(), water_tower(), hills()], [1300, 700, 1400, 1700, 900, 760, 700, 4000]),
    "village_obstacles": (lambda: [obs_trailer(), obs_bamboo(), obs_barrier()], [3000, 1900, 1700]),
}
