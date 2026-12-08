
import bpy, os, json, traceback
from mathutils import Vector
PROJ = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
ns = {}
out = {}
try:
    for f in ("icecream_lib.py", "icecream_models.py"):
        src = open(os.path.join(PROJ, f), encoding="utf-8").read()
        exec(compile(src, f, "exec"), ns)
    ns["PROJ"] = PROJ
    out = ns["build"]()
    sc = bpy.context.scene
    for c in sc.collection.children: c.hide_render = False
    # overview render of the whole collection on a matte counter
    stage = bpy.data.collections["Stage"]
    me = bpy.data.meshes.new("Counter"); s = 40
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("CounterTop")
    try: m.use_nodes = True
    except Exception: pass
    b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    b.inputs["Base Color"].default_value = (0.82, 0.76, 0.69, 1); b.inputs["Roughness"].default_value = 0.85
    me.materials.append(m); ob = bpy.data.objects.new("Counter", me); stage.objects.link(ob)
    hc = bpy.data.objects.new("HeroCam", bpy.data.cameras.new("HeroCam")); stage.objects.link(hc)
    hc.data.lens = 36; hc.data.clip_start = 0.05; hc.data.clip_end = 200
    target = Vector((1.89, -1.0, 0.02)); hc.location = Vector((1.89, -4.7, 2.75))
    hc.rotation_euler = (target - hc.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = hc; sc.render.film_transparent = False
    sc.render.resolution_x = 1920; sc.render.resolution_y = 1080
    bg = [n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"][0]
    sc.render.filepath = os.path.join(PROJ, "renders", "collection.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJ, "ice-cream-collection.blend"), compress=True)
    out["blend_mb"] = round(os.path.getsize(os.path.join(PROJ, "ice-cream-collection.blend"))/1e6, 1)
except Exception:
    out["error"] = traceback.format_exc()[-2500:]
json.dump(out, open(os.path.join(PROJ, "build_log.json"), "w"), indent=1)
