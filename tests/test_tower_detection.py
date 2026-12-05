"""Wipe tower detection for PrusaSlicer 2.9+, which no longer writes wipe_tower_x/y. Run: python3 tests/test_tower_detection.py"""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# P2PP's gui module opens a Qt window on import: replace it with no-ops
gui = types.ModuleType("p2pp.gui")
for name in ["create_logitem", "log_warning", "create_emptyline", "progress_string", "setfilename"]:
    setattr(gui, name, lambda *a, **k: None)
sys.modules["p2pp.gui"] = gui
sys.modules["p2pp.p3_upload"] = types.ModuleType("p2pp.p3_upload")

import p2pp.mcf as mcf
import p2pp.variables as v

mcf.purgetower.purge_create_layers = lambda *a: None

# PS 2.9.5 output: first tower extrusion only gives X, Y comes from the previous move
v.input_gcode = [
    ";TYPE:Perimeter",
    "G1 X10 Y10 E1",
    ";TYPE:Wipe tower",
    "G1 E-4 F2100",
    "G1 X219.25 Y164.0",
    "G1 Y164.5",
    "G1 X180.25 E1.48",
    "G1 X180.5 Y140.5 F7200",
    "G1 X219.5 E1.48",
    "G1 Y163.5 E0.87",
    "G1 X180.5 E1.48",
    "G1 Y140.5 E0.87",
    ";TYPE:External perimeter",
    "G1 X10 Y10 E1",
]
v.wipe_tower_posx = v.wipe_tower_posy = 0.0
v.extrusion_width = 0.5
v.tower_measured = False

mcf.find_alternative_tower()

assert (v.wipe_tower_posx, v.wipe_tower_posy) == (180.25, 164.5), (v.wipe_tower_posx, v.wipe_tower_posy)
assert v.side_wipe_towerdefined
assert (v.wipe_tower_info_minx, v.wipe_tower_info_maxx) == (177.25, 222.5), (v.wipe_tower_info_minx, v.wipe_tower_info_maxx)
assert (v.wipe_tower_info_miny, v.wipe_tower_info_maxy) == (137.5, 166.5), (v.wipe_tower_info_miny, v.wipe_tower_info_maxy)
print("ok")
