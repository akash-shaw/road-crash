"""Small things beside the road and on the farm. Pivots at the ground centre; posts start a little below the ground."""
import math
import random

from kit import *
from foliage import SINK, blade

TAU = 2 * math.pi
WOOD, WOOD_LIGHT, WOOD_DARK = "#A98A6A", "#C9AE8C", "#7A5E48"
LIME, STONE, STONE_LIGHT = "#E6DDCB", "#A8A498", "#CBC6B8"
STRAW, STRAW_LIGHT, STRAW_DARK = "#D8B45E", "#EBD08A", "#AC8640"
LAMPLIGHT = "#FFE9B8"


def upright(dark, light, z0=0.0, z1=1.0):
    return lambda co, nn, f: mix(dark, light, smoothstep(z0, z1, co.z))


def rock_tone(co, nn, f):
    return mix("#7E7D79", "#B8B3A6", smoothstep(-.5, 1, nn.z))


def done(k, **kw):
    kw = {"ground": False, "ao": .42, "ao_dist": .4, "top": .05, "grade": .06, "sharp": 40, **kw}
    return k.finish(**kw)


# ---- stones ----------------------------------------------------------------
def boulder(k, r, at, seed, sub=1, moss=True):
    tone = (lambda co, nn, f: mix(rock_tone(co, nn, f), "#8FAE5A", .55 * smoothstep(.80, .97, nn.z))) if moss else rock_tone
    k.blob(r, at, tone, sub, .13, seed, flat=True, rot=(0, 0, seed * 37))


def rock():
    k = Kit("SM_Env_Rock")
    boulder(k, (.66, .56, .46), (0, 0, .22), 9)
    boulder(k, (.30, .28, .22), (-.42, .48, .08), 4, 0, False)
    return done(k)


def rocks():
    k = Kit("SM_Env_Rocks")
    boulder(k, (.80, .70, .66), (.15, -.10, .36), 3)
    boulder(k, (.52, .50, .40), (-.55, .55, .18), 12)
    boulder(k, (.42, .40, .34), (-.40, -.75, .14), 7, 0)
    boulder(k, (.26, .24, .20), (-.95, .05, .08), 5, 0, False)
    boulder(k, (.20, .20, .15), (.30, .95, .06), 8, 0, False)
    return done(k)


def wall():
    """3 m of dry stone wall along X. Rough blocks in two courses under a row of upright cap stones."""
    k = Kit("SM_Env_Wall")
    rnd = random.Random(5)
    tones = ("#A9A496", "#BDB7A7", "#98958B", "#C8C1AF", "#AFA693")

    def block(x0, x1, z0, z1, d, c, lean=0.0):
        j = lambda q=.03: rnd.uniform(-q, q)
        g = .012
        low = [(x0 + g, -d - .02), (x1 - g, -d - .02), (x1 - g, d + .02), (x0 + g, d + .02)]
        bm = bmesh.new()
        a = [bm.verts.new((x, y, z0)) for x, y in low]
        b = [bm.verts.new((x + lean + j(.02) * (abs(abs(x) - 1.5) > .05), y * .90 + j(), z1 + j(.025))) for x, y in low]
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        bm.faces.new(b)
        base = rgb(c)
        k.add(bm, lambda co, nn, f: base * (1.10 if nn.z > .7 else .72 if co.z < z0 + .01 else 1), flat=True, outward=False, ao=False)
    k.box((2.90, .34, .95), (0, 0, .28), "#6F6C66", bevel=0, drop="-z +z")      # dark core seen through the gaps
    n = 0
    for z0, z1, d, cuts in ((SINK, .36, .27, (-1.5, -.95, -.25, .40, .95, 1.5)), (.36, .68, .24, (-1.5, -.65, .05, .75, 1.5))):
        for a, b in zip(cuts, cuts[1:]):
            block(a, b, z0, z1, d, tones[(n * 3) % 5])
            n += 1
    x = -1.5
    for i, w in enumerate((.36, .30, .42, .32, .38, .30, .40, .52)):
        block(x, x + w, .68, .88 + (.07 if i % 2 else 0), .20, tones[(i * 2 + 1) % 5])
        x += w
    return done(k, ao=0, grade=0, cull=False)


# ---- wood --------------------------------------------------------------------
def fence():
    """3 m of whitewashed post-and-rail fence. The wood shows through near the ground."""
    k = Kit("SM_Env_Fence")
    tone = lambda co, nn, f: mix("#9C8A72", LIME, smoothstep(-.05, .5, co.z))
    for x, lean, h in ((-1.0, 1.8, 1.10), (0, -1.2, 1.04), (1.0, 1, 1.12)):
        r = .085
        bm = bmesh.new()
        low = [bm.verts.new((a * r, b * r, SINK)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        top = [bm.verts.new((a * r * .85, b * r * .85, h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tip = bm.verts.new((0, 0, h + .07))
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
            bm.faces.new((top[i], top[(i + 1) % 4], tip))
        k.add(bm, tone, xf((x, 0, 0), (0, lean, 0)), outward=False)
    for z, sag, c in ((.24, .02, .7), (.54, -.015, .35), (.84, .015, .0)):
        for x, t in ((-.75, 1), (.75, -1)):
            k.box((1.52, .05, .125), (x, 0, z + sag * t), mix(LIME, "#C9B99E", c + .1 * t), rot=(0, t * sag * 60, 0), bevel=0, drop="+x" if t < 0 else "")
    return done(k, ao_dist=.2, top=.04, grade=0)


def pole():
    """Utility pole. Its two wires run 30 m along +X, to the next one."""
    k = Kit("SM_Env_Pole")
    k.tube([(0, 0, -.25), (0, 0, 2.6), (0, 0, 7.0)], [.16, .14, .105], 7, upright("#6E5644", "#9C8064", 0, 5))
    k.box((.13, 2.0, .16), (-.10, 0, 6.45), "#86694F", bevel=0)
    for s in (1, -1):
        k.tube([(-.09, s * .10, 5.95), (-.09, s * .62, 6.40)], .028, 3, "#6B665F", caps=False)
        k.revolve([(.06, 0), (.095, .10), (.055, .14), (0, .23)], 6, "z", (-.10, s * .85, 6.52), "#CFE0DA")
        n = 9
        path = [(-.10 + 30 * i / n, s * .85, 6.66 - .85 * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        k.tube(path, .018, 3, "#4C5058", caps=False, ao=False)
    k.box((.03, .24, .16), (-.155, 0, 1.75), "#E5DCC4", bevel=0, drop="+x")
    return done(k, grade=0)


def post():
    """Marker post of the road, with a reflector that lights up."""
    k = Kit("SM_Env_Post")
    k.prism([(-.065, SINK), (.065, SINK), (.065, .92), (-.065, .84)], .15, "y", (0, 0, 0), upright("#C9C2B2", "#F1EBDD", 0, .5), drop="-z", bevel=.014, rim=True)
    k.box((.012, .155, .14), (-.068, 0, .70), "#4A4F58", bevel=0, drop="+x")
    k.box((.02, .07, .10), (-.074, 0, .70), "#F3B65A", bevel=0, drop="+x", lit=True, ao=False)
    return done(k, ao=.2, grade=0)


def sign():
    """Yellow sign: road works ahead, a drill on a cracked road."""
    k = Kit("SM_Env_Sign")
    k.revolve([(.045, SINK), (.045, 2.0)], 6, "z", (.05, 0, 0), color="#A5ABB2")
    k.prism(rounded_rect(1.0, 1.0, .16, 2), .05, "x", (0, 0, 1.75), "#EFE6D2", rot=(45, 0, 0))
    k.prism(rounded_rect(.86, .86, .10, 1), .012, "x", (-.030, 0, 1.75), "#E9B946", rot=(45, 0, 0), drop="+x")

    def flat(pts):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((-.038, y, 1.75 + z)) for y, z in pts])
        bm.normal_update()
        if bm.faces[:][0].normal.x > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        k.add(bm, "#454A55", outward=False, ao=False)
    flat([(-.15, .40), (.15, .40), (.15, .27), (-.15, .27)])
    for i, w in enumerate((.23, .18, .12)):
        z = .24 - i * .145
        flat([(-w, z), (w, z - .06), (w * .92, z - .125), (-w * .92, z - .065)])
    flat([(-.05, -.20), (.05, -.225), (0, -.32)])
    for q in (1, -1):
        flat([(q * .10, -.20), (q * .40, -.12), (q * .33, -.24), (q * .15, -.36)])
    return done(k, ao=.3, grade=.05)


def signpost():
    """Wooden arrows, without text."""
    k = Kit("SM_Env_Signpost")
    k.tube([(0, 0, -.2), (0, 0, 2.35)], [.085, .07], 6, upright(WOOD_DARK, WOOD, 0, 1.4), caps=False)
    k.revolve([(.10, 2.33), (.10, 2.38), (0, 2.50)], 6, "z", color=WOOD_DARK)
    for i, (z, s, turn, c, L) in enumerate(((2.02, 1, -10, "#D9C49A", 1.05), (1.66, -1, 8, "#BFCBAC", .95), (1.32, 1, 6, "#D3AC88", .80))):
        pts = [(-.16, -.13), (L * .72, -.13), (L * .92, 0), (L * .72, .13), (-.16, .13), (-.08, 0)]
        if s < 0:
            pts = [(-y, z_) for y, z_ in reversed(pts)]
        tilt = (-2 * s + i, 0, turn)
        c = rgb(c)
        k.prism(pts, .07, "x", (-.10, 0, z), lambda co, nn, f, c=c: c if abs(nn.x) > .5 else c * .80, rot=tilt, bevel=0)
        for q in (.18, .50):        # painted grooves of the boards
            k.box((.006, L * .30, .018), (0, s * (q + .02), .035 if q < .3 else -.045), WOOD_DARK, bevel=0, drop="+x +y -y +z -z", ao=False, m=xf((-.10, 0, z), tilt) @ xf((-.034, 0, 0)))
    return done(k, grade=.04, cull=False)


def lamp():
    """Lantern on a wooden pole with an arm over the shoulder of the road. The arm points to -Y."""
    k = Kit("SM_Env_Lamp")
    k.tube([(0, 0, -.2), (0, 0, .5), (0, 0, 3.95)], [.12, .085, .065], 6, upright("#5B5148", "#8A7460", 0, 2.5), caps=True)
    k.tube([(0, .12, 3.72), (0, -.50, 3.86), (0, -.95, 3.80)], [.04, .04, .032], 5, "#4C5058")
    k.tube([(0, 0, 3.15), (0, -.48, 3.80)], .025, 4, "#4C5058", caps=False)
    at = (0, -.92, 0)
    k.revolve([(.20, 3.56), (.23, 3.60), (.10, 3.72), (0, 3.80)], 8, "z", at, "#4F565E")
    k.revolve([(0, 3.20), (.10, 3.22), (.165, 3.56)], 8, "z", at, LAMPLIGHT, lit=True, ao=False)
    k.revolve([(.0, 3.165), (.13, 3.21)], 8, "z", at, "#4F565E")
    return done(k, grade=0, sharp=50)


def bale():
    """Round bale, lying along Y, with the spiral of the straw on its ends."""
    k = Kit("SM_Env_HayBale")
    r = .74
    ends = {0: STRAW_DARK, 1: STRAW, 2: "#C9A150", 3: STRAW}

    def straw(co, nn, t):
        if t in (4, 5, 6):          # the round side, with a slightly darker belt
            return mix("#C39D4E", STRAW_LIGHT, .5 + .5 * nn.z) * (.95 if t == 5 else 1)
        return ends[min(t, 10 - t)]
    k.revolve([(0, -.57), (.26, -.60), (.50, -.60), (r - .04, -.60), (r, -.54), (r, -.18), (r, .18), (r, .54), (r - .04, .60), (.50, .60), (.26, .60), (0, .57)],
              10, "y", (0, 0, r - .07), color=straw, phase=.25)
    rnd = random.Random(4)
    for i in range(6):          # loose straw at the foot
        a = TAU * i / 6 + .3
        x, y = .52 * math.cos(a), .66 * math.sin(a)
        blade(k, (x, y, -.03), (x * 1.5, y * 1.35, rnd.uniform(.10, .2)), .05, STRAW_DARK, STRAW_LIGHT)
    return done(k, ao_dist=.5)


def haystack():
    """Loose hay round a pole, 2.6 m."""
    k = Kit("SM_Env_Haystack")
    rnd = random.Random(6)
    prof = [(1.18, -.10), (1.32, .35), (1.22, .85), (.96, 1.42), (.58, 1.95), (.20, 2.32)]
    n = 11
    bm = bmesh.new()
    rows = [[bm.verts.new((r * (1 + rnd.uniform(-.06, .06)) * math.cos(TAU * (i + .5 * (j % 2)) / n), r * (1 + rnd.uniform(-.06, .06)) * math.sin(TAU * (i + .5 * (j % 2)) / n), z + rnd.uniform(-.06, .06) * (j > 0))) for i in range(n)] for j, (r, z) in enumerate(prof)]
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[-1])
    tone = {}

    def color(co, nn, f):
        q = tone.setdefault((round(co.x, 2), round(co.y, 2), round(co.z, 2)), rnd.uniform(.88, 1.06))
        return mix(STRAW_DARK, STRAW_LIGHT, smoothstep(-.2, 2.0, co.z)) * q
    k.add(bm, color, outward=False)
    k.tube([(0, 0, 2.2), (.03, 0, 2.75)], [.05, .035], 5, WOOD_DARK)
    for i in range(11):         # strands
        a = TAU * i / 11
        z = rnd.uniform(.3, 1.7)
        r = 1.30 - .42 * z
        blade(k, (r * math.cos(a), r * math.sin(a), z + .15), (r * 1.22 * math.cos(a + .12), r * 1.22 * math.sin(a + .12), z - .12), .055, STRAW_LIGHT, STRAW)
    return done(k, sharp=70, ao=.3)


def scarecrow():
    """Straw man with open arms, in the colours of old clothes."""
    k = Kit("SM_Env_Scarecrow")
    k.tube([(0, 0, -.2), (0, 0, 1.0)], .05, 5, WOOD_DARK, caps=False)
    k.tube([(0, -.92, 1.52), (0, .92, 1.52)], .035, 4, WOOD_DARK)
    k.revolve([(.30, .78), (.25, 1.05), (.22, 1.35), (.20, 1.58), (.08, 1.70)], 7, "z", bands=["#5F7F96", "#5F7F96", "#6F92A8", "#7FA0B3"], scale=(.72, 1, 1))
    k.box((.05, .30, .07), (-.17, 0, 1.14), "#8C6448", bevel=0, ao=False)
    for s in (1, -1):
        k.tube([(0, s * .14, 1.56), (0, s * .46, 1.53), (0, s * .72, 1.44)], [.11, .10, .125], 5, "#7795A6", caps=True)
        for a in (-24, 0, 24):
            blade(k, (0, s * .70, 1.45), (-.05 + .12 * math.sin(math.radians(a)), s * .95, 1.36 + .13 * math.sin(math.radians(a * 2))), .045, STRAW_DARK, STRAW_LIGHT)
    for i in range(5):          # straw under the coat
        a = TAU * i / 5
        blade(k, (.14 * math.cos(a), .20 * math.sin(a), .92), (.20 * math.cos(a), .30 * math.sin(a), .62), .06, STRAW_LIGHT, STRAW)
    k.blob((.20, .20, .22), (0, 0, 1.88), lambda co, nn, f: mix("#C9AE7E", "#EBD9B0", smoothstep(-.8, .6, co.z)), 0, 0, 1)
    for s in (1, -1):
        k.box((.02, .045, .055), (-.185, s * .075, 1.92), "#4B4038", bevel=0, ao=False)
    k.box((.02, .14, .025), (-.180, 0, 1.79), "#7B5B45", bevel=0, ao=False)
    k.revolve([(.40, 1.99), (.38, 2.03), (.19, 2.05), (.15, 2.26), (.05, 2.36), (0, 2.36)], 8, "z", bands=["#B98F4B", "#D9B46A", "#A9563F", "#D9B46A", "#E3C27E"], rot=(0, -6, 0), m=xf((.18, 0, 0)))
    return done(k, sharp=50, grade=0)


# ---- animals -------------------------------------------------------------------
def loft(k, rings, color, caps=True, **kw):
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps:
        bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    k.add(bm, color, **kw)


def body(sections, n=8):
    """Rings along X: (x, half width, half height, centre height)."""
    return [[(x, w * math.cos(TAU * (i + .5) / n), z + h * math.sin(TAU * (i + .5) / n)) for i in range(n)] for x, w, h, z in sections]


def cow():
    """Grazing sideways: 2.2 m long along Y, so that the player sees her side. White with brown patches."""
    k = Kit("SM_Env_Cow")
    k.base = xf(rot=(0, 0, 90))
    hide, spot, pink = "#E9DFCD", "#8B5E45", "#E0A79A"

    def coat(co, nn, f):
        a = math.sin(co.x * 3.6 + .6 + co.y * 1.5) + math.sin(co.z * 5.2 + co.x * 2.1 - co.y * 2.0)
        c = rgb(spot) if a > .62 else rgb(hide)
        return c * (.80 + .22 * smoothstep(.45, 1.35, co.z))
    loft(k, body([(-1.02, .20, .22, 1.02), (-.92, .33, .36, .98), (-.45, .40, .43, .93), (.05, .39, .42, .94), (.45, .36, .40, .98), (.78, .24, .29, 1.05), (.95, .15, .20, 1.10)], 8), coat)
    loft(k, body([(.80, .16, .22, 1.10), (1.08, .13, .17, 1.10)], 6), coat, caps=False)
    m = xf((1.22, 0, 1.08), (0, 32, 0))
    for sec, c in (([(-.20, .13, .15, .02), (-.02, .155, .155, .0), (.16, .11, .12, -.01)], hide), ([(.14, .115, .105, -.015), (.26, .11, .095, -.02), (.30, .07, .06, -.02)], pink)):
        loft(k, body(sec, 7), lambda co, nn, f, c=c: rgb(c) if c == pink or abs(co.y) < .06 else rgb(spot), m=m)
    for s in (1, -1):
        k.box((.05, .17, .10), (-.12, s * .22, .06), spot, rot=(s * -14, 0, 0), bevel=0, m=m)
        k.revolve([(.030, 0), (.022, .07), (0, .13)], 4, "z", (-.13, s * .09, .14), "#CDBB9B", rot=(s * -22, 0, 0), m=m)
        k.box((.03, .02, .045), (.02, s * .150, .05), "#3B3330", bevel=0, m=m, ao=False)
        for x, w in ((-.72, .02), (.48, 0)):
            k.tube([(x, s * .20, .80), (x + .03, s * .21, .40), (x, s * .21, .08)], [.13, .072, .062], 5, lambda co, nn, f: mix("#CFC2AE", hide, smoothstep(.1, .6, co.z)), caps=False)
            k.tube([(x, s * .21, .10), (x, s * .21, -.05)], [.068, .078], 5, "#5B4A42", caps=False)
    k.blob((.17, .15, .13), (-.42, 0, .55), pink, 0, 0, 1)
    k.tube([(-1.0, 0, 1.18), (-1.10, 0, .95), (-1.08, .02, .55)], [.028, .022, .022], 3, hide, caps=False)
    k.revolve([(0, -.10), (.045, -.02), (0, .10)], 4, "z", (-1.08, .02, .48), spot)
    return done(k, sharp=60, grade=0, ao_dist=.35)


def sheep():
    """A ball of wool with a dark face, standing sideways."""
    k = Kit("SM_Env_Sheep")
    k.base = xf(rot=(0, 0, 90))
    wool = lambda co, nn, f: mix("#B9AE99", "#ECE3D0", smoothstep(-.7, .6, co.z))
    k.blob((.52, .36, .36), (0, 0, .62), wool, 1, .07, 3)
    k.blob((.24, .24, .22), (.38, 0, .80), wool, 0, .05, 5)
    k.blob((.17, .20, .16), (-.46, 0, .72), wool, 0, .05, 6)
    face = "#5D514C"
    loft(k, body([(.50, .11, .12, .86), (.66, .10, .11, .80), (.78, .06, .07, .74)], 6), face)
    k.blob((.13, .13, .09), (.50, 0, .98), wool, 0, .04, 7)
    for s in (1, -1):
        k.box((.05, .13, .05), (.54, s * .15, .88), face, rot=(s * -20, 0, 0), bevel=0)
        for x in (-.26, .26):
            k.tube([(x, s * .15, .42), (x, s * .16, -.05)], [.055, .045], 4, face, caps=False)
    return done(k, sharp=70, grade=0, ao_dist=.3)


# ---- machines of the farm --------------------------------------------------------
def wheel(k, r, wide, at, hub, n=12, out=1):
    """Wheel standing in the XZ plane. out: the side its hub looks to."""
    m = xf(at) @ (Matrix.Identity(4) if out < 0 else xf(rot=(0, 0, 180)))
    w = wide / 2
    if n > 9:
        prof = [(0, -w * .8), (r * .97, -w * .9), (r, w * .5), (r * .90, w), (r * .62, w), (r * .52, w * .3), (0, w * .7)]
    else:
        prof = [(0, -w * .8), (r, -w * .8), (r * .97, w * .9), (r * .62, w), (0, w * .5)]
    bands = ["#3C3F47", "#575B64", "#4A4D55", "#41444C", hub, hub] if n > 9 else ["#3C3F47", "#575B64", "#41444C", hub]
    k.revolve(prof, n, "y", bands=bands, m=m)


def tractor():
    """Old green tractor, parked with its back to the player. 3.3 m."""
    k = Kit("SM_Env_Tractor")
    green, dark, cream, iron = "#6F9A5A", "#557B47", "#EDE2C6", "#4D515A"
    for s in (1, -1):
        wheel(k, .74, .36, (-.75, s * .78, .70), cream, 11, s)
        wheel(k, .42, .24, (1.15, s * .62, .38), cream, 9, s)
        bm = bmesh.new()            # mudguard
        rows = []
        for i in range(6):
            a = math.radians(8 + 150 * i / 5)
            rows.append([bm.verts.new((-.75 + q * math.cos(a), s * y, .72 + q * math.sin(a))) for q, y in ((.84, .50), (.92, .52), (.92, 1.0), (.84, 1.0))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]) if s > 0 else (a[j], b[j], b[j + 1], a[j + 1]))
        bm.faces.new(rows[-1] if s < 0 else rows[-1][::-1])
        k.add(bm, lambda co, nn, f: green if nn.z > .3 or abs(nn.y) < .5 else dark, outward=False)
        k.box((.05, .13, .10), (-1.52, s * .76, 1.0), "#CF7060", bevel=0, drop="+x")
        k.revolve([(.10, 0), (.09, .05), (0, .07)], 6, "x", (1.62, s * .22, 1.10), "#F4EBD2", lit=True, ao=False)
    k.prism(rounded_rect(.66, .70, .16, 1), 1.55, "x", (.86, 0, 1.03), lambda co, nn, f: green if nn.z > -.5 else dark, bevel=0, drop="-z")
    k.box((.05, .46, .46), (1.65, 0, .92), cream, bevel=0, drop="-x")
    k.box((1.0, .60, .44), (-.55, 0, .76), dark, bevel=0)
    k.box((2.2, .36, .24), (.4, 0, .58), iron, bevel=0)
    k.box((.44, .52, .14), (-.70, 0, 1.10), "#9A6B4C", bevel=0, drop="-z")
    k.box((.10, .52, .40), (-.93, 0, 1.34), "#A97857", rot=(0, -10, 0), bevel=.03)
    k.revolve([(.215, -.02), (.215, .02), (.165, 0)], 7, "z", color=iron, closed=True, m=xf((-.18, 0, 1.52), (0, -28, 0)))
    k.tube([(.06, 0, 1.25), (-.16, 0, 1.50)], .025, 3, iron, caps=False)
    k.tube([(1.18, .16, 1.30), (1.18, .16, 1.95)], [.045, .05], 6, iron)
    for s in (1, -1):               # roof on four posts
        for x in (-1.12, .10):
            k.tube([(x, s * .50, .95), (x, s * .50, 2.16)], .03, 3, dark, caps=False)
    k.box((1.62, 1.26, .12), (-.52, 0, 2.22), cream, bevel=.05)
    return done(k, sharp=45, ao_dist=.5)


def cart():
    """Hay cart with two big spoked wheels, its shafts resting on the ground."""
    k = Kit("SM_Env_Cart")
    m = xf((0, 0, .78), (0, 7, 0))
    k.box((1.9, 1.06, .09), (0, 0, 0), WOOD, bevel=0, m=m)
    for s in (1, -1):
        for z in (.18, .38):
            k.box((1.94, .05, .14), (0, s * (.53 + .05 * z), z), WOOD_LIGHT if z > .3 else WOOD, bevel=0, m=m)
        for x in (-.85, .85):
            k.box((.07, .06, .50), (x, s * .60, .24), WOOD_DARK, bevel=0, m=m, drop="-z")
        k.tube([(.9, s * .40, .02), (2.15, s * .34, -.72)], [.045, .035], 4, WOOD_DARK, m=m, caps=False)
        w = xf((0, s * .74, .60))
        k.revolve([(.49, -.045), (.61, -.045), (.61, .045), (.49, .045)], 10, "y", color="#8A6A4E", closed=True, m=w)
        for i in range(4):
            k.box((.07, .045, 1.04), (0, 0, 0), WOOD_LIGHT, rot=(0, 22 + 45 * i, 0), bevel=0, m=w, drop="+z -z")
        k.revolve([(.10, -.08), (.10, .06), (0, .10)] if s > 0 else [(0, -.10), (.10, -.06), (.10, .08)], 6, "y", color="#B08D68", m=w)
    for z in (.18, .38):
        k.box((.05, 1.10, .14), (-.96, 0, z), WOOD_LIGHT if z > .3 else WOOD, bevel=0, m=m)
    k.blob((.86, .55, .46), (0, 0, 1.08), lambda co, nn, f: mix(STRAW_DARK, STRAW_LIGHT, smoothstep(-.6, .8, co.z)), 1, .08, 4)
    rnd = random.Random(8)
    for i in range(8):
        x, y = -.75 + .2 * i, .50 * (1 if i % 2 else -1)
        blade(k, (x, y * .8, 1.22), (x + rnd.uniform(-.1, .1), y * 1.45, 1.10), .05, STRAW_LIGHT, STRAW)
    return done(k, sharp=45)
