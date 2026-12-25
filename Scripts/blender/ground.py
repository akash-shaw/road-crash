"""Ground beside the road: five kinds of 30 m that share one height, road.ground_height, and one border of grass.

A field is a raised patch set into the grass, so the joints between two segments are always meadow.
"""
import math
import random

from kit import *
from road import ground_height

TAU = 2 * math.pi
XS = [2.5 * i for i in range(13)]
YS = [4.4, 5.0, 5.5, 6.1, 6.9, 8.0, 9.6, 12.5, 16.5, 21.5, 27.5, 35, 46, 60]
FIELD = (6, 10)             # strips of YS that a field replaces: 9.6 to 27.5 m from the middle of the road

DEEP, MID, FRESH, DRY = "#6E9A45", "#86B24F", "#A4C565", "#C0B377"


def grass(x, y):
    """Colour of the meadow, the same at x = 0 and x = 30 for every kind of ground."""
    a, s = abs(y), 1 if y > 0 else 2.6
    t = .5 + .30 * math.sin(TAU * x / 30 + a * .42 + s) + .20 * math.sin(2 * TAU * x / 30 - a * .81 + s * 2)
    c = mix(DEEP, MID, smoothstep(.10, .60, t)).lerp(rgb(FRESH), .75 * smoothstep(.58, .95, t))
    c = c.lerp(rgb(FRESH), .30 * smoothstep(.8, 2.2, ground_height(x, y)))
    c = c.lerp(rgb("#5F8C42"), .55 * smoothstep(5.0, 5.8, a) * (1 - smoothstep(6.1, 7.2, a)))     # damp, dark grass in the ditch
    return c.lerp(rgb(DRY), .80 * (1 - smoothstep(4.6, 5.5, a)))


def base(k, hole=None):
    """The grass. hole(i, j, side) leaves out a cell under a field."""
    for sgn in (1, -1):
        bm = bmesh.new()
        rows = [[bm.verts.new((x, sgn * y, ground_height(x, sgn * y))) for y in YS] for x in XS]
        for i in range(12):
            for j in range(len(YS) - 1):
                if hole and hole(i, j, sgn):
                    continue
                q = (rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])
                bm.faces.new(q if sgn > 0 else q[::-1])
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        k.add(bm, lambda co, nn, f: grass(co.x, co.y), outward=False)


def tuft(k, x, y, rnd, blades=3, tall=.42, flower=None):
    z = ground_height(x, y) - .04
    turn = rnd.uniform(0, TAU)
    for b in range(blades):
        a = turn + TAU * b / blades + rnd.uniform(-.4, .4)
        h, lean = tall * rnd.uniform(.7, 1.1), rnd.uniform(.12, .26)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        o = Vector((x, y, z)) + d * .05
        bm = bmesh.new()
        v = [bm.verts.new(q) for q in (o - s * .07, o + d * .08, o + s * .07, o + d * lean + Vector((0, 0, h)))]
        for i, j in ((0, 1), (1, 2), (2, 0)):
            bm.faces.new((v[i], v[j], v[3]))
        k.add(bm, lambda co, nn, f, z=z: mix("#5C8A3C", "#B2CF6C", smoothstep(0, .35, co.z - z)), outward=False)
    if flower:
        for b in range(2):
            a = turn + 1 + 2.6 * b
            o = Vector((x + .20 * math.cos(a), y + .20 * math.sin(a), z + tall * rnd.uniform(.8, 1.05)))
            bm = bmesh.new()
            ring = [bm.verts.new(o + Vector((.085 * math.cos(TAU * i / 5), .085 * math.sin(TAU * i / 5), .02))) for i in range(5)]
            c = bm.verts.new(o + Vector((0, 0, .055)))
            for i in range(5):
                bm.faces.new((ring[i], ring[(i + 1) % 5], c))
            top = o.z + .04
            k.add(bm, lambda co, nn, f, top=top: flower if co.z < top else "#F3C64B", outward=False)


def verge(k, seed, n=9, flowers=("#F6F1E2", "#F0CC5A", "#E6A3B4")):
    rnd = random.Random(seed)
    for sgn in (1, -1):
        for t in range(n):
            x = 1.2 + 27.6 * (t + rnd.random() * .8) / n
            y = rnd.choice((rnd.uniform(5.1, 5.5), rnd.uniform(6.6, 9.0)))
            tuft(k, x, sgn * y, rnd, 3, .40, flowers[t // 3 % len(flowers)] if t % 3 == 1 else None)


def in_field(spans):
    """spans: side -> (first x, last x)."""
    return lambda i, j, s: FIELD[0] <= j < FIELD[1] and spans[s][0] <= XS[i] and XS[i + 1] <= spans[s][1]


def field(k, sgn, x0, x1, rows, color, lift, side_color, cols=5, margin=.45, relief=0.0):
    """Rows of a crop along the road. color(row, x) paints one row; lift is the height of the crop. relief makes every
    second edge between two rows a furrow. The sides go down into the grass."""
    y0, y1 = YS[FIELD[0]] - margin, YS[FIELD[1]] + margin
    ys = [y0 + (y1 - y0) * i / rows for i in range(rows + 1)]
    xs = [x0 - .75 + (x1 - x0 + 1.5) * i / cols for i in range(cols + 1)]
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("tag")
    grid = []
    for i, x in enumerate(xs):
        line = []
        for j, y in enumerate(ys):
            # the short ends of the field are not straight
            xx = x + (.5 * math.sin(j * 1.9 + sgn) * (1 if i == 0 else -1) if i in (0, cols) else 0)
            line.append(bm.verts.new((xx, sgn * y, ground_height(xx, sgn * y) + lift - (relief if j % 2 else 0))))
        grid.append(line)
    for i in range(cols):
        for j in range(rows):
            q = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
            bm.faces.new(q if sgn > 0 else q[::-1])[tag] = j
    grid_co = {(i, j): v.co.copy() for i, line in enumerate(grid) for j, v in enumerate(line)}
    k.add(bm, lambda co, nn, t: color(t, co.x), outward=False)
    # sides
    border = [(0, j) for j in range(rows, -1, -1)] + [(i, 0) for i in range(1, cols + 1)]       # only where the player can see them
    tops = [grid_co[p] for p in border]
    bm = bmesh.new()
    up = [bm.verts.new(p) for p in tops]
    low = [bm.verts.new((p.x + (-.10 if p.x < 15 else .10), p.y, ground_height(p.x, p.y) - .25)) for p in tops]
    for a in range(len(tops) - 1):
        q = (up[a], low[a], low[a + 1], up[a + 1])
        bm.faces.new(q if sgn > 0 else q[::-1])
    k.add(bm, lambda co, nn, f: mix(side_color[0], side_color[1], smoothstep(-.1, max(lift, .1), co.z - ground_height(co.x, co.y))), outward=False)


def ground_normal(co):
    """The grass rolls the light softly. Plants on it are lit from above."""
    z = ground_height(co.x, co.y)
    if co.z > z + .03 or co.z < z - .015:
        return None
    e = .05
    return ((ground_height(co.x - e, co.y) - ground_height(co.x + e, co.y)) / (2 * e),
            (ground_height(co.x, co.y - e) - ground_height(co.x, co.y + e)) / (2 * e), 1)


def finish(k):
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=40, normal_fn=ground_normal)


def meadow():
    k = Kit("SM_Ground_Segment")
    base(k)
    verge(k, 7, 13)
    return finish(k)


def wheat():
    k = Kit("SM_Ground_Wheat")
    spans = {1: (2.5, 27.5), -1: (7.5, 27.5)}
    base(k, in_field(spans))
    gold = ("#D9B255", "#E6C56C", "#CFA548", "#E2BE62")
    for s, (x0, x1) in spans.items():
        field(k, s, x0, x1, 12, lambda t, x: rgb(gold[(t * 3 + (t // 4)) % 4]) * (1 + .05 * math.sin(x * .7 + t)), .55, ("#8F7A38", "#D2A94E"))
    verge(k, 21, 7, ("#D9695A", "#F6F1E2", "#7F9BD8"))
    return finish(k)


def plough():
    k = Kit("SM_Ground_Plough")
    spans = {1: (2.5, 20), -1: (2.5, 27.5)}
    base(k, in_field(spans))
    for s, (x0, x1) in spans.items():
        field(k, s, x0, x1, 14, lambda t, x: mix("#7A5A44", "#A98467", .5 + .5 * (1 if t % 2 else -1) * s) * (1 + .05 * math.sin(x * .5 + t * .8)), .16, ("#6F6A42", "#7C5C45"), relief=.24)
    verge(k, 33, 6)
    return finish(k)


def green():
    k = Kit("SM_Ground_Green")
    spans = {1: (5, 27.5), -1: (2.5, 22.5)}
    base(k, in_field(spans))
    crops = ("#7FA94C", "#98BE5E", "#7FA94C", "#6F9A58", "#8BB077", "#6F9A58")
    for s, (x0, x1) in spans.items():
        def paint(t, x):
            if t % 2 == 0:
                return "#8D6B50"
            return rgb(crops[(t // 2) // 2 % 6]) * (1 + .06 * math.sin(x * 1.1 + t))
        field(k, s, x0, x1, 14, paint, .20, ("#6B7A42", "#7C5C45"), relief=-.10)
    verge(k, 45, 6)
    return finish(k)


def yard():
    """A gravel track from the road to a yard on both sides, for a farm to stand on."""
    k = Kit("SM_Ground_Yard")
    base(k)
    dust, dust_light = "#C2B08C", "#D3C3A2"
    ys = [4.75, 5.4, 6.1, 7.0, 8.4, 10.2, 12.0, 14.0, 17.0, 20.5, 24.0, 26.2]
    half = [2.9, 2.0, 1.75, 1.7, 1.7, 1.9, 3.4, 7.0, 8.8, 9.0, 7.6, 4.6]
    rnd = random.Random(4)
    for s in (1, -1):
        bm = bmesh.new()
        rows = []
        for i, (y, w) in enumerate(zip(ys, half)):
            row = []
            for q in (-1.0, -.62, -.25, .25, .62, 1.0):
                edge = abs(q) == 1
                x = 15 + w * q + (rnd.uniform(-.25, .25) * min(1, w / 4) if edge else 0) + .5 * math.sin(y * .45) * smoothstep(5, 9, y) * (1 - smoothstep(9, 13, y))
                lift = -.05 if edge else .05
                if not edge and 5 < y < 7.5:
                    lift += .20 * smoothstep(4.9, 5.9, y) * (1 - smoothstep(6.0, 7.4, y))      # the track crosses the ditch on a culvert
                row.append(bm.verts.new((x, s * y, ground_height(x, s * y) + lift)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for j in range(5):
                q = (a[j], a[j + 1], b[j + 1], b[j])
                bm.faces.new(q if s > 0 else q[::-1])

        def paint(co, nn, f):
            a = abs(co.y)
            z = co.z - ground_height(co.x, co.y)
            if z < 0:
                return mix(DRY, MID, .35)
            wheel = abs(abs(co.x - 15) - .85) < .55 and a < 12
            return mix(dust, dust_light, .95 if wheel else .25 + .30 * math.sin(co.x * .8 + a))
        k.add(bm, paint, outward=False)
    verge(k, 52, 6)
    return finish(k)


GROUPS = {
    "ground": (lambda: [meadow(), wheat(), plough(), green(), yard()], [1000] * 5),
}
