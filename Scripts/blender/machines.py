"""The five drilling machines. Units are metres, front = +X. The pivot is on the road under the middle of the machine.

Every machine works the road between y = -0.85 and 0.85, about 1.1 m ahead of its middle, so all of them fit the same
broken track. PARTS lists where the moving parts sit; Scripts/unreal/build_assets.py reads it, so both always agree.
"""
import math

from mathutils import Matrix

from kit import circle, rounded_rect, smoothstep, star_outline, xf
from pkit import TAU, PaletteKit, curve, side, taper

BOTH = (1, -1)


# ---- shared parts --------------------------------------------------------
def wheel(name, row, r=.46, wide=.32, lugs=9, rim=("paint1", "accent"), spokes=5):
    """Chunky tyre with a deep rim. Seen from both sides."""
    k = PaletteKit(name, row)
    h = wide / 2
    k.revolve([(r * .58, -h * .80), (r * .66, -h), (r * .84, -h * 1.04), (r * .93, -h * .80), (r * .95, -h * .3), (r * .95, h * .3), (r * .93, h * .80),
               (r * .84, h * 1.04), (r * .66, h), (r * .58, h * .80)], 16, "y", color="rubber")
    for i in range(lugs):
        for s in BOTH:
            a = 360 * (i + (.25 if s > 0 else -.25)) / lugs
            w = TAU * r / lugs * .27
            y0, y1 = .01, h * 1.02
            low = [(-w * 1.2, y0), (w * .8, y0), (w * 1.5, y1), (-w * .5, y1)]
            rings = [[(x * f, s * y, r * q - (r * .035 if y > .1 else 0)) for x, y in low] for q, f in ((.90, 1.08), (.985, 1.0), (1.0, .86))]
            k.loft(rings, lambda co, nn, f: ("rubber", 1.35) if nn.z > .8 else "rubber", m=xf(rot=(0, a, 0)))
    for s in BOTH:
        rot = (-90 * s, 0, 0)
        k.revolve([(r * .64, h * .92), (r * .61, h * 1.03), (r * .55, h * 1.0), (r * .50, h * .62), (r * .30, h * .50), (r * .27, h * .80), (r * .20, h * .92), (0, h * .94)],
                  14, "z", rot=rot, bands=["light", "light", rim[0], (rim[0], .85), rim[0], rim[1], rim[1]])
        for i in range(spokes):
            a = TAU * i / spokes
            k.revolve([(r * .065, h * .54), (r * .055, h * .68), (0, h * .70)], 5, "z", color="light" if i == 0 else "dark",
                      m=xf(rot=rot) @ xf((r * .40 * math.cos(a), r * .40 * math.sin(a), 0)))
    return k.finish(ground=False, ao=.5, ao_dist=.16, top=0, grade=0, sharp=42)


def water(name, row, r, h, n=20):
    """The water itself. The game scales its height, so its pivot is at the bottom."""
    k = PaletteKit(name, row)
    k.revolve([(r * .95, 0), (r, .02), (r, h * .5), (r, h - .04), (r * .97, h - .012), (r * .86, h), (0, h - .012)], n, "z",
              bands=[("water", .72), ("water", .82), ("water", .95), "water", "foam", "foam"])
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=60)


def gauge(k, at, r, h, open_to, lid="paint2", cap="accent", m=None, n=20):
    """Holder for the water: a shell with a light inside that is open at the back, a foot ring and a lid. The water stands free
    inside, so its level shows without any glass."""
    m = (m or xf()) @ xf(at, (0, 0, 0))
    k.revolve([(r + .10, -.05), (r + .10, .02), (r + .075, .05), (r + .02, .05), (r + .01, .0)], n + 4, "z", color=lid, m=m)
    a = open_to
    prof = [(r + .025, .03), (r + .075, .03), (r + .075, h + .02), (r + .025, h + .02)]
    k.arc(prof, -a, a, n, lambda co, nn, f: "light" if nn.x * co.x + nn.y * co.y < 0 else "paint1", axis="z", m=m)
    for i in range(1, 4):                                   # level marks at both edges of the shell
        for s in BOTH:
            k.box((.012, .07, .022), (0, 0, 0), "accent", bevel=0, m=m @ xf((0, 0, h * i / 4), (0, 0, s * (a - 13))) @ xf((r + .022, 0, 0)))
    for s in BOTH:                                          # slim posts at the open side
        q = math.radians(180 - s * 38)
        k.tube([((r + .05) * math.cos(q), (r + .05) * math.sin(q), z) for z in (.03, h + .04)], .02, 6, "steel", caps=False, m=m)
    k.revolve([(r + .02, h), (r + .085, h + .005), (r + .10, h + .035), (r + .085, h + .075), (r * .72, h + .135), (r * .42, h + .155), (r * .40, h + .15)],
              n + 4, "z", bands=[lid, lid, "light", lid, lid, lid], m=m)
    k.revolve([(r * .42, h + .13), (r * .42, h + .20), (r * .34, h + .235), (0, h + .245)], 12, "z", color=cap, m=m)
    return k


def stack(k, path, r, m, tip="steel", shield="iron"):
    """Exhaust pipe with a heat shield and a flared end."""
    p = curve(path, 4)
    k.tube(p, r, 10, "steel", caps=False, m=m)
    a, b = p[len(p) // 5], p[len(p) * 3 // 5]
    k.tube([a, a.lerp(b, .04), a.lerp(b, .96), b], [r * 1.25, r * 1.5, r * 1.5, r * 1.25], 12, shield, m=m)
    for t in (.25, .5, .75):
        q = a.lerp(b, t)
        k.tube([q - (b - a).normalized() * .012, q + (b - a).normalized() * .012], r * 1.58, 12, "black", m=m)
    d = (p[-1] - p[-2]).normalized()
    k.tube([p[-1] - d * .01, p[-1] + d * .03, p[-1] + d * .06, p[-1] + d * .058, p[-1] + d * .02], [r, r * 1.35, r * 1.45, r * 1.1, r * .9], 10,
           lambda co, nn, f: tip, caps=False, m=m)
    k.tube([p[-1] + d * .018, p[-1] + d * .02], [r * .95, r * .95], 10, "black", m=m)


def hazard(k, length, height, thick, at, n=8, colors=("accent", "dark"), rot=(0, 0, 0), m=None):
    """Bar with slanted warning stripes, along y."""
    k.stripes(length, height, thick, n, height * .7, list(colors), .03, m=(m or xf()) @ xf(at, rot))


# ---- Badger: the balanced one -------------------------------------------
BADGER = [
    ("Wheel_FL", "SM_Badger_Wheel", (.50, -.58, .37), 180, .80, "wheel"), ("Wheel_FR", "SM_Badger_Wheel", (.50, .58, .37), 0, .80, "wheel"),
    ("Wheel_RL", "SM_Badger_Wheel", (-.62, -.66, .46), 180, 1, "wheel"), ("Wheel_RR", "SM_Badger_Wheel", (-.62, .66, .46), 0, 1, "wheel"),
    ("Drill_L", "SM_Badger_Auger", (1.10, -.60, -.08), 0, 1, "drill"), ("Drill_R", "SM_Badger_Auger", (1.10, .60, -.08), 70, 1, "drill"),
    ("Water", "SM_Badger_Water", (-.72, 0, 1.06), 0, 1, "water")]


def badger_body():
    k = PaletteKit("SM_Badger_Body", 0)
    # frame and tub
    k.box((1.9, .56, .26), (-.10, 0, .42), "dark", bevel=.05)
    k.hull([(-1.12, .86, .40, .74, .13), (-.90, .96, .46, .75, .15), (-.10, 1.00, .48, .75, .15), (.45, .96, .46, .75, .15), (.78, .82, .40, .73, .15), (.98, .62, .30, .70, .12)],
           "paint1", round_end=.07)
    k.hull([(-1.08, .90, .09, .985, .04), (-.30, .94, .09, .985, .04)], "dark", round_end=.02, seg=2)      # rear deck
    for s in BOTH:
        m = side(s)
        # mudguards: high round hips at the back
        k.fender((-.62, .47, .46), .535, .38, 8, 150, "paint1", .075, 13, m=m)
        k.fender((.50, .42, .37), .435, .33, 12, 164, "paint1", .065, 11, m=m)
        k.hull([(-.16, .13, .16, .56, .04), (.12, .13, .16, .56, .04)], "dark", m=m @ xf((0, .50, 0)), seg=2, round_end=.02)   # step
        for x in (-.09, .05):
            k.box((.05, .10, .014), (x, .50, .645), "accent", bevel=0, drop="-z", m=m)
        k.box((.50, .02, .055), (-.02, .505, .80), "light", bevel=.008, m=m)
        k.box((.30, .02, .035), (-.02, .505, .725), "accent", bevel=.006, m=m)
        # tail lamps in round housings on the hips
        k.revolve([(.15, -.16), (.165, -.05), (.16, .02), (.13, .03)], 16, "x", (-1.13, .40, .80), "paint2", (0, 0, 180), m=m)
        k.lamp((-1.155, .40, .80), .105, "red", m=m, rim="light")
        k.lamp((-1.14, .185, .80), .042, "amber", m=m, rim="dark", n=10)
        k.box((.035, .30, .27), (-1.16, .66, .37), "dark", rot=(0, -7, 0), bevel=.012, m=m)                     # mud flap
        k.box((.012, .22, .045), (-1.187, .66, .29), "light", rot=(0, -7, 0), bevel=0, m=m)
        stack(k, [(-.22, .40, .92), (-.23, .47, 1.08), (-.24, .49, 1.40), (-.30, .53, 1.62)], .05, m)
        # drill arm: a boom from the shoulder, its ram and hose
        k.hull([(0, .15, .20, 0, .05), (.22, .14, .19, 0, .05), (.50, .11, .14, 0, .04)], "paint2", m=m @ xf((.60, .47, 1.03), (0, -35, 11)), round_end=.03, seg=2)
        k.revolve([(.085, -.10), (.10, -.085), (.10, .085), (.085, .10), (0, .10)], 14, "y", (.63, .48, 1.03), "steel", m=m)
        k.tube([(.66, .42, .86), (.80, .46, 1.00)], .048, 10, "dark", m=m)
        k.tube([(.79, .457, .99), (.95, .505, 1.17)], .027, 8, "steel", m=m)
        k.tube(curve([(.52, .40, 1.05), (.66, .40, 1.34), (.90, .47, 1.56), (1.06, .56, 1.60)], 4), .021, 6, "black", caps=False, m=m)
        k.revolve([(.165, 1.27), (.215, 1.27), (.245, 1.30), (.245, 1.40), (.215, 1.43), (.165, 1.43)], 20, "z", (1.10, .60, 0), "paint2", closed=True, m=m)
        k.revolve([(.250, 1.33), (.262, 1.34), (.262, 1.36), (.250, 1.37)], 20, "z", (1.10, .60, 0), "light", m=m)
        for a in (20, 110, 200, 290):
            q = math.radians(a)
            k.bolt((1.10 + .205 * math.cos(q), .60 + .205 * math.sin(q), 1.425), m=m)
        # head lamps, only seen in the menu
        k.lamp((.93, .24, .80), .085, "lamp", (0, 0, 0), "light", m=m, n=14)
        k.tube(curve([(.46, .43, 1.24), (.50, .56, 1.28), (.49, .60, 1.34)], 3), .014, 5, "steel", m=m)
        k.hull([(1.30, .10, .05, .49, .02), (1.46, .10, .05, .49, .02)], "accent", axis="z", m=m @ xf((0, .60, 0)), round_end=.015, seg=2)

    # back: bumper, radiator, plate
    k.hull([(-.62, .13, .19, 0, .06), (.62, .13, .19, 0, .06)], "dark", m=xf((-1.17, 0, .47), (0, 0, 90)), round_end=.03, seg=2)
    hazard(k, 1.12, .12, .05, (-1.235, 0, .47), 9, ("paint1", "dark"))
    k.hull([(-1.19, .30, .22, .77, .04), (-1.08, .30, .22, .77, .04)], "dark", round_end=.02, seg=2)
    for i in range(3):
        k.box((.03, .24, .026), (-1.195, 0, .83 - .055 * i), "steel", bevel=.008)
    k.box((.02, .20, .05), (-1.20, 0, .665), "light", bevel=.008)
    k.tube(curve([(-1.20, -.06, .36), (-1.29, -.05, .33), (-1.31, 0, .32), (-1.29, .05, .33), (-1.20, .06, .36)], 3), .022, 6, "steel", closed=False)
    # front: grille like a smile
    for i in range(3):
        k.box((.03, .30 - .05 * i, .028), (.965 - .012 * i, 0, .76 - .05 * i), "dark", bevel=.008)

    # cab: dark glass, with the painted frame around it
    k.hull([(.96, .86, .84, .08, .16), (1.12, .86, .84, .08, .16), (1.44, .78, .74, .08, .16)], "glass", axis="z", round_end=.02, seg=3)
    k.hull([(.95, .92, .90, .08, .17), (1.12, .91, .89, .08, .17)], "paint1", axis="z", round_end=.03, seg=3)
    for x, y in ((.46, .37), (-.30, .37)):
        for s in BOTH:
            k.tube([(x + .01, s * (y + .03), 1.08), (x - (.05 if x > 0 else -.05), s * (y - .02), 1.46)], .042, 8, "paint1", caps=False)
    k.prism([(-.07, -.11), (.02, -.11), (.10, .11), (.01, .11)], .008, "x", (-.335, .16, 1.28), ("accent", 1), rot=(0, 8, 0))

    # hard hat
    hx, hz, ry = .08, 1.45, .90
    hat = (1, ry, 1)
    dome = [(.565 * math.cos(math.radians(a)) ** .80, .43 * math.sin(math.radians(a))) for a in (0, 10, 22, 35, 49, 63, 77)]
    k.revolve([(.585, .02), (.592, .03), (.592, .085), (.575, .10)], 32, "z", (hx, 0, hz), "accent", scale=hat)
    k.revolve([(r, z + .075) for r, z in dome] + [(0, .43 + .075)], 32, "z", (hx, 0, hz), "paint1", scale=hat, ao=False)
    rings = []
    for r, z in ((.55, -.03), (.68, -.045), (.715, -.03), (.72, -.005), (.70, .018), (.57, .045)):
        ring = []
        for i in range(36):
            a = TAU * i / 36
            peak = max(0, math.cos(a)) ** 1.6 * max(0, r - .55)
            ring.append(((r + peak * .95) * math.cos(a), r * ry * math.sin(a), z - peak * .16))
        rings.append(ring)
    k.loft(rings, "paint1", caps=False, m=xf((hx, 0, hz + .02)))
    for y, w, h in ((0, .10, .06), (.25, .05, .04), (-.25, .05, .04)):              # raised ribs
        q = math.sqrt(1 - (y / (.565 * ry)) ** 2)
        rings = []
        for i in range(17):
            a = math.radians(4 + 172 * i / 16)
            ca, sa = math.cos(a), math.sin(a)
            x, z = .565 * math.copysign(abs(ca) ** .80, ca) * q, .43 * sa * q + .075
            nx, nz = ca * .8, sa
            up = h * (.30 + .70 * smoothstep(0, .5, sa))
            rings.append([(x + d * nx, y + t * w, z + d * nz) for d, t in ((-.03, -1), (up * .7, -1), (up, -.6), (up, .6), (up * .7, 1), (-.03, 1))])
        k.loft(rings, "paint2", m=xf((hx, 0, hz)))
    k.revolve([(.115, 0), (.115, .05), (.09, .07)], 12, "x", (hx + .50, 0, hz + .20), "dark", (0, -28, 0))         # front lamp on the hat
    k.lamp((hx + .56, 0, hz + .23), .075, "lamp", (0, -28, 0), "steel")

    gauge(k, (-.72, 0, 1.05), .29, .56, 106)
    # toolbox, filler hose and bolts on the deck
    k.tube(curve([(-.42, .13, 1.62), (-.34, .22, 1.52), (-.34, .30, 1.20), (-.36, .34, 1.02)], 4), .028, 7, "black", caps=False)
    for x in (-1.02, -.45):
        for s in BOTH:
            k.bolt((x, s * .39, 1.028))
    return k.finish(ao=.55, ao_dist=.45, top=.06, grade=.12, sharp=38)


def auger(name, row, r=.30, top=1.86, horn=False, blades=("light", "paint2")):
    """Spiral drill with a pointed tip, cutting teeth and its motor on top. horn: it grows wider all the way up."""
    reach = (lambda t: r * (.36 + .64 * smoothstep(-.10, 1.05, t))) if horn else (lambda t: r * (.34 + .66 * smoothstep(-.03, .27, t)))
    k = PaletteKit(name, row)
    k.revolve([(0, 0), (.05, .09), (.105, .28), (.105, 1.50)], 12, "z", bands=["steel", "steel", "iron"])
    turns, z0, z1, per = 2.5, .14, 1.36, 16
    for start, c in zip((0, .5), blades):
        rings = []
        n = int(turns * per)
        for i in range(n + 1):
            t = i / n
            a = TAU * (start + turns * t)
            z = z0 + (z1 - z0) * t
            q = reach(t)
            th = .03 + .045 * smoothstep(0, .2, t)
            rings.append([(d * math.cos(a), d * math.sin(a), z + w) for d, w in
                          ((.09, -th * 1.6), (q - .02, -th), (q + .012, -th * .5), (q + .012, th * .5), (q - .02, th), (.09, th * 1.6))])
        k.loft(rings, lambda co, nn, f, c=c: ("steel" if math.hypot(co.x, co.y) > reach((co.z - z0) / (z1 - z0)) * .97 + .002 and abs(nn.z) < .5 else c))
        for i in range(3):                                      # hard metal teeth on the lowest turn
            t = .02 + .09 * i
            a = TAU * (start + turns * t)
            q = reach(t)
            k.box((.07, .05, .09), (0, 0, 0), "accent", bevel=.015, m=xf((q * math.cos(a), q * math.sin(a), z0 + (z1 - z0) * t - .03), (0, 0, math.degrees(a))))
    b = top - 1.44
    k.revolve([(.11, 1.42), (.15, 1.43), (.15, 1.46), (.20, 1.48), (.215, 1.51), (.215, 1.44 + b * .55), (.20, 1.44 + b * .60), (.17, 1.44 + b * .62), (.17, 1.44 + b * .74),
               (.19, 1.44 + b * .77), (.19, 1.44 + b * .86), (.14, top - .02), (0, top)], 20, "z",
              bands=["dark", "dark", "dark", "paint1", "paint1", "paint1", "dark", "dark", "light", "light", "dark", "dark"])
    for i in range(6):
        a = 360 * i / 6
        k.box((.03, .05, b * .40), (0, 0, 0), "paint2", bevel=.01, m=xf(rot=(0, 0, a)) @ xf((.215, 0, 1.50 + b * .24)))
    k.box((.22, .06, .03), (0, 0, top), "accent", bevel=.01, drop="-z")
    return k.finish(ground=False, ao=.55, ao_dist=.35, top=.05, grade=.05, sharp=42)


def badger():
    return [badger_body(), wheel("SM_Badger_Wheel", 0), auger("SM_Badger_Auger", 0), water("SM_Badger_Water", 0, .29, .55)]



# ---- Jackrabbit: the light one ------------------------------------------
JACKRABBIT = [
    ("Wheel_FL", "SM_Jackrabbit_Wheel", (.60, -.47, .29), 180, .60, "wheel"), ("Wheel_FR", "SM_Jackrabbit_Wheel", (.60, .47, .29), 0, .60, "wheel"),
    ("Wheel_RL", "SM_Jackrabbit_Wheel", (-.58, -.60, .48), 180, 1, "wheel"), ("Wheel_RR", "SM_Jackrabbit_Wheel", (-.58, .60, .48), 0, 1, "wheel"),
    ("Drill_L", "SM_Jackrabbit_Hammer", (1.06, -.34, .02), 0, 1, "hammer"), ("Drill_R", "SM_Jackrabbit_Hammer", (1.06, .34, .02), 0, 1, "hammer"),
    ("Water_L", "SM_Jackrabbit_Water", (-.80, -.20, .82), 0, 1, "water"), ("Water_R", "SM_Jackrabbit_Water", (-.80, .20, .82), 0, 1, "water")]


def jackrabbit_body():
    """A slim buggy with fat back tyres. The two hammers stand up in front like ears."""
    k = PaletteKit("SM_Jackrabbit_Body", 3)
    k.hull([(-.98, .34, .20, .44, .07), (.80, .30, .20, .42, .07)], "dark", round_end=.05)
    k.hull([(-1.00, .46, .26, .68, .12), (-.80, .62, .34, .68, .16), (-.20, .70, .38, .68, .18), (.30, .64, .36, .66, .17), (.70, .46, .28, .62, .13), (.92, .28, .18, .58, .08)],
           "paint1", round_end=.06, seg=4)
    k.hull([(-.30, .30, .05, .872, .02), (.50, .22, .05, .85, .02)], "paint2", round_end=.02, seg=2)
    # bubble cabin
    prof = [(1.0, 0), (.99, .18), (.93, .38), (.80, .58), (.60, .75), (.34, .87), (0, .92)]
    k.revolve([(r * .43, z * .62) for r, z in prof], 22, "z", (.06, 0, .82), scale=(1.12, .74, 1), bands=["glass"] * 6)
    k.revolve([(.44, -.02), (.475, 0), (.475, .055), (.44, .075)], 26, "z", (.06, 0, .82), "paint2", scale=(1.12, .76, 1))
    for y in (.0,):                                             # roll hoop over the cabin and its braces
        k.tube(curve([(-.24, -.38, .80), (-.24, -.37, 1.16), (-.22, -.24, 1.46), (-.22, .24, 1.46), (-.24, .37, 1.16), (-.24, .38, .80)], 4), .045, 10, "accent")
    for s in BOTH:
        m = side(s)
        k.tube(curve([(-.22, .22, 1.46), (.14, .19, 1.45), (.44, .19, 1.20), (.56, .20, .84)], 4), .034, 8, "accent", caps=False, m=m)
        # cycle mudguards that float over the back wheels
        k.fender((-.58, .435, .48), .545, .34, 28, 146, "paint1", .055, 11, lip="paint2", m=m)
        k.tube([(-.58, .30, .72), (-.58, .52, 1.04)], .03, 6, "steel", caps=False, m=m)
        k.fender((.60, .385, .29), .33, .20, 25, 140, "paint1", .045, 8, lip="paint2", m=m)
        k.tube([(.58, .14, .52), (.60, .40, .60)], .025, 6, "steel", caps=False, m=m)
        k.tube([(-.58, .10, .50), (-.58, .46, .48)], .055, 8, "iron", caps=False, m=m)
        k.tube([(.60, .10, .44), (.60, .40, .29)], .035, 8, "iron", caps=False, m=m)
        k.tube([(-.30, .30, .74), (-.56, .40, .54)], .045, 8, "accent", m=m)               # spring
        for i in range(4):
            k.revolve([(.06, -.012), (.072, 0), (.06, .012)], 9, "z", (-.36 - .05 * i, .323 + .02 * i, .694 - .04 * i), "steel", (52, 52, 0), m=m)
        # holders of the hammers
        k.hull([(.62, .10, .10, .72, .03), (.98, .12, .10, .92, .03)], "paint2", m=m @ xf((0, .27, 0), (0, 0, 6)), round_end=.02, seg=2)
        k.revolve([(.150, .90), (.185, .905), (.195, .93), (.195, 1.00), (.185, 1.025), (.150, 1.03)], 16, "z", (1.06, .34, 0), "accent", closed=True, m=m)
        k.tube(curve([(.44, .16, .86), (.62, .20, 1.24), (.84, .28, 1.32), (1.00, .32, 1.18)], 4), .019, 6, "black", caps=False, m=m)
        gauge(k, (-.80, .20, .81), .135, .56, 104, "paint2", "accent", m=m, n=14)
    # engine between the tanks, with an air intake and a tail pipe
    k.hull([(-1.06, .24, .26, .70, .05), (-.82, .26, .30, .70, .05)], "iron", round_end=.03, seg=2)
    k.revolve([(.10, -.02), (.125, 0), (.125, .07), (.105, .09), (.085, .03), (0, .03)], 16, "x", (-1.05, 0, .72), "steel", (0, 0, 180))
    for i in range(5):
        k.box((.012, .022, .15), (-1.095, 0, .72), "dark", (36 * i, 0, 0), bevel=0)
    k.lamp((-1.075, .235, .60), .075, "red", rim="paint2")
    k.lamp((-1.075, -.235, .60), .075, "red", rim="paint2")
    stack(k, [(-.92, 0, .86), (-1.0, 0, 1.0), (-.97, 0, 1.30), (-1.08, 0, 1.52)], .042, xf())
    k.tube(curve([(-1.02, -.40, .44), (-1.16, -.30, .43), (-1.18, 0, .43), (-1.16, .30, .43), (-1.02, .40, .44)], 4), .045, 10, "accent")
    k.box((.02, .22, .10), (-1.225, 0, .43), "paint2", bevel=.01)
    k.lamp((.93, 0, .60), .10, "lamp", (0, 0, 0), "paint2")
    # aerial with a little flag
    k.tube(curve([(-.46, .30, .86), (-.50, .32, 1.40), (-.60, .34, 1.86)], 3), .010, 5, "dark")
    k.loft([[(-.60, .335, 1.86), (-.59, .345, 1.86), (-.565, .345, 1.68), (-.575, .335, 1.68)], [(-.74, .35, 1.82), (-.74, .36, 1.82), (-.73, .36, 1.72), (-.73, .35, 1.72)],
            [(-.86, .33, 1.785), (-.86, .335, 1.785), (-.86, .335, 1.765), (-.86, .33, 1.765)]], "accent")
    return k.finish(ao=.55, ao_dist=.40, top=.06, grade=.12, sharp=40)


def jackrabbit_hammer():
    """Road hammer: chisel, sleeve, cylinder, and a long housing shaped like an ear, lined in pink at the back."""
    k = PaletteKit("SM_Jackrabbit_Hammer", 3)
    k.revolve([(0, 0), (.045, .13), (.050, .16), (.050, .46)], 8, "z", bands=["steel", "steel", "iron"])
    k.revolve([(.05, .42), (.085, .44), (.095, .47), (.095, .60), (.075, .62), (.075, .66), (.12, .68), (.135, .71), (.135, 1.16), (.12, 1.19), (0, 1.19)], 16, "z",
              bands=["dark", "dark", "accent", "dark", "steel", "dark", "paint2", "paint2", "paint2", "paint2"])
    for z in (.80, .87):
        k.revolve([(.136, z), (.143, z + .008), (.143, z + .022), (.136, z + .03)], 16, "z", color="accent")
    secs = [(1.13, .20, .19), (1.22, .27, .22), (1.42, .34, .22), (1.62, .335, .20), (1.80, .26, .17), (1.92, .16, .13), (1.97, .07, .07)]
    rings = [[(d / 2 * math.cos(a) - .03 * (z - 1.13), w / 2 * math.sin(a), z) for a in (TAU * i / 16 for i in range(16))] for z, w, d in secs]
    k.loft(rings, "paint1")
    inner = [(1.24, .13), (1.42, .20), (1.62, .195), (1.77, .13), (1.85, .04)]
    outline = []
    for sgn, seq in ((1, inner), (-1, inner[::-1])):
        for z, w in seq:
            q = next((a, b) for a, b in zip(secs, secs[1:]) if a[0] <= z <= b[0])
            t = (z - q[0][0]) / (q[1][0] - q[0][0])
            W, D = q[0][1] + (q[1][1] - q[0][1]) * t, q[0][2] + (q[1][2] - q[0][2]) * t
            outline.append((-D / 2 * math.sqrt(1 - min(.98, (w / W)) ** 2) - .03 * (z - 1.13) - .012, sgn * w / 2, z))
    k.loft([[(x + .03, y, z) for x, y, z in outline], outline, [(min(x, -.108 - .03 * (z - 1.13)) - .002, y * .55, 1.545 + (z - 1.545) * .72) for x, y, z in outline]], "extra")
    k.tube([(.0, -.21, 1.22), (.0, .21, 1.22)], .028, 8, "dark")
    for s in BOTH:
        k.tube([(0, s * .17, 1.22), (0, s * .27, 1.22)], .042, 8, "accent")
    return k.finish(ground=False, ao=.5, ao_dist=.25, top=.05, grade=.05, sharp=42)


def jackrabbit():
    return [jackrabbit_body(), wheel("SM_Jackrabbit_Wheel", 3, .48, .34, 8, ("paint2", "accent"), 4), jackrabbit_hammer(), water("SM_Jackrabbit_Water", 3, .135, .55, 14)]


# ---- Mammoth: the heavy one ---------------------------------------------
MAMMOTH = [("Drill", "SM_Mammoth_Drum", (1.06, 0, .33), 0, 1, "drum"), ("Water", "SM_Mammoth_Water", (-.66, 0, 1.20), 0, 1, "water")]
BELT = dict(mesh="SM_Mammoth_Link", side=.64, front=.46, back=-.86, height=.33, radius=.29, links=24)     # path of each track


def on_belt(t):
    """Place and pitch (degrees) on the track's path, for t from 0 to 1. The same path as UMachineDefinition's."""
    b = BELT
    flat, bend = b["front"] - b["back"], math.pi * b["radius"]
    d = (t % 1) * (2 * flat + 2 * bend)
    if d < flat:                                             # along the top, forwards
        return b["back"] + d, b["height"] + b["radius"], 0
    d -= flat
    if d < bend:
        a = d / b["radius"]
        return b["front"] + b["radius"] * math.sin(a), b["height"] + b["radius"] * math.cos(a), -math.degrees(a)
    d -= bend
    if d < flat:
        return b["front"] - d, b["height"] - b["radius"], -180
    a = (d - flat) / b["radius"]
    return b["back"] - b["radius"] * math.sin(a), b["height"] - b["radius"] * math.cos(a), -180 - math.degrees(a)


def mammoth_body():
    """Broad and high, on tracks, with ivory tusks that carry the milling drum."""
    k = PaletteKit("SM_Mammoth_Body", 6)
    k.hull([(-.98, .92, .34, .46, .06), (.62, .92, .34, .46, .06)], "dark", round_end=.05)
    k.hull([(-1.12, .92, .54, .88, .16), (-.90, 1.04, .62, .88, .18), (.20, 1.06, .62, .88, .18), (.60, .94, .52, .85, .17), (.80, .74, .40, .80, .14)], "paint1", round_end=.08, seg=4)
    b = BELT
    for s in BOTH:
        m = side(s)
        # track frame with road wheels, then the armour over the track
        k.hull([(b["back"] - .12, .20, .30, .33, .10), (b["front"] + .12, .20, .30, .33, .10)], "dark", m=m @ xf((0, .60, 0)), round_end=.08)
        for x, r in ((b["back"], .235), (b["front"], .235), (-.42, .15), (.02, .15)):
            k.revolve([(r, -.14), (r, .11), (r * .85, .13), (r * .75, .10), (r * .35, .10), (r * .30, .15), (0, .15)], 14, "z", m=m @ xf((x, .64, .33 if r > .2 else .21), (-90, 0, 0)),
                      bands=["iron", "iron", "accent", "paint2", "paint2", "accent"])
        k.hull([(-1.20, .36, .10, .775, .045), (.70, .36, .10, .775, .045)], "paint2", m=m @ xf((0, .66, 0)), round_end=.04)
        k.arc([(.50, .48), (.565, .48), (.565, .84), (.50, .84)], 118, 168, 5, "paint2", m=m @ xf((-.86, 0, .295)))
        k.box((1.70, .03, .07), (-.24, .845, .775), "accent", bevel=.01, m=m)
        for x in (-1.0, -.6, -.2, .2, .5):
            k.bolt((x, .70, .826), r=.03, m=m)
        k.lamp((-1.20, .30, .84), .10, "red", m=m, rim="light")
        k.box((.05, .30, .09), (-1.235, .66, .70), "amber", bevel=.02, m=m, glow=True)
        # tusks: from the shoulder up, forwards and down to the axle of the drum
        p = curve([(.22, .60, 1.02), (.44, .74, 1.36), (.78, .84, 1.42), (1.06, .87, 1.12), (1.12, .87, .70), (1.06, .86, .36)], 5)
        k.tube(p, taper(.125, .070, len(p)), 12, "light", m=m)
        k.revolve([(.15, -.05), (.175, -.03), (.175, .07), (.15, .09)], 16, "z", (.20, .59, 1.00), "accent", (-18, 34, 0), m=m)
        k.revolve([(.13, 0), (.14, .015), (.14, .05), (.11, .075), (0, .08)], 14, "z", (1.06, .86, .33), "accent", (-90, 0, 0), m=m)
        # fat exhausts behind the cab
        stack(k, [(-.16, .42, 1.14), (-.16, .45, 1.34), (-.17, .46, 1.62), (-.24, .50, 1.86)], .070, m)
        k.lamp((.44, .26, 1.90), .055, "lamp", (0, 0, 0), "dark", m=m, n=10)
        k.box((.05, .18, .15), (.77, .24, .90), "dark", bevel=.02, m=m)
        k.lamp((.79, .24, .90), .06, "lamp", (0, 0, 0), "accent", m=m, n=12)
        for z in (1.03, .94, .85):                             # vents on the flanks
            k.box((.36, .02, .035), (-.62, .525, z), "dark", bevel=.006, m=m)
    # cab
    k.hull([(1.16, .72, .62, .30, .14), (1.62, .66, .54, .28, .14)], "glass", axis="z", round_end=.02)
    k.hull([(1.12, .80, .70, .30, .15), (1.30, .78, .68, .30, .15)], "paint1", axis="z", round_end=.03)
    for x in (.55, .05):
        for s in BOTH:
            k.tube([(x, s * .32, 1.26), (x - (.02 if x > .3 else -.02), s * .29, 1.66)], .045, 8, "paint1", caps=False)
    k.hull([(1.62, .84, .74, .30, .18), (1.72, .84, .74, .30, .18), (1.80, .62, .54, .30, .18)], "paint2", axis="z", round_end=.03)
    k.hull([(-.34, .10, .08, 0, .03), (.34, .10, .08, 0, .03)], "dark", m=xf((.40, 0, 1.86), (0, 0, 90)), round_end=.02, seg=2)
    k.revolve([(.11, 1.79), (.115, 1.83), (.09, 1.85)], 12, "z", (.14, 0, 0), "dark")
    k.revolve([(.082, 1.84), (.085, 1.92), (.06, 1.965), (0, 1.98)], 12, "z", (.14, 0, 0), "amber", glow=True)
    # water: a wide tank with a window at the back
    k.hull([(1.13, .98, .66, -.66, .15), (1.215, .98, .66, -.66, .15)], "accent", axis="z", round_end=.025)
    k.hull([(1.70, .98, .66, -.66, .15), (1.78, .98, .66, -.66, .15), (1.84, .74, .46, -.66, .15)], "paint2", axis="z", round_end=.025)
    k.box((.06, .74, .52), (-.385, 0, 1.46), lambda co, nn, f: "light" if nn.x < 0 else "paint1", bevel=.01)
    for s in BOTH:
        k.box((.38, .06, .52), (-.54, s * .435, 1.46), lambda co, nn, f, s=s: "light" if nn.y * s < 0 else "paint1", bevel=.01)
        k.tube([(-.93, s * .42, 1.20), (-.93, s * .42, 1.72)], .035, 8, "steel", caps=False)
        for i in range(1, 4):
            k.box((.02, .08, .022), (-.735, s * .43, 1.21 + .125 * i), "accent", bevel=0)
    k.revolve([(.11, 1.82), (.11, 1.90), (.085, 1.93), (0, 1.94)], 12, "z", (-.66, .16, 0), "accent")
    # hood over the drum, held by the tusks, and a hose like a trunk
    k.arc([(.47, -.80), (.53, -.80), (.545, 0), (.53, .80), (.47, .80)], 48, 168, 12, "paint1", m=xf((1.06, 0, .33)))
    k.arc([(.46, -.82), (.56, -.82), (.56, -.76), (.46, -.76)], 46, 170, 12, "accent", m=xf((1.06, 0, .33)))
    k.arc([(.46, .76), (.56, .76), (.56, .82), (.46, .82)], 46, 170, 12, "accent", m=xf((1.06, 0, .33)))
    p = curve([(.74, 0, 1.02), (.98, 0, 1.20), (1.26, 0, 1.12), (1.34, 0, .88), (1.30, 0, .74)], 4)
    k.tube(p, [.105 if i % 2 else .088 for i in range(len(p))], 12, "paint2")
    # back: bumper and radiator
    k.hull([(-.50, .12, .20, 0, .05), (.50, .12, .20, 0, .05)], "dark", m=xf((-1.17, 0, .50), (0, 0, 90)), round_end=.03, seg=2)
    hazard(k, .92, .13, .05, (-1.235, 0, .50), 7, ("accent", "dark"))
    k.hull([(-1.17, .34, .24, .86, .04), (-1.06, .34, .24, .86, .04)], "dark", round_end=.02, seg=2)
    for i in range(3):
        k.box((.03, .28, .03), (-1.175, 0, .925 - .06 * i), "steel", bevel=.008)
    return k.finish(ao=.55, ao_dist=.45, top=.06, grade=.12, sharp=38)


def mammoth_drum():
    """Milling drum along y. Its cutters form two spirals that meet in the middle."""
    k = PaletteKit("SM_Mammoth_Drum", 6)
    k.revolve([(0, -.74), (.27, -.74), (.30, -.71), (.30, .71), (.27, .74), (0, .74)], 20, "y", bands=["dark", "steel", "iron", "steel", "dark"])
    for s in BOTH:
        for start in (0, .5):
            n = 11
            for i in range(n):
                t = (i + .5) / n
                a = 360 * (start + t * 1.15)
                y = s * (.02 + .68 * t)
                m = xf(rot=(0, -a, 0)) @ xf((.30, y, 0), (0, 0, 0))
                k.box((.10, .085, .13), (.02, 0, 0), "accent" if i % 2 else "light", bevel=.012, taper=(.9, .8), m=m)
                k.revolve([(.035, 0), (.028, .05), (0, .095)], 6, "z", bands=["iron", "steel"], m=m @ xf((.045, 0, .035), (0, 48, 0)))
    return k.finish(ground=False, ao=.5, ao_dist=.15, top=0, grade=0, sharp=42)


def mammoth_link():
    k = PaletteKit("SM_Mammoth_Link", 6)
    k.box((.178, .34, .045), (0, 0, 0), "rubber", bevel=.012)
    k.box((.045, .35, .045), (0, 0, .035), "iron", bevel=.012, drop="-z")
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0)


def mammoth_water():
    k = PaletteKit("SM_Mammoth_Water", 6)
    k.hull([(0, .76, .44, 0, .10), (.03, .77, .45, 0, .10), (.25, .77, .45, 0, .10), (.44, .77, .45, 0, .10), (.49, .74, .42, 0, .10)],
           lambda co, nn, f: ("water", (.72, .82, .95, 1)[min(f, 3)]) if nn.z < .8 else "foam", axis="z", round_end=0)
    return k.finish(ground=False, cull=False, ao=0, top=0, grade=0, sharp=60)


def mammoth():
    return [mammoth_body(), mammoth_drum(), mammoth_link(), mammoth_water()]


# ---- Camel: the water carrier -------------------------------------------
CAMEL = [
    ("Wheel_FL", "SM_Camel_Wheel", (.44, -.60, .38), 180, .95, "wheel"), ("Wheel_FR", "SM_Camel_Wheel", (.44, .60, .38), 0, .95, "wheel"),
    ("Wheel_ML", "SM_Camel_Wheel", (-.20, -.62, .38), 180, .95, "wheel"), ("Wheel_MR", "SM_Camel_Wheel", (-.20, .62, .38), 0, .95, "wheel"),
    ("Wheel_RL", "SM_Camel_Wheel", (-.86, -.62, .38), 180, .95, "wheel"), ("Wheel_RR", "SM_Camel_Wheel", (-.86, .62, .38), 0, .95, "wheel"),
    ("Drill", "SM_Camel_Drum", (1.08, 0, .34), 0, 1, "drum"),
    ("Water_B", "SM_Camel_Water", (-.78, 0, 1.00), 0, 1, "water"), ("Water_F", "SM_Camel_Water", (-.04, 0, 1.20), 0, 1, "water")]


def camel_body():
    """A long six-wheeler with two humps of water. In front a boom rises like a neck, with a lamp for a head."""
    k = PaletteKit("SM_Camel_Body", 9)
    k.box((2.0, .60, .24), (-.18, 0, .42), "dark", bevel=.05)
    k.hull([(-1.16, .72, .34, .74, .12), (-1.00, .86, .42, .74, .15), (.30, .88, .44, .76, .16), (.66, .74, .40, .76, .15), (.84, .52, .28, .72, .11)], "paint1", round_end=.07)
    k.hull([(-1.12, .80, .10, .95, .04), (-.40, .84, .10, .95, .04)], "paint2", round_end=.02, seg=2)
    k.hull([(-.42, .84, .26, 1.03, .08), (.40, .80, .26, 1.03, .08)], "paint2", round_end=.04, seg=3)
    # saddle blanket between the humps, hanging over the sides
    k.hull([(-.50, .92, .08, 1.10, .03), (-.34, .92, .08, 1.19, .03)], "accent", round_end=.02, seg=2)
    for s in BOTH:
        m = side(s)
        k.box((.34, .06, .42), (-.42, .445, .92), "accent", bevel=.012, m=m)
        k.box((.36, .040, .05), (-.42, .460, .80), "light", bevel=0, m=m)
        for i in range(4):
            k.box((.05, .03, .08), (-.55 + .087 * i, .455, .68), "light", bevel=0, m=m)
        for x in (.44, -.20, -.86):                             # one mudguard over each wheel
            k.fender((x, .44, .38), .425, .34, 28, 152, "paint1", .06, 10, lip="paint2", m=m)
        k.revolve([(.14, -.14), (.155, -.05), (.15, .02), (.12, .03)], 16, "x", (-1.17, .30, .74), "paint2", (0, 0, 180), m=m)
        k.lamp((-1.195, .30, .74), .10, "red", m=m, rim="light")
        k.lamp((-1.19, .52, .74), .045, "amber", m=m, rim="dark", n=10)
        stack(k, [(.22, .36, 1.12), (.22, .42, 1.28), (.21, .44, 1.52), (.14, .47, 1.70)], .042, m)
        # arms that hold the saw
        k.hull([(.50, .12, .18, .62, .04), (.86, .11, .15, .52, .04), (1.10, .10, .16, .34, .04)], "paint2", m=m @ xf((0, .60, 0)), round_end=.04, seg=2)
        k.revolve([(.12, 0), (.13, .015), (.13, .05), (.10, .07), (0, .075)], 14, "z", (1.08, .655, .34), "accent", (-90, 0, 0), m=m)
        k.tube([(.58, .40, .92), (.92, .56, .56)], .035, 8, "steel", m=m)
    gauge(k, (-.78, 0, .99), .33, .46, 108, "paint2", "accent")
    gauge(k, (-.04, 0, 1.19), .33, .46, 108, "paint2", "accent")
    # neck, head with lamp and ears, and bridle
    p = curve([(.52, 0, .98), (.80, 0, 1.10), (.92, 0, 1.40), (.86, 0, 1.74), (.96, 0, 1.96)], 5)
    k.tube(p, taper(.17, .095, len(p)), 12, "paint1")
    for t in (.35, .65):
        q = p[int(t * len(p))]
        k.revolve([(.145, -.03), (.165, 0), (.145, .03)], 14, "z", tuple(q), "accent")
    k.hull([(.84, .24, .22, 1.99, .07), (1.02, .26, .24, 1.99, .08), (1.24, .20, .17, 1.94, .06), (1.32, .17, .13, 1.93, .05)], "paint1", round_end=.04, seg=3)
    for s in BOTH:
        k.tube([(.88, s * .09, 2.06), (.84, s * .17, 2.19)], [.045, .018], 7, "paint2")
        k.lamp((1.10, s * .125, 2.03), .045, "lamp", (0, 0, s * 70), "dark", n=10)
        k.tube(curve([(1.20, s * .10, 1.94), (.98, s * .24, 1.52), (.60, s * .30, 1.12)], 4), .013, 5, "dark", caps=False)
    k.lamp((1.35, 0, 1.94), .06, "lamp", (0, 0, 0), "steel", n=12)
    # little cabin in the bow
    k.hull([(.78, .62, .50, .52, .10), (1.10, .56, .42, .50, .10)], "glass", axis="z", round_end=.02, seg=3)
    k.hull([(1.09, .66, .52, .50, .10), (1.15, .60, .46, .50, .10)], "paint2", axis="z", round_end=.02, seg=3)
    # hood over the saw, bumper, radiator
    k.arc([(.47, -.54), (.52, -.54), (.53, 0), (.52, .54), (.47, .54)], 62, 160, 10, "paint1", m=xf((1.08, 0, .34)))
    k.hull([(-.56, .12, .18, 0, .05), (.56, .12, .18, 0, .05)], "dark", m=xf((-1.19, 0, .46), (0, 0, 90)), round_end=.03, seg=2)
    hazard(k, 1.02, .11, .05, (-1.25, 0, .46), 9, ("light", "dark"))
    for i in range(3):
        k.box((.03, .24, .026), (-1.165, 0, .82 - .055 * i), "steel", bevel=.008)
    return k.finish(ao=.55, ao_dist=.42, top=.06, grade=.12, sharp=38)


def camel_drum():
    """Four saw blades on one axle."""
    k = PaletteKit("SM_Camel_Drum", 9)
    k.revolve([(0, -.60), (.09, -.60), (.09, .60), (0, .60)], 12, "y", color="iron")
    for j, y in enumerate((-.48, -.16, .16, .48)):
        k.revolve([(.09, y - .06), (.15, y - .06), (.16, y - .025), (.33, y - .022), (.33, y + .022), (.16, y + .025), (.15, y + .06), (.09, y + .06)], 24, "y",
                  bands=["dark", "accent", "steel", "light", "steel", "accent", "dark"])
        for i in range(12):
            k.box((.075, .062, .075), (0, 0, 0), "accent" if i % 3 == 0 else "light", bevel=0, taper=(.75, .9), m=xf(rot=(0, 30 * i + 7 * j, 0)) @ xf((.345, y, 0), (0, 22, 0)))
    return k.finish(ground=False, ao=.5, ao_dist=.15, top=0, grade=0, sharp=42)


def camel():
    return [camel_body(), wheel("SM_Camel_Wheel", 9, .40, .30, 8, ("paint2", "accent"), 6), camel_drum(), water("SM_Camel_Water", 9, .33, .46)]


# ---- Rhino: tough and thirsty --------------------------------------------
RHINO = [
    ("Wheel_FL", "SM_Rhino_Wheel", (.42, -.64, .45), 180, 1, "wheel"), ("Wheel_FR", "SM_Rhino_Wheel", (.42, .64, .45), 0, 1, "wheel"),
    ("Wheel_RL", "SM_Rhino_Wheel", (-.66, -.66, .45), 180, 1, "wheel"), ("Wheel_RR", "SM_Rhino_Wheel", (-.66, .66, .45), 0, 1, "wheel"),
    ("Drill", "SM_Rhino_Auger", (1.12, 0, -.08), 0, 1, "drill"), ("Water", "SM_Rhino_Water", (-.80, 0, 1.16), 0, 1, "water")]


def rhino_body():
    """Low and broad under plates of armour, with one huge drill for a horn."""
    k = PaletteKit("SM_Rhino_Body", 60)
    k.box((1.8, .60, .28), (-.14, 0, .44), "dark", bevel=.05)
    k.hull([(-1.14, .84, .46, .78, .14), (-.92, .98, .56, .80, .18), (.10, 1.00, .58, .80, .18), (.52, .86, .52, .78, .16), (.76, .60, .40, .74, .12)], "paint1", round_end=.08, seg=4)
    # overlapping plates over the back, each a little higher than the last
    for x, w, z in ((.38, .92, 1.03), (.02, 1.00, 1.10), (-.34, 1.04, 1.13)):
        k.hull([(x - .20, w * .95, .20, z, .08), (x, w, .24, z + .02, .10), (x + .24, w * .90, .16, z - .04, .07)], "paint2", round_end=.04, seg=3)
        for s in BOTH:
            k.bolt((x - .08, s * w * .36, z + .13), r=.032)
    # cabin between the plates and the drill
    k.hull([(1.10, .62, .56, .16, .12), (1.44, .54, .46, .14, .12)], "glass", axis="z", round_end=.02, seg=3)
    k.hull([(1.43, .70, .60, .14, .12), (1.52, .66, .56, .14, .12), (1.56, .50, .42, .14, .10)], "paint1", axis="z", round_end=.03, seg=3)
    for s in BOTH:
        m = side(s)
        k.tube([(-.08, .29, 1.12), (-.05, .26, 1.45)], .04, 8, "paint1", caps=False, m=m)
        k.fender((-.66, .47, .45), .52, .38, 14, 160, "paint1", .085, 12, lip="light", m=m)
        k.fender((.42, .46, .45), .52, .36, 18, 158, "paint1", .085, 12, lip="light", m=m)
        k.hull([(-.24, .10, .20, .56, .04), (.02, .10, .20, .56, .04)], "accent", m=m @ xf((0, .56, 0)), seg=2, round_end=.02)
        # ears: two funnels on the roof
        k.revolve([(.05, 0), (.075, .05), (.12, .22), (.13, .30), (.10, .29), (.06, .12), (0, .10)], 12, "z", (.02, .23, 1.55), bands=["dark", "paint1", "paint1", "light", "extra", "extra"], rot=(-24, 0, 0), m=m)
        k.revolve([(.16, -.16), (.175, -.05), (.17, .02), (.14, .03)], 16, "x", (-1.17, .36, .84), "paint2", (0, 0, 180), m=m)
        k.lamp((-1.195, .36, .84), .115, "red", m=m, rim="light")
        k.box((.03, .16, .05), (-1.17, .60, .84), "amber", bevel=.01, m=m, glow=True)
        # the frame of the horn: two thick arms to its collar
        k.hull([(.52, .16, .24, .94, .05), (.86, .15, .22, 1.12, .05), (1.06, .12, .18, 1.22, .05)], "paint1", m=m @ xf((0, .36, 0), (0, 0, -5)), round_end=.04, seg=3)
        k.tube([(.60, .28, .72), (.94, .38, 1.04)], .045, 8, "steel", m=m)
        k.lamp((.80, .20, .80), .085, "lamp", (0, 0, 0), "light", m=m, n=14)
        k.tube(curve([(.30, .22, 1.24), (.56, .24, 1.56), (.84, .20, 1.66), (1.02, .12, 1.58)], 4), .024, 6, "black", caps=False, m=m)
    k.revolve([(.27, 1.12), (.33, 1.12), (.37, 1.16), (.37, 1.29), (.33, 1.33), (.27, 1.33)], 24, "z", (1.12, 0, 0), "paint2", closed=True)
    k.revolve([(.375, 1.20), (.39, 1.21), (.39, 1.24), (.375, 1.25)], 24, "z", (1.12, 0, 0), "accent")
    gauge(k, (-.80, 0, 1.15), .25, .42, 106, "light", "accent")
    # back: heavy bumper with two hooks
    k.hull([(-.66, .15, .22, 0, .06), (.66, .15, .22, 0, .06)], "dark", m=xf((-1.18, 0, .48), (0, 0, 90)), round_end=.03, seg=2)
    hazard(k, 1.10, .14, .05, (-1.255, 0, .48), 8, ("accent", "dark"))
    k.hull([(-1.20, .30, .22, .84, .04), (-1.08, .30, .22, .84, .04)], "dark", round_end=.02, seg=2)
    for i in range(3):
        k.box((.03, .24, .028), (-1.205, 0, .90 - .058 * i), "steel", bevel=.008)
    return k.finish(ao=.55, ao_dist=.45, top=.06, grade=.12, sharp=38)


def rhino():
    return [rhino_body(), wheel("SM_Rhino_Wheel", 60, .45, .36, 8, ("paint1", "accent"), 5), auger("SM_Rhino_Auger", 60, .60, 1.90, True, ("light", "paint1")), water("SM_Rhino_Water", 60, .25, .42)]


# ---- list ----------------------------------------------------------------
def belt(name):
    """The links of both tracks, for the preview."""
    if name != "Mammoth":
        return []
    out = []
    for s in BOTH:
        for i in range(BELT["links"]):
            x, z, pitch = on_belt(i / BELT["links"])
            out.append((f"Link{pitch}", BELT["mesh"], (x, s * BELT["side"], z), 0, 1, "link"))
    return out


def pitch_of(part, kind):
    return float(part[4:]) if kind == "link" else 0


ROSTER = {"Badger": (BADGER, badger, 0), "Jackrabbit": (JACKRABBIT, jackrabbit, 9), "Mammoth": (MAMMOTH, mammoth, 18),
          "Camel": (CAMEL, camel, 27), "Rhino": (RHINO, rhino, 36)}    # name: (parts, build, row in the .blend)
