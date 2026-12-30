"""Writes STEP, per-part STEP, print-oriented STL/3MF and GLB files. Run: python src/export_all.py"""
import csv
import json
from pathlib import Path
import build123d as bd
import trimesh
import torch_model as m

ROOT = Path(__file__).resolve().parent.parent
BED = 256

# part -> (quantity, rotation for printing, material, supports, note)
PRINT = {
    "shell_right": (1, (90, 0, 0), "PETG / ASA", "yes", "split face down, supports only inside the cavities"),
    "shell_left": (1, (-90, 0, 0), "PETG / ASA", "yes", "split face down, supports only inside the cavities"),
    "grip": (1, (90, 0, 0), "PETG / ASA", "yes", "on its side"),
    "guard_upper": (1, (0, 0, 0), "PETG / ASA", "yes", "standing on the parting face"),
    "guard_lower": (1, (0, -90, 0), "PETG / ASA", "yes", "standing on the foot face"),
    "grip_pad_right": (1, (90, 0, 0), "TPU 95A", "no", "flat side down"),
    "grip_pad_left": (1, (-90, 0, 0), "TPU 95A", "no", "flat side down"),
    "nozzle": (1, (0, 90, 0), "PETG", "yes", "mock-up only, ceramic or phenolic on a real tool"),
    "trigger": (1, (90, 0, 0), "PETG / PA", "yes", "on its side"),
    "pull_rod": (1, (90, 0, 0), "PETG / PA", "no", "flat"),
    "drive_arm": (1, (90, 0, 0), "PETG / PA", "no", "flat"),
    "pawl": (2, (90, 0, 0), "PETG / PA", "no", "flat, print 2"),
    "feed_wheel": (1, (90, 0, 0), "PETG / PA", "no", "wheel down, ratchet up"),
    "pressure_lever": (1, (90, 0, 0), "PETG / PA", "yes", "on its side"),
    "idler": (1, (90, 0, 0), "PETG", "no", "axis vertical"),
    "end_cap": (1, (0, -90, 0), "PETG", "no", "closed end down"),
    **{f"stage_{i}": (1, (0, 90, 0), "PETG", "no", "standing, collar down, lip up") for i in range(6)},
}


def oriented(name):
    s, rot = m.static_parts()[name][0], PRINT[name][1]
    if name == "guard_upper":                                  # parting plane onto the bed
        p, t, _ = m.guard_frames()[m.SPLIT]
        s = bd.Plane(origin=p, z_dir=-t).location.inverse() * s
    else:
        s = bd.Rot(*rot) * s
    b = s.bounding_box()
    c = b.center()
    return bd.Pos(-c.X, -c.Y, -b.min.Z) * s


def main():
    for d in ("step/parts", "stl", "3mf", "glb"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    ext = m.assembly(0, 0)
    bd.export_step(m.compound(ext), str(ROOT / "step/underwater_welding_gun_assembly.step"))
    bd.export_step(m.compound(m.assembly(1, 1), "underwater_welding_gun_retracted"),
                   str(ROOT / "step/underwater_welding_gun_assembly_retracted.step"))
    bd.export_gltf(m.compound(ext), str(ROOT / "glb/underwater_welding_gun.glb"), binary=True,
                   linear_deflection=.03, angular_deflection=.08)
    rig = dict(stroke=m.STROKE, pitch=m.PITCH, wheel=m.WC, trigger=m.TP, arm_swing=m.ARM_SWING, trigger_swing=m.TRIG_SWING,
               rod_travel=m.ROD_TRAVEL, feed_per_pull=m.FEED_PER_PULL, electrode_rear=m.CAP_X - 4, electrode_length=m.ELECTRODE_L)
    (ROOT / "glb/rig.json").write_text(json.dumps(rig, indent=1))
    rows = []
    for name, (qty, _, mat, sup, note) in PRINT.items():
        src = m.static_parts()[name][0]
        src.label = name
        bd.export_step(src, str(ROOT / f"step/parts/{name}.step"))
        p = oriented(name)
        bd.export_stl(p, str(ROOT / f"stl/{name}.stl"), tolerance=.02, angular_tolerance=.1)
        t = trimesh.load(ROOT / f"stl/{name}.stl")
        t.merge_vertices(digits_vertex=4)
        assert t.is_watertight and t.body_count == 1, name
        t.units = "mm"
        t.export(ROOT / f"3mf/{name}.3mf")
        s = p.bounding_box().size
        rows.append((name, qty, mat, sup, f"{s.X:.0f} x {s.Y:.0f} x {s.Z:.0f}", f"{src.volume/1000:.1f}", note))
        print(rows[-1])
        assert max(s) < BED, name
    with open(ROOT / "docs/print_list.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("part", "qty", "material", "supports", "size_mm", "volume_cm3", "orientation"))
        w.writerows(rows)


if __name__ == "__main__":
    (ROOT / "docs").mkdir(exist_ok=True)
    main()
