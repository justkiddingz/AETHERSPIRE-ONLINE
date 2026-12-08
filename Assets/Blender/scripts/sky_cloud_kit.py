"""
Aetherspire Online - SKY CLOUD KIT (made 2026-12-07 for the capital concept; the user liked "clouds everywhere", then
asked to take the cloud props out and KEEP them for later). Four heaps of faceted balls with flat bottoms + a placer
that makes the 4 layers: sea of clouds below, banks hugging an island, tall towers on the horizon, small drifters.

Run inside Blender:  exec(open(r"<repo>/Assets/Blender/scripts/sky_cloud_kit.py", encoding="utf-8").read())
  meshes = cloud_meshes()                 -> 4 unit-size cloud meshes ("SKY_Cloud0..3")
  add_sky(scene, half=70, seed=11)        -> places the whole cloud sky round a square island of half size `half` (m)
  save_blend()                            -> Assets/Blender/Capital/CloudKit.blend
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = os.environ.get("AETHERSPIRE_REPO", r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE")


def _lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def cloud_material():
    m = bpy.data.materials.get("SKY_Cloud") or bpy.data.materials.new("SKY_Cloud")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*_lin("F4F7FF"), 1)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Emission Color"].default_value = (*_lin("BFD6FF"), 1)
    b.inputs["Emission Strength"].default_value = 0.16
    m.diffuse_color = (*_lin("F4F7FF"), 1)
    return m


def cloud_meshes():
    out = []
    for i, n in enumerate((7, 9, 6, 11)):
        name = "SKY_Cloud%d" % i
        if bpy.data.meshes.get(name):
            out.append(bpy.data.meshes[name])
            continue
        r = random.Random(100 + i)
        bm = bmesh.new()
        for _ in range(n):
            x = r.uniform(-1.0, 1.0)
            rad = (0.62 - 0.30 * abs(x)) * r.uniform(0.8, 1.15)
            c = Vector((x, r.uniform(-0.45, 0.45) * (1 - abs(x) * 0.5), rad * 0.35))
            made = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                              matrix=Matrix.Translation(c) @ Matrix.Diagonal((rad, rad * 0.9, rad * 0.72, 1)))
            for v in made["verts"]:
                v.co = c + (v.co - c) * (1 + r.uniform(-0.07, 0.07))
        for v in bm.verts:                      # flat bottom
            if v.co.z < 0.02:
                v.co.z = 0.02 + (v.co.z - 0.02) * 0.18
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(cloud_material())
        for poly in me.polygons:
            poly.use_smooth = True
        out.append(me)
    return out


def add_sky(scene, half=70.0, seed=11):
    R = random.Random(seed)
    meshes = cloud_meshes()

    def puff(x, y, z, size, tall=1.0):
        ob = bpy.data.objects.new("cloud", meshes[R.randrange(len(meshes))])
        ob.location, ob.rotation_euler.z = (x, y, z), R.uniform(0, math.tau)
        ob.scale = (size, size * R.uniform(0.75, 1.0), size * tall)
        ob["grp"] = "cloud"
        scene.collection.objects.link(ob)

    step = 24                                   # 1. sea of clouds below, out to the horizon
    for i in range(-22, 23):
        for j in range(-22, 23):
            x, y = i * step + R.uniform(-9, 9), j * step + R.uniform(-9, 9)
            if math.hypot(x, y) <= 520:
                puff(x, y, -50 - R.uniform(0, 8), R.uniform(15, 25), R.uniform(0.5, 0.85))
    for i in range(46):                         # 2. banks hugging the island's rock
        a = i * math.tau / 46 + R.uniform(-0.05, 0.05)
        d = (half + R.uniform(8, 26)) / max(abs(math.cos(a)), abs(math.sin(a)), 0.82)
        puff(d * math.cos(a), d * math.sin(a), -R.uniform(14, 30), R.uniform(10, 18), R.uniform(0.7, 1.0))
    for i in range(30):                         # 3. tall towers round the horizon
        a = i * math.tau / 30 + R.uniform(-0.08, 0.08)
        d = R.uniform(300, 430)
        s0 = R.uniform(30, 52)
        for dz, ss in ((0, 1.0), (0.55, 0.72), (1.0, 0.46)):
            puff(d * math.cos(a) + R.uniform(-8, 8), d * math.sin(a), -42 + dz * s0 * 1.25, s0 * ss, 0.95)
    for x, y, z, s0 in ((-128, 40, 6, 13), (126, -20, -2, 15), (118, 86, 34, 11), (-142, -66, -8, 16),     # 4. drifters
                        (-96, 140, 44, 14), (60, 168, 58, 17), (170, 40, 20, 13), (-190, 90, 24, 18), (30, 230, 30, 22),
                        (-60, 250, 70, 20), (150, 170, 12, 19), (-165, 10, 52, 10)):
        puff(x, y, z, s0, 0.8)


def save_blend():
    objs = []
    for i, me in enumerate(cloud_meshes()):
        ob = bpy.data.objects.get("SkyCloud_%d" % i) or bpy.data.objects.new("SkyCloud_%d" % i, me)
        ob.location = (i * 3.0, 0, 0)
        objs.append(ob)
    out = os.path.join(REPO, "Assets", "Blender", "Capital", "CloudKit.blend")
    coll = bpy.data.collections.get("SkyCloudKit") or bpy.data.collections.new("SkyCloudKit")
    for ob in objs:
        if ob.name not in coll.objects:
            coll.objects.link(ob)
    bpy.data.libraries.write(out, {coll}, fake_user=True)
    return out
