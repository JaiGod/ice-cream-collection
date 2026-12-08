
import bpy, os, json, traceback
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
    for c in bpy.context.scene.collection.children: c.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJ, "ice-cream-collection.blend"), compress=True)
    out["blend_mb"] = round(os.path.getsize(os.path.join(PROJ, "ice-cream-collection.blend"))/1e6, 1)
except Exception:
    out["error"] = traceback.format_exc()[-2500:]
json.dump(out, open(os.path.join(PROJ, "build_log.json"), "w"), indent=1)
