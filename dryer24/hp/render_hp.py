"""정지 렌더: 외관, 절개(오른쪽 옆판·앞판·윗판·문 숨김), 아래 모듈(드럼까지 숨김)."""
import os
os.environ.setdefault("VTK_DEFAULT_OPENGL_WINDOW", "vtkOSOpenGLRenderWindow")
import json, pyvista as pv
from anim import color
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
parts = json.load(open(f"{O}/parts.json"))
M = {n: pv.read(f"{O}/parts/{n}.stl") for n in parts}
def shot(name, hide, cam):
    pl = pv.Plotter(off_screen=True, window_size=(1200, 900)); pl.set_background("white")
    for n, m in M.items():
        if any(n.startswith(h) for h in hide): continue
        pl.add_mesh(m, color=color(n, parts[n]), specular=0.2)
    pl.camera_position = cam; pl.camera.clipping_range = (50, 8000); pl.render()
    pl.screenshot(f"{O}/img/{name}.png"); pl.close()
os.makedirs(f"{O}/img", exist_ok=True)
shot("render_exterior", [], [(1650, -1300, 1400), (300, 320, 420), (0, 0, 1)])
shot("render_cutaway", ["side_panel_R", "front_panel", "top_panel", "door_", "hinge_", "control_fascia", "controller_pcb"],
     [(1700, -1100, 1300), (300, 320, 400), (0, 0, 1)])
shot("render_module", ["side_panel", "front_panel", "top_panel", "door_", "hinge_", "control_fascia", "controller_pcb", "drum_", "front_", "lint_", "tank_", "water_tank", "moisture", "rear_felt", "roller_", "circlip", "hp_module_upper", "rear_panel", "rear_bulkhead", "rear_duct", "bearing_"],
     [(1100, -700, 1000), (300, 330, 150), (0, 0, 1)])
shot("render_rear", ["side_panel_L", "rear_panel", "top_panel"], [(-900, 1700, 1200), (300, 400, 400), (0, 0, 1)])
