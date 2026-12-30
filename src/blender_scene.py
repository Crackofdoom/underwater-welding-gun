"""Builds the Blender scene (materials, rig, 210-frame animation, cameras) from the GLB.

blender -b --python src/blender_scene.py -- <repo folder> <output.blend>
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

MM = .001
COL = {  # name prefix: (sRGB hex, metallic, roughness)
    "shell": ("85871F", 0, .36), "grip_pad": ("1B1C1E", 0, .8), "grip": ("85871F", 0, .36), "guard": ("85871F", 0, .36),
    "nozzle": ("1E2024", 0, .5), "cable_gland": ("1E2024", 0, .45), "cable": ("17181A", 0, .65),
    "stage": ("C9CDD1", 1, .24), "trigger_spring": ("D0D3D6", 1, .25), "trigger": ("B9BEC4", 1, .32),
    "pull_rod": ("B4B9BF", 1, .3), "drive_arm": ("B4B9BF", 1, .3), "pawl": ("5A6068", 1, .35), "feed_wheel": ("D1A548", 1, .3),
    "pressure_lever": ("E8571B", 0, .35), "end_cap": ("E8571B", 0, .35), "idler": ("C9CDD1", 1, .25),
    "electrode": ("5B554C", 0, .85), "bus_bar": ("C77B4A", 1, .28), "screw": ("D0D3D6", 1, .22), "pin": ("D0D3D6", 1, .22),
}


def lin(h):
    return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)


def material(key):
    name = "M_" + key
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c, me, ro = COL[key]
    b.inputs["Base Color"].default_value = lin(c)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = me, ro
    m.diffuse_color = lin(c)
    return m


def build(repo, scene_name="Underwater welding gun"):
    repo = Path(repo)
    rig = json.loads((repo / "glb/rig.json").read_text())
    sc = bpy.data.scenes.new(scene_name)
    bpy.context.window.scene = sc if bpy.context.window else sc
    before = set(bpy.data.objects)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        bpy.ops.import_scene.gltf(filepath=str(repo / "glb/underwater_welding_gun.glb"))
    objs = {}
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            w = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = w
            objs[o.name.split(".")[0]] = o
    for o in set(bpy.data.objects) - before - set(objs.values()):
        bpy.data.objects.remove(o)
    for n, o in objs.items():
        key = max((k for k in COL if n.startswith(k)), key=len)
        o.data.materials.clear()
        o.data.materials.append(material(key))
    col = sc.collection

    def empty(name, x, z):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = .01
        e.location = (x * MM, 0, z * MM)
        col.objects.link(e)
        return e

    def hang(e, *names):
        sc.view_layers[0].update()
        for n in names:
            w = objs[n].matrix_world.copy()
            objs[n].parent = e
            objs[n].matrix_parent_inverse = e.matrix_world.inverted()
            objs[n].matrix_world = w

    wheel = empty("CTRL_wheel", *rig["wheel"])
    arm = empty("CTRL_arm", *rig["wheel"])
    trig = empty("CTRL_trigger", *rig["trigger"])
    rod = empty("CTRL_rod", 0, 0)
    rear = empty("CTRL_electrode", rig["electrode_rear"], 0)
    hang(wheel, "feed_wheel")
    hang(arm, "drive_arm", "pawl_drive", "pin_pawl_drive", "pin_rod_front")
    hang(trig, "trigger", "pin_rod_rear")
    hang(rod, "pull_rod")
    hang(rear, "electrode", "end_cap")
    stages = []
    for i in range(1, 6):
        e = empty(f"CTRL_stage_{i}", 0, 0)
        hang(e, f"stage_{i}")
        stages.append((i, e))
    # the electrode burns at the tip: it shortens while its rear end moves forward
    burn = empty("CTRL_burn", rig["electrode_rear"], 0)
    burn.parent = rear
    burn.matrix_parent_inverse = rear.matrix_world.inverted()
    hang(burn, "electrode")
    spring_anchor = empty("CTRL_spring", -170.5, -70)
    hang(spring_anchor, "trigger_spring")

    def key(o, path, frame):
        o.keyframe_insert(path, frame=frame)

    turns = 0.0
    n_pull = math.ceil(rig["stroke"] / rig["feed_per_pull"])

    def pose(frame, feed_mm, pull, w):
        k = min(feed_mm, rig["stroke"]) / rig["stroke"]
        rear.location.x = (rig["electrode_rear"] + rig["stroke"] * k) * MM
        burn.scale.x = 1 - rig["stroke"] * k / rig["electrode_length"]
        for i, e in stages:
            e.location.x = i * rig["pitch"] * k * MM
            key(e, "location", frame)
        arm.rotation_euler.y = math.radians(rig["arm_swing"] * pull)
        trig.rotation_euler.y = math.radians(rig["trigger_swing"] * pull)
        rod.location.x = -rig["rod_travel"] * pull * MM
        wheel.rotation_euler.y = math.radians(w)
        spring_anchor.scale.x = 1 - .47 * pull
        key(rear, "location", frame); key(burn, "scale", frame); key(rod, "location", frame); key(spring_anchor, "scale", frame)
        for e in (arm, trig, wheel):
            key(e, "rotation_euler", frame)

    f = 1
    pose(f, 0, 0, 0)
    f += 11
    pose(f, 0, 0, 0)
    for p in range(n_pull):
        half = 12 if p < 2 else 3
        turns += rig["arm_swing"]
        pose(f + half, rig["feed_per_pull"] * (p + 1), 1, turns)
        pose(f + 2 * half, rig["feed_per_pull"] * (p + 1), 0, turns)
        f += 2 * half
    sc.frame_start, sc.frame_end, sc.render.fps = 1, f + 18, 24

    # studio
    w = bpy.data.worlds.new("Studio")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.50, .62, .72, 1), .4
    sc.world = w
    tgt = Vector((-.15, 0, -.09))

    def area(name, loc, size, power, color=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA")
        l.shape, l.size, l.energy, l.color = "DISK", size, power, color
        o = bpy.data.objects.new(name, l)
        o.location = loc
        o.rotation_euler = (Vector(loc) - tgt).to_track_quat("Z", "Y").to_euler()
        col.objects.link(o)
    area("Key", (.55, -.75, .75), .5, 9)
    area("Key_back", (-.5, .8, .6), .6, 6.5)
    area("Rim", (-.8, -.35, .35), .35, 7, (.75, .9, 1))
    area("Fill", (.4, -.3, -.7), .8, 2.2, (.8, .95, 1))

    def cam(name, az, el, dist, t, lens=70):
        c = bpy.data.cameras.new(name)
        c.lens, c.clip_start = lens, .01
        o = bpy.data.objects.new(name, c)
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
        o.location = Vector(t) + d * dist
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        col.objects.link(o)
        return o
    sc.camera = cam("CAM_hero", 38, 18, .98, (-.150, 0, -.095))
    cam("CAM_side", 0, 2, 1.0, (-.170, 0, -.105))
    cam("CAM_back", 215, 22, 1.1, (-.165, 0, -.105))
    cam("CAM_mechanism", 196, 22, .60, (-.115, 0, -.035))
    cam("CAM_exploded", 35, 20, 1.62, (-.155, 0, -.095))
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
    r.resolution_x, r.resolution_y = 1600, 1100
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.frame_set(1)
    return sc, objs


EXPLODE = {  # mm, for the exploded still
    "shell_right": (0, 150, 0), "shell_left": (0, -150, 0), "grip_pad_right": (0, 60, -90), "grip_pad_left": (0, -60, -90),
    "grip": (0, 0, -90), "bus_bar": (0, 0, -40), "guard_upper": (90, 0, -80), "guard_lower": (70, 0, -130), "nozzle": (55, 0, 0),
    "pressure_lever": (0, 0, 70), "idler": (0, 0, 45), "pin_lever": (0, 45, 70), "pin_idler": (0, 32, 45),
    "drive_arm": (0, 40, 0), "pull_rod": (0, 60, 0), "pawl_drive": (0, 22, 0), "pawl_hold": (0, 22, 0),
    "cable_gland": (-30, 0, -120), "cable": (-60, 0, -150), "trigger_spring": (0, 0, -50), "trigger": (0, 0, -35),
    "stage_1": (-25, 0, 0), "stage_2": (-50, 0, 0), "stage_3": (-75, 0, 0), "stage_4": (-100, 0, 0), "stage_5": (-125, 0, 0),
    "end_cap": (-150, 0, 0),
}


def stills(sc, objs, out, names=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for shot in names or ("hero", "side", "back", "retracted", "mechanism", "exploded"):
        cam = {"retracted": "CAM_hero"}.get(shot, "CAM_" + shot)
        sc.camera = bpy.data.objects[cam]
        sc.frame_set(sc.frame_end if shot == "retracted" else 1)
        hide = [o for n, o in objs.items() if (shot == "mechanism" and (n == "shell_right" or n.startswith("screw_M3")))
                or (shot == "exploded" and n.startswith(("screw", "electrode")))]
        for o in hide:
            o.hide_render = True
        moved = []
        if shot == "exploded":
            for n, d in EXPLODE.items():
                moved.append((objs[n], objs[n].matrix_world.copy()))
            for (o, w), d in zip(list(moved), EXPLODE.values()):
                w2 = w.copy()
                w2.translation += Vector(d) * MM
                o.matrix_world = w2
        sc.render.filepath = str(out / f"{shot}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        for o, w in moved:
            o.matrix_world = w
        for o in hide:
            o.hide_render = False
    sc.frame_set(1)


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s, ob = build(a[0])
    for x in list(bpy.data.scenes):
        if x != s:
            bpy.data.scenes.remove(x)
    if len(a) > 2:
        s.cycles.samples = 16
        s.render.resolution_percentage = 45
        stills(s, ob, a[2])
        s.cycles.samples = 96
        s.render.resolution_percentage = 100
    s.camera = bpy.data.objects["CAM_hero"]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()), compress=True)
