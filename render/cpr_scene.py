"""Draws the CPR video's shots (fmt-types-169 v2) in Blender. The poses come ready-made from anatomy/cpr_shots.py.

    Blender -b --factory-startup -noaudio -t 4 --python render/cpr_scene.py -- SPEC.json

SPEC: {"people": people.blend, "info": people.json, "shots": [{"npz", "out", ...}], "width", "height", "samples", "engine"}.
Each shot's npz holds every mesh's posed vertices ("mesh|name") and its JSON the camera, light, props and options.
Bodies, clothes, hair and skins: MakeHuman system assets (CC0). Anatomy: assets/models (Z-Anatomy, CC BY-SA 4.0).
Everything else (phone, AED, pads, room, lights) is modelled here.
"""
import json
import math
import os
import sys
import time

import bpy
import mathutils.kdtree
import numpy as np
from mathutils import Matrix, Vector

SPEC = json.load(open(sys.argv[sys.argv.index("--") + 1]))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INFO = json.load(open(SPEC["info"]))
DATA = INFO["data_dir"]
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat.ttf")

bpy.ops.wm.open_mainfile(filepath=SPEC["people"])
scene = bpy.context.scene
PEOPLE = {o.name: o for o in bpy.data.objects}
for o in PEOPLE.values():
    o.hide_render = o.hide_viewport = True


# --- nodes ------------------------------------------------------------------------------------------------------------
class Mat:
    """A material with a Principled shader and a few helpers, so each look below reads as a recipe."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.b = self.nt.nodes["Principled BSDF"]
        self.out = self.nt.nodes["Material Output"]
        self._bump = None

    def set(self, **kw):
        for k, v in kw.items():
            k = k.replace("_", " ")
            s = self.b.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, s)
            elif s.type == "RGBA" and len(v) == 3:
                s.default_value = (*v, 1)
            else:
                s.default_value = v
        return self

    def node(self, kind, *inputs, out=0, **props):
        n = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for i, v in enumerate(inputs):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[out] if out is not None else n

    def math(self, op, a, b=None, c=None, clamp=False):
        return self.node("Math", a, b, c, operation=op, use_clamp=clamp)

    def mix(self, f, a, b, blend="MIX"):
        n = self.nt.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", blend
        for s, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, s)
            else:
                s.default_value = (*v, 1) if hasattr(v, "__len__") and len(v) == 3 else v
        return n.outputs[2]

    def rng(self, v, a, b, c=0.0, d=1.0, smooth=True):
        n = self.nt.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        for i, q in enumerate((v, a, b, c, d)):
            if isinstance(q, bpy.types.NodeSocket):
                self.nt.links.new(q, n.inputs[i])
            else:
                n.inputs[i].default_value = q
        return n.outputs[0]

    def rest(self):
        """The rest-pose position (metres), so textures stay stuck to a moving body."""
        n = self.nt.nodes.new("ShaderNodeAttribute")
        n.attribute_name = "rest"
        return n.outputs["Vector"]

    def scaled(self, v, s):
        n = self.nt.nodes.new("ShaderNodeMapping")
        self.nt.links.new(v, n.inputs[0])
        n.inputs["Scale"].default_value = s if hasattr(s, "__len__") else (s, s, s)
        return n.outputs[0]

    def noise(self, v, scale, detail=3.0, rough=0.55, color=False):
        n = self.nt.nodes.new("ShaderNodeTexNoise")
        self.nt.links.new(v, n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
        return n.outputs["Color" if color else 0]

    def voronoi(self, v, scale, feature="F1"):
        n = self.nt.nodes.new("ShaderNodeTexVoronoi")
        n.feature = feature
        self.nt.links.new(v, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        return n.outputs["Distance"]

    def image(self, path, data=False, alpha=False):
        n = self.nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path, check_existing=True)
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs["Alpha" if alpha else "Color"]

    def bump(self, height, strength, distance=0.001):
        n = self.nt.nodes.new("ShaderNodeBump")
        n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, distance
        self.nt.links.new(height, n.inputs["Height"])
        if self._bump:
            self.nt.links.new(self._bump, n.inputs["Normal"])
        self._bump = n.outputs[0]
        self.nt.links.new(self._bump, self.b.inputs["Normal"])
        return self

    def normal_map(self, path, strength=1.0):
        n = self.nt.nodes.new("ShaderNodeNormalMap")
        n.inputs["Strength"].default_value = strength
        self.nt.links.new(self.image(path, data=True), n.inputs["Color"])
        self._bump = n.outputs[0]
        self.nt.links.new(self._bump, self.b.inputs["Normal"])
        return self

    def hsv(self, c, h=0.5, s=1.0, v=1.0):
        return self.node("HueSaturation", h, s, v, 1.0, c)

    def xyz(self, v):
        n = self.nt.nodes.new("ShaderNodeSeparateXYZ")
        self.nt.links.new(v, n.inputs[0])
        return n.outputs


def asset(kind, name, end):
    d = os.path.join(DATA, kind, name)
    f = sorted(x for x in os.listdir(d) if x.endswith(end))
    return os.path.join(d, f[0]) if f else None


SKIN = {"patient": dict(sat=1.12, val=0.80, rgb=(1.0, 0.95, 0.88)), "rescuer": dict(sat=1.08, val=1.02, rgb=(1.0, 0.96, 0.90)),
        "bystander": dict(sat=1.05, val=0.78, rgb=(1.0, 0.94, 0.83)), "medic": dict(sat=1.10, val=0.82, rgb=(1.0, 0.95, 0.90))}


def skin_mat(who, window=None):
    """Skin: the CC0 photo texture, slightly uneven colour and shine, pores and fine creases, and only a little light
    passing through (too much of it is what makes 3D skin look like wax)."""
    m = Mat(f"skin {who}")
    t = SKIN[who]
    p = m.rest()
    dome = m.nt.nodes.new("ShaderNodeAttribute")
    dome.attribute_name = "under_hair"
    c = m.image(asset("skins", INFO["people"][who]["skin"], "diffuse.png") or asset("skins", INFO["people"][who]["skin"], ".png"))
    c = m.hsv(c, 0.5, t["sat"], t["val"])
    c = m.mix(1.0, c, t["rgb"], "MULTIPLY")
    blotch = m.noise(p, 22, 4)
    c = m.mix(m.rng(blotch, 0.45, 0.75, 0, 0.22), c, m.mix(1.0, c, (1.0, 0.78, 0.72), "MULTIPLY"))
    mid = m.noise(p, 95, 4)
    c = m.mix(m.rng(mid, 0.38, 0.72, 0.0, 0.26), c, m.mix(1.0, c, (0.86, 0.72, 0.64), "MULTIPLY"))
    fine = m.noise(p, 260, 3)
    c = m.mix(m.rng(fine, 0.35, 0.7, 0.0, 0.16), c, m.mix(1.0, c, (0.80, 0.70, 0.66), "MULTIPLY"))
    c = m.mix(m.math("MULTIPLY", dome.outputs["Fac"], 0.8), c, (0.030, 0.020, 0.015))          # dark at the hair's roots
    shine = m.math("ADD", m.rng(m.noise(p, 60, 3), 0.3, 0.7, 0.42, 0.66), 0.0)
    m.set(Base_Color=c, Roughness=shine, Specular_IOR_Level=0.42, Subsurface_Weight=0.06, Subsurface_Scale=0.005)
    m.b.inputs["Subsurface Radius"].default_value = (1.0, 0.32, 0.16)
    m.bump(m.voronoi(p, 950), 0.22, 0.00025)
    m.bump(m.noise(p, 420, 4), 0.32, 0.0005)
    m.bump(m.noise(p, 120, 4), 0.30, 0.0012)
    if window:
        see_through(m, p, window, cavity=bool(window.get("cavity")))
    return m.m


def see_through(m, p, w, cavity=False):
    """A soft-edged window in the skin (rest coordinates: centre, radii), a glassy film left over it."""
    nt = m.nt
    c = m.xyz(p)
    dx = m.math("DIVIDE", m.math("SUBTRACT", c[0], w["at"][0]), w["r"][0])
    dz = m.math("DIVIDE", m.math("SUBTRACT", c[2], w["at"][2]), w["r"][1])
    r = m.math("SQRT", m.math("ADD", m.math("POWER", m.math("ABSOLUTE", dx), 2.6), m.math("POWER", m.math("ABSOLUTE", dz), 2.6)))
    front = m.rng(c[1], w["at"][1] + w.get("back", 0.09), w["at"][1] + w.get("back", 0.09) - 0.03)
    hole = m.math("MULTIPLY", m.rng(r, 1.0, 1.0 - w.get("soft", 0.22)), front)
    face = m.node("LayerWeight", 0.35, out=1)
    film = m.math("ADD", w.get("film", 0.10), m.math("MULTIPLY", face, w.get("edge", 0.5)))
    keep = m.math("MAXIMUM", m.math("SUBTRACT", 1.0, hole), film, clamp=True)
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(keep, mx.inputs[0])
    nt.links.new(clear.outputs[0], mx.inputs[1])
    nt.links.new(m.b.outputs[0], mx.inputs[2])
    end = mx
    if cavity:                       # the far wall, seen from inside through the window, is dark, not lit skin
        dark = nt.nodes.new("ShaderNodeBsdfDiffuse")
        dark.inputs[0].default_value = (0.055, 0.016, 0.016, 1)
        inside = nt.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"]
        end = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(m.math("MULTIPLY", inside, m.rng(c[1], w["at"][1] + 0.06, w["at"][1] + 0.09)), end.inputs[0])
        nt.links.new(mx.outputs[0], end.inputs[1])
        nt.links.new(dark.outputs[0], end.inputs[2])
    nt.links.new(end.outputs[0], m.out.inputs["Surface"])


SUITS = {  # top: a flat dye over the asset's folds; bottoms keep the denim photo, tinted
    "patient": dict(kind="male_casualsuit01", top=(0.50, 0.62, 0.76), pants=dict(sat=0.35, val=0.95), split=1.045, folds=0.5),
    "rescuer": dict(kind="female_casualsuit01", top=(0.36, 0.022, 0.022), pants=dict(sat=0.95, val=0.62), split=None, folds=1.0),
    "bystander": dict(kind="male_casualsuit04", top=(0.72, 0.36, 0.03), pants=dict(sat=0.15, val=0.50), split=None, folds=1.0),
    "medic": dict(kind="male_casualsuit05", top=(0.035, 0.06, 0.13), pants=dict(sat=0.3, val=0.22), split=None, folds=0.8),
}


def cloth_mat(who, part):
    s = SUITS[who]
    m = Mat(f"{part} {who}")
    p = m.rest()
    d = os.path.join(DATA, "clothes", s["kind"], s["kind"])
    photo = m.image(d + "_diffuse.png")
    ao = m.image(d + "_ao.png", data=True)
    c = m.xyz(p)
    nz = m.noise(p, 14, 4)
    vest = None
    if who == "medic":                       # hi-vis bands round the chest, waist and arms, silver on yellow
        band = lambda v, a, w: m.math("MULTIPLY", m.rng(v, a - w - 0.001, a - w + 0.001), m.rng(v, a + w + 0.001, a + w - 0.001))  # noqa: E731
        trunk = m.rng(m.math("ABSOLUTE", c[0]), 0.215, 0.205)
        hi = m.math("MULTIPLY", m.math("MAXIMUM", band(c[2], 1.30, 0.034), band(c[2], 1.13, 0.034)), trunk)
        lo = m.math("MULTIPLY", m.math("MAXIMUM", band(c[2], 1.30, 0.016), band(c[2], 1.13, 0.016)), trunk)
        vest = (hi, lo)
    top = m.mix(1.0, s["top"], m.mix(m.rng(nz, 0.3, 0.7), (0.90, 0.90, 0.90), (1.06, 1.06, 1.06)), "MULTIPLY")
    thread = m.noise(m.scaled(p, (1, 1, 0.25)), 1500, 2)
    top = m.mix(m.rng(thread, 0.35, 0.65, 0, 0.35), top, m.mix(1.0, top, (0.72, 0.72, 0.74), "MULTIPLY"))
    if vest:
        top = m.mix(vest[1], m.mix(vest[0], top, (0.62, 0.85, 0.03)), (0.80, 0.82, 0.84))
    pants = m.hsv(photo, 0.5, s["pants"]["sat"], s["pants"]["val"])
    if part == "suit":     # one mesh: the shirt is everything above the belt, and the sleeves
        up = m.math("MAXIMUM", m.rng(c[2], s["split"] - 0.002, s["split"] + 0.002), m.rng(m.math("ABSOLUTE", c[0]), 0.29, 0.30))
        col = m.mix(up, pants, top)
    else:
        col = top if part == "top" else pants
    col = m.mix(0.75, col, ao, "MULTIPLY")
    m.set(Base_Color=col, Roughness=0.86, Specular_IOR_Level=0.25, Sheen_Weight=0.12, Sheen_Roughness=0.5)
    m.normal_map(d + "_normal.png", 1.0)
    big = m.noise(m.scaled(p, (1.0, 1.0, 1.7)), 9, 2.0, 0.45)
    soft = m.noise(m.scaled(p, (1.6, 1.6, 0.7)), 26, 2.0, 0.5)
    m.bump(big, 0.55 * s["folds"], 0.016)
    m.bump(soft, 0.35 * s["folds"], 0.006)
    m.bump(m.noise(p, 900, 2), 0.3, 0.0004)
    if who == "patient" and WINDOW.get("cloth"):
        see_through(m, p, WINDOW["cloth"])
    return m.m


HAIR = {"patient": dict(sat=0.35, val=0.55, rgb=(1.0, 0.95, 0.9)), "rescuer": dict(sat=0.35, val=0.20, rgb=(1, 0.92, 0.86)),
        "bystander": dict(sat=0.3, val=0.5, rgb=(1, 1, 1)), "medic": dict(sat=0.7, val=0.9, rgb=(1, 0.9, 0.8))}


def card_mat(name, path, tint=None, rough=0.5, spec=0.35, alpha=True):
    m = Mat(name)
    c = m.image(path)
    if tint:
        c = m.hsv(c, 0.5, tint["sat"], tint["val"])
        c = m.mix(1.0, c, tint["rgb"], "MULTIPLY")
    m.set(Base_Color=c, Roughness=rough, Specular_IOR_Level=spec)
    if alpha:
        m.set(Alpha=m.image(path, alpha=True))
    return m.m


WINDOW = {}


def person_material(name):
    base = name.split("@")[0]
    who, kind = base.split(".")
    who = who.split("_")[0]
    p = INFO["people"][who]
    if kind.startswith("body"):
        return skin_mat(who, WINDOW.get("skin") if who == "patient" else None)
    if kind == "hair":
        return card_mat(f"hair {who}", asset("hair", p["hair"], "diffuse.png"), HAIR[who], 0.42, 0.45)
    if kind == "brows":
        return card_mat(f"brows {who}", asset("eyebrows", p["eyebrows"], ".png"), dict(sat=0.4, val=0.35, rgb=(1, 1, 1)), 0.7, 0.1)
    if kind == "lashes":
        return card_mat(f"lashes {who}", asset("eyelashes", p["eyelashes"], ".png"), dict(sat=0.3, val=0.25, rgb=(1, 1, 1)), 0.7, 0.1)
    if kind == "eyes":
        return card_mat(f"eyes {who}", os.path.join(DATA, "eyes", "materials", f"{p['eyes']}_eye.png"), dict(sat=0.75, val=0.62, rgb=(1, 0.97, 0.94)), 0.08, 0.5)
    if kind == "teeth":
        return card_mat("teeth", os.path.join(DATA, "teeth", "teeth_base", "teeth.png"), None, 0.25, 0.5, alpha=False)
    if kind == "tongue":
        return Mat("tongue").set(Base_Color=(0.45, 0.13, 0.12), Roughness=0.35).m
    if kind == "shoes":
        k = p["shoes"]
        m = Mat(f"shoes {who}")
        c = m.image(asset("clothes", k, "diffuse.png"))
        if who == "rescuer":                                  # the asset's bright pattern becomes a plain light gray sneaker
            c = m.mix(m.rng(m.hsv(c, 0.5, 0.0, 1.0), 0.0, 0.5), (0.055, 0.060, 0.075), (0.17, 0.18, 0.21))
            c = m.mix(m.rng(m.xyz(m.rest())[2], 0.031, 0.027), c, (0.74, 0.74, 0.71))              # on a white sole
        m.set(Base_Color=c, Roughness=0.55, Specular_IOR_Level=0.35)
        nm = asset("clothes", k, "normal.png")
        if nm:
            m.normal_map(nm, 1.0)
        return m.m
    raise KeyError(name)


# --- people -------------------------------------------------------------------------------------------------------------
_mats = {}


def dress(o, name):
    """Give a person's mesh its materials, the rest-pose attribute, smooth shading and one level of subdivision."""
    me = o.data
    if "rest" not in me.attributes:
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", co)
        who, kind = name.split(".")
        w = who.split("_")[0]
        me.materials.clear()
        if kind == "suit" and SUITS[w]["split"] is None:
            lab = piece_labels(name)
            ids = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", ids)
            start = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_start", start)
            z = co.reshape(-1, 3)[:, 2]
            tops = {u: z[lab == u].max() for u in np.unique(lab)}
            hi = max(tops.values())
            up = np.array([tops[l] > hi - 0.35 for l in lab])
            for part in ("top", "pants"):
                me.materials.append(_mats.setdefault((w, part), cloth_mat(w, part)))
            me.polygons.foreach_set("material_index", (~up[ids[start]]).astype(np.int32))
        else:
            key = (w, "suit") if kind == "suit" else (w, kind.replace("bodyfull", "body"))
            if key not in _mats:
                _mats[key] = cloth_mat(w, "suit") if kind == "suit" else person_material(name)
            me.materials.append(_mats[key])
        path = os.path.join(os.path.dirname(SPEC["people"]), f"hair_{w}.npz")
        if kind.startswith("body") and os.path.exists(path):
            q = np.load(path)
            r = co.reshape(-1, 3)
            tree = mathutils.kdtree.KDTree(len(q["scalp"]))
            for i, v in enumerate(q["scalp"]):
                tree.insert(v, i)
            tree.balance()
            f = np.zeros(n, np.float32)
            for i in np.where(r[:, 2] > q["scalp"][:, 2].min())[0]:
                _, j, d_ = tree.find(r[i])
                f[i] = q["weight"][j] if d_ < 0.004 else 0
            me.attributes.new("under_hair", "FLOAT", "POINT").data.foreach_set("value", f)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        if kind not in ("teeth", "tongue", "hair", "brows", "lashes"):
            s = o.modifiers.new("smooth", "SUBSURF")
            s.levels, s.render_levels = 1, 2 if kind.startswith("body") else 1


_people_npz = np.load(os.path.join(os.path.dirname(SPEC["people"]), "people.npz"))


def piece_labels(name):
    return _people_npz[f"{name}|island"]


def place_tees(z):
    """The simulated T-shirts, and the stiff originals hidden under them."""
    for who in SUITS:
        o = PEOPLE.get(f"{who}.suit")
        if o is None or not o.data.materials:
            continue
        mods = [m for m in o.modifiers if m.type == "MASK"]
        if f"tee|{who}|co" not in z.files:
            for m in mods:
                o.modifiers.remove(m)
            continue
        if not mods:
            lab = piece_labels(f"{who}.suit")
            r = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.attributes["rest"].data.foreach_get("vector", r)
            r = r.reshape(-1, 3)
            tops = {u: r[lab == u][:, 2].max() for u in np.unique(lab)}
            low = np.where(lab != max(tops, key=tops.get))[0]
            g = o.vertex_groups.new(name="trousers")
            g.add([int(i) for i in low], 1.0, "REPLACE")
            m = o.modifiers.new("trousers", "MASK")
            m.vertex_group = "trousers"
            o.modifiers.move(len(o.modifiers) - 1, 0)
        co, fc, fv, r0 = (z[f"tee|{who}|{e}"] for e in ("co", "fc", "fv", "rest"))
        me = bpy.data.meshes.new(f"tee {who}")
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.ravel())
        me.loops.add(len(fv))
        me.loops.foreach_set("vertex_index", fv)
        me.polygons.add(len(fc))
        me.polygons.foreach_set("loop_start", np.cumsum(fc) - fc)
        me.polygons.foreach_set("loop_total", fc)
        me.polygons.foreach_set("use_smooth", np.ones(len(fc), bool))
        me.update(calc_edges=True)
        me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", r0.ravel())
        me.attributes.new("hem", "FLOAT", "POINT").data.foreach_set("value", z[f"tee|{who}|hem"].ravel())
        me.materials.append(_mats.setdefault((who, "tee"), tee_mat(who)))
        t = link(bpy.data.objects.new(f"tee {who}", me))
        k = t.modifiers.new("thick", "SOLIDIFY")
        k.thickness, k.offset = 0.0016, 0
        k = t.modifiers.new("smooth", "SUBSURF")
        k.levels, k.render_levels = 1, 1


def tee_mat(who):
    """Jersey: a flat dye, fine knit, a little fuzz at the edges."""
    m = Mat(f"tee {who}")
    p = m.rest()
    c = SUITS[who]["top"]
    knit = m.noise(m.scaled(p, (1, 1, 0.3)), 1600, 2)
    col = m.mix(m.rng(knit, 0.35, 0.65, 0, 0.4), c, tuple(q * 0.72 for q in c))
    col = m.mix(m.rng(m.noise(p, 11, 3), 0.35, 0.7, 0, 0.18), col, tuple(q * 0.8 for q in c))
    h = m.nt.nodes.new("ShaderNodeAttribute")
    h.attribute_name = "hem"
    h = h.outputs["Fac"]
    seam = m.math("MULTIPLY", m.rng(h, 0.0145, 0.0165), m.rng(h, 0.0195, 0.0175))            # the stitch line of the turned hem
    col = m.mix(m.math("MULTIPLY", seam, 0.45), col, tuple(q * 0.35 for q in c))
    m.set(Base_Color=col, Roughness=0.9, Specular_IOR_Level=0.18, Sheen_Weight=0.10, Sheen_Roughness=0.5)
    # small creases the simulation is too coarse for: slanting pulls, stronger in some places than others
    where = m.rng(m.noise(p, 5, 2), 0.35, 0.65)
    n = m.nt.nodes.new("ShaderNodeMapping")
    m.nt.links.new(p, n.inputs[0])
    n.inputs["Rotation"].default_value = (0.0, math.radians(24), 0.0)
    n.inputs["Scale"].default_value = (0.55, 1.0, 1.9)
    m.bump(m.math("MULTIPLY", m.noise(n.outputs[0], 13, 2.5, 0.45), where), 0.55, 0.022)
    m.bump(m.math("SUBTRACT", 1.0, seam), 0.35, 0.0015)
    m.bump(m.noise(p, 1000, 2), 0.35, 0.0004)
    return m.m


def place_people(z, s):
    shown = set()
    want = {"skin": s.get("window"), "cloth": s.get("window") if s.get("glass_shirt") else None}
    if want != WINDOW:                                  # his skin's window changed: make its materials again
        WINDOW.clear()
        WINDOW.update(want)
        for k in list(_mats):
            if k[0] == "patient":
                old = _mats.pop(k)
                kind = k[1]
                for n, o in PEOPLE.items():
                    if old.name in [m.name for m in o.data.materials if m]:
                        o.data.materials[0] = _mats.setdefault(k, cloth_mat("patient", "suit") if kind == "suit" else person_material(n))
    for k in z.files:
        if not k.startswith("mesh|"):
            continue
        name = k[5:]
        o = PEOPLE[name]
        dress(o, name)
        o.data.vertices.foreach_set("co", np.asarray(z[k], np.float32).ravel())
        if name == "patient.suit" or name.endswith(".bodyfull"):   # not drawn: polygons bridging his open shirt, skin deep under a T-shirt
            if len(o.data.materials) < 2:
                clear_ = bpy.data.materials.new("nothing")
                clear_.use_nodes = True
                nt = clear_.node_tree
                nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], nt.nodes["Material Output"].inputs["Surface"])
                o.data.materials.append(clear_)
            hid = f"hide|{name.split('.')[0].split('_')[0]}.{name.split('.')[1]}"     # (a face's body is named for it: rescuer_shout)
            gone = z[hid] if hid in z.files else np.zeros(len(o.data.polygons), bool)
            o.data.polygons.foreach_set("material_index", gone.astype(np.int32))
            me = o.data                                   # and their edge is creased, or smoothing would drag it across the gap
            le = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("edge_index", le)
            lt = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_total", lt)
            g = np.repeat(gone, lt)
            cut = (np.bincount(le, g, len(me.edges)) > 0) & (np.bincount(le, ~g, len(me.edges)) > 0)
            a = me.attributes.get("crease_edge") or me.attributes.new("crease_edge", "FLOAT", "EDGE")
            a.data.foreach_set("value", cut.astype(np.float32))
        o.data.update()
        o.hide_render = o.hide_viewport = False
        shown.add(name)
    for n, o in PEOPLE.items():
        if n not in shown or n in s.get("hide", []):
            o.hide_render = o.hide_viewport = True


# --- the room --------------------------------------------------------------------------------------------------------------
def link(o):
    scene.collection.objects.link(o)
    return o


def mesh(name, verts, faces, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    return o


def studio_room(spec):
    """A gray studio sweep, like the channel's backdrop, with a real floor under it: big matte tiles, faintly reflective."""
    m = Mat("floor")
    tc = m.nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    x = m.xyz(tc)
    tile, seam = 0.60, 0.0022
    lines = []
    for c in (m.math("ADD", x[0], 0.22), m.math("ADD", x[1], 0.13)):
        d = m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", m.math("DIVIDE", c, tile)), 0.5))
        lines.append(m.rng(d, 0.5 - seam / tile * 1.6, 0.5 - seam / tile * 0.6))
    depth = spec.get("wall", 2.6)
    on = m.rng(x[1], depth - 1.1, depth - 1.5)                          # no tiles up the wall
    line = m.math("MULTIPLY", m.math("MAXIMUM", *lines), on)
    base_ = m.mix(m.rng(x[2], 0.0, 2.6), (0.215, 0.228, 0.250), (0.30, 0.315, 0.34))
    base_ = m.mix(m.math("MULTIPLY", m.rng(m.noise(tc, 260, 2), 0.42, 0.72, 0, 0.22), on), base_, (0.15, 0.155, 0.17))
    m.set(Base_Color=m.mix(m.math("MULTIPLY", line, 0.75), base_, (0.085, 0.088, 0.095)),
          Roughness=m.math("ADD", m.rng(m.noise(tc, 5, 3), 0.3, 0.7, 0.42, 0.46), m.math("MULTIPLY", m.math("SUBTRACT", 1.0, on), 0.4)), Specular_IOR_Level=0.35)
    m.bump(m.math("SUBTRACT", 1.0, line), 0.35, 0.0012)
    r, high = 0.9, 6.0
    prof = [(-9.0, 0.0), (depth - r, 0.0)]
    prof += [(depth - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)[1:]]
    prof += [(depth, high)]
    v = [(x, y, z) for x in (-14, 14) for y, z in prof]
    n = len(prof)
    f = [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]
    o = mesh("sweep", v, f, m.m, smooth=True)
    a = math.radians(spec.get("wall_turn", 0))
    o.rotation_euler = (0, 0, a)
    return o


def area(name, loc, at, power, size, color=(1, 1, 1), size_y=None, spread=None):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = power, color, size
    if size_y:
        d.shape, d.size_y = "RECTANGLE", size_y
    if spread:
        d.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera(c):
    d = bpy.data.cameras.new("cam")
    o = link(bpy.data.objects.new("cam", d))
    d.sensor_fit, d.sensor_height, d.lens = "VERTICAL", 24, c["lens"]
    d.clip_start = 0.02
    d.shift_y = c.get("shift", 0.0)
    eye, at, up = Vector(c["eye"]), Vector(c["at"]), Vector(c.get("up", (0, 0, 1)))
    f = (at - eye).normalized()
    r = f.cross(up).normalized()
    u = r.cross(f)
    o.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4()
    if c.get("fstop"):
        d.dof.use_dof = True
        d.dof.aperture_fstop = c["fstop"]
        d.dof.focus_distance = (Vector(c["focus_at"]) - eye).dot(f) if c.get("focus_at") else (at - eye).length
    scene.camera = o
    return o


# --- props ------------------------------------------------------------------------------------------------------------------
ART = os.path.join(os.path.dirname(SPEC["people"]), "art")


def art(name):
    plain = os.path.join(ART, f"{name}_plain.png")
    return plain if SPEC.get("plain") and os.path.exists(plain) else os.path.join(ART, f"{name}.png")


def solid(name, rgb, rough=0.45, metal=0.0, coat=0.0, emit=0.0, grain=0.0, spec=0.4):
    m = Mat(name)
    m.set(Base_Color=rgb, Roughness=rough, Metallic=metal, Coat_Weight=coat, Specular_IOR_Level=spec)
    if emit:
        m.set(Emission_Color=rgb, Emission_Strength=emit)
    if grain:
        tc = m.nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        m.bump(m.noise(tc, 900, 2), grain, 0.0004)
    return m.m


def slab(name, size, r, mat, parent=None, at=(0, 0, 0), turn=(0, 0, 0), seg=5):
    """A rounded box: size x, y, z, standing on its own bottom face at `at`."""
    x, y, z = (q / 2 for q in size)
    v = [(i * x, j * y, k * z + z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, v, f, mat)
    b = o.modifiers.new("round", "BEVEL")
    b.width, b.segments, b.limit_method = min(r, min(size) * 0.49), seg, "NONE"
    for p in o.data.polygons:
        p.use_smooth = True
    o.modifiers.new("shade", "WEIGHTED_NORMAL")
    o.parent, o.location, o.rotation_euler = parent, at, [math.radians(a) for a in turn]
    return o


def picture(name, w, h, path, parent=None, at=(0, 0, 0), turn=(0, 0, 0), emit=0.0, rough=0.4, r=0.0, coat=0.0):
    """A flat panel (facing up) with a picture on it, corners rounded by r."""
    pts, n = [], 8
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0))
    o = mesh(name, pts, [list(range(len(pts)))])
    uv = o.data.uv_layers.new(name="uv")
    for lp in o.data.loops:
        x, y, _ = pts[lp.vertex_index]
        uv.data[lp.index].uv = (x / w + 0.5, y / h + 0.5)
    m = Mat(name)
    c = m.image(path)
    m.set(Base_Color=c, Roughness=rough, Coat_Weight=coat, Coat_Roughness=0.05)
    if emit:
        m.set(Base_Color=(0, 0, 0), Emission_Color=c, Emission_Strength=emit)
    o.data.materials.append(m.m)
    o.parent, o.location, o.rotation_euler = parent, at, [math.radians(a) for a in turn]
    return o


def base(t):
    e = link(bpy.data.objects.new(t["kind"], None))
    e.location = t.get("at", (0, 0, 0))
    e.rotation_euler = (math.radians(t.get("tilt", 0)), 0, math.radians(t.get("turn", 0)))
    return e


def tube(name, pts, r, mat, res=4):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, res
    sp = c.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*map(float, p), 1)
    sp.use_smooth = True
    c.materials.append(mat)
    return link(bpy.data.objects.new(name, c))


def prop_phone(t, z, s):
    e = base(t)
    slab("phone body", (0.0752, 0.1560, 0.0086), 0.0085, solid("phone rim", (0.05, 0.055, 0.065), 0.28, 0.9), e)
    slab("phone glass", (0.0728, 0.1536, 0.0010), 0.0005, solid("phone glass", (0.004, 0.004, 0.005), 0.06, 0, 1.0), e, (0, 0, 0.0080))
    picture("phone screen", 0.0690, 0.1496, art(t.get("screen", "phone")), e, (0, 0, 0.00915), emit=t.get("glow", 2.6), r=0.0095)


def prop_aed(t, z, s):
    e = base(t)
    shell = solid("aed shell", (0.72, 0.74, 0.75), 0.42, grain=0.15)
    green = solid("aed green", (0.012, 0.23, 0.115), 0.4, grain=0.1)
    slab("aed", (0.27, 0.235, 0.075), 0.022, shell, e)
    slab("aed skirt", (0.276, 0.241, 0.030), 0.012, green, e)
    picture("aed face", 0.246, 0.206, art("aed_face"), e, (0, 0, 0.0756), r=0.018, rough=0.35, coat=0.4)
    if t.get("lit"):                                     # switched on: a green light by the face
        slab("aed on", (0.020, 0.020, 0.006), 0.0029, solid("aed on", (0.05, 1.0, 0.25), 0.3, emit=9.0), e, (-0.098, -0.080, 0.0752))
    slab("aed hinge", (0.20, 0.018, 0.022), 0.008, green, e, (0, 0.117, 0.066))
    lid = link(bpy.data.objects.new("lid", None))
    lid.parent, lid.location, lid.rotation_euler = e, (0, 0.121, 0.080), (math.radians(t.get("lid", 104)), 0, 0)
    slab("aed lid", (0.27, 0.235, 0.022), 0.010, green, lid, (0, 0.121, -0.011))
    picture("aed lid art", 0.236, 0.163, art("aed_lid"), lid, (0, 0.122, 0.0113), r=0.012)
    hot = 7.0 if t.get("shock") else 1.6
    slab("shock button", (0.040, 0.040, 0.010), 0.0049, solid("shock", (1.0, 0.27, 0.02), 0.3, 0, 0.5, emit=hot), e, (0.078, -0.066, 0.0752))
    picture("shock bolt", 0.026, 0.026, art("bolt"), e, (0.078, -0.066, 0.0853), emit=2.5)


def prop_cabinet(t, z, s):
    """The AED box on the wall: a white frame, glass, the machine inside, the green sign above."""
    e = base(t)
    white, dark = solid("cab", (0.80, 0.82, 0.84), 0.35), solid("cab in", (0.30, 0.32, 0.34), 0.6)
    w, h, d = 0.42, 0.44, 0.17
    slab("cab back", (w, 0.02, h), 0.006, dark, e, (0, 0.02, 0))
    for x in (-1, 1):
        slab("cab side", (0.03, d, h), 0.008, white, e, (x * (w / 2), -d / 2, 0))
    for zz in (0, h - 0.03):
        slab("cab end", (w + 0.03, d, 0.03), 0.008, white, e, (0, -d / 2, zz))
    inner = {"kind": "aed", "at": (0, 0, 0)}
    b = link(bpy.data.objects.new("cab aed", None))
    b.parent, b.location, b.rotation_euler = e, (0, -0.055, 0.19), (math.radians(78), 0, 0)
    slab("cab unit", (0.27, 0.235, 0.075), 0.022, solid("aed shell", (0.72, 0.74, 0.75), 0.42), b, (0, 0, -0.04))
    picture("cab face", 0.246, 0.206, art("aed_face"), b, (0, 0, 0.0365), r=0.018)
    slab("sign", (0.36, 0.014, 0.43), 0.004, solid("sign edge", (0.8, 0.82, 0.82), 0.5), e, (0, 0.0, h + 0.09))
    picture("sign art", 0.345, 0.414, art("sign"), e, (0, -0.0082, h + 0.09 + 0.215), (90, 0, 0), emit=0.25, rough=0.5)


def prop_pads(t, z, s):
    for side in ("right", "left"):
        lo, hi, uv = (z[f"pad|{side}|{k}"] for k in ("base", "top", "uv"))
        nu, nv = 15, 21
        n = nu * nv
        idx = lambda i, j: i * nv + j  # noqa: E731
        f = [(idx(i, j) + n, idx(i + 1, j) + n, idx(i + 1, j + 1) + n, idx(i, j + 1) + n) for i in range(nu - 1) for j in range(nv - 1)]
        rim = [idx(i, 0) for i in range(nu)] + [idx(nu - 1, j) for j in range(1, nv)] + [idx(i, nv - 1) for i in range(nu - 2, -1, -1)] + [idx(0, j) for j in range(nv - 2, 0, -1)]
        f += [(rim[k], rim[(k + 1) % len(rim)], rim[(k + 1) % len(rim)] + n, rim[k] + n) for k in range(len(rim))]
        o = mesh(f"pad {side}", np.concatenate([lo, hi]), f, smooth=True)
        lay = o.data.uv_layers.new(name="uv")
        for lp in o.data.loops:
            lay.data[lp.index].uv = uv[lp.vertex_index % n]
        m = Mat(f"pad {side}")
        c = m.image(art("pad"))
        m.set(Base_Color=c, Roughness=0.55, Specular_IOR_Level=0.3)
        if t.get("lit"):
            m.set(Emission_Color=m.mix(0.5, c, (1.0, 0.62, 0.22)), Emission_Strength=0.35 * t["lit"])
        o.data.materials.append(m.m)
        c0 = np.asarray(hi).mean(0)
        if f"wire|{side}" in z.files:
            w = z[f"wire|{side}"]
            tube(f"wire {side}", w, 0.0022, solid("wire", (0.72, 0.74, 0.76), 0.5))
            slab("snap", (0.024, 0.030, 0.007), 0.003, solid("snap", (0.05, 0.22, 0.55), 0.4), None, tuple(map(float, w[0] - np.array([0, 0, 0.002]))))
        if t.get("lit"):
            d = bpy.data.lights.new("padlight", "POINT")
            d.energy, d.color, d.shadow_soft_size = 1.6 * t["lit"], (1.0, 0.72, 0.35), 0.05
            lo_ = link(bpy.data.objects.new("padlight", d))
            lo_.location = tuple(map(float, c0 + np.array([0, -0.02 if side == "left" else 0, 0.08])))


def prop_beacons(t, z, s):
    """An ambulance arriving behind them, out of focus, its red and blue lights washing over the room."""
    e = base({"kind": "ambulance", "at": t.get("at", (-0.75, 5.6, 0.0)), "turn": t.get("turn", 14)})
    white = solid("amb", (0.82, 0.84, 0.86), 0.3, coat=0.4)
    slab("amb box", (2.05, 3.2, 1.75), 0.09, white, e, (0, 2.4, 0.45))
    slab("amb cab", (1.90, 1.3, 1.05), 0.16, white, e, (0, 0.55, 0.40))
    slab("amb nose", (1.86, 0.9, 0.62), 0.16, white, e, (0, -0.05, 0.38))
    glass = solid("amb glass", (0.015, 0.02, 0.028), 0.08, 0, 1.0)
    slab("amb glass", (1.66, 0.10, 0.47), 0.05, glass, e, (0, -0.10, 0.955), (-7, 0, 0))
    for x in (-1, 1):                                                   # mirrors, and the blue six-armed star over the cab
        slab("mirror", (0.20, 0.08, 0.30), 0.04, solid("mirror", (0.05, 0.055, 0.06), 0.4), e, (x * 1.12, -0.08, 0.98))
    blue = solid("star", (0.01, 0.07, 0.42), 0.4)
    for a in (0, 60, 120):
        k = link(bpy.data.objects.new("star", None))
        k.parent, k.location, k.rotation_euler = e, (0, 0.79, 1.80), (0, math.radians(a), 0)
        slab("star arm", (0.135, 0.03, 0.52), 0.006, blue, k, (0, 0, -0.26))
    slab("amb stripe", (2.07, 3.22, 0.17), 0.02, solid("amb stripe", (0.85, 0.10, 0.03), 0.4), e, (0, 2.4, 1.02))
    slab("amb stripe2", (1.885, 0.92, 0.12), 0.05, solid("amb stripe", (0.85, 0.10, 0.03), 0.4), e, (0, -0.07, 0.62))
    slab("amb grille", (0.95, 0.05, 0.22), 0.03, solid("grille", (0.03, 0.03, 0.035), 0.4), e, (0, -0.49, 0.58))
    slab("amb bumper", (1.9, 0.16, 0.16), 0.05, solid("bumper", (0.08, 0.085, 0.09), 0.5), e, (0, -0.48, 0.30))
    for x in (-1, 1):
        slab("head", (0.30, 0.06, 0.15), 0.05, solid("headlamp", (1.0, 0.95, 0.85), 0.3, emit=9), e, (x * 0.70, -0.48, 0.64))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.26, location=(0, 0, 0))
        w = bpy.context.active_object
        w.parent, w.location, w.rotation_euler = e, (x * 0.84, 0.35, 0.36), (0, math.radians(90), 0)
        w.data.materials.append(solid("tyre", (0.02, 0.02, 0.022), 0.8))
    slab("bar", (1.5, 0.26, 0.05), 0.02, solid("bar", (0.03, 0.03, 0.035), 0.4), e, (0, 1.05, 1.45 + 0.75))
    slab("bar mount", (1.7, 0.5, 0.80), 0.10, white, e, (0, 1.1, 1.40))
    for k, x in enumerate((-0.60, -0.36, -0.12, 0.12, 0.36, 0.60)):
        col = (1.0, 0.03, 0.02) if x < 0 else (0.03, 0.14, 1.0)
        slab("beacon", (0.21, 0.24, 0.15), 0.05, solid(f"beacon{k}", col, 0.3, emit=26 if k in (0, 1, 4, 5) else 12), e, (x, 1.05, 2.24))
    area("red wash", (-2.1, 1.6, 1.7), (0.0, 0.2, 0.3), t.get("wash", 110), 0.8, (1.0, 0.06, 0.04))
    area("blue wash", (2.3, 1.7, 1.7), (0.1, 0.2, 0.3), t.get("wash", 110) * 1.5, 0.8, (0.05, 0.18, 1.0))


def prop_wash(t, z, s):
    """The ambulance's lights, out of the picture behind them: red from one side, blue from the other, taking turns."""
    area("red wash", (-2.3, 2.6, 1.9), (0.0, 0.2, 0.3), 260 * t["red"], 0.8, (1.0, 0.05, 0.03))
    area("blue wash", (2.5, 2.6, 1.9), (0.1, 0.2, 0.3), 400 * t["blue"], 0.8, (0.05, 0.18, 1.0))


def glow(name, r, color, strength, parent, at):
    """A light far out of focus: a soft ball, bright in the middle and gone at its rim."""
    m = Mat(name)
    face = m.math("POWER", m.math("SUBTRACT", 1.0, m.node("LayerWeight", 0.5, out=1)), 4.5)
    em, clear, mix_ = (m.nt.nodes.new(f"ShaderNode{k}") for k in ("Emission", "BsdfTransparent", "MixShader"))
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), strength
    m.nt.links.new(face, mix_.inputs[0])
    m.nt.links.new(clear.outputs[0], mix_.inputs[1])
    m.nt.links.new(em.outputs[0], mix_.inputs[2])
    m.nt.links.new(mix_.outputs[0], m.out.inputs["Surface"])
    us = np.linspace(0, 2 * math.pi, 33)[:-1]
    v = [(r * math.sin(b) * math.cos(a), r * math.sin(b) * math.sin(a), r * math.cos(b)) for b in np.linspace(0.02, math.pi - 0.02, 20) for a in us]
    f = [(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(19) for j in range(32)]
    o = mesh(name, v, f, m.m, smooth=True)
    o.parent, o.location = parent, at
    return o


def prop_doors(t, z, s):
    """A back wall with its double doors open on the night, and only the ambulance's lights beyond them, far out of focus."""
    x, y, _ = t["at"]
    e = base(dict(kind="doors", at=(x, y, 0)))
    wall = solid("back wall", (0.27, 0.285, 0.31), 0.85, grain=0.1)
    frame, steel = solid("door frame", (0.045, 0.05, 0.058), 0.4), solid("door bar", (0.55, 0.57, 0.6), 0.3, 0.9)
    w, h = 1.24, 2.16
    slab("wall l", (6, 0.12, 3.6), 0.002, wall, e, (-w / 2 - 3.06, 0, 0))
    slab("wall r", (6, 0.12, 3.6), 0.002, wall, e, (w / 2 + 3.06, 0, 0))
    slab("wall top", (w + 0.14, 0.12, 1.4), 0.002, wall, e, (0, 0, h + 0.05))
    for k in (-1, 1):
        slab("jamb", (0.07, 0.17, h + 0.05), 0.006, frame, e, (k * (w / 2 + 0.03), 0, 0))
        leaf = link(bpy.data.objects.new("leaf", None))                            # a glass leaf, swung open towards us
        leaf.parent, leaf.location, leaf.rotation_euler = e, (k * w / 2, -0.09, 0), (0, 0, math.radians(k * 82))
        for zz in (0.02, h - 0.10):
            slab("rail", (w / 2, 0.045, 0.08), 0.004, frame, leaf, (-k * w / 4, 0, zz))
        for xx in (0.03, w / 2 - 0.03):
            slab("stile", (0.06, 0.045, h - 0.04), 0.004, frame, leaf, (-k * xx, 0, 0.02))
        slab("push bar", (w / 2 - 0.12, 0.03, 0.04), 0.01, steel, leaf, (-k * w / 4, 0.05, 1.02))
    slab("lintel", (w + 0.13, 0.17, 0.07), 0.006, frame, e, (0, 0, h))
    night = Mat("night")
    night.set(Base_Color=(0, 0, 0), Emission_Color=(0.012, 0.020, 0.045), Emission_Strength=1.0, Roughness=1.0)
    slab("night", (5, 0.05, 4), 0.002, night.m, e, (0, 3.4, 0))
    slab("ground", (5, 3.2, 0.01), 0.002, solid("asphalt", (0.02, 0.022, 0.026), 0.35), e, (0, 1.72, -0.005))
    for k, (xx, zz, r, col, on) in enumerate(((0.02, 1.86, 0.62, (1.0, 0.015, 0.015), t["red"]), (0.88, 1.86, 0.62, (0.015, 0.09, 1.0), t["blue"]),
                                              (0.02, 0.72, 0.34, (1.0, 0.66, 0.36), 0.4), (0.92, 0.72, 0.34, (1.0, 0.66, 0.36), 0.4))):
        glow(f"lamp{k}", r, col, 0.15 + 3.2 * on, e, (xx, 2.6, zz))
    red, blue = area("door red", (x - 0.5, y + 2.0, 2.0), (x - 0.6, y - 4, 0.4), 320 * t["red"], 0.5, (1.0, 0.05, 0.03)), area("door blue", (x + 0.4, y + 2.0, 2.0), (x - 0.4, y - 4, 0.4), 480 * t["blue"], 0.5, (0.05, 0.18, 1.0))
    del red, blue


def prop_bag(t, z, s):
    """The paramedic's red kit bag, hanging from a hand."""
    e = link(bpy.data.objects.new("bag", None))
    e.location = t["at"]
    e.rotation_euler = (math.radians(t.get("swing", 0)), 0, math.radians(t.get("turn", 0)))
    red = solid("bag", (0.62, 0.025, 0.02), 0.7, grain=0.5)
    slab("bag body", (0.44, 0.20, 0.27), 0.055, red, e, (0, 0, -0.40))
    slab("bag band", (0.447, 0.207, 0.035), 0.012, solid("bag band", (0.86, 0.88, 0.84), 0.4), e, (0, 0, -0.30))
    slab("bag pocket", (0.26, 0.05, 0.14), 0.02, red, e, (0, -0.10, -0.37))
    tube("bag strap", [(x, 0, zz) for x, zz in ((-0.13, -0.14), (-0.11, -0.06), (-0.05, -0.005), (0.05, -0.005), (0.11, -0.06), (0.13, -0.14))], 0.011,
         solid("strap", (0.03, 0.03, 0.035), 0.7)).parent = e


PROPS = {k[5:]: v for k, v in list(globals().items()) if k.startswith("prop_")}


# --- hair -----------------------------------------------------------------------------------------------------------------------
HAIR_LOOK = {"patient": dict(melanin=0.93, red=0.05, rough=0.35, gray=0.10), "bystander": dict(melanin=0.97, red=0.3, rough=0.3, gray=0.0),
             "medic": dict(melanin=0.86, red=0.15, rough=0.32, gray=0.0), "rescuer": dict(melanin=0.95, red=0.5, rough=0.42, gray=0.0)}
_hair = {}


def hair_mat(who):
    k = HAIR_LOOK[who]
    m = Mat(f"strands {who}")
    n = m.nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    n.parametrization = "MELANIN"
    n.inputs["Melanin"].default_value = k["melanin"]
    n.inputs["Melanin Redness"].default_value = k["red"]
    n.inputs["Roughness"].default_value = k["rough"]
    n.inputs["Radial Roughness"].default_value = 0.45
    n.inputs["Random Color"].default_value = 0.25
    n.inputs["Random Roughness"].default_value = 0.2
    if k["gray"]:
        info = m.nt.nodes.new("ShaderNodeHairInfo")
        m.nt.links.new(m.rng(info.outputs["Random"], 1 - k["gray"], 1 - k["gray"] * 0.6, k["melanin"], 0.18), n.inputs["Melanin"])
    m.nt.links.new(n.outputs[0], m.out.inputs["Surface"])
    return m.m


def place_hair(z, s):
    """Strand hair rides on the head bone; MakeHuman's own hair shell stays hidden."""
    for who in SUITS:
        shell = PEOPLE.get(f"{who}.hair")
        path = os.path.join(os.path.dirname(SPEC["people"]), f"hair_{who}.npz")
        if shell is None or shell.hide_render or not os.path.exists(path):
            continue
        shell.hide_render = shell.hide_viewport = True
        if who in s.get("bald", []):
            continue
        if who not in _hair:
            q = np.load(path)
            objs = []
            for i in (0, 1):
                if f"p{i}" not in q.files:
                    continue
                p, r = q[f"p{i}"], q[f"r{i}"]
                N, K, _ = p.shape
                c = bpy.data.hair_curves.new(f"strands {who} {i}")
                c.add_curves([K] * N)
                c.position_data.foreach_set("vector", p.astype(np.float32).ravel())
                taper = np.interp(np.linspace(0, 1, K), [0, 0.6, 1], [1, 0.9, 0.35])
                a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")
                a.data.foreach_set("value", (r[:, None] * taper).astype(np.float32).ravel())
                c.materials.append(_mats.setdefault((who, "strands"), hair_mat(who)))
                objs.append(c)
            _hair[who] = (objs, (q["band"], q["axis"]) if "band" in q.files else None)
        M = Matrix(s["bones"][who])
        objs, band = _hair[who]
        for c in objs:
            link(bpy.data.objects.new(c.name, c)).matrix_world = M
        if band:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.006, major_segments=40, minor_segments=12)
            t = bpy.context.active_object
            t.matrix_world = M @ (Matrix.Translation(Vector(band[0])) @ Vector((0, 0, 1)).rotation_difference(Vector(band[1])).to_matrix().to_4x4())
            t.data.materials.append(solid("band", (0.55, 0.05, 0.04), 0.7))


# --- anatomy --------------------------------------------------------------------------------------------------------------------
def tissue(kind, s):
    m = Mat(f"in {kind}")
    p = m.rest()
    look = {"bone": ((0.80, 0.71, 0.55), 0.5), "sternum": ((0.84, 0.75, 0.58), 0.48), "cartilage": ((0.70, 0.78, 0.80), 0.36),
            "heart": ((0.42, 0.035, 0.030), 0.34), "aorta": ((0.62, 0.07, 0.045), 0.38), "vein": ((0.10, 0.13, 0.36), 0.4),
            "coronary": ((0.75, 0.22, 0.10), 0.35), "lung": ((0.60, 0.29, 0.28), 0.55), "brain": ((0.72, 0.46, 0.42), 0.42)}[kind]
    c = m.mix(m.rng(m.noise(p, 90, 4), 0.35, 0.7, 0, 0.55), look[0], tuple(q * 0.62 for q in look[0]))
    m.set(Base_Color=c, Roughness=look[1], Subsurface_Weight=0.08, Subsurface_Scale=0.004, Specular_IOR_Level=0.45)
    m.bump(m.noise(p, 260, 3), 0.25, 0.0006)
    if kind == "heart":
        m.bump(m.noise(m.scaled(p, (1, 1, 0.35)), 170, 3), 0.35, 0.0012)
    x = m.xyz(p)
    if kind in ("sternum", "cartilage", "bone") and s.get("target"):
        t = s["spot_rest"]                 # the lower half of the breastbone, lit from inside
        half = m.math("MULTIPLY", m.rng(x[2], t["top"] + 0.006, t["top"] - 0.010), m.rng(x[2], t["bottom"] - 0.012, t["bottom"]))
        if kind == "sternum":
            m.set(Emission_Color=(1.0, 0.36, 0.02), Emission_Strength=m.math("MULTIPLY", half, 2.6 * s["target"]))
            m.set(Base_Color=m.mix(half, c, (0.9, 0.34, 0.03)))
    if kind == "heart" and s.get("squeeze"):
        m.set(Emission_Color=(1.0, 0.05, 0.02), Emission_Strength=0.10 + 0.30 * s["squeeze"])
    if kind == "bone" and s.get("faint"):
        return faint(m, s["faint"])
    if kind == "cartilage" and s.get("faint"):
        return faint(m, s["faint"])
    if kind == "brain" and s.get("lit_brain"):
        m.set(Emission_Color=(1.0, 0.22, 0.10), Emission_Strength=0.35 * s["lit_brain"])
    return m.m


def faint(m, a):
    nt = m.nt
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m.math("ADD", a, m.math("MULTIPLY", m.node("LayerWeight", 0.4, out=1), 0.4), clamp=True), mx.inputs[0])
    nt.links.new(clear.outputs[0], mx.inputs[1])
    nt.links.new(m.b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], m.out.inputs["Surface"])
    return m.m


def place_insides(z, s):
    for k in z.files:
        if not (k.startswith("in|") and k.endswith("|co")):
            continue
        _, name, kind, _ = k.split("|")
        co, fc, fv, r0 = (z[k[:-2] + e] for e in ("co", "fc", "fv", "rest"))
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.ravel())
        me.loops.add(len(fv))
        me.loops.foreach_set("vertex_index", fv)
        me.polygons.add(len(fc))
        me.polygons.foreach_set("loop_start", np.cumsum(fc) - fc)
        me.polygons.foreach_set("loop_total", fc)
        me.polygons.foreach_set("use_smooth", np.ones(len(fc), bool))
        me.update(calc_edges=True)
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", r0.ravel())
        me.materials.append(tissue(kind, s))
        o = link(bpy.data.objects.new("in " + name, me))
        if kind in ("heart", "brain", "lung", "aorta", "vein"):
            sm = o.modifiers.new("smooth", "SMOOTH")
            sm.factor, sm.iterations = 0.5, 4 if kind != "brain" else 1
    ways = [z[k] for k in z.files if k.startswith("blood|")]
    if ways:
        red = solid("blood", (1.0, 0.035, 0.02), 0.3, emit=5.0)
        wall = Mat("vessel")
        wall.set(Base_Color=(0.75, 0.06, 0.04), Roughness=0.3, Emission_Color=(1.0, 0.05, 0.03), Emission_Strength=0.5)
        wall = faint(wall, 0.22)
        for w in ways:
            tube("vessel", w[36:], 0.0044, wall)
            step = np.linalg.norm(np.diff(w, axis=0), axis=1)
            L = np.r_[0, np.cumsum(step)]
            gap = 0.0210 if "flow" in s else 0.0105
            for q in np.arange(0.012 + s.get("flow", 0.0) % gap, L[-1], gap):
                pt = np.array([np.interp(q, L, w[:, i]) for i in range(3)])
                bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.0040 if "flow" in s else 0.0030, location=pt)
                b = bpy.context.active_object
                b.data.materials.append(red)
                for p in b.data.polygons:
                    p.use_smooth = True


def lights(s):
    at = s.get("center", (0, 0, 0.35))
    k = s.get("light", {})
    c = Vector(at)
    turn_ = Matrix.Rotation(math.radians(k.get("turn", 0)), 4, "Z")
    p = lambda *v: tuple(c + (turn_ @ Vector(v)))  # noqa: E731
    area("key", p(-1.7, -2.1, 2.6), at, k.get("key", 190), 1.5, (1.0, 0.955, 0.90))
    area("fill", p(2.6, -1.7, 1.3), at, k.get("fill", 45), 2.6, (0.84, 0.91, 1.0))
    area("rim", p(1.6, 2.1, 2.3), at, k.get("rim", 150), 0.9, (0.90, 0.95, 1.0))
    area("top", p(-0.2, 0.4, 3.4), at, k.get("top", 70), 2.2, (1, 1, 1))
    w = scene.world or bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.60, 0.68, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = k.get("world", 0.22)


KEEP = set(o.name for o in bpy.data.objects)


def clear():
    for o in list(bpy.data.objects):
        if o.name not in KEEP:
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
    kept = {m.name for m in _mats.values()}                       # and what the last frame made, or a long run fills the memory
    for pile in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras, bpy.data.materials):
        for d in [d for d in pile if d.users == 0 and d.name not in kept]:
            pile.remove(d)


# --- render settings ---------------------------------------------------------------------------------------------------------
def setup():
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = SPEC.get("width", 1080), SPEC.get("height", 1920), 100
    r.image_settings.file_format = "PNG"
    r.film_transparent = False
    r.use_persistent_data = SPEC.get("persistent", False)       # kept data goes stale: parts made anew each frame came out black now and then
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    if SPEC.get("engine", "CYCLES") == "CYCLES":
        r.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        c = scene.cycles
        c.device = "GPU"
        c.samples = SPEC.get("samples", 160)
        c.use_adaptive_sampling, c.adaptive_threshold = True, SPEC.get("noise", 0.015)
        c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 8, 4, 4, 24
        c.sample_clamp_indirect = 6
        c.film_exposure = 1.0
    else:
        r.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = SPEC.get("samples", 48)
        scene.eevee.use_raytracing = True


def draw(shot):
    t0 = time.time()
    clear()
    z = np.load(shot["npz"], allow_pickle=False)
    s = json.loads(str(z["spec"])) | shot.get("over", {})
    place_people(z, s)
    place_tees(z)
    place_hair(z, s)
    studio_room(s)
    place_insides(z, s)
    for t in s.get("things", []):
        PROPS[t["kind"]](t, z, s)
    lights(s)
    camera(s["cam"])
    scene.view_settings.exposure = s.get("exposure", 0.0)
    part = shot["out"][:-4] + ".part.png"        # renamed once whole, so a run cut short never leaves half a picture
    scene.render.filepath = part
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(part, shot["out"])
    print(f"SHOT {shot['out']} setup {t1 - t0:.1f}s render {time.time() - t1:.1f}s", flush=True)


setup()
for shot in SPEC["shots"]:
    try:
        draw(shot)
    except Exception:                    # one broken shot shouldn't waste the run (the Blender lock is shared)
        import traceback
        traceback.print_exc()
        print("Error in", shot["out"], flush=True)
