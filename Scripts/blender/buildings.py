"""Landmarks of the countryside. Fronts face -X, towards the player, and both long sides are finished, so a building can
stand on either side of the road. The back (+X) is plain. Window glass lights up at night (vertex colour alpha 0).
"""
import math
import random

from kit import *
from foliage import SINK, blade

TAU = 2 * math.pi
PANE = "#6D8CA0"
PLASTER, PLASTER_LOW, FRAME = "#EBDDC2", "#CDB894", "#F3EBDA"
TILE, TILE_LIGHT, TILE_DARK = "#B9694B", "#CF8461", "#96523C"
SLATE, SLATE_LIGHT = "#6A7280", "#858D9A"
STONE, STONE_LIGHT = "#A29C8F", "#C3BCAB"
BARN, BARN_LIGHT, BARN_DARK = "#A9503F", "#BC6550", "#8B3F33"


def face(d):
    """Matrix for something on a wall, drawn as if the wall looked at -X. d: "-x", "+y" or "-y"."""
    return xf(rot=(0, 0, {"-x": 0, "-y": 90, "+y": -90, "+x": 180}[d]))


def spot(d, dist, along, z):
    """A place on a wall. along is the real X on the long walls and the real Y on the front."""
    return face(d) @ xf((-dist, -along if d == "-y" else along, z))


def wash(low, high, z0, z1):
    return lambda co, nn, f: mix(low, high, smoothstep(z0, z1, co.z))


def quad(k, pts, color, m=None, **kw):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    k.add(bm, color, m, outward=False, **kw)


def pane(k, x, y, z, w, h, m, color=PANE):
    """Glass, one quad that looks at -X."""
    quad(k, [(x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2), (x, y + w / 2, z - h / 2)], color, m, ao=False, lit=True)


def window(k, d, dist, along, z, w=.80, h=.95, shutters=None, box=False, cross=True, frame=FRAME):
    """A window on the wall that lies dist from the middle. along: position on the wall."""
    m = spot(d, dist, along, z)
    k.box((.10, w + .20, h + .20), (0, 0, 0), frame, bevel=0, drop="+x", m=m)
    pane(k, -.055, 0, 0, w, h, m)
    if cross:
        for size, at in (((w, .05), (0, .08 * h)), ((.05, h), (0, 0))):
            a, b, (y, zz) = size[0] / 2, size[1] / 2, at
            quad(k, [(-.066, y - a, zz - b), (-.066, y - a, zz + b), (-.066, y + a, zz + b), (-.066, y + a, zz - b)], frame, m, ao=False)
    if shutters:
        for s in (1, -1):
            k.box((.06, w * .44, h + .10), (-.03, s * (w * .5 + .10 + w * .23), 0), shutters, bevel=0, drop="+x", m=m)
    if box:
        k.box((.24, w + .16, .20), (-.14, 0, -h / 2 - .14), "#94694A", bevel=0, drop="+x", m=m)
        rnd = random.Random(int(along * 10 + z * 7))
        for i in range(3):
            k.revolve([(.15, -.06), (.10, .10), (0, .16)], 4, "z", (-.16, (i - 1) * w * .36, -h / 2), ("#D58D86", "#8DAE5B", "#EBD0A2")[(i + rnd.randrange(3)) % 3], phase=rnd.random(), m=m, ao=False)


def gable(k, L, W, eave, ridge, wall, roof, over=.40, gap=.35, thick=.20, at=(0, 0), turn=0, front=None, sag=0.0, rows=0):
    """A house body with a pitched roof along X (before turn). wall, roof: colour functions of a point. The roof shows a light
    edge of tiles; rows paints that many courses across it."""
    m = xf((*at, 0), (0, 0, turn))
    w, l = W / 2, L / 2
    pts = [(-w, SINK), (w, SINK), (w, eave), (0, ridge), (-w, eave)]
    k.prism(pts, L, "x", color=wall, m=m, drop="-z")
    slope = (ridge - eave) / w
    ye, ze = w + over, eave - over * slope
    n = max(rows, 1)
    for s in (1, -1):
        bm = bmesh.new()
        cols = [-l - gap, l + gap] if not sag else [-l - gap, 0, l + gap]
        top = [[bm.verts.new((x, s * ye * (1 - j / n), ze + thick + (ridge + thick - ze - thick) * j / n - (sag * math.sin(math.pi * j / n) if n > 1 else 0) - (sag * (abs(x) < .1)) * j / n)) for j in range(n + 1)] for x in cols]
        low = [bm.verts.new((x, s * ye, ze)) for x in cols]
        lowr = [bm.verts.new((x, 0, ridge)) for x in cols]
        tag = bm.faces.layers.int.new("tag")

        def put(vs, t):
            f = bm.faces.new(vs)
            f[tag] = t
            f.normal_update()
            return f
        for a in range(len(cols) - 1):
            for j in range(n):
                f = put((top[a][j], top[a + 1][j], top[a + 1][j + 1], top[a][j + 1]), j)
                if f.normal.z < 0:
                    f.normal_flip()
            f = put((low[a], low[a + 1], top[a + 1][0], top[a][0]), 90)       # eave
            if f.normal.y * s < 0:
                f.normal_flip()
            f = put((low[a], low[a + 1], lowr[a + 1], lowr[a]), 91)           # underside
            if f.normal.z > 0:
                f.normal_flip()
        f = put([low[0]] + top[0] + [lowr[0]], 92)                             # verge towards the player
        if f.normal.x > 0:
            f.normal_flip()
        k.add(bm, roof, m, outward=False)


def tiles(dark, mid, light, z0, z1, edge=None):
    """Roof colour for gable(): alternating courses, lighter to the ridge."""
    def color(co, nn, t):
        if t == 91:
            return rgb(dark) * .7
        if t in (90, 92):
            return edge or light
        c = mix(dark, mid, smoothstep(z0 - .6, z1, co.z))
        return c.lerp(rgb(light), .45) if t % 2 else c
    return color


def chimney(k, at, h, color=STONE, m=None):
    k.box((.55, .55, h), (at[0], at[1], at[2] + h / 2), wash(mix(color, "#6F665C", .4), color, at[2], at[2] + h), bevel=0, drop="-z", m=m)
    k.box((.70, .70, .16), (at[0], at[1], at[2] + h), mix(color, "#FFFFFF", .15), bevel=0, m=m)
    k.revolve([(.16, .08), (.13, .36), (0, .37)], 6, "z", (at[0], at[1], at[2] + h), TILE_DARK, m=m)


def door(k, d, dist, along, w, h, color, base=.1, frame=FRAME, step=True):
    m = spot(d, dist, along, base)
    k.box((.12, w + .26, h + .13), (0, 0, (h + .13) / 2), frame, bevel=0, drop="+x -z", m=m)
    k.box((.06, w, h), (-.07, 0, h / 2), color, bevel=0, drop="+x -z", m=m)
    for z, q in ((h * .70, .32), (h * .28, .34)):
        zz, a, b = z, w * .32, h * q / 2
        quad(k, [(-.104, -a, zz - b), (-.104, -a, zz + b), (-.104, a, zz + b), (-.104, a, zz - b)], mix(color, "#FFFFFF", .16), m, ao=False)
    k.box((.05, .05, .12), (-.12, w * .38, h * .48), "#D9B25E", bevel=0, drop="+x", m=m)
    if step:
        k.box((.70, w + .5, base + .25), (-.35, 0, -(base + .25) / 2 + .02), STONE_LIGHT, bevel=0, drop="+x -z", m=m)


def done(k, **kw):
    kw = {"ground": False, "ao": .45, "ao_dist": .9, "top": .04, "grade": .05, "sharp": 38, **kw}
    return k.finish(**kw)


# ---- the farm ------------------------------------------------------------------
def barn():
    """8 m long, 6 m wide, 6.6 m high, with a gambrel roof, big doors and a hay loft."""
    k = Kit("SM_Env_Barn")
    trim, L, x0 = FRAME, 7.2, -3.6
    boards = lambda co, nn, f: mix(BARN_DARK, BARN_LIGHT, smoothstep(.2, 4.6, co.z))
    out = [(-2.9, SINK), (2.9, SINK), (2.9, 3.0), (1.95, 4.85), (0, 5.75), (-1.95, 4.85), (-2.9, 3.0)]
    k.prism(out, L, "x", color=boards, drop="-z")
    k.box((L + .14, 5.94, .55), (0, 0, .12), wash("#8B857A", STONE_LIGHT, 0, .4), bevel=0, drop="-z +x")
    # roof: a thick folded sheet with courses of shingles
    fold = [(3.32, 2.62), (2.66, 3.92), (2.02, 5.02), (1.05, 5.50), (0, 5.96)]
    for s in (1, -1):
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        a = [bm.verts.new((-L / 2 - .45, s * y, z + .18)) for y, z in fold]
        b = [bm.verts.new((L / 2 + .30, s * y, z + .18)) for y, z in fold]
        al = [bm.verts.new((-L / 2 - .45, s * (y - .10), z - .06)) for y, z in fold]
        bl = [bm.verts.new((L / 2 + .30, s * (y - .10), z - .06)) for y, z in fold]
        for j in range(4):
            for vs, t in (((a[j], b[j], b[j + 1], a[j + 1]), j), ((al[j], al[j + 1], bl[j + 1], bl[j]), 91), ((a[j], a[j + 1], al[j + 1], al[j]), 92)):
                f = bm.faces.new(vs if s < 0 else vs[::-1])
                f[tag] = t
        f = bm.faces.new((a[0], al[0], bl[0], b[0]) if s < 0 else (b[0], bl[0], al[0], a[0]))
        f[tag] = 90
        k.add(bm, lambda co, nn, t: "#4A434A" if t == 91 else trim if t in (90, 92) else mix("#6B6068", "#978A8E", smoothstep(2.6, 6, co.z)) * (1.05 if t % 2 else .97), outward=False)
    for y in (-2.86, 2.86):                                     # white corner boards and frieze
        k.box((.14, .22, 2.75), (x0, y, 1.62), trim, bevel=0, drop="+x -z")
        k.box((.22, .12, 2.75), (x0 + .08, y * 1.018, 1.62), trim, bevel=0, drop="-z")
    k.box((.12, 5.7, .20), (x0 - .02, 0, 3.06), trim, bevel=0, drop="+x")
    # big double door with crossed boards
    k.box((.12, 3.0, 2.72), (x0 - .01, 0, 1.40), trim, bevel=0, drop="+x -z")
    for s in (1, -1):
        k.box((.08, 1.28, 2.46), (x0 - .06, s * .69, 1.33), BARN, bevel=0, drop="+x -z")
        for z in (.22, 2.44):
            k.box((.05, 1.28, .17), (x0 - .12, s * .69, z), trim, bevel=0, drop="+x")
        for a in (1, -1):
            k.box((.04, .15, 2.42), (x0 - .115 - .008 * a, s * .69, 1.33), trim, rot=(a * 25, 0, 0), bevel=0, drop="+x +z -z")
    # loft
    window(k, "-x", -x0 + .02, 0, 4.12, .86, .92, frame=trim)
    k.box((.95, .16, .16), (x0 - .45, 0, 5.22), "#7A5E48", bevel=0, drop="+x")          # hoist beam
    k.tube([(x0 - .78, 0, 5.18), (x0 - .78, 0, 4.86)], .025, 3, "#55504C", caps=False)
    k.box((.12, .12, .16), (x0 - .78, 0, 4.80), "#6B665F", bevel=0)
    for d in ("+y", "-y"):
        for x in (-2.0, 0, 2.0):
            window(k, d, 2.90, x, 1.75, .74, .80, frame=trim, cross=x != 0)
    # vent on the ridge with a weather vane
    k.box((.95, .85, .62), (.3, 0, 6.32), trim, bevel=0, drop="-z")
    for m in ("-x", "+y", "-y"):
        f = xf((.3, 0, 0)) @ face(m)
        r = .48 if m == "-x" else .43
        quad(k, [(-r, -.24, 6.18), (-r, -.24, 6.50), (-r, .24, 6.50), (-r, .24, 6.18)], "#5E5257", f, ao=False)
    k.revolve([(.80, 6.62), (.70, 6.68), (0, 7.12)], 4, "z", (.3, 0, 0), "#83757B", phase=.5)
    k.tube([(.3, 0, 7.05), (.3, 0, 7.62)], .025, 3, "#4C5058", caps=False)
    k.prism([(-.30, -.03), (.12, -.03), (.12, -.11), (.34, .02), (.12, .13), (.12, .05), (-.30, .05), (-.38, .02)], .04, "y", (.3, 0, 7.5), "#4C5058")
    return done(k, ao_dist=1.1)


def farmhouse():
    """Two wings under tiled roofs, a porch and a chimney. 8.5 m long, 8 m wide, 6.9 m high."""
    k = Kit("SM_Env_Farmhouse")
    wall = wash(PLASTER_LOW, PLASTER, -.1, 2.2)
    roof = tiles(TILE_DARK, TILE, TILE_LIGHT, 3, 6.4)
    # main house, its gable towards the player; a lower wing lies across behind it
    gable(k, 7.2, 5.0, 3.7, 6.1, wall, roof, at=(.4, 1.2), rows=5, thick=.18)
    gable(k, 4.6, 3.8, 2.7, 4.5, wall, tiles(TILE_DARK, TILE, TILE_LIGHT, 2, 4.8), at=(1.5, -2.2), turn=90, rows=4, thick=.18, over=.32)
    k.box((7.36, 5.16, .62), (.4, 1.2, .13), wash("#8B857A", STONE_LIGHT, 0, .4), bevel=0, drop="-z +x")
    shutter = "#7F9F92"
    x0, my = 3.2, 1.2
    for y in (-1.15, 1.15):
        window(k, "-x", x0, my + y, 2.95, .72, .95, shutter, box=y > 0)
    window(k, "-x", x0, my, 4.75, .55, .60, cross=False)
    window(k, "-x", x0, my + 1.3, 1.35, .85, .95, shutter, box=True)
    # porch
    door(k, "-x", x0, my - 1.05, .95, 2.0, "#587C73", .28)
    for s in (1, -1):
        quad(k, [(-x0 - 1.25, my - 1.05 + s * 1.02, 2.50), (-x0, my - 1.05 + s * 1.02, 2.50), (-x0, my - 1.05, 3.06), (-x0 - 1.25, my - 1.05, 3.06)][:: s], lambda co, nn, f: mix(TILE, TILE_LIGHT, smoothstep(2.5, 3.0, co.z)))
        k.box((.12, .12, 2.3), (-x0 - 1.10, my - 1.05 + s * .85, 1.32), FRAME, bevel=0, drop="-z +z")
    quad(k, [(-x0 - 1.25, my - 2.07, 2.46), (-x0 - 1.25, my - 1.05, 3.02), (-x0 - 1.25, my - .03, 2.46)], FRAME)
    k.box((1.3, 2.05, .40), (-x0 - .60, my - 1.05, .06), wash("#8B857A", STONE_LIGHT, -.1, .3), bevel=0, drop="+x -z")
    # sides
    for x in (-1.8, .6, 2.9):
        window(k, "+y", 3.7, x, 1.55, .80, 1.0, shutter, box=x == .6)
    for x in (-1.6, ):
        window(k, "-y", 1.3, x, 1.55, .72, 1.0)
    window(k, "-x", .4, -2.9, 1.45, .80, .95, shutter)
    window(k, "-y", 4.5, 1.5, 1.45, .90, 1.0, shutter, box=True)
    window(k, "-y", 4.5, 1.5, 3.15, .50, .50, cross=False)
    chimney(k, (1.9, 2.0, 5.0), 1.7)
    return done(k)


def cottage():
    """Small stone cottage under a thick thatched roof with a round-headed door. 5.4 m long, 4.2 m high."""
    k = Kit("SM_Env_Cottage")
    wall = wash("#B9AD97", "#E3D6BC", -.1, 1.6)
    straw = ("#9A7B48", "#BC9A5D", "#D6B878")

    def thatch(co, nn, t):
        if t == 91:
            return "#6E5836"
        if t in (90, 92):
            return "#B08E54"
        return mix(straw[0], straw[2], smoothstep(1.4, 4.2, co.z)) * (1.05 if t % 2 else .98)
    gable(k, 4.4, 3.8, 2.05, 3.75, wall, thatch, over=.55, gap=.42, thick=.42, sag=.10, rows=4)
    k.box((4.55, 3.95, .55), (0, 0, .10), wash("#8B857A", STONE_LIGHT, 0, .4), bevel=0, drop="-z +x")
    k.tube([(-2.72, 0, 4.12), (0, 0, 4.03), (2.70, 0, 4.12)], .17, 5, "#8C6D3E")               # ridge roll
    door(k, "-x", 2.2, -.80, .85, 1.75, "#7D9B8B", .16)
    window(k, "-x", 2.2, .85, 1.25, .75, .75, "#7D9B8B", box=True)
    window(k, "-x", 2.2, 0, 2.75, .42, .42, cross=False)
    for d in ("+y", "-y"):
        for x in (-1.05, 1.05):
            window(k, d, 1.9, x, 1.25, .68, .72, "#7D9B8B" if x < 0 else None, box=x > 0)
    chimney(k, (1.25, .55, 3.2), 1.45)
    return done(k)


def silo():
    """Grain silo of 9 m with a ribbed wall and a domed cap."""
    k = Kit("SM_Env_Silo")
    n = 10
    tone = lambda co, nn, t: (wash("#8B857A", STONE_LIGHT, 0, .4)(co, nn, t) if co.z < .43 else mix("#A9B1AC", "#D8DAD0", smoothstep(.4, 6.5, co.z)) * (.86 if math.hypot(co.x, co.y) > 1.45 else 1))
    prof = [(1.62, SINK), (1.62, .35), (1.44, .42), (1.44, 6.7)]
    k.revolve(prof, n, "z", color=tone)
    for z in (2.5, 4.7):               # hoops
        k.revolve([(1.44, z - .09), (1.51, z), (1.44, z + .09)], n, "z", color="#A3AAA4")
    k.revolve([(1.44, 6.62), (1.62, 6.66), (1.62, 6.82), (1.24, 7.62), (.24, 8.30), (.18, 8.58), (0, 8.62)], n, "z",
              bands=["#566A5C", "#61776A", "#6F8978", "#86A08B", "#566A5C", "#86A08B"])
    # ladder and hatch on the side of the player
    for s in (1, -1):
        k.box((.05, .06, 6.2), (-1.60, s * .22 + .55, 3.6), "#7D838A", bevel=0, drop="+z -z +x")
    for i in range(7):
        k.box((.04, .40, .06), (-1.62, .55, .95 + .85 * i), "#7D838A", bevel=0, drop="+x +y -y -z")
    k.box((.12, .80, 1.05), (-1.46, -.45, 1.10), "#61776A", bevel=0, drop="+x")
    return done(k, sharp=45)


# ---- the village ---------------------------------------------------------------
WINDMILL_HUB = (-1.42, 0, 6.55)


def windmill():
    """Tower mill without its blades: they are SM_Env_Windmill_Blades, with their hub at WINDMILL_HUB."""
    k = Kit("SM_Env_Windmill")
    n = 12
    k.revolve([(1.95, SINK), (1.95, .55), (1.72, .68)], n, "z", color=wash("#8B857A", STONE_LIGHT, 0, .5))
    k.revolve([(1.70, .60), (1.50, 2.4), (1.18, 5.55)], n, "z", color=lambda co, nn, f: mix(PLASTER_LOW, "#EFE4CC", smoothstep(.4, 2.6, co.z)))
    # a gallery round the waist
    k.revolve([(1.42, 2.62), (1.98, 2.84), (1.44, 2.92)], n, "z", bands=["#A98A6A", "#C0A27F"])
    for i in range(7):
        a = TAU * i / 7 + TAU / 14
        k.box((.07, .07, .62), (1.90 * math.cos(a), 1.90 * math.sin(a), 3.24), FRAME, bevel=0, drop="-z")
    k.revolve([(1.84, 3.54), (1.97, 3.48), (1.97, 3.62)], n, "z", color=FRAME, closed=True)
    k.revolve([(1.18, 5.46), (1.42, 5.56), (1.26, 6.35), (.72, 7.08), (0, 7.42)], n, "z", bands=[TILE_DARK, TILE, TILE, TILE_LIGHT])
    k.revolve([(.10, 7.34), (.12, 7.50), (0, 7.62)], 6, "z", color="#D9B25E")
    door(k, "-x", 1.62, 0, .85, 1.65, "#587C73", .55)
    k.box((.55, 1.25, .30), (-2.10, 0, .10), STONE_LIGHT, bevel=0, drop="-z +x")
    for d in ("-x", "+y", "-y"):
        window(k, d, 1.26, 0, 4.45, .50, .68, cross=False)
    k.revolve([(.24, 0), (.18, .50)], 8, "x", (-1.45, 0, 6.55), "#5B5148")
    return done(k)


def blades():
    """Four sails in the YZ plane, turning round X. Pivot at the hub. Radius 4.2 m."""
    k = Kit("SM_Env_Windmill_Blades")
    k.revolve([(.34, .10), (.34, -.14), (.18, -.32), (0, -.38)][::-1], 8, "x", color="#C98A4A")
    for i in range(4):
        m = xf((0, 0, 0), (45 + 90 * i, 0, 0))
        k.box((.13, .15, 4.0), (0, 0, 2.15), "#7A5E48", bevel=0, m=m, drop="-z")
        k.box((.03, .82, 2.95), (.0, .48, 2.60), lambda co, nn, f: mix("#D8C9AB", "#F1E7D2", smoothstep(-1.4, 1.2, co.z)), bevel=0, m=m)
        for z in (1.16, 2.60, 4.02):
            k.box((.07, .92, .09), (-.01, .46, z), "#A98A6A", bevel=0, m=m, drop="-y")
    return done(k, ao=.25, ao_dist=.4, grade=0, top=0)


def church():
    """Village church: a 14 m tower with a slate spire in front of a small nave."""
    k = Kit("SM_Env_Church")
    wall = wash("#CFC1A6", "#EFE6D2", -.1, 3.5)
    gable(k, 7.6, 5.2, 3.6, 6.3, wall, tiles("#565E6C", SLATE, SLATE_LIGHT, 3.2, 6.5, "#A9AEB4"), at=(2.0, 0), rows=5, thick=.18)
    k.box((7.76, 5.36, .60), (2.0, 0, .12), wash("#8B857A", STONE_LIGHT, 0, .4), bevel=0, drop="-z +x -x")
    x = -3.2
    k.box((3.0, 3.0, 8.4), (x, 0, 4.02), wash("#CFC1A6", "#F3EBD8", -3.5, 0), bevel=0, drop="-z")
    k.box((3.2, 3.2, .85), (x, 0, .18), wash("#8B857A", STONE_LIGHT, -.3, .3), bevel=0, drop="-z +x")
    for z, w in ((4.15, 3.16), (8.20, 3.34)):
        k.box((w, w, .22), (x, 0, z), "#D5C6A8", bevel=0)
    k.revolve([(2.46, 8.30), (2.40, 8.42), (1.30, 10.0), (.60, 12.1), (0, 13.6)], 4, "z", (x, 0, 0), lambda co, nn, f: mix("#565E6C", SLATE_LIGHT, smoothstep(8, 13, co.z)), phase=.5)
    k.box((.09, .09, 1.05), (x, 0, 13.85), "#D9B25E", bevel=0, drop="-z")
    k.box((.09, .56, .09), (x, 0, 14.05), "#D9B25E", bevel=0)

    def arch(d, dist, along, z, w, h, sill=True, lit=True, color=PANE, m0=None):
        """Window with a round head."""
        m = (m0 or xf()) @ spot(d, dist, along, z)
        shape = lambda a, b, q: [(-a, -b), (a, -b)] + [(a * math.cos(math.radians(t)), b - a + a * math.sin(math.radians(t)) * q) for t in (0, 45, 90, 135, 180)]
        k.prism(shape(w / 2 + .11, h / 2 + .11, 1), .10, "x", color=FRAME, drop="+x", m=m)
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((-.056, y, zz)) for y, zz in shape(w / 2, h / 2, 1)])
        f.normal_update()
        if f.normal.x > 0:
            f.normal_flip()
        k.add(bm, color, m, outward=False, ao=False, lit=lit)
    here = xf((x, 0, 0))
    for d in ("-x", "+y", "-y"):
        arch(d, 1.5, 0, 6.75, .95, 1.75, lit=False, color="#5E5F68", m0=here)
        for z in (6.3, 6.65, 7.0):                                  # louvres of the bell chamber
            k.box((.03, .90, .10), (-.07, 0, z), "#8A8478", bevel=0, drop="+x +y -y", m=here @ face(d) @ xf((-1.5, 0, 0)))
        k.revolve([(.52, 0), (.52, .10)], 10, "x", color="#D9B25E", m=here @ face(d) @ xf((-1.5, 0, 5.05)) @ xf(rot=(0, 0, 180)))
        k.revolve([(.44, .11), (0, .11)], 10, "x", color="#F3ECDC", m=here @ face(d) @ xf((-1.5, 0, 5.05)) @ xf(rot=(0, 0, 180)), lit=True, ao=False)
        for turn, h in ((0, .36), (100, .26)):
            k.box((.01, .06, h), (0, 0, h / 2), "#4C5058", bevel=0, drop="+x +y -y +z -z", m=here @ face(d) @ xf((-1.62, 0, 5.05), (turn, 0, 0)), ao=False)
    arch("-x", 1.5, 0, 1.45, 1.15, 2.1, lit=False, color="#7A5742", m0=here)
    k.box((.8, 1.9, .30), (x - 1.85, 0, .06), STONE_LIGHT, bevel=0, drop="+x -z")
    for d in ("+y", "-y"):
        for xx in (.2, 2.4, 4.6):
            arch(d, 2.6, xx, 1.95, .75, 1.75, m0=xf())
    return done(k, ao_dist=1.2)


def water_tower():
    """Water tower on four legs, 10 m. A second landmark for the skyline."""
    k = Kit("SM_Env_WaterTower")
    wood = "#8A6D54"
    feet = [(a * 1.75, b * 1.75) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i, (x, y) in enumerate(feet):
        k.tube([(x, y, SINK), (x * .72, y * .72, 5.7)], [.15, .12], 5, wash("#6B5442", wood, 0, 4), caps=False)
        x2, y2 = feet[(i + 1) % 4]
        for z0, z1 in ((.6, 3.0), (3.1, 5.4)):
            f0, f1 = 1 - .28 * z0 / 5.7, 1 - .28 * z1 / 5.7
            k.tube([(x * f0, y * f0, z0), (x2 * f1, y2 * f1, z1)], .05, 3, "#A98A6A", caps=False)
    k.revolve([(0, 5.58), (1.95, 5.60), (1.95, 5.80), (1.62, 5.82)], 12, "z", bands=["#5F4C3D", "#A98A6A", "#B99B78"])
    k.revolve([(1.62, 5.78), (1.70, 6.60), (1.72, 6.62), (1.72, 6.78), (1.70, 6.80), (1.66, 8.45)], 14, "z",
              bands=["#8FA9A0", "#6E847E", "#6E847E", "#6E847E", "#A3BAB0"])
    k.revolve([(1.92, 8.36), (1.90, 8.48), (1.05, 9.18), (0, 9.62)], 14, "z", bands=[TILE_DARK, TILE, TILE_LIGHT])
    k.revolve([(.09, 9.55), (.12, 9.72), (0, 9.85)], 6, "z", color="#D9B25E")
    k.tube([(0, 0, SINK), (0, 0, 5.62)], .14, 6, "#7D838A", caps=False)
    drop = drop_outline(.36, 12)
    k.prism(drop, .05, "x", (-1.73, 0, 7.45), "#E4EEE8", drop="+x")
    return done(k, sharp=45)
