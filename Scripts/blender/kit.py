"""Mesh toolkit for the ROAD CRASH prototype art. Runs inside Blender.

A Kit collects coloured parts, removes faces nobody can see, bakes soft occlusion
into a byte corner colour attribute "Col" (sRGB), adds a 1 m box UV projection and
makes one object with the single material M_Stylized.
Units are metres, Z up, front = +X.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

# Palette, sRGB
YELLOW, ORANGE, CHARCOAL = "#FFB81C", "#F2711C", "#2F3542"
TEAL, CREAM = "#18B5A6", "#FFF4DC"
ASPHALT, LINE = "#7B7F8A", "#F7F0DF"
SOIL, SOIL_LIGHT = "#5A3B28", "#8A5C3B"
GRASS_A, GRASS_B = "#7CC644", "#5FAE3A"
TRUNK, ROCK = "#8B5A3C", "#A9B0BD"
RED, WHITE, TERRACOTTA = "#E8413C", "#FFFFFF", "#E0793F"
GOLD, WATER, STEEL = "#FFD02E", "#2EA8FF", "#B9C3D2"
CORAL, GLASS, AMBER = "#FF6F61", "#2B4A66", "#FFA51F"


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return Vector([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return Vector(c)


def mix(a, b, t):
    return rgb(a).lerp(rgb(b), max(0.0, min(1.0, t)))


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def xf(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """Matrix from metres, degrees and scale."""
    r = Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    return Matrix.Translation(loc) @ r @ Matrix.Diagonal((*scale, 1))


MIRROR_Y = Matrix.Diagonal((1, -1, 1, 1))
AXIS = {"z": Matrix.Identity(4),
        "x": Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))),   # local (x,y,z) -> (y,z,x)
        "y": Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))}  # local (x,y,z) -> (x,z,-y)


def rounded_rect(w, h, r, seg=3):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle(r, n, squash=1.0):
    return [(r * math.cos(2 * math.pi * i / n), squash * r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def star_outline(r_out, r_in, tip=3, points=5):
    """Star with rounded tips, first tip along +second axis."""
    out = []
    for k in range(points):
        a = math.pi / 2 + 2 * math.pi * k / points
        for i in range(tip):
            s = (i / (tip - 1) - 0.5) * 2 if tip > 1 else 0
            rr = r_out * (1 - 0.07 * s * s)
            aa = a + s * 0.17
            out.append((rr * math.cos(aa), rr * math.sin(aa)))
        b = a + math.pi / points
        out.append((r_in * math.cos(b), r_in * math.sin(b)))
    return out


def drop_outline(r, n=10):
    """Water drop pointing along +second axis, centred on its round part."""
    out = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        x, y = r * math.cos(a), r * math.sin(a)
        if i == n // 2:
            x, y = 0, 1.95 * r
        elif y > 0:
            x, y = x * (1 - .25 * y / r), y * 1.15
        out.append((x, y))
    return out


class Kit:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("base")
        self.glow = self.bm.faces.layers.int.new("glow")
        self.lit = self.bm.faces.layers.int.new("lit")
        self.soft = self.bm.loops.layers.float_vector.new("soft")
        self.base = Matrix.Identity(4)   # extra transform for every added part

    # ---- parts -----------------------------------------------------------
    def add(self, bm, color, m=None, flat=False, glow=False, ao=True, outward=True, lit=False, soft=None):
        """Append a temporary bmesh. color is hex/rgb or f(local_co, local_normal, face_index).
        lit: the faces shine at night (vertex colour alpha 0). soft: (centre, weight 0..1, squash) bends the normals
        to those of a ball round a point in the space of the mesh, so that several lobes shade as one soft shape."""
        if outward:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        m = self.base @ (m or Matrix.Identity(4))
        flip = m.determinant() < 0
        vs = [self.bm.verts.new(m @ v.co) for v in bm.verts]
        bm.verts.index_update()
        tag = bm.faces.layers.int.get("tag")
        fixed = None if callable(color) else rgb(color)
        for i, f in enumerate(bm.faces):
            idx = [v.index for v in f.verts]
            nf = self.bm.faces.new([vs[j] for j in (reversed(idx) if flip else idx)])
            nf.smooth = not flat
            nf[self.glow] = 1 if glow else 0 if ao else 2
            nf[self.lit] = 1 if lit else 0
            order = list(reversed(f.verts)) if flip else list(f.verts)
            key = f[tag] if tag else i
            for lp, v in zip(nf.loops, order):
                c = fixed if fixed is not None else rgb(color(v.co, f.normal, key))
                lp[self.col] = (*c, 1)
                if soft:
                    d = lp.vert.co - Vector(soft[0])
                    d.z *= soft[2] if len(soft) > 2 else 1
                    lp[self.soft] = d.normalized() * min(soft[1], .999)
        bm.free()

    def box(self, size, loc=(0, 0, 0), color=YELLOW, rot=(0, 0, 0), bevel=.03, seg=1, taper=(1, 1),
            shift=(0, 0), drop="", m=None, **kw):
        """Bevelled box centred on loc. taper/shift act on the top. drop: e.g. '-z' removes those faces."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            top = v.co.z > 0
            v.co = Vector((v.co.x * size[0] * (taper[0] if top else 1) + (shift[0] if top else 0),
                           v.co.y * size[1] * (taper[1] if top else 1) + (shift[1] if top else 0),
                           v.co.z * size[2]))
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .49), segments=seg,
                            profile=.5, affect="EDGES", clamp_overlap=True)
        self._drop(bm, drop)
        self.add(bm, color, (m or Matrix.Identity(4)) @ xf(loc, rot), outward=False, **kw)

    @staticmethod
    def _drop(bm, drop):
        bm.normal_update()
        dirs = [Vector([s * (ax == a) for a in "xyz"]) for s, ax in
                ((1 if d[0] == "+" else -1, d[1]) for d in drop.split())]
        kill = [f for f in bm.faces if any(f.normal.dot(d) > .98 for d in dirs)]
        bmesh.ops.delete(bm, geom=kill, context="FACES")

    def prism(self, pts, depth, axis="z", loc=(0, 0, 0), color=YELLOW, rot=(0, 0, 0), bevel=0, seg=1,
              inset=0, rim=True, drop="", m=None, **kw):
        """Extrude a 2D outline by depth, centred. Outline axes: z->(x,y), x->(y,z), y->(x,z)."""
        bm = bmesh.new()
        lo = [bm.verts.new((x, y, -depth / 2)) for x, y in pts]
        hi = [bm.verts.new((x, y, depth / 2)) for x, y in pts]
        n = len(pts)
        bm.faces.new(hi)
        bm.faces.new(lo[::-1])
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        if bevel:
            es = [e for e in bm.edges if not rim or abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
            bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
        a = AXIS[axis]
        if axis == "y":   # outline (x,z), depth along y
            a = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        bmesh.ops.transform(bm, matrix=a, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._drop(bm, drop)
        self.add(bm, color, (m or Matrix.Identity(4)) @ xf(loc, rot), outward=False, **kw)

    def revolve(self, profile, n=12, axis="z", loc=(0, 0, 0), color=YELLOW, rot=(0, 0, 0), scale=(1, 1, 1),
                bands=None, phase=0.0, closed=False, m=None, **kw):
        """Spin [(radius, height)] round an axis, listed from bottom to top on the outside.
        bands: one colour for each profile step."""
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        rings = []
        for r, z in profile:
            if r < 1e-6:
                rings.append([bm.verts.new((0, 0, z))] * n)
            else:
                rings.append([bm.verts.new((r * math.cos(2 * math.pi * (i + phase) / n),
                                            r * math.sin(2 * math.pi * (i + phase) / n), z)) for i in range(n)])
        steps = len(profile) if closed else len(profile) - 1
        for k in range(steps):
            a, b = rings[k], rings[(k + 1) % len(rings)]
            for i in range(n):
                j = (i + 1) % n
                vs = list(dict.fromkeys((a[i], a[j], b[j], b[i])))
                if len(vs) >= 3:
                    bm.faces.new(vs)[tag] = k
        c = (lambda co, nn, k: bands[k]) if bands else color
        self.add(bm, c, (m or Matrix.Identity(4)) @ xf(loc, rot, scale) @ AXIS[axis], outward=False, **kw)

    def tube(self, path, r, n=8, color=CHARCOAL, caps=True, closed=False, m=None, **kw):
        """Round bar along a path. r may be a list."""
        p = [Vector(q) for q in path]
        rs = r if isinstance(r, (list, tuple)) else [r] * len(p)
        bm = bmesh.new()
        rings, up = [], None
        cnt = len(p)
        for i, q in enumerate(p):
            if closed:
                t = (p[(i + 1) % cnt] - p[i - 1]).normalized()
            else:
                t = (p[min(i + 1, cnt - 1)] - p[max(i - 1, 0)]).normalized()
            if up is None:
                up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
            side = t.cross(up).normalized()
            up = side.cross(t).normalized()
            rings.append([bm.verts.new(q + rs[i] * (math.cos(2 * math.pi * (k + .5) / n) * side +
                                                    math.sin(2 * math.pi * (k + .5) / n) * up)) for k in range(n)])
        for i in range(cnt if closed else cnt - 1):
            a, b = rings[i], rings[(i + 1) % cnt]
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if caps and not closed:
            bm.faces.new(rings[0])
            bm.faces.new(rings[-1][::-1])
        self.add(bm, color, m, **kw)

    def blob(self, r, loc=(0, 0, 0), color=GRASS_A, sub=1, noise=.0, seed=0, floor=None, rot=(0, 0, 0), **kw):
        """Lumpy ball. sub 0/1/2 = 20/80/320 triangles. floor flattens everything below that local height."""
        rnd = random.Random(seed)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=1)
        r = (r, r, r) if isinstance(r, (int, float)) else r
        for v in bm.verts:
            v.co *= 1 + rnd.uniform(-noise, noise)
            if floor is not None and v.co.z < floor:
                v.co.z = floor + (v.co.z - floor) * .15
        self.add(bm, color, xf(loc, rot, r), **kw)

    def stripes(self, length, height, thick, n, skew, colors, chamfer=.03, m=None, **kw):
        """Board along Y with slanted painted stripes, centred. n stripes."""
        h, t, c = height / 2, thick / 2, chamfer
        sec = [(-t, -h + c), (-t, h - c), (-t + c, h), (t - c, h), (t, h - c), (t, -h + c), (t - c, -h), (-t + c, -h)]
        w = length / n
        cuts = [min(max(-length / 2 + w * i, -length / 2), length / 2) for i in range(-2, n + 4)]
        raw = [-length / 2 + w * i for i in range(-2, n + 4)]
        bm = bmesh.new()
        tag = bm.faces.layers.int.new("tag")
        rings = []
        for y0 in raw:
            rings.append([bm.verts.new((x, min(max(y0 + skew * z / height, -length / 2), length / 2), z)) for x, z in sec])
        for i in range(len(rings) - 1):
            for k in range(8):
                j = (k + 1) % 8
                f = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
                f[tag] = i % len(colors)
        for ring, i in ((rings[0], 0), (rings[-1], 1)):
            bm.faces.new(ring)[tag] = 0
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
        for f in [f for f in bm.faces if f.calc_area() < 1e-7]:
            bm.faces.remove(f)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        self.add(bm, lambda co, nn, k: colors[k], m, **kw)

    # ---- finish ----------------------------------------------------------
    def finish(self, ground=True, cull=True, ao=.55, ao_dist=.6, top=.07, grade=.10, sharp=50,
               normal_fn=None, collection=None):
        """ao: occlusion strength; grade: how much darker the lowest part is; top: light on upward faces."""
        bm = self.bm
        dirs = []
        for i in range(48):       # even spread over the sphere
            z = 1 - 2 * (i + .5) / 48
            a = i * 2.399963
            s = math.sqrt(1 - z * z)
            dirs.append(Vector((s * math.cos(a), s * math.sin(a), z)))

        def blocked(bvh, p, d, dist):
            if ground and d.z < -1e-4 and -p.z / d.z < dist:
                return True
            return bvh.ray_cast(p, d, dist)[0] is not None

        if ground:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .004 and
                                       (f.normal_update() or f.normal.z < -.95)], context="FACES")
        bm.normal_update()
        if not hasattr(self, "slot"):      # not for a PaletteKit: cut bent quads in two, or the search for hidden faces can start under the surface
            bent = [f for f in bm.faces if len(f.verts) == 4 and
                    abs((f.verts[3].co - f.verts[0].co).dot((f.verts[1].co - f.verts[0].co).cross(f.verts[2].co - f.verts[0].co).normalized())) > .004]
            bmesh.ops.triangulate(bm, faces=bent)
            bm.normal_update()
        if cull:
            bvh = BVHTree.FromBMesh(bm)
            kill = []
            for f in bm.faces:
                c = f.calc_center_median()
                pts = [c] + [c.lerp(v.co, .88) for v in f.verts] + [c.lerp((f.verts[i].co + f.verts[i - 1].co) / 2, .9)
                                                                      for i in range(len(f.verts))]
                hem = [d for d in dirs if d.dot(f.normal) > .03]
                if not any(not blocked(bvh, p + f.normal * .0015, d, 1e4) for p in pts for d in hem):
                    kill.append(f)
            bmesh.ops.delete(bm, geom=kill, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.normal_update()
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(sharp)

        # area weighted corner normals: keeps big faces flat and lets bevels roll the light
        bm.faces.index_update(); bm.verts.index_update()
        normals = {}
        for f in bm.faces:
            for lp in f.loops:
                if not f.smooth:
                    normals[lp] = f.normal.copy(); continue
                fan, stack = {f}, [f]
                while stack:
                    g = stack.pop()
                    for e in g.edges:
                        if lp.vert in e.verts and e.smooth:
                            for h in e.link_faces:
                                if h not in fan and h.smooth:
                                    fan.add(h); stack.append(h)
                s = Vector()
                for g in fan:
                    s += g.normal * (g.calc_area() ** .75)
                normals[lp] = s.normalized() if s.length > 1e-9 else f.normal.copy()
                q = lp[self.soft]
                if q.length > 1e-6:
                    normals[lp] = (normals[lp] * (1 - q.length) + q).normalized()
        if normal_fn:
            for lp in normals:
                q = normal_fn(lp.vert.co)
                if q is not None:
                    normals[lp] = Vector(q).normalized()

        bvh = BVHTree.FromBMesh(bm)
        zs = [v.co.z for v in bm.verts]
        z0, z1 = min(zs), max(zs)
        for f in bm.faces:
            c = f.calc_center_median()
            size = math.sqrt(f.calc_area())
            for lp in f.loops:
                base = Vector(lp[self.col][:3])
                if f[self.glow] == 1:
                    lp[self.col] = (*base, 1 - f[self.lit]); continue
                s = 1.0
                if ao and not f[self.glow]:
                    p = lp.vert.co.lerp(c, min(.35, .03 / max(size, .01) + .04)) + f.normal * .004
                    hem = [d for d in dirs if d.dot(f.normal) > .05]
                    w = sum(d.dot(f.normal) for d in hem)
                    vis = sum(d.dot(f.normal) for d in hem if not blocked(bvh, p, d, ao_dist)) / w
                    s *= 1 - ao * (1 - vis) ** 1.2
                nz = normals[lp].z
                s *= 1 + top * nz if nz > 0 else 1 + top * 1.6 * nz
                s *= 1 - grade * (1 - smoothstep(0, .75, (lp.vert.co.z - z0) / max(z1 - z0, 1e-6)))
                lp[self.col] = (*self.shade(base, s, f), 1 - f[self.lit])

        me = bpy.data.meshes.new(self.name)
        order = [normals[lp][:] for f in bm.faces for lp in f.loops]
        cols = [lp[self.col][:] for f in bm.faces for lp in f.loops]
        self.unwrap(bm, bm.loops.layers.uv.new("UVMap"))
        bm.loops.layers.float_color.remove(bm.loops.layers.float_color["base"])
        bm.loops.layers.float_vector.remove(bm.loops.layers.float_vector["soft"])
        for layer in ("glow", "lit"):
            bm.faces.layers.int.remove(bm.faces.layers.int[layer])
        bm.to_mesh(me)
        bm.free()
        a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        a.data.foreach_set("color_srgb", np.array(cols, dtype=np.float32).ravel())
        me.color_attributes.active_color = a
        me.color_attributes.render_color_index = 0
        me.normals_split_custom_set(order)
        me.materials.append(self.material())
        ob = bpy.data.objects.new(self.name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        return ob


    # ---- what a PaletteKit does differently ------------------------------
    def shade(self, base, s, face):
        """Shadows stay saturated: warm colours turn redder, cold ones bluer."""
        warm = max(0, base.x - base.z)
        c = (base.x * s ** (1 - .2 * warm), base.y * s ** (1.06 + .3 * warm), base.z * s ** .95)
        return [min(1, max(0, q)) for q in c]

    def unwrap(self, bm, uv):
        """A box projection of 1 m, for the shared surface texture."""
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]) + (.15 if i == 2 else 0))
            for lp in f.loops:
                p = lp.vert.co
                lp[uv].uv = ((p.x, p.y), (p.x, p.z), (p.y, p.z))[2 - ax]

    def material(self):
        return stylized()


def stylized():
    m = bpy.data.materials.get("M_Stylized")
    if m:
        return m
    m = bpy.data.materials.new("M_Stylized")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    nt.links.new(at.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .55
    m.use_backface_culling = True
    return m
