"""STL 을 VTK(오프스크린)로 렌더: 외관, 절개, 뒷면, 드럼 아래."""
import os, pyvista as pv
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, "parts")
COL = {"drum_belt": "#1a1a1a", "lifters": "#f2f2f2", "drum_roller": "#333333", "drum": "#c7ccd4", "door": "#3f4c60",
       "heater_coil": "#e0561f", "heater_box": "#b9a98a", "heater_ins": "#f0ead8", "thermal": "#d23c3c", "highlimit": "#d23c3c",
       "ntc": "#d23c3c", "motor_pulley": "#888888", "motor_mount": "#777777", "motor": "#4c72b0", "blower_imp": "#3a9d5d",
       "blower": "#7fc39a", "panel": "#eeeeec", "duct": "#bdb39b", "plenum": "#bdb39b", "lint": "#e6c85a",
       "bulkhead": "#9aa0a8", "control": "#555555", "pcb": "#1d7a3a", "idler": "#444444", "bearing": "#999999",
       "moisture": "#d4a017", "switch": "#d23c3c", "foot": "#222222", "base": "#cfcfcf"}
def col(n):
    for k, v in COL.items():
        if k in n: return v
    return "#999999"
def render(fn, hide, cam, title, opacity_panels=None):
    p = pv.Plotter(off_screen=True, window_size=(1100, 1100)); p.set_background("white")
    for f in sorted(os.listdir(P)):
        if not f.endswith(".stl"): continue
        n = f[:-4]
        if any(h in n for h in hide): continue
        m = pv.read(os.path.join(P, f))
        op = opacity_panels if (opacity_panels and "panel" in n) else 1.0
        p.add_mesh(m, color=col(n), smooth_shading=False, opacity=op, specular=0.2)
    p.camera_position = cam
    p.add_text(title, font_size=12, color="black")
    p.screenshot(os.path.join(HERE, fn)); p.close()
C = (300, 300, 425)
render("render_exterior.png", [], [(1500, -1300, 1300), C, (0, 0, 1)], "24in vented dryer, 600 x 600 x 850 mm")
render("render_cutaway.png", ["side_panel_R", "top_panel", "front_panel", "door", "knob", "control_box", "controller_pcb", "door_"],
       [(1700, -1000, 900), C, (0, 0, 1)], "Cutaway: drum on rollers, belt, motor, blower, lint filter")
render("render_rear.png", ["side_panel_R", "top_panel", "rear_panel"], [(1500, 1900, 1300), C, (0, 0, 1)],
       "Rear: heater box, inlet plenum, drum bearing, exhaust duct")
render("render_bottom.png", ["side_panel_R", "top_panel", "front_panel", "door", "drum", "side_panel_L", "front_bulkhead",
                             "rear_bulkhead", "plenum", "heater", "rear_panel", "knob", "control", "highlimit", "thermal", "ntc_heater"],
       [(1100, -500, 500), (330, 250, 120), (0, 0, 1)], "Under the drum: motor, pulley, idler, blower, lint duct, exhaust")
