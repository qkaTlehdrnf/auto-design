"""부품 도면집 (PDF) + 판금 전개도 (DXF).

자체 제작 부품마다 한 장: 3면도(은선 포함), 등각도, 표제란(재질·공법·수량·외형·질량·조립 단계),
판금이면 전개도와 구멍표. 표준품은 부품표에만 올린다.
실행: python3 drawings.py  ->  out/drawings.pdf, out/flats/*.dxf
"""
import os, sys, io, json, math
import cadquery as cq
import cairosvg
from PIL import Image, ImageDraw, ImageFont
import ezdxf
from shapely.geometry import box as sbox, Polygon, Point
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_hp as B
from lib import PARTS

OUT = B.OUT
os.makedirs(os.path.join(OUT, "flats"), exist_ok=True)
FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
f_big, f_mid, f_small = (ImageFont.truetype(FONT, s) for s in (34, 22, 17))
DENS = [("STS", 7.75), ("SECC", 7.85), ("SPCC", 7.85), ("S45C", 7.85), ("강", 7.85), ("AL", 2.7), ("알루미", 2.7),
        ("ASA", 1.07), ("ABS", 1.05), ("PA66", 1.14), ("PA6", 1.36), ("PP", 0.9), ("PC", 1.2), ("FR4", 1.85),
        ("EPDM", 0.3), ("펠트", 0.3), ("운모", 2.8), ("실리콘", 1.1), ("스프링", 7.85)]

def density(mat):
    for k, d in DENS:
        if k in mat:
            return d
    return 1.0

def view_png(shape, pdir, w, h):
    svg = cq.occ_impl.exporters.svg.getSVG(shape, opts=dict(width=w, height=h, marginLeft=10, marginTop=10,
                                                             projectionDir=pdir, showAxes=False, showHidden=True,
                                                             strokeWidth=0.6, hiddenColor=(170, 170, 170),
                                                             strokeColor=(0, 0, 0)))
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h, background_color="white")
    return Image.open(io.BytesIO(png)).convert("RGB")

def flat_geom(fl):
    outline = unary_union([sbox(*r) for r in fl["rects"]])
    cut = [Polygon(p) for p in fl["polys"]]
    if cut:
        outline = outline.difference(unary_union(cut))
    return outline

def write_dxf(name, fl):
    doc = ezdxf.new(); msp = doc.modelspace()
    doc.layers.add("CUT", color=7); doc.layers.add("BEND", color=1, linetype="DASHED")
    g = flat_geom(fl)
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    for p in polys:
        msp.add_lwpolyline(list(p.exterior.coords), close=True, dxfattribs={"layer": "CUT"})
        for i in p.interiors:
            msp.add_lwpolyline(list(i.coords), close=True, dxfattribs={"layer": "CUT"})
    for (u, v, d) in fl["circles"]:
        msp.add_circle((u, v), d / 2, dxfattribs={"layer": "CUT"})
    for (a, b) in fl["bends"]:
        msp.add_line(a, b, dxfattribs={"layer": "BEND"})
    doc.saveas(os.path.join(OUT, "flats", f"{name}.dxf"))
    minx, miny, maxx, maxy = g.bounds
    return round(maxx - minx, 1), round(maxy - miny, 1)

def flat_png(fl, w, h):
    g = flat_geom(fl); minx, miny, maxx, maxy = g.bounds
    sc = min((w - 40) / (maxx - minx), (h - 40) / (maxy - miny))
    img = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(img)
    T = lambda x, y: (20 + (x - minx) * sc, h - 20 - (y - miny) * sc)
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    for p in polys:
        d.line([T(*c) for c in p.exterior.coords], fill="black", width=2)
        for i in p.interiors:
            d.line([T(*c) for c in i.coords], fill="black", width=1)
    for (u, v, dia) in fl["circles"]:
        x, y = T(u, v); r = max(dia / 2 * sc, 1.5)
        d.ellipse([x - r, y - r, x + r, y + r], outline="black")
    for (a, b) in fl["bends"]:
        d.line([T(*a), T(*b)], fill=(200, 40, 40), width=1)
    return img, (maxx - minx, maxy - miny)

pages, index = [], []
custom = [(n, p) for n, p in PARTS.items() if p["kind"] == "custom"]
for i, (n, p) in enumerate(custom):
    sh = p["shape"]; bb = sh.BoundingBox()
    mass = sh.Volume() / 1000 * density(p["material"])
    page = Image.new("RGB", (1754, 1240), "white"); d = ImageDraw.Draw(page)
    d.rectangle([20, 20, 1734, 1220], outline="black", width=3)
    views = [((0, -1, 0), "앞에서 (XZ)"), ((0, 0, 1), "위에서 (XY)"), ((1, 0, 0), "오른쪽에서 (YZ)"), ((1, -1, 0.8), "등각")]
    pos = [(40, 40), (600, 40), (40, 560), (600, 560)]
    for (pd, label), (x, y) in zip(views, pos):
        try:
            im = view_png(sh, pd, 540, 490)
        except Exception as e:
            im = Image.new("RGB", (540, 490), "white")
        page.paste(im, (x, y)); d.rectangle([x, y, x + 540, y + 490], outline=(180, 180, 180))
        d.text((x + 8, y + 6), label, font=f_small, fill=(60, 60, 60))
    tx = 1170
    d.rectangle([tx, 40, 1714, 1200], outline="black", width=2)
    d.text((tx + 16, 56), n, font=f_big, fill="black")
    lines = [f"재질: {p['material']}", f"공법: {p['process']}", f"조립 단계: {p['step']}",
             f"외형 X×Y×Z: {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm",
             f"부피 {sh.Volume()/1000:.1f} cm³, 질량 약 {mass:.0f} g",
             f"위치(조립 좌표): X {bb.xmin:.1f}~{bb.xmax:.1f}, Y {bb.ymin:.1f}~{bb.ymax:.1f}, Z {bb.zmin:.1f}~{bb.zmax:.1f}"]
    if p["note"]:
        lines.append(f"비고: {p['note']}")
    yy = 110
    for ln in lines:
        words, cur = ln.split(" "), ""
        for w_ in words:
            if d.textlength(cur + w_ + " ", font=f_mid) > 520:
                d.text((tx + 16, yy), cur, font=f_mid, fill="black"); yy += 32; cur = ""
            cur += w_ + " "
        d.text((tx + 16, yy), cur, font=f_mid, fill="black"); yy += 36
    flat_info = None
    if p["flat"]:
        fw, fh = write_dxf(n, p["flat"])
        im, _ = flat_png(p["flat"], 520, 420)
        yy += 10
        d.text((tx + 16, yy), f"전개도 {fw} × {fh} mm (DXF: flats/{n}.dxf)", font=f_mid, fill=(180, 30, 30)); yy += 34
        d.text((tx + 16, yy), f"t={p['flat']['t']}, 내측R=t, K=0.44, 굽힘공제 {p['flat']['BD']:.2f}", font=f_small, fill="black"); yy += 28
        page.paste(im, (tx + 12, yy)); yy += 425
        d.text((tx + 16, yy), f"구멍 {len(p['flat']['circles'])}개, 굽힘 {len(p['flat']['bends'])}곳 (빨간 선)", font=f_small, fill="black")
        flat_info = dict(w=fw, h=fh, holes=len(p["flat"]["circles"]), bends=len(p["flat"]["bends"]))
    d.text((40, 1180), f"24인치 히트펌프 건조기 · 도면 {i+1}/{len(custom)} · 치수 mm · 은선 회색", font=f_small, fill=(90, 90, 90))
    pages.append(page)
    index.append(dict(name=n, material=p["material"], process=p["process"], step=p["step"], mass_g=round(mass),
                      bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)], flat=flat_info))
    print(i + 1, n); sys.stdout.flush()
pages[0].save(os.path.join(OUT, "drawings.pdf"), save_all=True, append_images=pages[1:], resolution=150)
json.dump(index, open(os.path.join(OUT, "drawings_index.json"), "w"), indent=1, ensure_ascii=False)
print("pages", len(pages))
