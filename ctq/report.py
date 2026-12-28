"""결과를 엑셀과 웹 보고서로. 사용: python report.py <출력.xlsx> <보고서.html> <결과 폴더>..."""
import sys, json, os, io, base64, yaml, html
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
xl, web, dirs = sys.argv[1], sys.argv[2], sys.argv[3:]; D = [json.load(open(f"{d}/result.json")) for d in dirs]
rules = yaml.safe_load(open(f"{HERE}/rules.yaml")); check = yaml.safe_load(open(f"{HERE}/known_check.yaml"))
wb = Workbook(); wb.remove(wb.active); H = PatternFill("solid", fgColor="0B4F8A"); thin = Side(style="thin", color="D0D5DB")
def sheet(name, head, widths, rows, grade=None):
    w = wb.create_sheet(name[:31]); w.append(head)
    for c in w[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = H; c.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows: w.append(["" if x is None else x for x in r])
    for i, k in enumerate(widths, 1): w.column_dimensions[CL(i)].width = k
    for row in w.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = Border(bottom=thin)
        if grade is not None and row[grade].value == "A": row[grade].font = Font(bold=True, color="C1121F")
    w.freeze_panes = "D2"; w.auto_filter.ref = w.dimensions; return w
sheet("요약", ["제품", "찾은 후보", "A 반드시 관리", "B 관리", "부품·공정 특성(CTQ)", "계산 시간(초)"], [28, 12, 14, 10, 20, 14], [[d["case"], d["counts"]["후보"], d["counts"]["A"], d["counts"]["B"], d["counts"]["CTQ"], d["sec"]] for d in D]).freeze_panes = "A2"
for d in D:
    k = d["case"].replace("건조기 ", "")
    sheet(f"CTF {k}", ["번호", "등급", "특성", "종류", "설계값", "하한", "상한", "단위", "예측 산포 ±(3σ)", "최악 합 ±", "열팽창", "예측 Cpk", "판정", "할 일", "측정 방법", "근거", "출처", "발의 부서", "메모"], [8, 6, 46, 13, 9, 8, 8, 8, 12, 10, 13, 10, 17, 26, 32, 44, 10, 12, 30],
          [[r["id"], r["grade"], r["title"], r["kind"], r["nom"], r["lsl"], r["usl"], r["unit"], r["rss"], r["worst"], None if not r["thermal"] else f"{r['thermal'][0]} ~ {r['thermal'][1]}", r["cpk"], r["verdict"], r["action"], r["how"], r["basis"], r["src"], r["dept"], r["note"]] for r in d["ctf"]], 1)
    sheet(f"CTQ {k}", ["번호", "특성", "구분", "부품", "CAD 거리(mm)", "일반 공차 ±", "필요 공차 ±", "기준", "영향 큰 정도(%)", "딸린 CTF", "측정 방법"], [8, 52, 9, 30, 12, 11, 11, 38, 14, 30, 26],
          [[q["id"], q["name"], q["type"], ", ".join(q["part_ko"]), q["nom"] if isinstance(q["nom"], (int, float)) else None, q["tol"], q["need"], q.get("spec"), q["share"], ", ".join(q["parents"]), q["how"]] for q in d["ctq"]])
hits = {r["번호"]: [d["rule_hits"].get(r["번호"], 0) if r["상태"] == "사용" else None for d in D] for r in rules}
sheet("규칙 장부", ["번호", "부서", "규칙", "상태", "날짜"] + [f"잡은 건수 {d['case'].replace('건조기 ', '')}" for d in D] + ["유래·폐기 이유"], [8, 13, 62, 8, 12] + [14] * len(D) + [34], [[r["번호"], r["부서"], r["규칙"], r["상태"], str(r["날짜"])] + hits[r["번호"]] + [r.get("유래") or r.get("폐기 이유")] for r in rules])
sheet("이미 아는 문제 대조", ["문제", "찾은 부서", "결과", "설명"], [48, 14, 14, 60], [[c["문제"], c["부서"], c["결과"], c["설명"]] for c in check])
wb.save(xl)
# ---------------------------------------------------------------- 웹
PAL = {"먹": (52, 55, 60), "흰": (232, 230, 223), "금": (176, 180, 186), "창": (88, 104, 118), "그": (208, 206, 199)}
def tone(n):
    if n in ("door_outer", "door_lens", "knob") or n.startswith(("hinge", "button_cap_4", "band_")): return PAL["먹"]
    if n in ("door_trim", "knob_seat"): return PAL["금"]
    if n == "display_lens": return PAL["창"]
    if n in ("front_panel", "body", "top_panel", "control_fascia", "control_skin", "water_tank", "drawer", "plinth_filter_cassette", "kick_flap") or n.startswith("button"): return PAL["흰"]
    return (120, 122, 126)
figs = []
for d, p in zip(D, dirs):
    z = np.load(f"{p}/front.npz"); ID, T, us, vs, nm = z["ID"], z["T"], z["us"], z["vs"], z["names"]; im = np.zeros(ID.shape + (4,), np.uint8)
    for k in np.unique(ID[ID >= 0]): im[ID == k] = (*tone(str(nm[k])), 255)
    e = np.zeros(ID.shape, bool); t = np.nan_to_num(T, nan=999); e[1:] |= (ID[1:] != ID[:-1]) | (np.abs(t[1:] - t[:-1]) > 1.2); e[:, 1:] |= (ID[:, 1:] != ID[:, :-1]) | (np.abs(t[:, 1:] - t[:, :-1]) > 1.2)
    im[e & (ID >= 0)] = (96, 100, 106, 255); b = io.BytesIO(); Image.fromarray(im[::-1]).quantize(32).save(b, "PNG")
    pts = [dict(id=r["id"], x=r["at"][0], z=r["at"][2], g=r["grade"], t=r["title"]) for r in d["ctf"] if r["at"] and r["grade"] == "A" and (r.get("view") == "앞" or r["kind"] in ("손 닿음", "사출 외관"))]
    figs.append(dict(name=d["case"], img="data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), x0=float(us[0]), x1=float(us[-1]), z0=float(vs[0]), z1=float(vs[-1]), pts=pts))
data = [dict(name=d["case"], c=d["counts"], sec=d["sec"], ctf=[{k: r[k] for k in ("id", "grade", "title", "nom", "lsl", "usl", "unit", "rss", "cpk", "verdict", "action", "basis", "src", "dept", "how")} for r in d["ctf"] if r["grade"] != "C"],
             ctq=[dict(id=q["id"], name=q["name"], tol=q["tol"], need=q["need"], spec=q.get("spec"), parents=q["parents"], how=q["how"], infl=round(q.get("infl", 0) or 0, 2)) for q in d["ctq"]]) for d in D]
tpl = open(f"{HERE}/report_template.html").read()
js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
open(web, "w").write(tpl.replace("/*DATA*/", "const D=" + js(data) + ",F=" + js(figs) + ",R=" + js([dict(no=r["번호"], dept=r["부서"], rule=r["규칙"], st=r["상태"], why=r.get("폐기 이유") if r["상태"] == "폐기" else None, h=hits[r["번호"]]) for r in rules]) + ",K=" + js(check) + ";"))
print(xl, web, os.path.getsize(web) // 1024, "KB")
