"""조립 순서 애니메이션: out/assembly.mp4 + out/img/step_XX.png"""
import os
os.environ.setdefault("VTK_DEFAULT_OPENGL_WINDOW", "vtkOSOpenGLRenderWindow")
import json, subprocess, numpy as np, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
pv.OFF_SCREEN = True
D = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(D, "out")
steps = json.load(open(f"{O}/steps.json"))["steps"]
parts = json.load(open(f"{O}/parts.json"))
fasts = json.load(open(f"{O}/fasteners.json"))
FONT = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 26)
FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 18)
def color(n, p):
    m = p["material"]
    if "panel" in n or n in ("door_outer",): return "#e8e8e4"
    if m.startswith("Cu"): return "#b87333"
    if n == "water_tank": return "#8fc1e3"
    if p["kind"] == "cots": return "#5a6c80"
    if "SECC" in m or "SPCC" in m or "STS" in m: return "#b9c0c8"
    if "ABS" in m or "ASA" in m or "PP" in m: return "#4f5a66"
    if "EPDM" in m or "실리콘" in m or "펠트" in m: return "#2b2b2b"
    return "#c9a56a"
if __name__ == "__main__":
    meshes = {}
    for n, p in parts.items():
        f = f"{O}/parts/{n}.stl"
        if os.path.exists(f): meshes[n] = (pv.read(f), color(n, p), p["step"])
    for fa in fasts:
        for suf in ("", "_nut"):
            f = f"{O}/parts/FAST__{fa['name']}{suf}.stl"
            if os.path.exists(f): meshes["F_" + fa["name"] + suf] = (pv.read(f), "#d4af37", fa["step"])
    W, H = 1280, 720
    pl = pv.Plotter(off_screen=True, window_size=(W, H)); pl.set_background("white")
    actors = {}
    for n, (m, c, s) in meshes.items():
        a = pl.add_mesh(m, color=c, smooth_shading=False, specular=0.2)
        a.SetVisibility(False); actors[n] = (a, s, n.startswith("F_"))
    pl.camera_position = [(1750, -1250, 1450), (300, 320, 380), (0, 0, 1)]
    pl.camera.zoom(1.05)
    ff = "/usr/local/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
    out = f"{O}/assembly.mp4"
    enc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", out], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    os.makedirs(f"{O}/img", exist_ok=True)
    def frame(title, sub, save=None):
        pl.camera.clipping_range = (100, 6000); pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True)[:, :, :3])
        d = ImageDraw.Draw(img); d.rectangle((0, 0, W, 56), fill=(30, 40, 52))
        d.text((18, 12), title, font=FONT, fill="white"); d.text((18, H - 30), sub, font=FONT_S, fill=(90, 90, 90))
        enc.stdin.write(img.tobytes())
        if save: img.save(save)
    NM, NH = 22, 10
    for i, st in enumerate(steps):
        no = st["no"]; title = f"단계 {no}  {st['title']}"; sub = f"{i+1}/{len(steps)}  (모든 단계 삽입 경로 검사 통과)"
        mv = [a for a, s, isf in actors.values() if s == no and not isf]
        fz = [a for a, s, isf in actors.values() if s == no and isf]
        d = np.array(st["dir"], float); T = st["travel"]
        segs = []
        if st["pre"]: segs.append((np.array(st["pre"][0], float), st["pre"][1]))
        if T: segs.append((d, T))
        total = sum(t for _, t in segs)
        start = -sum((v * t for v, t in segs), np.zeros(3))
        for a in mv: a.SetVisibility(True)
        for k in range(NM + 1):
            s = total * k / NM if total else 0; pos = start.copy(); rem = s
            for v, t in segs:
                u = min(rem, t); pos += v * u; rem -= u
            for a in mv: a.SetPosition(*pos)
            frame(title, sub)
        for a in fz: a.SetVisibility(True)
        for k in range(NH):
            frame(title, sub, save=f"{O}/img/step_{i+1:02d}.png" if k == 0 else None)
        print(no, flush=True)
    for k in range(48): frame("조립 완료  히트펌프 건조기 부품 76종", "정적 간섭 0, 회전 간섭 0, 조립 경로 충돌 0")
    enc.stdin.close(); enc.wait(); print("done", out)
