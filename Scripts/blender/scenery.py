"""Countryside scenery. Pivots at the ground centre."""
import math
import random

from kit import *

TAU = 2 * math.pi


def leaf(dark, light):
    """Foliage colour: dark below, light on top."""
    return lambda co, nn, f: mix(dark, light, .5 * smoothstep(-1, 1, co.z) + .5 * smoothstep(-.4, 1, nn.z))


def tree_round():
    k = Kit("SM_Env_Tree_Round")
    k.revolve([(.30, 0), (.19, .22), (.15, .9), (.17, 1.5)], 7, "z", bands=["#7A4C31", TRUNK, "#9A6746"])
    k.tube([(.05, 0, 1.0), (.42, .25, 1.5)], [.08, .05], 5, TRUNK, caps=False)
    for i, (r, p) in enumerate((((1.12, 1.10, 1.0), (0, 0, 2.55)), ((.72, .72, .62), (.62, .42, 1.95)),
                               ((.68, .72, .60), (-.55, -.50, 1.92)), ((.52, .52, .46), (-.45, .62, 2.15)))):
        k.blob(r, p, leaf("#3F8F33", "#93D94F"), 1, .05, i, rot=(0, 0, 25 * i))
    return k.finish(ao=.45, ao_dist=.9, top=.05, grade=.10)


def tree_tall():
    k = Kit("SM_Env_Tree_Tall")
    k.revolve([(.24, 0), (.15, .25), (.13, 1.0)], 7, "z", color=TRUNK)
    prof = [(0, .75), (.52, .95), (.80, 1.55), (.66, 2.05), (.76, 2.35), (.70, 2.95), (.52, 3.40), (.60, 3.62), (.46, 4.25), (.24, 4.95), (0, 5.5)]
    n = 12
    greens = ["#2F7B38", "#358640", "#43973F", "#39893C", "#4BA244", "#57AE48", "#479C42", "#5FB64C", "#74C555", "#8AD45F"]
    k.revolve(prof, n, "z", bands=greens, m=Matrix.Diagonal((1, .94, 1, 1)))
    return k.finish(ao=.35, ao_dist=.6, top=.10, grade=.08, sharp=70)


def bush():
    k = Kit("SM_Env_Bush")
    k.blob((.62, .56, .52), (0, 0, .34), leaf("#3A8A34", "#8FD64E"), 1, .07, 1)
    k.blob((.40, .40, .36), (.45, -.25, .24), leaf("#3F9036", "#A3E05A"), 0, .05, 2)
    k.blob((.36, .38, .34), (-.42, .30, .22), leaf("#3F9036", "#A3E05A"), 0, .05, 3)
    o = k.finish(ao=.5, ao_dist=.5, top=.05, grade=.12)
    return drop_to_ground(o)


def drop_to_ground(o):
    """Flatten whatever sinks below the ground."""
    for v in o.data.vertices:
        v.co.z = max(v.co.z, 0)
    return o


def rock():
    k = Kit("SM_Env_Rock")
    c = lambda co, nn, f: mix("#838B9B", "#C6CCD6", smoothstep(-.5, 1, nn.z))
    k.blob((.62, .50, .46), (0, 0, .26), c, 1, .13, 9, flat=True)
    k.blob((.26, .24, .20), (.56, .34, .11), c, 0, .1, 4, flat=True)
    return drop_to_ground(k.finish(ao=.45, ao_dist=.4, top=.05, grade=.12))


def fence():
    k = Kit("SM_Env_Fence")
    w = "#F6F1E4"
    for x in (-1.0, 0, 1.0):
        k.prism([(-.07, 0), (.07, 0), (.07, .86), (0, .98), (-.07, .86)], .12, "y", (x, 0, 0), w, drop="-z", bevel=0)
    for z in (.36, .70):
        k.box((3.0, .06, .13), (0, -.075, z), "#EAE3D2", bevel=.02)
    return k.finish(ao=.4, ao_dist=.25, top=.05, grade=.18)


def sign():
    k = Kit("SM_Env_Sign")
    k.revolve([(.05, 0), (.05, 2.0)], 7, "z", (.05, 0, 0), color=STEEL)
    k.prism(rounded_rect(1.0, 1.0, .16, 2), .06, "x", (0, 0, 1.75), CREAM, rot=(45, 0, 0))
    k.prism(rounded_rect(.86, .86, .10, 1), .012, "x", (-.034, 0, 1.75), YELLOW, rot=(45, 0, 0), drop="+x")
    # pictogram: a spiral drill biting into a cracked road
    def flat(pts):                                    # painted shape, a single face looking at -X
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((-.042, y, 1.75 + z)) for y, z in pts])
        bm.normal_update()
        if bm.faces[:][0].normal.x > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        k.add(bm, CHARCOAL, outward=False)
    flat([(-.15, .40), (.15, .40), (.15, .27), (-.15, .27)])
    for i, w in enumerate((.23, .18, .12)):
        z = .24 - i * .145
        flat([(-w, z), (w, z - .06), (w * .92, z - .125), (-w * .92, z - .065)])
    flat([(-.05, -.20), (.05, -.225), (0, -.32)])
    for q in (1, -1):
        flat([(q * .10, -.20), (q * .40, -.12), (q * .33, -.24), (q * .15, -.36)])
    return k.finish(ao=.3, ao_dist=.3, top=.03, grade=.10)


def hay():
    k = Kit("SM_Env_HayBale")
    r = .72
    c = ["#C08F33", "#F2CD68", "#D9A945", "#E9BE59", "#D09F3C", "#E9BE59", "#D9A945", "#F2CD68", "#C08F33"]
    k.revolve([(0, -.60), (.24, -.60), (.46, -.60), (r, -.56), (r, -.14), (r, .14), (r, .56), (.46, .60), (.24, .60), (0, .60)],
              9, "y", (0, 0, r * math.cos(math.pi / 9)), bands=c, phase=.25)
    o = k.finish(ao=.4, ao_dist=.5, top=.06, grade=.16)
    return drop_to_ground(o)


def barn():
    """7 long (X), 6 wide (Y), 5.5 high. The big door faces -X, towards the player."""
    k = Kit("SM_Env_Barn")
    red, trim, roof = "#D2403A", CREAM, "#5A4A55"
    k.prism([(-2.75, 0), (2.75, 0), (2.75, 2.7), (1.75, 4.45), (0, 5.2), (-1.75, 4.45), (-2.75, 2.7)], 6.5, "x", color=red, drop="-z")
    k.box((6.62, 5.62, .35), (0, 0, .175), "#A9A29B", bevel=.05, drop="-z")
    # gambrel roof: thick folded sheet
    out = [(-3.0, 2.50), (-1.88, 4.62), (0, 5.45), (1.88, 4.62), (3.0, 2.50)]
    inn = [(2.78, 2.42), (1.74, 4.42), (0, 5.18), (-1.74, 4.42), (-2.78, 2.42)]
    k.prism(out + inn, 7.0, "x", color=lambda co, nn, f: trim if abs(nn.x) > .8 else mix(roof, "#7A6674", smoothstep(.3, .9, nn.z)), bevel=0)
    for s in (1, -1):
        x = s * 3.27
        for yy in (-2.70, 2.70):
            k.box((.12, .20, 2.6), (x, yy, 1.35), trim, bevel=.03)
        k.box((.12, 5.4, .18), (x, 0, 2.72), trim, bevel=.03)
        k.prism(rounded_rect(1.0, 1.0, .12, 2), .10, "x", (x, 0, 3.75), trim, bevel=.02)
        k.prism(rounded_rect(.72, .72, .06, 2), .06, "x", (x + s * .035, 0, 3.75), "#4A2B2B")
    x = -3.27
    k.box((.10, 2.7, 2.35), (x, 0, 1.18), trim, bevel=.03, drop="-z")
    for s in (1, -1):
        k.box((.10, 1.14, 2.1), (x - .03, s * .62, 1.12), "#B5322F", bevel=.02)
        for a in (1, -1):                              # crossed boards
            k.box((.05, .13, 2.15), (x - .09, s * .62, 1.12), trim, rot=(a * 24, 0, 0), bevel=0)
    for s in (1, -1):                                  # side windows
        for x in (-1.6, 1.6):
            k.box((1.0, .12, .9), (x, s * 2.77, 1.6), trim, bevel=.03)
            k.box((.74, .06, .64), (x, s * 2.83, 1.6), GLASS, bevel=0)
    k.box((.7, .7, .55), (0, 0, 5.20), trim, bevel=.03)  # roof vent
    k.revolve([(.62, 0), (.0, .0001)], 4, "z", (0, 0, 5.40), "#7A6674", phase=.5)
    return k.finish(ao=.45, ao_dist=1.2, top=.04, grade=.12, sharp=35)


def windmill():
    """8 high to the blade tips. The blades face -X, towards the player, and are part of the mesh."""
    k = Kit("SM_Env_Windmill")
    k.revolve([(1.45, 0), (1.45, .30), (1.30, .42)], 12, "z", color="#A9A29B")
    k.revolve([(1.28, .38), (1.12, 1.55), (1.085, 1.85), (.93, 3.05), (.895, 3.35), (.76, 4.65)], 12, "z",
              bands=[CREAM, TEAL, CREAM, TEAL, CREAM])
    k.revolve([(.96, 4.60), (.98, 4.74), (.80, 5.15), (.42, 5.62), (0, 5.80)], 12, "z", bands=[ORANGE, ORANGE, "#F58238", "#F9934C"])
    k.box((.10, .74, 1.35), (-1.16, 0, .95), TRUNK, rot=(0, 7, 0), bevel=.03)
    for z, x in ((2.45, -1.0), (3.75, -.84)):
        k.prism(rounded_rect(.48, .56, .2, 2), .12, "x", (x, 0, z), WHITE, rot=(0, 7, 0), drop="+x")
        k.prism(rounded_rect(.32, .40, .13, 2), .06, "x", (x - .05, 0, z), GLASS, rot=(0, 7, 0))
    hub = (-1.12, 0, 5.0)
    k.revolve([(.14, 0), (.14, .45)], 8, "x", (-1.15, 0, 5.0), CHARCOAL)
    k.revolve([(.24, 0), (.24, .12), (.12, .22), (0, .24)], 10, "x", (-1.12, 0, 5.0), YELLOW, rot=(0, 0, 180))
    for i in range(4):
        m = xf(hub, (45 + 90 * i, 0, 0))
        k.box((.07, .10, 3.35), (-.03, 0, 1.78), TRUNK, bevel=0, m=m)
        k.box((.035, .62, 2.35), (-.02, .30, 2.18), CREAM, bevel=0, m=m)
        for j in range(3):
            k.box((.05, .62, .08), (-.03, .30, 1.35 + .82 * j), ORANGE, bevel=0, m=m)
    return k.finish(ao=.4, ao_dist=.8, top=.04, grade=.10)


def hills():
    """Three soft layers ahead (+X) and to both sides. Only the inner side has faces."""
    k = Kit("SM_Env_Hills")
    n = 50
    a0, a1 = math.radians(-105), math.radians(105)
    layers = ((172, 9.5, 3.0, "#6FB36A", "#8CCB78", 0.0), (198, 15.0, 5.0, "#7FBFA0", "#93CDB0", 1.7), (224, 21.5, 6.5, "#9CCBD0", "#ABD6DC", 3.9))
    for r, h, amp, low, high, ph in layers:
        bm = bmesh.new()
        rows = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            z = h + amp * (.55 * math.sin(a * 5 + ph) + .30 * math.sin(a * 11 + ph * 2.3) + .15 * math.sin(a * 19 + ph))
            row = []
            for t, q in ((-6, -4), (.45, 0), (.86, 3.0), (1.0, 6.0)):
                zz = t if t < 0 else z * t
                row.append(bm.verts.new(((r + q) * math.cos(a), (r + q) * math.sin(a), zz)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        k.add(bm, lambda co, nn, f, lo=low, hi=high, h=h: mix(mix(lo, "#BFE0E6", .25), hi, smoothstep(-2, h, co.z)), outward=False)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


def cloud():
    k = Kit("SM_Env_Cloud")
    c = lambda co, nn, f: mix("#C9DDF2", "#FFFFFF", smoothstep(-.9, .35, nn.z))
    for r, h, p in ((1.7, 1.75, (.1, 0, 0)), (1.35, 1.15, (-1.75, .15, -.05)), (1.25, 1.1, (1.9, -.1, -.05)), (.85, .62, (-3.1, 0, -.1)),
                    (.80, .58, (3.2, .1, -.1))):
        prof = [(0, -.45), (r * .80, -.45), (r, -.45 + h * .32), (r * .66, -.45 + h * .92), (0, h * 1.14 - .45)]
        k.revolve(prof, 8, "z", (p[1], p[0], p[2]), c, scale=(.82, 1, 1))   # 8 wide across the view
    return k.finish(ground=False, ao=.12, ao_dist=1.2, top=0, grade=0, sharp=95)


GROUPS = {
    "scenery": (lambda: [tree_round(), tree_tall(), bush(), rock(), fence(), sign(), hay()], [350, 300, 120, 100, 150, 150, 150]),
    "landmarks": (lambda: [barn(), windmill(), hills(), cloud()], [700, 700, 900, 250]),
}
