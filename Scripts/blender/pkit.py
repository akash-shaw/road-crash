"""Mesh toolkit for the production assets. A Kit whose parts are painted with palette slots instead of colours.

Colours are slot names from palette.py, or (slot, tint). The vertex colour holds only shading, which the material
multiplies with the palette: soft occlusion, darker undersides, and a light line along bevelled edges.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import palette
from kit import AXIS, Kit, circle, rounded_rect, smoothstep, xf   # noqa: F401  (used by the asset scripts)

TAU = 2 * math.pi


def side(s):
    """Matrix that mirrors a part to the other side when s is -1."""
    from mathutils import Matrix
    return Matrix.Diagonal((1, s, 1, 1))


def curve(points, steps=4):
    """A smooth path through the points."""
    p = [Vector(q) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for j in range(steps):
            t = j / steps
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def taper(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


class PaletteKit(Kit):
    row = 0

    def __init__(self, name, row=0):
        super().__init__(name)
        self.row = row
        self.slot = self.bm.faces.layers.int.new("slot")

    @staticmethod
    def paint(c):
        slot, tint = c if isinstance(c, tuple) else (c, 1)
        t = Vector((tint,) * 3) if isinstance(tint, (int, float)) else Vector(tint)
        return palette.SLOTS.index(slot), t

    def add(self, bm, color, m=None, flat=False, glow=False, ao=True, outward=True):
        if outward:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        m = self.base @ m if m else self.base
        flip = m.determinant() < 0
        vs = [self.bm.verts.new(m @ v.co) for v in bm.verts]
        bm.verts.index_update()
        tag = bm.faces.layers.int.get("tag")
        for i, f in enumerate(bm.faces):
            order = list(reversed(f.verts)) if flip else list(f.verts)
            nf = self.bm.faces.new([vs[v.index] for v in order])
            nf.smooth = not flat
            nf[self.glow] = 1 if glow else 0 if ao else 2
            for lp, v in zip(nf.loops, order):
                nf[self.slot], tint = self.paint(color(v.co, f.normal, f[tag] if tag else i) if callable(color) else color)
                lp[self.col] = (*tint, 1)
        bm.free()

    def shade(self, base, s, face):
        # A thin face between convex edges is a bevel: it catches the light.
        if len(face.verts) <= 4 and min(e.calc_length() for e in face.edges) < .035:
            angles = [e.calc_face_angle_signed(0) for e in face.edges if len(e.link_faces) == 2]
            if angles and min(angles) > -.05 and max(angles) > .3:
                s *= 1.12
        return [min(1, max(0, b * s ** p)) for b, p in zip(base * .9, (.95, 1.08, .98))]

    def unwrap(self, bm, uv):
        slot = bm.faces.layers.int["slot"]
        for f in bm.faces:
            for lp in f.loops:
                lp[uv].uv = ((f[slot] + .5) / palette.SIZE, .5)
        bm.faces.layers.int.remove(slot)

    def material(self):
        return material(self.row)

    # ---- shapes ----------------------------------------------------------
    def loft(self, rings, color, caps=True, m=None, **kw):
        """Skin over closed rings of points. All rings have the same number of points."""
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        rows = [[bm.verts.new(p) for p in ring] for ring in rings]
        n = len(rows[0])
        for k, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))[tag] = k
        if caps:
            bm.faces.new(rows[0])[tag] = 0
            bm.faces.new(rows[-1][::-1])[tag] = len(rows) - 2
        self.add(bm, color, m, **kw)

    def hull(self, sections, color, axis="x", round_end=.05, seg=3, **kw):
        """Soft body along an axis. sections: (position, width, height, centre height, corner radius).
        Along x, width is y and height is z. Along z, width is y, height is x and the centre is an x offset."""
        secs = list(sections)
        if round_end:
            def small(sec, d, cut):
                x, w, h, c, r = sec
                return (x + d, w - 2 * cut, h - 2 * cut, c, max(r - cut * .6, .01))
            e, (first, last) = round_end, (secs[0], secs[-1])
            up = 1 if last[0] > first[0] else -1
            secs = [small(first, 0, e), small(first, up * e * .3, e * .3), (first[0] + up * e, *first[1:])] + secs[1:-1] + \
                   [(last[0] - up * e, *last[1:]), small(last, -up * e * .3, e * .3), small(last, 0, e)]
        rings = []
        for x, w, h, c, r in secs:
            pts = rounded_rect(w, h, min(r, w * .499, h * .499), seg)
            rings.append([(x, y, z + c) for y, z in pts] if axis == "x" else [(z + c, y, x) for y, z in pts])
        self.loft(rings, color, **kw)

    def arc(self, profile, a0, a1, n, color, axis="y", m=None, **kw):
        """Sweep a closed outline of (radius, position on the axis) through an angle, with closed ends. For fenders, shells."""
        rings = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            c, s = math.cos(a), math.sin(a)
            rings.append([(r * c, y, r * s) if axis == "y" else (r * c, r * s, y) for r, y in profile])
        self.loft(rings, color, m=m, **kw)

    def fender(self, centre, r, wide, a0, a1, color, thick=.07, n=12, lip="light", m=None):
        """Thick round mudguard with a coloured lip on its outer edge. centre is at the inner edge of the wheel."""
        x, y, z = centre
        b = .035
        prof = [(r, 0), (r + thick, 0), (r + thick + .012, wide * .5), (r + thick, wide - b), (r + thick - b, wide), (r, wide)]
        self.arc(prof, a0, a1, n, color, m=(m or xf()) @ xf((x, y, z)))
        if lip:
            q = [(r - .012, wide - .012), (r + .032, wide - .012), (r + .026, wide + .022), (r - .006, wide + .022)]
            self.arc(q, a0 - 1, a1 + 1, n, lip, m=(m or xf()) @ xf((x, y, z)))

    def bolt(self, loc, rot=(0, 0, 0), r=.022, color="steel", m=None):
        self.revolve([(r, 0), (r * .8, r * .7), (0, r * .8)], 6, "z", loc, color, rot, m=m)

    def lamp(self, loc, r, color, rot=(0, 0, 180), rim="steel", m=None, n=16):
        """Round light with a rim, facing +x before rot."""
        self.revolve([(r * 1.12, -.03), (r * 1.3, .01), (r * 1.26, .05), (r * 1.02, .06), (r * .98, .035)], n, "x", loc, rim, rot, m=m)
        self.revolve([(r, .03), (r * .96, .05), (r * .7, .078), (r * .36, .092), (0, .096)], n, "x", loc, rot=rot, m=m, glow=True,
                     bands=[(color, .8), (color, .92), color, (color, 1.1)])


def material(row):
    """Preview of the game's material in Blender."""
    name = f"M_Palette_{row}"
    m = bpy.data.materials.get(name)
    if m and m.get("rows") == palette.HEIGHT:
        return m
    if m:                       # made when the palette had another height
        bpy.data.materials.remove(m)
    palette.write(palette.PATH)
    img = bpy.data.images.get("T_Palette.png") or bpy.data.images.load(palette.PATH)
    img.reload()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["rows"] = palette.HEIGHT
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    add, link = nt.nodes.new, nt.links.new
    split = add("ShaderNodeSeparateXYZ")
    link(add("ShaderNodeUVMap").outputs[0], split.inputs[0])

    def look(offset, color):
        shift = add("ShaderNodeMath"); shift.operation = "ADD"; shift.inputs[1].default_value = offset
        link(split.outputs[0], shift.inputs[0])
        at = add("ShaderNodeCombineXYZ"); at.inputs[1].default_value = 1 - (row + .5) / palette.HEIGHT
        link(shift.outputs[0], at.inputs[0])
        t = add("ShaderNodeTexImage"); t.interpolation = "Closest"
        t.image = img
        if not color:
            t.image = bpy.data.images.get("T_Palette_Surface") or img.copy()
            t.image.name = "T_Palette_Surface"
            t.image.colorspace_settings.name = "Non-Color"
        link(at.outputs[0], t.inputs[0])
        return t.outputs[0]
    base, surface = look(0, True), look(.5, False)
    shade = add("ShaderNodeVertexColor"); shade.layer_name = "Col"
    mul = add("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
    colors = [s for s in mul.inputs if s.type == "RGBA"]
    link(base, colors[0]); link(shade.outputs[0], colors[1])
    result = next(s for s in mul.outputs if s.type == "RGBA")
    link(result, p.inputs["Base Color"])
    sep = add("ShaderNodeSeparateColor")
    link(surface, sep.inputs[0])
    link(sep.outputs[0], p.inputs["Roughness"]); link(sep.outputs[1], p.inputs["Metallic"])
    link(result, p.inputs["Emission Color"]); link(sep.outputs[2], p.inputs["Emission Strength"])
    m.use_backface_culling = True
    return m
