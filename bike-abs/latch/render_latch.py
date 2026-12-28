"""새 래치 부품 3D 그림 (STL -> matplotlib). 하우징은 리브만 잘라서 보여 줌."""
import os, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
P = "/mnt/project-files/bike-abs/cad/parts/"
HERE = os.path.dirname(os.path.abspath(__file__))
parts = [("cable_anchor_slider", "#43a047"), ("sear2_lever", "#c62828"), ("sear2_roller", "#ffb300"), ("sear2_roller_axle", "#777"),
         ("sear2_pivot", "#777"), ("sear1_lever", "#1e88e5"), ("sear1_roller", "#ffb300"), ("sear1_roller_axle", "#777"),
         ("trigger_pin", "#8e24aa"), ("sear1_stop_screw", "#555"), ("cable_barrel_ref", "#222")]
light = np.array([-0.4, -0.7, 0.6]); light /= np.linalg.norm(light)
def add(ax, m, col, alpha=1.0):
    tri = m.vertices[m.faces]; n = m.face_normals
    sh = 0.45 + 0.55 * np.clip(n @ light, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(col))
    fc = np.clip(base[None, :] * sh[:, None], 0, 1)
    pc = Poly3DCollection(tri, facecolors=np.c_[fc, np.full(len(fc), alpha)], edgecolor="none")
    ax.add_collection3d(pc)
for view, (el, az) in {"iso": (22, -58), "back": (16, 122)}.items():
    fig = plt.figure(figsize=(8, 6)); ax = fig.add_subplot(projection="3d")
    for name, col in parts:
        m = trimesh.load(P + name + ".stl")
        if name == "trigger_pin":
            m = m.slice_plane([0, 0, 50], [0, 0, 1], cap=True)
        if name == "sear1_stop_screw":
            m = m.slice_plane([0, 0, 58], [0, 0, 1], cap=True)
        add(ax, m, col)
    for sg in (() if view == "iso" else (1,)):
        rib = trimesh.creation.box(extents=[12, 3, 21], transform=trimesh.transformations.translation_matrix([40, sg * 8.8, 52.5]))
        add(ax, rib, "#b0bec5", 0.9)
    ax.set_xlim(17, 63); ax.set_ylim(-14, 14); ax.set_zlim(43, 74)
    ax.set_box_aspect((46, 28, 31), zoom=1.35); ax.view_init(el, az); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(os.path.join(HERE, f"latch_3d_{view}.png"), dpi=150); plt.close(fig)
print("ok")
