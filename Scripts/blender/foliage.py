"""Trees, bushes, crops and other plants of the countryside. Pivots at the ground centre.

A crown is several lobes whose normals are bent to one common ball: it shades as one soft shape while its outline stays
lumpy. Trunks and stems start a little below the ground, because the terrain under them is never quite flat.
"""
import math
import random

from kit import *

TAU = 2 * math.pi
SINK = -.18
BARK, BARK_DARK = "#8C6448", "#6B4A36"

# dark below, body colour, light on top
LEAVES = {
    "oak": ("#4C7338", "#74A044", "#A9C763"),
    "round": ("#507C3C", "#80AE4A", "#BAD36C"),
    "tall": ("#3F6B3E", "#5F944A", "#93BC5C"),
    "birch": ("#6A8C3E", "#9ABA55", "#D0DB7C"),
    "pine": ("#2F5A46", "#467B55", "#76A56A"),
    "apple": ("#4F7F42", "#7DAC50", "#B4D070"),
    "bush": ("#4A7639", "#78A649", "#AFCB66"),
    "hedge": ("#426B38", "#648F42", "#94B658"),
}


def three(c, t):
    return mix(c[0], c[1], t * 2) if t < .5 else mix(c[1], c[2], t * 2 - 1)


def crown(k, lobes, leaves, weight=.45, noise=.05, seed=0, squash=1.0, marks=0, mark=.30):
    """lobes: (radius or radii, centre, subdivision). Light comes from above, on the whole crown and on every lobe."""
    c = LEAVES[leaves] if isinstance(leaves, str) else leaves
    size = [(r, r, r) if isinstance(r, (int, float)) else r for r, _, _ in lobes]
    z0 = min(p[2] - r[2] for r, (_, p, _) in zip(size, lobes))
    z1 = max(p[2] + r[2] for r, (_, p, _) in zip(size, lobes))
    tot = sum(r[0] ** 3 for r in size)
    mid = sum((Vector(p) * r[0] ** 3 for r, (_, p, _) in zip(size, lobes)), Vector()) / tot
    rnd = random.Random(seed)
    for i, (r, (_, p, sub)) in enumerate(zip(size, lobes)):
        tint = rnd.uniform(-.06, .06)
        lobe = random.Random(seed * 31 + i)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=1)
        turn = Euler((lobe.uniform(0, 6), lobe.uniform(0, 6), lobe.uniform(0, 6))).to_matrix()
        for v in bm.verts:
            q = turn @ v.co * (1 + lobe.uniform(-noise, noise))
            v.co = Vector(p) + Vector((q.x * r[0], q.y * r[1], q.z * r[2]))

        def color(co, nn, f, p=p, r=r, tint=tint):
            own = (co.z - p[2]) / r[2]
            all_ = (co.z - z0) / (z1 - z0)
            return three(c, max(0, min(1, .16 + .42 * all_ + .30 * own + tint)))
        k.add(bm, color, outward=False, soft=(mid - Vector((0, 0, (z1 - z0) * .10)), weight, squash))


    # Leaf clusters painted on as small kites, light on the upper half and dark below, on the sides the player sees.
    done_, tries = 0, 0
    while done_ < marks and tries < 400:
        tries += 1
        i = rnd.choices(range(len(size)), [q[0] ** 2 for q in size])[0]
        r, p = size[i], Vector(lobes[i][1])
        d = Vector((rnd.uniform(-1, .35), rnd.uniform(-1, 1), rnd.uniform(-.45, .9))).normalized()
        at = p + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * 1.015
        if any(j != i and (Vector(((at.x - q[1][0]) / t[0], (at.y - q[1][1]) / t[1], (at.z - q[1][2]) / t[2])).length) < 1.04
               for j, (t, q) in enumerate(zip(size, lobes))):
            continue
        n = Vector((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
        side = n.cross(Vector((0, 0, 1)))
        if side.length < .2:
            continue
        side.normalize()
        down = side.cross(n) * (1 if side.cross(n).z < 0 else -1)
        side = down.cross(n) * -1
        q = mark * rnd.uniform(.75, 1.25)
        up = d.z > rnd.uniform(-.1, .25)
        own = max(0, min(1, .16 + .42 * (at.z - z0) / (z1 - z0) + .30 * d.z + (.20 if up else -.20)))
        bm = bmesh.new()
        v = [bm.verts.new(at + side * a + down * b + n * c) for a, b, c in ((-.42 * q, 0, .0), (0, .62 * q, .05), (.42 * q, 0, .0), (0, -.42 * q, .03))]
        f = bm.faces.new(v)
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
        k.add(bm, three(c, own), outward=False, ao=False, soft=(mid, .85))
        done_ += 1


def trunk(k, path, radii, n=6, dark=BARK_DARK, light=BARK, caps=False, **kw):
    z0, z1 = path[0][2], path[-1][2]
    k.tube(path, radii, n, lambda co, nn, f: mix(dark, light, smoothstep(z0, z0 + (z1 - z0) * .6, co.z)), caps=caps, **kw)


def done(k, ao=.42, dist=.8, sharp=180, **kw):
    kw = {"top": .06, "grade": .05, **kw}
    return k.finish(ground=False, ao=ao, ao_dist=dist, sharp=sharp, **kw)


# ---- trees -----------------------------------------------------------------
def tree_oak():
    """Broad and old: a short thick trunk that forks under a wide crown. 6 m."""
    k = Kit("SM_Env_Tree_Oak")
    trunk(k, [(0, 0, SINK), (.02, 0, .30), (0, .03, 1.1), (.05, 0, 2.3)], [.52, .34, .27, .24], 7)
    trunk(k, [(0, .05, 1.35), (.15, .75, 2.1), (.2, 1.35, 2.8)], [.17, .13, .09], 5)
    trunk(k, [(0, -.05, 1.5), (-.2, -.75, 2.2), (-.2, -1.3, 2.9)], [.16, .12, .09], 5)
    crown(k, [((1.75, 1.75, 1.40), (.1, 0, 4.40), 1), ((1.15, 1.20, .92), (-.15, 1.75, 3.45), 1), ((1.15, 1.15, .90), (-.10, -1.80, 3.55), 1), ((1.05, 1.05, .85), (-1.25, .15, 3.35), 1),
              ((1.05, 1.05, .80), (1.35, .30, 3.35), 1), ((.95, .95, .75), (-.55, 1.05, 4.80), 0), ((.90, .90, .72), (-.50, -1.05, 4.90), 0)], "oak", seed=2, marks=28, mark=0.42)
    return done(k)


def tree_round():
    """The common tree. Its crown leans a little and is made of unlike lobes. 4 m."""
    k = Kit("SM_Env_Tree_Round")
    trunk(k, [(0, 0, SINK), (.02, .02, .25), (.06, 0, 1.0), (.02, .05, 1.9)], [.30, .17, .13, .11], 6)
    trunk(k, [(.05, 0, 1.0), (.0, .45, 1.65)], [.08, .05], 4)
    crown(k, [((1.12, 1.18, 1.0), (.05, -.10, 2.95), 1), ((.80, .85, .68), (-.20, .85, 2.25), 1), ((.72, .78, .62), (-.25, -.90, 2.15), 1), ((.75, .75, .60), (.70, .10, 2.10), 0),
              ((.60, .60, .50), (-.80, .05, 2.45), 0)], "round", seed=5, marks=20, mark=0.36)
    return done(k)


def tree_tall():
    """Poplar: a slim flame of stacked lobes. 8 m."""
    k = Kit("SM_Env_Tree_Tall")
    trunk(k, [(0, 0, SINK), (0, 0, .4), (0, 0, 1.5)], [.32, .18, .14], 6)
    crown(k, [((.86, .90, 1.35), (0, .05, 2.05), 1), ((.92, .88, 1.55), (.06, -.10, 3.75), 1), ((.74, .78, 1.45), (-.05, .10, 5.45), 1), ((.46, .48, 1.15), (.02, .02, 6.95), 1)], "tall", weight=.35, noise=.07, seed=8, squash=.25, marks=20, mark=0.36)
    return done(k, dist=.6)


def tree_birch():
    """Slim, with light bark and small airy leaf clouds. 5.5 m."""
    k = Kit("SM_Env_Tree_Birch")
    path = [(0, 0, SINK), (.03, 0, .75), (.10, .05, 1.5), (.14, .06, 2.3), (.10, .10, 3.2), (.0, .12, 4.2)]
    bark = lambda co, nn, f: "#EFE8DA"
    k.tube(path, [.20, .135, .12, .105, .08, .05], 6, bark, caps=False)
    rnd = random.Random(3)
    for i, z in enumerate((.42, .95, 1.35, 1.85)):      # dark bark marks on the side the player sees
        x = .015 + .06 * z
        y = rnd.uniform(-.05, .05) + .02 * z
        k.box((.05, .13, .06), (x - .115 + .01 * z, y, z), "#5A544F", rot=(rnd.uniform(-14, 14), 0, 0), bevel=0, drop="+x", ao=False)
    k.tube([(.12, .05, 2.0), (.05, .60, 2.8)], [.05, .03], 4, "#DDD5C6", caps=False)
    k.tube([(.12, .05, 2.3), (.05, -.55, 3.0)], [.05, .03], 4, "#DDD5C6", caps=False)
    crown(k, [((.80, .85, .85), (.02, .15, 4.55), 1), ((.62, .70, .62), (-.05, .85, 3.35), 1), ((.62, .66, .60), (0, -.78, 3.55), 1), ((.52, .52, .50), (.55, .05, 3.15), 0), ((.48, .48, .42), (-.42, -.15, 2.85), 0)], "birch", seed=11, marks=12, mark=0.28)
    return done(k)


def tree_pine():
    """Fir: four skirts with a jagged hem, each darker inside. 6.5 m."""
    k = Kit("SM_Env_Tree_Pine")
    trunk(k, [(0, 0, SINK), (0, 0, .3), (0, 0, 1.2)], [.30, .19, .15], 6)
    c = LEAVES["pine"]
    tiers = ((.75, 2.45, 1.70, 16), (1.70, 3.45, 1.44, 14), (2.70, 4.45, 1.16, 14), (3.70, 5.45, .88, 12), (4.70, 6.60, .60, 10))
    for t, (z0, z1, r, n) in enumerate(tiers):
        bm = bmesh.new()
        tip = bm.verts.new((0, 0, z1))
        mid, hem, inn = [], [], []
        for i in range(n):
            a = TAU * (i + .37 * t) / n
            q = 1.12 if i % 2 else .86
            drop = -.17 if i % 2 else .07
            hem.append(bm.verts.new((r * q * math.cos(a), r * q * math.sin(a), z0 + drop)))
            mid.append(bm.verts.new((r * .50 * math.cos(a), r * .50 * math.sin(a), z0 + (z1 - z0) * .42)))
            inn.append(bm.verts.new((r * .42 * math.cos(a), r * .42 * math.sin(a), z0 + .22)))
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((hem[i], hem[j], mid[j], mid[i]))
            bm.faces.new((mid[i], mid[j], tip))
            if t == 0:
                bm.faces.new((hem[j], hem[i], inn[i], inn[j]))
        k.add(bm, lambda co, nn, f, z0=z0, z1=z1, r=r: "#28493C" if nn.z < -.2 else three(c, .10 + .10 * t + .52 * smoothstep(.25, 1.05, math.hypot(co.x, co.y) / r) * (1 if nn.z > 0 else 0) + (.18 if co.z > z1 - .1 else 0)), outward=False)
    return done(k, ao=.45, dist=.7, sharp=60)


def tree_apple():
    """Small orchard tree with fruit. 3.2 m."""
    k = Kit("SM_Env_Tree_Apple")
    trunk(k, [(0, 0, SINK), (.02, 0, .25), (.06, .03, .95), (0, 0, 1.5)], [.24, .13, .11, .09], 6)
    lobes = [((1.0, 1.05, .78), (0, 0, 2.25), 1), ((.68, .72, .54), (-.15, .82, 1.80), 1), ((.68, .70, .54), (-.15, -.82, 1.85), 1), ((.60, .60, .48), (.62, .05, 1.75), 0)]
    crown(k, lobes, "apple", seed=14, marks=14, mark=0.26)
    rnd = random.Random(6)
    for i, (y, z) in enumerate(((-1.10, 1.75), (-.62, 2.25), (-.20, 1.85), (.15, 2.50), (.45, 2.02), (.98, 1.72), (1.22, 2.02), (-1.25, 2.12))):
        # where a ray along +x from the player's side meets the crown
        best = 0
        for r, p, _ in lobes:
            d = 1 - ((y - p[1]) / r[1]) ** 2 - ((z - p[2]) / r[2]) ** 2
            if d > 0:
                best = min(best, p[0] - r[0] * math.sqrt(d))
        k.revolve([(0, -.085), (.10, -.02), (.08, .07), (0, .09)], 4, "z", (best + .02, y, z), lambda co, nn, f: mix("#B9483C", "#E58A62", smoothstep(-.08, .07, co.z)), ao=False)
    return done(k)


# ---- bushes and small plants -------------------------------------------------
def bush():
    k = Kit("SM_Env_Bush")
    crown(k, [((.62, .66, .56), (0, .05, .42), 1), ((.46, .50, .40), (-.10, -.55, .26), 1), ((.42, .42, .36), (.10, .62, .22), 0), ((.40, .40, .32), (-.42, .10, .20), 0)], "bush", weight=.45, noise=.07, seed=21, marks=5, mark=0.2)
    rnd = random.Random(2)
    for y, z, x in ((-.55, .52, -.42), (.05, .72, -.45), (.38, .46, -.52), (-.18, .40, -.72)):      # pale blossoms
        k.revolve([(.055, -.02), (0, .045)], 5, "x", (x, y, z), "#F1E6D2", rot=(0, 25, 180), ao=False)
    return done(k, ao=.45, dist=.5)


def hedge():
    """3 m of trimmed hedge along X. The ends match, so pieces join."""
    k = Kit("SM_Env_Hedge")
    rnd = random.Random(9)
    sec = [(-.44, SINK), (-.50, .30), (-.47, .78), (-.27, 1.06), (.27, 1.06), (.47, .78), (.50, .30), (.44, SINK)]
    n = 8
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        end = i in (0, n)
        swell = 0 if end else .06 * math.sin(TAU * i / n * 2 + .6)
        row = []
        for y, z in sec:
            j = (0, 0, 0) if end or z < 0 else [rnd.uniform(-.06, .06) for _ in range(3)]
            row.append(bm.verts.new((-1.5 + 3 * i / n + j[0], y * (1 + swell) + j[1], z * (1 + swell * .8) + (j[2] if z > .5 else 0))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(len(sec) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    c = LEAVES["hedge"]
    patches = {}
    bm.faces.new(rows[0])       # the end that the player sees

    def color(co, nn, f):
        key = (round(co.x, 2), round(co.y, 2), round(co.z, 2))
        if key not in patches:
            patches[key] = 0 if abs(abs(co.x) - 1.5) < .01 else rnd.uniform(-.09, .09)
        return three(c, max(0, min(1, .10 + .62 * smoothstep(0, 1.1, co.z) + (.16 if co.z > .95 else 0) + patches[key])))
    k.add(bm, color, outward=False)
    # a few young shoots break the straight top
    for i in range(3):
        x, y = -.9 + .9 * i + rnd.uniform(-.1, .1), rnd.uniform(-.25, .25)
        k.revolve([(.13, 0), (.10, .10), (0, .19)], 4, "z", (x, y, 1.0), lambda co, nn, f: three(c, .72 + 1.2 * co.z), phase=rnd.random(), ao=False)
    return done(k, ao=0, top=.05, grade=0, cull=False, sharp=70)


def blade(k, base, tip, w, c0, c1, bend=0.0, seg=1):
    """A leaf with three sides, so that it can be seen from everywhere."""
    b, t = Vector(base), Vector(tip)
    d = Vector((t.x - b.x, t.y - b.y, 0))
    d = d.normalized() if d.length > 1e-4 else Vector((1, 0, 0))
    s = Vector((-d.y, d.x, 0))
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        f = i / seg
        at = b.lerp(t, f) - d * bend * math.sin(math.pi * f)
        q = w * (1 - f * .45)
        rows.append([bm.verts.new(at + o) for o in (s * q, -s * q, d * -q * .8)])
    end = bm.verts.new(t)
    for a, c in zip(rows, rows[1:]):
        for j in range(3):
            bm.faces.new((a[j], a[(j + 1) % 3], c[(j + 1) % 3], c[j]))
    for j in range(3):
        bm.faces.new((rows[-1][j], rows[-1][(j + 1) % 3], end))
    z0, z1 = b.z, t.z
    k.add(bm, lambda co, nn, f: mix(c0, c1, (co.z - z0) / (z1 - z0)), ao=False, soft=(b - Vector((0, 0, .6)), .7))


def grass():
    k = Kit("SM_Env_Grass")
    rnd = random.Random(12)
    for i in range(4):
        a = TAU * i / 4 + rnd.uniform(-.3, .3)
        r = rnd.uniform(.30, .42)
        blade(k, (.08 * math.cos(a), .08 * math.sin(a), -.08), (r * math.cos(a), r * math.sin(a), rnd.uniform(.38, .50)), .062, "#5C863C", "#B4CE6E", .07, 2)
    for i in range(10):
        a = TAU * i / 10 + rnd.uniform(-.2, .2)
        r, q = rnd.uniform(.10, .36), rnd.uniform(.02, .16)
        blade(k, (q * math.cos(a), q * math.sin(a), -.08), (r * math.cos(a), r * math.sin(a), rnd.uniform(.28, .62)), .050, "#57803A", ("#A5C462", "#BED67C", "#98B95A")[i % 3])
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


def flowers():
    """A patch of wild flowers, 1.2 m wide."""
    k = Kit("SM_Env_Flowers")
    rnd = random.Random(31)
    colors = ("#F4ECDC", "#E9A0B0", "#EFC85E", "#F4ECDC", "#E9A0B0", "#9AA7DA", "#EFC85E")
    for i, c in enumerate(colors):
        a, r = TAU * i / 7 * 2.4, .16 + .40 * ((i * .37) % 1)
        x, y, h = r * math.cos(a), r * math.sin(a), rnd.uniform(.26, .44)
        blade(k, (x * .85, y * .85, -.08), (x, y, h), .024, "#5F8A3E", "#8DB255")
        n = 6
        bm = bmesh.new()
        t = Matrix.Translation((x, y, h)) @ Euler((rnd.uniform(-.3, .3), -.55, 0)).to_matrix().to_4x4()
        ring = [bm.verts.new(t @ Vector((.095 * q * math.cos(TAU * j / n), .095 * q * math.sin(TAU * j / n), .03))) for j in range(n) for q in (1,)]
        mid = bm.verts.new(t @ Vector((0, 0, .055)))
        for j in range(n):
            bm.faces.new((ring[j], ring[(j + 1) % n], mid))
        core = mid.co.copy()
        k.add(bm, lambda co, nn, f, c=c, core=core: ("#D99A3A" if c != "#EFC85E" else "#C9792F") if (co - core).length < .001 else c, outward=False, ao=False)
    for i in range(14):
        a, r = TAU * i / 14 + rnd.uniform(-.2, .2), rnd.uniform(.12, .56)
        x, y = r * math.cos(a), r * math.sin(a)
        blade(k, (x, y, -.08), (x * 1.2, y * 1.2, rnd.uniform(.14, .28)), .050, "#57803A", "#9DBD60")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


def sunflowers():
    """Five of them in a row of 3 m along X, looking at the player."""
    k = Kit("SM_Env_Sunflowers")
    rnd = random.Random(17)
    for i in range(5):
        x, y, h = -1.3 + .65 * i, .22 * (1 if i % 2 else -1) + rnd.uniform(-.06, .06), rnd.uniform(1.35, 1.85)
        k.tube([(x, y, -.12), (x + .04, y, h * .6), (x, y, h)], [.045, .035, .035], 3, lambda co, nn, f: mix("#557D3A", "#86A94F", co.z / 1.5), caps=False, ao=False)
        for s, z in ((1, .42), (-1, .60)):
            bm = bmesh.new()
            z *= h
            v = [bm.verts.new((x + a, y + s * b, z + c)) for a, b, c in ((0, .02, -.05), (-.13, .22, .04), (0, .46, -.10), (.13, .22, .04))]
            for q in ((v[0], v[1], v[2]), (v[0], v[2], v[3])):      # only the upper side: the camera is higher
                f = bm.faces.new(q)
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
            k.add(bm, lambda co, nn, f, y=y: mix("#5F8A3E", "#9ABB5A", abs(co.y - y) * 2.4), outward=False, flat=True, ao=False)
        r, n = rnd.uniform(.30, .36), 8
        m = xf((x - .03, y, h), (0, rnd.uniform(-22, -8), rnd.uniform(-16, 16)))
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        at = lambda x, q, a: bm.verts.new((x, r * q * math.cos(TAU * a / n), r * q * math.sin(TAU * a / n)))
        mid = bm.verts.new((-.075, 0, 0))
        disc = [at(-.05, .48, j) for j in range(n)]
        for j in range(n):
            bm.faces.new((disc[(j + 1) % n], disc[j], mid))[tag] = 0
            z = .006 * (j % 2)
            a, b, c, d, e = at(-.02 - z, .38, j - .42), at(-.02 - z, .38, j + .42), at(-.01 - z, .80, j + .40), at(.02 - z, 1.08, j), at(-.01 - z, .80, j - .40)
            bm.faces.new((a, e, c, b))[tag] = 1
            bm.faces.new((e, d, c))[tag] = 1
        for f in bm.faces:
            f.normal_update()
            if f.normal.x > 0:
                f.normal_flip()
        k.add(bm, lambda co, nn, t, r=r: mix("#7A4E30", "#A06F42", math.hypot(co.y, co.z) / r * 2) if t == 0 else mix("#F0A51E", "#FFDC55", smoothstep(.4, 1.0, math.hypot(co.y, co.z) / r)), m, outward=False, ao=False,
              soft=((x + .5, y, h - 1.0), .85))      # they look at the player, away from the sun, and would be black without this
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=30)


def wheat():
    """A block of standing wheat, 3 m along X and 2 m deep, with ears on top."""
    k = Kit("SM_Env_Wheat")
    rnd = random.Random(23)
    nx, ny = 7, 4
    bm = bmesh.new()
    g = [[bm.verts.new((-1.5 + 3 * i / nx + (0 if i in (0, nx) else rnd.uniform(-.1, .1)), -1 + 2 * j / ny, .80 + rnd.uniform(-.06, .06) + (.09 if (i + j) % 2 else -.04))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    border = [g[i][0] for i in range(nx + 1)] + [g[nx][j] for j in range(1, ny + 1)] + [g[i][ny] for i in range(nx - 1, -1, -1)] + [g[0][j] for j in range(ny - 1, 0, -1)]
    low = [bm.verts.new((v.co.x * .97, v.co.y * .96, -.12)) for v in border]
    for a in range(len(border)):
        b = (a + 1) % len(border)
        bm.faces.new((low[a], low[b], border[b], border[a]))
    tone = {}

    def color(co, nn, f):
        q = tone.setdefault((round(co.x, 3), round(co.y, 3), round(co.z, 3)), rnd.uniform(.93, 1.06))
        return mix("#94793A", "#DDB75B", smoothstep(-.05, .75, co.z)) * q
    k.add(bm, color, outward=False, ao=False)
    for i in range(30):
        x, y = -1.4 + 2.8 * ((i * .618) % 1), -.95 + 1.9 * (i + .5) / 30
        blade(k, (x, y, .72), (x + rnd.uniform(.05, .14), y + rnd.uniform(-.06, .06), rnd.uniform(.94, 1.08)), .105, "#D2A74C", "#F0D588")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=60)


def reeds():
    k = Kit("SM_Env_Reeds")
    rnd = random.Random(41)
    for i in range(4):
        a, h = TAU * i / 4 + .5, rnd.uniform(1.15, 1.6)
        x, y = .16 * math.cos(a), .20 * math.sin(a)
        tip = Vector((x * 1.5, y * 1.6, h))
        blade(k, (x, y, -.12), tip, .022, "#647F42", "#A8B565")
        c = Vector((x, y, -.12)).lerp(tip, .86)
        k.revolve([(0, -.15), (.045, -.11), (.045, .11), (0, .15)], 4, "z", c, lambda co, nn, f: mix("#6B4630", "#94694A", smoothstep(-.1, .15, co.z)), ao=False)
    for i in range(4):
        a = TAU * i / 4 + rnd.uniform(-.3, .3)
        blade(k, (.10 * math.cos(a), .12 * math.sin(a), -.12), (.42 * math.cos(a), .46 * math.sin(a), rnd.uniform(.7, 1.15)), .040, "#567A42", "#AFC46C")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)
