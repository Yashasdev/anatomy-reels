"""The people in the CPR video (fmt-types-169 v2): built once with MPFB (MakeHuman for Blender), then saved in rest pose.

    Blender -b --factory-startup -noaudio --python-expr \
        "import bpy; bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')" \
        --python render/cpr_people.py -- OUT_DIR

Writes OUT_DIR/people.npz (every mesh in rest pose with its bone weights, plus each skeleton) for anatomy/cpr_pose.py,
which works the poses out in numpy, and OUT_DIR/people.blend (the same meshes with UVs) for render/cpr_scene.py.
Only the CC0 "MakeHuman system assets" pack is used (listed in ASSETS_USED, checked against the pack's own licence file).
"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

OUT = sys.argv[sys.argv.index("--") + 1:][0]
os.makedirs(OUT, exist_ok=True)
D = LocationService.get_user_data()
TGT = os.path.join(LocationService.get_mpfb_data(), "targets")
UNIT = "expression/units/caucasian/"

# every asset here is in the CC0 system pack; "face" are expression targets baked into the mesh
PEOPLE = {
    "patient": {
        "macros": {"gender": 1.0, "age": 0.66, "muscle": 0.52, "weight": 0.60, "height": 0.52, "proportions": 0.55,
                   "race": {"caucasian": 1.0, "asian": 0.0, "african": 0.0}},
        "skin": "middleage_caucasian_male", "eyes": "grey", "eyebrows": "eyebrow006", "eyelashes": "eyelashes01",
        "hair": "short02", "clothes": ["male_casualsuit01"], "shoes": "shoes01", "keep_body": True,
        "face": {"eye-left-closure": 1.0, "eye-right-closure": 1.0, "mouth-parling": 0.25},
    },
    "rescuer": {
        "macros": {"gender": 0.0, "age": 0.54, "muscle": 0.55, "weight": 0.48, "height": 0.62, "proportions": 0.75,
                   "race": {"caucasian": 0.25, "asian": 0.0, "african": 0.75}},
        "skin": "young_african_female", "eyes": "brown", "eyebrows": "eyebrow010", "eyelashes": "eyelashes03",
        "hair": "short03", "clothes": ["female_casualsuit01"], "shoes": "shoes06",
        "face": {"eyebrows-left-down": 0.35, "eyebrows-right-down": 0.35},
        "variants": {"shout": {"mouth-open": 0.85, "eyebrows-left-inner-up": 0.6, "eyebrows-right-inner-up": 0.6}},
    },
    "bystander": {
        "macros": {"gender": 1.0, "age": 0.52, "muscle": 0.58, "weight": 0.47, "height": 0.60, "proportions": 0.7,
                   "race": {"caucasian": 0.0, "asian": 1.0, "african": 0.0}},
        "skin": "young_asian_male", "eyes": "brown", "eyebrows": "eyebrow003", "eyelashes": "eyelashes01",
        "hair": "short01", "clothes": ["male_casualsuit04"], "shoes": "shoes05",
        "face": {"eyebrows-left-down": 0.25, "eyebrows-right-down": 0.25},
    },
    "medic": {
        "macros": {"gender": 1.0, "age": 0.56, "muscle": 0.62, "weight": 0.52, "height": 0.62, "proportions": 0.7,
                   "race": {"caucasian": 0.8, "asian": 0.2, "african": 0.0}},
        "skin": "young_caucasian_male", "eyes": "brown", "eyebrows": "eyebrow005", "eyelashes": "eyelashes01",
        "hair": "short04", "clothes": ["male_casualsuit05"], "shoes": "shoes03",
        "face": {"eyebrows-left-down": 0.2, "eyebrows-right-down": 0.2},
    },
}

pack = json.load(open(os.path.join(D, "packs", "makehuman_system_assets.json")))
USED = {}


def asset(kind, name, ext="mhclo"):
    lic = pack.get(name, {}).get("license", "NOT IN PACK FILE")
    USED[f"{kind}/{name}"] = lic
    return os.path.join(D, kind, name, f"{name}.{ext}")


def load_targets(body, table):
    for nm, w in table.items():
        path = nm if "/" in nm else UNIT + nm
        path = os.path.join(TGT, path + ".target.gz")
        if not os.path.exists(path):
            print("NO TARGET", path)
            continue
        TargetService.load_target(body, path, weight=w, name=nm.replace("/", "-"))


def baked(o):
    """The object's rest mesh with shape keys and masks applied (no armature, no subdivision), weights and UVs kept."""
    for m in o.modifiers:
        on = m.type == "MASK"
        m.show_viewport = m.show_render = on
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(o.matrix_world)
    return me


def islands(me):
    """Connected pieces of a mesh, as a label per vertex."""
    lab = np.arange(len(me.vertices))
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], m)
        np.minimum.at(new, e[:, 1], m)
        if (new == lab).all():
            return lab
        lab = new


keep = {}       # name -> (mesh, group names)
bones_out = {}
for who, spec in PEOPLE.items():
    for variant, extra in {"": {}, **spec.get("variants", {})}.items():
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        macro = TargetService.get_default_macro_info_dict()
        macro.update(spec["macros"])
        body = HumanService.create_human(macro_detail_dict=macro)
        load_targets(body, {**spec.get("shape", {}), **spec["face"], **extra})
        rig = HumanService.add_builtin_rig(body, "default")
        parts = {}

        def add(kind, path, atype):
            had = set(bpy.data.objects)
            HumanService.add_mhclo_asset(path, body, asset_type=atype, material_type="MAKESKIN")
            parts[kind] = [o for o in bpy.data.objects if o not in had and o.type == "MESH"][0]

        USED[f"skins/{spec['skin']}"] = pack.get(spec["skin"], {}).get("license", "NOT IN PACK FILE")
        add("eyes", os.path.join(D, "eyes", "high-poly", "high-poly.mhclo"), "Eyes")
        USED["eyes/high-poly"] = pack.get("high-poly", {}).get("license", "NOT IN PACK FILE")
        USED[f"eyes/{spec['eyes']}"] = pack.get(spec["eyes"], {}).get("license", "NOT IN PACK FILE")
        add("brows", asset("eyebrows", spec["eyebrows"]), "Eyebrows")
        add("lashes", asset("eyelashes", spec["eyelashes"]), "Eyelashes")
        add("teeth", asset("teeth", "teeth_base"), "Teeth")
        add("tongue", asset("tongue", "tongue01"), "Tongue")
        add("hair", asset("hair", spec["hair"]), "Hair")
        for c in spec["clothes"]:
            add("suit", asset("clothes", c), "Clothes")
        add("shoes", asset("clothes", spec["shoes"]), "Clothes")
        tag = who + ("_" + variant if variant else "")
        if not variant:
            mw = rig.matrix_world
            bones_out[who] = {
                "names": [b.name for b in rig.data.bones],
                "parent": [rig.data.bones.find(b.parent.name) if b.parent else -1 for b in rig.data.bones],
                "head": np.array([mw @ b.head_local for b in rig.data.bones]),
                "tail": np.array([mw @ b.tail_local for b in rig.data.bones])}
        print(tag, "modifiers", [(m.name, m.type) for m in body.modifiers])
        for k, o in parts.items():
            keep[f"{tag}.{k}"] = (baked(o), [g.name for g in o.vertex_groups])
        if spec.get("keep_body"):  # the open-shirt body: only what the trousers and shoes hide is cut away later
            for m in body.modifiers:
                if m.type == "MASK" and "helper" not in m.name.lower():
                    print("  mask", m.name, m.vertex_group)
            hidden = [m for m in body.modifiers if m.type == "MASK" and "helper" not in m.name.lower() and "suit" in (m.name + m.vertex_group).lower()]
            keep[f"{tag}.body"] = (baked(body), [g.name for g in body.vertex_groups])
            for m in hidden:
                body.modifiers.remove(m)
            keep[f"{tag}.bodyfull"] = (baked(body), [g.name for g in body.vertex_groups])
        else:
            keep[f"{tag}.body"] = (baked(body), [g.name for g in body.vertex_groups])

data = {}
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for name, (me, groups) in keep.items():
    who = name.split(".")[0].split("_")[0]
    names = bones_out[who]["names"]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.name = name
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    W = np.zeros((n, len(names)), np.float32)
    gi = [names.index(g) if g in names else -1 for g in groups]
    for v in me.vertices:
        for g in v.groups:
            if g.group < len(gi) and gi[g.group] >= 0:
                W[v.index, gi[g.group]] += g.weight
    s = W.sum(1)
    if (s < 1e-6).any():
        print("UNWEIGHTED", name, int((s < 1e-6).sum()), "of", n)
        W[s < 1e-6, names.index("head")] = 1
        s = W.sum(1)
    W /= s[:, None]
    top = np.argsort(-W, 1)[:, :6]
    tw = np.take_along_axis(W, top, 1)
    tw /= tw.sum(1, keepdims=True)
    cnt = np.empty(len(me.polygons), int)
    me.polygons.foreach_get("loop_total", cnt)
    lv = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", lv)
    lab = islands(me)
    pieces = [(int((lab == u).sum()), co.reshape(-1, 3)[lab == u].min(0).round(2).tolist(), co.reshape(-1, 3)[lab == u].max(0).round(2).tolist()) for u in np.unique(lab)]
    print(name, n, "verts", len(pieces), "pieces", sorted(pieces, reverse=True)[:6], "mats", [m.name for m in me.materials])
    data[f"{name}|co"] = co.reshape(-1, 3)
    data[f"{name}|wi"] = top.astype(np.int16)
    data[f"{name}|ww"] = tw.astype(np.float32)
    data[f"{name}|fc"] = cnt.astype(np.int32)
    data[f"{name}|fv"] = lv.astype(np.int32)
    data[f"{name}|island"] = lab.astype(np.int32)
for who, b in bones_out.items():
    data[f"{who}|names"] = np.array(b["names"])
    data[f"{who}|parent"] = np.array(b["parent"])
    data[f"{who}|head"] = b["head"].astype(np.float64)
    data[f"{who}|tail"] = b["tail"].astype(np.float64)
np.savez_compressed(os.path.join(OUT, "people.npz"), **data)
json.dump({"assets": USED, "people": PEOPLE, "data_dir": D}, open(os.path.join(OUT, "people.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "people.blend"), compress=True)
print("ASSETS", json.dumps(USED))
print("DONE people")
