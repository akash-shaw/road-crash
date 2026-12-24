"""The drilling machine: body, wheel, auger and water tank."""
import math

from kit import *

# Assembled positions relative to the body pivot, metres
WHEELS = [(.38, .57, .38), (.38, -.57, .38), (-.78, .57, .38), (-.78, -.57, .38)]
AUGERS = [(1.10, .655, -.08), (1.10, -.655, -.08)]
TANK = (-.80, 0, 1.0)


def body():
    k = Kit("SM_Drill_Body")
    # chassis and hull
    k.box((1.95, .72, .30), (-.12, 0, .40), CHARCOAL, bevel=.05)
    k.box((2.06, .76, .42), (-.16, 0, .68), YELLOW, bevel=.08, seg=2)
    k.box((2.02, 1.06, .20), (-.16, 0, .89), YELLOW, bevel=.06, seg=2)
    k.box((.92, .98, .05), (-.76, 0, .985), CHARCOAL, bevel=.02)          # rear deck plate
    # nose, headlights, smiling grille
    k.box((.42, .80, .36), (.80, 0, .82), YELLOW, bevel=.10, seg=2, taper=(.6, .9), shift=(-.07, 0))
    k.box((.06, .46, .14), (1.0, 0, .74), CHARCOAL, bevel=.025)
    for s in (1, -1):
        k.revolve([(.11, 0), (.12, .03), (.10, .07), (.075, .07), (0, .085)], 12, "x", (.97, s * .30, .88),
                  bands=[CHARCOAL, CHARCOAL, CREAM, CREAM])

    for s in (1, -1):
        m = Matrix.Diagonal((1, s, 1, 1))
        # chunky fenders over the wheels
        for x, y, z in (WHEELS[0], WHEELS[2]):
            out, inn, a0, a1, n = .55, .43, 4, 176, 12
            pts = [(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * out,
                    math.sin(math.radians(a0 + (a1 - a0) * i / n)) * out) for i in range(n + 1)]
            pts += [(math.cos(math.radians(a1 - (a1 - a0) * i / n)) * inn,
                     math.sin(math.radians(a1 - (a1 - a0) * i / n)) * inn) for i in range(n + 1)]
            k.prism(pts, .30, "y", (x, .50, z), ORANGE, bevel=.035, seg=2, m=m)
        # side sill with teal stripe between the wheels, and a step
        k.box((.34, .16, .13), (-.20, .52, .56), CHARCOAL, bevel=.03, m=m)
        k.box((.72, .025, .07), (-.18, .535, .90), TEAL, bevel=.01, m=m)
        # tail light pods on the rear beam
        k.revolve([(.135, -.02), (.15, .03), (.135, .07), (.115, .07), (.115, .045)], 18, "x", (-1.215, .47, .84),
                  rot=(0, 0, 180), color=CREAM, m=m)
        k.revolve([(.115, .035), (.112, .065), (.085, .092), (.045, .105), (0, .108)], 18, "x", (-1.215, .47, .84),
                  rot=(0, 0, 180), bands=["#D92B2F", "#F23B3A", "#FF5C50", "#FF8C78"], m=m, glow=True)
        # exhaust stacks
        p = [(-.50, .50, .94), (-.50, .52, 1.12), (-.50, .52, 1.44), (-.56, .55, 1.60)]
        k.tube(p, [.055, .055, .055, .06], 10, "#59616F", m=m)
        k.revolve([(.085, 0), (.085, .22), (.075, .24), (.055, .24)], 12, "z", (-.50, .52, 1.14), CREAM, m=m)
        k.revolve([(.055, 0), (.078, .02), (.082, .09), (.06, .09), (.05, .0)], 10, "z", (-.553, .547, 1.575),
                  rot=(0, -20, 0), bands=[ORANGE, ORANGE, ORANGE, "#15181F"], m=m)
        k.revolve([(.10, 0), (.10, .05), (.08, .07), (.05, .07)], 12, "z", (-.50, .505, .96), CHARCOAL, m=m)
        # yoke arm, piston and auger clamp
        k.box((.22, .16, .34), (.60, .47, 1.12), ORANGE, bevel=.04, seg=2, m=m)
        k.tube([(.56, .50, 1.18), (.76, .56, 1.36), (1.02, .64, 1.46)], [.085, .08, .07], 8, ORANGE, m=m)
        k.tube([(.60, .56, 1.00), (.80, .60, 1.17)], .05, 8, CHARCOAL, m=m)
        k.tube([(.78, .60, 1.15), (.98, .645, 1.36)], .03, 6, STEEL, m=m)
        k.revolve([(.155, 1.405), (.215, 1.405), (.235, 1.425), (.235, 1.495), (.215, 1.515), (.155, 1.515)], 16, "z",
                  (1.10, .655, 0), ORANGE, closed=True, m=m)
        # cab side window with a painted glint
        win = [(-.36, -.17), (.30, -.17), (.36, -.12), (.27, .17), (-.32, .17), (-.36, .13)]
        k.prism(win, .05, "y", (.12, .425, 1.27), GLASS, rot=(4.5, 0, 0), bevel=.012, m=m)
        k.prism([(-.02, -.13), (.08, -.13), (.18, .13), (.08, .13)], .012, "y", (.10, .455, 1.27), "#6FA9C9",
                rot=(4.5, 0, 0), m=m)
        # mirrors
        k.tube([(.52, .42, 1.30), (.56, .60, 1.34)], .018, 5, CHARCOAL, m=m)
        k.box((.05, .10, .17), (.56, .62, 1.36), TEAL, bevel=.02, m=m)

    # rear beam, hatch and bumper
    k.box((.14, 1.24, .26), (-1.19, 0, .84), YELLOW, bevel=.05, seg=2)
    k.box((.05, .50, .17), (-1.255, 0, .845), CREAM, bevel=.018)
    k.prism(drop_outline(.045, 10), .014, "x", (-1.283, 0, .83), TEAL)
    for s in (1, -1):
        k.revolve([(.022, 0), (.018, .014), (0, .016)], 6, "x", (-1.279, s * .20, .845), rot=(0, 0, 180), color=CHARCOAL)
    for i in range(3):
        k.box((.05, .44, .035), (-1.20, 0, .665 - .055 * i), CHARCOAL, bevel=.012)
    k.stripes(.96, .15, .12, 8, .10, [ORANGE, CREAM], .03, m=xf((-1.225, 0, .425)))
    k.box((.14, .14, .09), (-1.24, 0, .31), CHARCOAL, bevel=.025)

    # cab
    k.box((.98, .92, .62), (.13, 0, 1.25), YELLOW, bevel=.09, seg=2, taper=(.90, .88))
    k.prism(rounded_rect(.60, .30, .07, 3), .05, "x", (-.335, 0, 1.29), GLASS, rot=(0, 4.5, 0), bevel=.012)
    k.prism([(-.10, -.12), (.0, -.12), (.10, .12), (0, .12)], .012, "x", (-.363, .12, 1.29), "#6FA9C9", rot=(0, 4.5, 0))
    k.prism(rounded_rect(.68, .32, .07, 3), .05, "x", (.595, 0, 1.29), GLASS, rot=(0, -4.5, 0), bevel=.012)

    # hard hat roof
    hx, hz = .12, 1.45
    hat = (1.0, .90, 1.0)
    dome = [(.60 * math.cos(math.radians(a)) ** .85, .40 * math.sin(math.radians(a))) for a in (0, 14, 30, 47, 65, 80)]
    k.revolve([(.625, 0), (.625, .065), (.60, .075)], 24, "z", (hx, 0, hz + .03), TEAL, scale=hat)
    k.revolve([(r, z + .09) for r, z in dome] + [(0, .49)], 24, "z", (hx, 0, hz), YELLOW, scale=hat, ao=False)
    bm = bmesh.new()                                     # brim with a peak at the front
    prof = [(.60, -.015), (.715, -.03), (.745, -.01), (.74, .02), (.625, .045)]
    n = 28
    rings = []
    for r, z in prof:
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            f = max(0, math.cos(a)) ** 1.5 * (r - .60)
            ring.append(bm.verts.new(((r + f * .9) * math.cos(a), r * .90 * math.sin(a), z - f * .12)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    k.add(bm, YELLOW, xf((hx, 0, hz + .02)), outward=False)
    for y, w, h, c in ((0, .085, .055, ORANGE), (.235, .045, .035, ORANGE), (-.235, .045, .035, ORANGE)):
        bm = bmesh.new()                                 # raised ribs along the shell
        q = math.sqrt(1 - (y / .56) ** 2)
        rows = []
        steps = 12
        for i in range(steps + 1):
            a = math.radians(6 + 168 * i / steps)
            ca, sa = math.cos(a), math.sin(a)
            r = .60 * math.copysign(abs(ca) ** .85, ca) * q
            z = .40 * sa * q + .09
            nx, nz = ca * .75, sa
            fade = h * (.35 + .65 * min(1, sa * 2.2))
            row = [(r - .02 * nx, y - w, z - .02 * nz), (r + fade * nx, y - w * .62, z + fade * nz),
                   (r + fade * nx, y + w * .62, z + fade * nz), (r - .02 * nx, y + w, z - .02 * nz)]
            rows.append([bm.verts.new(p) for p in row])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.add(bm, c, xf((hx, 0, hz)))

    # open cage for the water tank
    tx, tz = TANK[0], TANK[2]
    k.revolve([(.40, tz - .02), (.40, tz + .035), (.375, tz + .055), (.325, tz + .055), (.325, tz - .01)], 24, "z",
              (tx, 0, 0), ORANGE)
    R = .375
    for a in (45, 135, 225, 315):
        x, y = tx + R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
        k.tube([(x, y, tz + .03), (x, y, tz + .46)], .032, 8, CHARCOAL, caps=False)
        k.revolve([(.05, 0), (.05, .03), (.03, .05), (0, .055)], 8, "z", (x, y, tz + .49), CREAM)
    k.tube([(tx + R * math.cos(2 * math.pi * i / 24), R * math.sin(2 * math.pi * i / 24), tz + .46) for i in range(24)],
           .042, 8, CREAM, closed=True)
    k.tube([(tx + R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), tz + .235) for a in range(45, 316, 18)],
           .024, 6, CHARCOAL, caps=False)
    return k.finish(ao=.55, ao_dist=.45, top=.06, grade=.12)


def wheel():
    k = Kit("SM_Drill_Wheel")
    tyre = "#3A4150"
    k.revolve([(.20, -.125), (.25, -.155), (.315, -.15), (.345, -.10), (.345, .10), (.315, .15), (.25, .155), (.20, .125)],
              14, "y", color=tyre)
    n = 10
    for i in range(n):                                       # two staggered rows of slanted blocks
        for s in (1, -1):
            a = 360 * (i + (.25 if s > 0 else -.25)) / n
            m = xf(rot=(0, a, 0))
            bm = bmesh.new()
            w0, w1 = .012, .152
            lo = [(-.055, w0), (.045, w0), (.07, w1), (-.03, w1)]
            bot = [bm.verts.new((x, s * y, .325)) for x, y in lo]
            tp = [bm.verts.new((x * .72 + .003, s * (y * .86 + .008), .38 if y < .1 else .365)) for x, y in lo]
            bm.faces.new(tp)
            for j in range(4):
                bm.faces.new((bot[j], bot[(j + 1) % 4], tp[(j + 1) % 4], tp[j]))
            fc = bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.normal_update()
            if bm.faces[:][0].normal.z < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            k.add(bm, lambda co, nn, f: "#4D5566" if nn.z > .8 else "#2B303B", m, outward=False)
    for s in (1, -1):                                        # hub, seen on both sides
        r = (90, 0, 0) if s < 0 else (-90, 0, 0)
        k.revolve([(.205, .125), (.185, .148), (.155, .115), (.075, .115), (.065, .172), (0, .18)], 11, "z",
                  rot=r, bands=[CREAM, YELLOW, YELLOW, ORANGE, ORANGE])
        for j in range(3):                                   # two charcoal holes and one teal mark
            a = math.radians(120 * j + 90)
            k.revolve([(.034, .112), (.030, .128), (0, .128)], 5, "z",
                      m=xf(rot=r) @ xf((.115 * math.cos(a), .115 * math.sin(a), 0)), color=TEAL if j == 0 else CHARCOAL)
    return k.finish(ground=False, ao=.5, ao_dist=.15, top=0, grade=0)


def auger():
    k = Kit("SM_Drill_Auger")
    k.revolve([(0, 0), (.05, .10), (.115, .30), (.115, 1.60)], 10, "z", bands=[STEEL, STEEL, "#8D97A8"])
    turns, z0, z1, per = 2.3, .16, 1.46, 18
    for start, c, edge in ((0, CREAM, "#FFFAEC"), (.5, ORANGE, "#FF8A2E")):
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        n = int(turns * per)
        rows = []
        for i in range(n + 1):
            t = i / n
            a = 2 * math.pi * (start + turns * t)
            z = z0 + (z1 - z0) * t
            r = .32 * (.36 + .64 * smoothstep(-.05, .30, t)) if t < .30 else .32
            if t > .95:
                r = .30
            th = .035 + .05 * smoothstep(0, .2, t)
            d = Vector((math.cos(a), math.sin(a), 0))
            rows.append([bm.verts.new(d * q + Vector((0, 0, w))) for q, w in
                         ((.10, z - th * 1.5), (r, z - th * .75), (r, z + th * .75), (.10, z + th * 1.5))])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))[tag] = j
        bm.faces.new(rows[0])[tag] = 1
        bm.faces.new(rows[-1][::-1])[tag] = 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.add(bm, lambda co, nn, j, c=c, e=edge: e if j == 1 else c)
    k.revolve([(.12, 1.60), (.21, 1.615), (.22, 1.65), (.22, 1.71), (.205, 1.74), (.205, 1.82), (.16, 1.88), (0, 1.90)], 14, "z",
              bands=[CHARCOAL, YELLOW, YELLOW, YELLOW, CHARCOAL, CHARCOAL, CHARCOAL])
    k.box((.30, .06, .04), (0, 0, 1.885), TEAL, bevel=.0, drop="-z")
    return k.finish(ground=False, ao=.6, ao_dist=.35, top=.05, grade=.05)


def tank():
    k = Kit("SM_Drill_Tank")
    k.revolve([(.285, 0), (.30, .02), (.30, .22), (.30, .45), (.30, .64), (.27, .685), (.19, .70), (0, .70)], 14, "z",
              bands=["#1B7FD6", "#1F8CEB", "#2EA8FF", "#4DB8FF", "#8FDcFF", "#BDEBFF", "#A6E3FF"])
    return k.finish(ground=False, cull=False, ao=0, top=.05, grade=.08)


def build():
    b, w, a, t = body(), wheel(), auger(), tank()
    return [b, w, a, t]
