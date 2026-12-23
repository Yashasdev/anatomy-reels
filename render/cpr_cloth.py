"""Lets a T-shirt fall into place on a posed body (Blender's cloth simulation), so it hangs and folds like cloth.

    Blender -b --factory-startup -noaudio -t 4 --python render/cpr_cloth.py -- JOBS.json

JOBS: [{"in": npz, "out": npz, "settle": frames}]. The input npz (anatomy/cpr_shots.py) holds the body at every frame from
the rest pose to the posed one ("body": F x V x 3, "bt": triangles) and the shirt at rest ("co", "fc", "fv"). The output is the
shirt, one subdivision finer, after it has settled (and at every later frame when "keep" is set, for moving shots).
"""
import json
import os
import sys
import time

import bpy
import numpy as np

JOBS = json.load(open(sys.argv[sys.argv.index("--") + 1]))
scene = bpy.context.scene


def mesh(name, co, fc, fv):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    me.loops.add(len(fv))
    me.loops.foreach_set("vertex_index", np.asarray(fv, np.int32))
    me.polygons.add(len(fc))
    me.polygons.foreach_set("loop_start", np.asarray(np.cumsum(fc) - fc, np.int32))
    me.polygons.foreach_set("loop_total", np.asarray(fc, np.int32))
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def animate(o, frames):
    """Play a list of vertex positions, one a frame, as shape keys."""
    o.shape_key_add(name="Basis", from_mix=False)
    F = len(frames)
    for f in range(1, F):
        k = o.shape_key_add(name=f"f{f}", from_mix=False)
        k.data.foreach_set("co", np.asarray(frames[f], np.float32).ravel())
        for g, v in ((f, 0.0), (f + 1, 1.0)) + (((f + 2, 0.0),) if f < F - 1 else ()):
            k.value = v
            k.keyframe_insert("value", frame=g)
    for c in o.data.shape_keys.animation_data.action.fcurves:
        for p in c.keyframe_points:
            p.interpolation = "LINEAR"


for job in JOBS:
    t0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    z = np.load(job["in"])
    B = z["body"]
    F = len(B)
    end = F + job.get("settle", 14) - 1
    scene.frame_start, scene.frame_end = 1, end
    scene.render.fps = 30
    body = mesh("body", B[0], np.full(len(z["bt"]), 3), z["bt"].ravel())
    animate(body, B)
    col = body.modifiers.new("hit", "COLLISION")
    body.collision.thickness_outer = 0.004
    body.collision.thickness_inner = 0.02
    body.collision.cloth_friction = 12
    tee = mesh("tee", z["co"], z["fc"], z["fv"])
    sub = tee.modifiers.new("fine", "SUBSURF")
    sub.levels = sub.render_levels = 1
    dg = bpy.context.evaluated_depsgraph_get()
    me = tee.evaluated_get(dg).to_mesh()
    rest = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", rest)
    pin = tee.vertex_groups.new(name="pin")
    for i, w in enumerate(z["pin"]):
        if w > 0:
            pin.add([i], float(w), "REPLACE")
    animate(tee, z["tee"])
    m = tee.modifiers.new("cloth", "CLOTH")
    s = m.settings
    s.vertex_group_mass = "pin"
    s.pin_stiffness = 1.0
    s.quality, s.mass = 7, 0.3
    s.tension_stiffness = s.compression_stiffness = 20
    s.shear_stiffness, s.bending_stiffness = 8, job.get("bend", 4.0)
    s.tension_damping = s.compression_damping = 10
    s.bending_damping = 0.8
    s.air_damping = 1.2
    s.shrink_min = -job.get("loose", 0.035)
    m.collision_settings.collision_quality = 3
    m.collision_settings.distance_min = 0.005
    m.collision_settings.use_self_collision = bool(job.get("self"))
    m.collision_settings.self_distance_min = 0.002
    m.point_cache.frame_start, m.point_cache.frame_end = 1, end
    kept = []
    for f in range(1, end + 1):
        scene.frame_set(f)
        if f == end or (job.get("keep") and f >= job["keep"]):
            dg = bpy.context.evaluated_depsgraph_get()
            e = tee.evaluated_get(dg)
            me = e.to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            kept.append(co.reshape(-1, 3).copy())
            fc = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_total", fc)
            fv = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", fv)
            e.to_mesh_clear()
    np.savez_compressed(job["out"][:-4] + ".part.npz", co=np.array(kept), fc=fc, fv=fv, rest=rest.reshape(-1, 3))
    os.replace(job["out"][:-4] + ".part.npz", job["out"])
    print(f"CLOTH {job['out']} {end} frames {len(kept[0])} verts {time.time() - t0:.1f}s", flush=True)
