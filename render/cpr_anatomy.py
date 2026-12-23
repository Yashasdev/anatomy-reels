"""Copies the anatomy the CPR video needs out of assets/models into one npz, for anatomy/cpr_shots.py to fit to the man.

    Blender -b --factory-startup -noaudio --python render/cpr_anatomy.py -- OUT.npz
"""
import os
import sys

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[sys.argv.index("--") + 1:][0]
WANT = {"chest": None, "heart_vessels": None, "lungs": None, "spine": None, "brain": None, "airway": ["Trachea"],
        "brain_arteries": [n for n in ("Internal carotid artery.l", "Vertebral artery.l", "Basilar artery", "Middle cerebral artery (M1-segment).l")]}
data = {}
for model, only in WANT.items():
    with bpy.data.libraries.load(os.path.join(ROOT, "assets", "models", model + ".blend")) as (src, dst):
        names = [n for n in src.objects if (only is None or n in only)]
        dst.objects = list(names)
    for o in dst.objects:
        if o is not None and o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for name, o in zip(names, dst.objects):
        if name.startswith("Cross Section"):
            continue
        if o is None or o.type != "MESH":
            print("skip", model, name, None if o is None else o.type)
            continue
        me = o.data
        n = len(me.vertices)
        if not n:
            continue
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world, dtype=float)
        co = co.reshape(-1, 3).astype(float) @ M[:3, :3].T + M[:3, 3]
        cnt = np.empty(len(me.polygons), int)
        me.polygons.foreach_get("loop_total", cnt)
        lv = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", lv)
        e = np.empty(len(me.edges) * 2, int)
        me.edges.foreach_get("vertices", e)
        k = f"{model}|{name}"
        data[k + "|co"], data[k + "|fc"], data[k + "|fv"] = co.astype(np.float32), cnt.astype(np.int32), lv.astype(np.int32)
        if not len(cnt):
            data[k + "|e"] = e.reshape(-1, 2).astype(np.int32)
        if model != "brain":
            print(k, n, len(cnt), co.min(0).round(3), co.max(0).round(3))
np.savez_compressed(OUT, **data)
print("DONE anatomy", len(data))
