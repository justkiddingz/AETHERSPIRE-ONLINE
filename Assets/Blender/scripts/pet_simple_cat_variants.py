"""
Makes the other colour variants of the SimpleCat as full copies (mesh + rig + animation) standing to the RIGHT of the original:
  SimpleCat (grey, x = 21)  ->  SimpleCat_White (x + 3)  ->  SimpleCat_Orange (x + 6)
Run after build -> transplant -> rig -> colour(grey) -> anim.  Re-run it whenever the grey cat changes (old copies are deleted first).
Copies share the same actions (same NLA clip sequence) and are recoloured by pet_simple_cat_colour.py with SC_VARIANT / SC_COLNAME.
"""
import bpy

scene = bpy.data.scenes["Poling_Anim"]
src_col = bpy.data.collections["SimpleCat"]
SPACING = globals().get("SC_VARIANT_SPACING", 3.0)
VARIANTS = [("white", "SimpleCat_White"), ("orange", "SimpleCat_Orange")]

def wipe(name):
    c = bpy.data.collections.get(name)
    if not c:
        return
    for o in list(c.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
            elif isinstance(d, bpy.types.Armature): bpy.data.armatures.remove(d)
    bpy.data.collections.remove(c)

for k, (variant, cname) in enumerate(VARIANTS, start=1):
    wipe(cname)
    col = bpy.data.collections.new(cname)
    scene.collection.children.link(col)
    mp = {}
    for o in src_col.objects:
        n = o.copy()
        if o.data is not None:
            n.data = o.data.copy()
        n.name = o.name + "." + variant
        col.objects.link(n)
        mp[o] = n
    for o, n in mp.items():                                   # relink parents + armature modifiers to the copies
        if o.parent in mp:
            n.parent = mp[o.parent]
            n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for m in n.modifiers:
            if m.type == "ARMATURE" and m.object in mp:
                m.object = mp[m.object]
    rig = mp[bpy.data.objects["SC_Rig"]]
    rig.location.x += SPACING * k                             # children follow (parented to the rig)
    bpy.context.view_layer.update()
    g = {"__name__": "__main__", "bpy": bpy, "SC_VARIANT": variant, "SC_COLNAME": cname, "SC_CX": 21.0 + SPACING * k, "SC_DX": SPACING * k}
    exec(open(__file__.replace("pet_simple_cat_variants.py", "pet_simple_cat_colour.py") if "__file__" in globals() else
             r"C:\Users\taego\Desktop\AETHERSPIRE ONLINE\Assets\Blender\scripts\pet_simple_cat_colour.py", encoding="utf-8").read(), g)
print("[SimpleCatVariants] made", [c for _, c in VARIANTS])
