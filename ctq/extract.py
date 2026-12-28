"""CTF·CTQ 자동 추출. 사용: python extract.py <외관사양.yaml> <경계조건.yaml> <출력 폴더>
CTF = 완성품이 지켜야 하는 기능·겉모습 특성, CTQ = 그것을 좌우하는 부품·공정의 관리 특성."""
import sys, os, json, re, fnmatch, time, itertools
import numpy as np, yaml, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gauge as G, stack as K, motion as Mo
from collections import defaultdict

AX = {0: "좌우(x)", 1: "앞뒤(y)", 2: "위아래(z)"}
def match(n, pats): return any(fnmatch.fnmatch(n, p) for p in ([pats] if isinstance(pats, str) else pats))
def wa(n): c = ord(n[-1]) - 0xAC00; return n + ("과" if 0 <= c < 11172 and c % 28 else "와")
def i_ga(n): c = ord(n[-1]) - 0xAC00; return n + ("이" if 0 <= c < 11172 and c % 28 else "가")
def f2(x): return None if x is None or not np.isfinite(x) else round(float(x), 2)

class Run:
    def __init__(s, app, bc):
        s.app, s.bc, s.ctf, s.use, s.t0 = app, bc, [], {}, time.time()
        c = app["cad"]; root = c.get("root", "."); s.M = G.load_meshes([f"{root}/{d}" for d in c["dirs"]], c.get("drop", []), keep=c.get("넣을 나사", []))
        for w in c.get("바꿔 보기", []):                               # 가정 시험: 부품을 옮기거나 좌우로 뒤집어 본다
            for n in s.M:
                if match(n, w["부품"]):
                    if "뒤집기 x" in w: s.M[n].vertices[:, 0] = 2 * w["뒤집기 x"] - s.M[n].vertices[:, 0]; s.M[n].invert()
                    if "이동" in w: s.M[n].apply_translation(w["이동"])
        meta = json.load(open(f"{root}/{c['parts']}")) if c.get("parts") else {}
        meta.update({k: {**meta.get(k, {}), **v} for k, v in c.get("materials", {}).items()}); s.meta = {n: meta.get(n, {}) for n in s.M}
        s.nometa = [n for n in s.M if not s.meta[n].get("material")]
        s.net = K.Net(s.M, s.meta, s.joints(root, c)); s.S = G.Scene(s.M)
        s.rules = {r["특성"]: r for r in yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.yaml"))) if r["상태"] == "사용"}
        s.log(f"부품 {len(s.M)}개, 접촉 {len(s.net.contacts)}쌍")
    def log(s, *a): print(*a, f"({time.time() - s.t0:.0f}초)", flush=True)
    def joints(s, root, c):
        s.par = {n: b for q, b in c.get("산포를 따라갈 부품", {}).items() for n in s.M if fnmatch.fnmatch(n, q)}; J, al = [], c.get("alias", {}); al_ = lambda n: al.get(n, n)
        for f in (json.load(open(f"{root}/{c['fasteners']}")) if c.get("fasteners") else []):
            ns = [al_(x) for x in [f.get("thread_into")] + list(f["clamps"]) if x]
            J += [(ns[0], b, "screw", [f["p"]], f["axis"]) for b in ns[1:]]
            if ns: s.par[f"FAST__{f['name']}"] = ns[-1]                          # 나사 머리의 산포는 조인 판의 산포로 봄
        for f in (json.load(open(f"{root}/{c['snaps']}")) if c.get("snaps") else []): J += [(al_(f["part"]), al_(b), "snap", [f["p"]], f["axis"]) for b in f["mates"]]
        return J + [(j["a"], j["b"], j["kind"], j["at"], j.get("axis"), j.get("자유")) for j in c.get("joints", [])]
    def temps(s, n):
        for z in s.bc["온도"]["구역"]:
            if match(n, z["부품"]): return z["범위"]
        return s.bc["온도"]["기본"]
    # ------------------------------------------------------------ 한 특성 등록
    def add(s, kind, title, parts, nom=None, lsl=None, usl=None, unit="mm", st=None, sev=7, basis="", src="가정", how="", at=None, note="", det=5, **kw):
        cp, rss, th = None, None, None
        if st is not None:
            rss = st["rss"]; th = (min(st["hot"], st["cold"], 0), max(st["hot"], st["cold"], 0)); m = []
            if lsl is not None: m.append(nom + th[0] - lsl)
            if usl is not None: m.append(usl - nom - th[1])
            cp = min(m) / max(rss, 1e-6) if m else None
        out = nom is not None and ((lsl is not None and nom < lsl - 1e-6) or (usl is not None and nom > usl + 1e-6))
        occ = 9 if out else (2 if kw.get("checked") else 4) if cp is None else 2 if cp >= 1.67 else 3 if cp >= 1.33 else 5 if cp >= 1 else 7 if cp >= .67 else 9
        loose = st is not None and rss > 4
        v = "기준 벗어남" if out else "잡아 주는 자리 없음" if loose else ("확인됨" if kw.get("checked") else "예측 못 함") if cp is None else "여유 있음" if cp >= 1.33 else "빠듯함" if cp >= 1 else "공차로 못 맞춤"
        act = "설계값부터 고치기" if out else "위치를 직접 잡는 자리(멈춤턱·맞춤핀) 만들기" if loose or (cp is not None and cp < .45) else "공차를 조이고 관리" if cp is not None and cp < 1.33 else "해석이나 시험으로 값 얻기" if cp is None and not kw.get("checked") else "일반 관리"
        g = "A" if sev >= 9 or sev * occ >= 49 else "B" if sev * occ >= 28 else "C"
        r = dict(id="", kind=kind, title=title, parts=parts, nom=f2(nom), lsl=f2(lsl), usl=f2(usl), unit=unit, rss=f2(rss), worst=f2(st["worst"]) if st else None,
                 thermal=None if th is None else [f2(th[0]), f2(th[1])], cpk=f2(cp), sev=sev, occ=occ, det=det, rpn=sev * occ * det, grade=g, verdict=v, action=act, basis=basis, src=src, how=how,
                 at=None if at is None else [round(float(x), 1) for x in at], note=note, stack=st, **kw)
        ru = s.rules.get(kind)
        if ru is None: return r                                       # 폐기했거나 없는 규칙
        r["rule"], r["dept"] = ru["번호"], ru["부서"]; s.ctf.append(r); return r
    def worst_stack(s, a, b, P, n, k=7):
        """이음새를 따라 고른 점 가운데 예측 산포가 가장 큰 곳"""
        best = None
        for i in np.unique(np.linspace(0, len(P) - 1, k).astype(int)):
            nn = n[i] if n.ndim == 2 else n; st = s.net.stack(a, b, P[i], nn, s.temps)
            if st and (best is None or st["rss"] > best[0]["rss"]): best = (st, P[i])
        return best or (None, P[len(P) // 2])
    # ------------------------------------------------------------ 1. 겉에서 보이는 것
    def dedup(s):
        G_ = {}
        for r in s.ctf:
            t = re.sub(r"(버튼|경첩|보강판|핀|브래킷|롤러) \d+", r"\1", r["title"]); k = (r["kind"], t)
            if k in G_:
                q = G_[k]; q["count"] += 1; q["parts"] = list(dict.fromkeys(q["parts"] + r["parts"]))
                if r["rpn"] > q["rpn"]: r.update(count=q["count"], parts=q["parts"], title=t); G_[k] = r
            else: G_[k] = r; r["count"] = 1; r["_t"] = t
        s.raw = len(s.ctf)
        for r in s.ctf: s.use[r["rule"]] = s.use.get(r["rule"], 0) + (r["grade"] != "C")
        s.ctf = list(G_.values())
        for r in s.ctf:
            if r["count"] > 1: r["title"] = f"{r.pop('_t', r['title'])} ({r['count']}곳)"
            r.pop("_t", None)
    def surface(s):
        ap = s.app; s.img, s.face, s.peek, s.seam = {}, defaultdict(float), {}, []
        moving = {b for m in s.bc.get("움직임", []) for b in m["부품"]}
        for v in ap["보는 방향"]:
            I = G.cast(s.S, v); fc, pk = G.visible(I); s.img[v] = I
            for n, a in fc.items(): s.face[n] += a
            for n, a in pk.items(): s.peek.setdefault(n, (v, a))
            s.seam += [q for q in G.seams(I, [n for n in fc if not match(n, ap.get("이음새 제외", []))])]
        s.log(f"겉면 부품 {len(s.face)}개, 이음새 {len(s.seam)}곳")
        merged = defaultdict(list)                                     # 단차가 다른 구간(면이 이어지는 곳, 계단진 곳)은 따로 본다
        for q in s.seam:
            o = np.argsort(q["flush"]); cut = np.nonzero(np.diff(q["flush"][o]) > 1.2)[0] + 1
            for m in np.split(o, cut):
                if len(m) >= 5 and len(m) >= .06 * len(o):
                    m = np.sort(m); merged[q["a"], q["b"], q["view"], round(float(np.median(q["flush"][m])))].append({**q, "p": q["p"][m], "n": q["n"][m], "gap": q["gap"][m], "flush": q["flush"][m], "layer": None if q["layer"] is None else q["layer"][m], "length": q["length"] * len(m) / len(o)})
        for (a, b, v, _), L in merged.items():
            q = L[0]; goal = next((t["틈"] for t in ap.get("목표", []) if {a, b} == set(t["사이"])), None); mv = (a in moving) != (b in moving); tol = next((t for t in ap["이음새 기준"] if (match(a, t["부품"]) or match(b, t["부품"]))), ap["이음새 기준"][-1])
            sev = 7 if v == "앞" else 5; nm = f"{s.ko(a)}–{s.ko(b)}"; big = q["length"] >= 20
            if not big: continue
            lay = q["layer"]; g = lay if lay is not None else q["gap"]; gm = float(np.nanmedian(g)) if np.isfinite(g).any() else np.nan; d = s.S.lo * 0; d[s.img[v]["iw"]] = 1.0
            if lay is not None and gm > (12 if mv else 6): continue                       # 얹힌 부품의 두께일 뿐 틈이 아님
            nn = np.tile(d, (len(q["p"]), 1)) if lay is not None else q["n"]
            st, at = s.worst_stack(a, b, q["p"], nn); gt = tol["틈"]; kind = "겹친 틈" if lay is not None else "틈"
            if gm < .05 and lay is None:
                if s.net.path(a, b) and len(s.net.path(a, b)) == 2 and s.net.adj[a][b]["kind"] == "weld": continue
                if q["flush"] is not None and abs(np.median(q["flush"])) > 6: continue
                s.add("틈 치수 없음", f"{nm} 틈 치수를 정해야 함 (CAD 틈 0)", [a, b], nom=0.0, lsl=.1, sev=sev, st=st, basis="따로 만든 두 부품이 틈 0 으로 그려져 있으면 산포만큼 겹치거나 벌어짐", src="계산", how="필러 게이지", at=at, view=v, axis="틈", seam=q)
            else:
                s.add("이음새 틈", f"{nm} {kind}", [a, b], nom=gm, lsl=max((goal or gm) - gt, 0.0), usl=(goal or gm) + gt, st=st, sev=sev, basis=tol["근거"], src=tol["출처"], how="틈 게이지 또는 화상 측정, 이음새마다 4점", at=at, view=v, axis="틈", seam=q)
                lo, hi = np.nanpercentile(g, [8, 92])
                if q["length"] > 100 and lay is None and hi - lo > tol["고름"]:
                    s.add("틈 고르기", f"{nm} 틈이 자리마다 다름 (설계값 {lo:.1f}~{hi:.1f})", [a, b], nom=float(hi - lo), usl=tol["고름"], sev=sev, basis=tol["근거"], src=tol["출처"], how="틈 게이지 최대-최소", at=q["p"][int(np.nanargmax(np.abs(g - gm)))], view=v, seam=q)
            fl = q["flush"]; fm = float(np.nanmedian(fl))
            if abs(fm) <= 6:
                st, at = s.worst_stack(a, b, q["p"], np.tile(d, (len(q["p"]), 1))); ft = tol["단차"]
                s.add("이음새 단차", f"{nm} 단차", [a, b], nom=fm, lsl=fm - ft, usl=fm + ft, st=st, sev=sev, basis=tol["근거"], src=tol["출처"], how="단차 게이지 또는 레이저 단면 측정", at=at, view=v, axis="단차", seam=q)
        for n, (v, a) in s.peek.items():
            if match(n, ap.get("비침 허용", [])) or n in s.face: continue
            s.add("속 비침", f"틈 사이로 {i_ga(s.ko(n))} 보임", [n], nom=round(a, 1), usl=0.3, unit="cm²", sev=6, basis="완성품에서 속 부품이 보이면 안 됨", src="가정", how="조명 500 lx, 60 cm, 정면과 45도 눈 검사", view=v, note="속 부품을 어둡게 하거나 가림턱을 둠")
    def ko(s, n): 
        for p, k in s.app.get("이름", {}).items():
            if fnmatch.fnmatch(n, p): return k if n.startswith("FAST") else k + (re.search(r"_(\d+|[LR])$", n).group(0).replace("_", " ") if "*" in p and re.search(r"_(\d+|[LR])$", n) else "")
        return n
    def finish(s):
        """보이는 재질에서 나오는 특성: 색, 광택, 사출 외관, 접지, 날카로운 모서리"""
        q = s.app["색"]; grp = q["묶음"]
        for name, g in grp.items():
            ps = [n for n in s.face if match(n, g["부품"])]
            fam = defaultdict(list)
            for n in ps: fam[(s.meta[n].get("material", "?") + " / " + s.meta[n].get("process", "?"))].append(n)
            if len(ps) < 2: continue
            nx = [(x["a"], x["b"]) for x in s.seam if x["a"] in ps and x["b"] in ps and K.family(s.meta[x["a"]]) != K.family(s.meta[x["b"]])]
            s.add("색 맞춤", f"{name}: 맞닿은 부품끼리 색 차이 ΔE00", ps, usl=q["ΔE00"], unit="ΔE00", sev=7, basis=q["근거"], src=q["출처"], how="분광측색계 D65·A·TL84, 부품 묶음마다", note=f"재질이 다른 맞닿음 {len(nx)}곳", det=3)
            s.add("광택 맞춤", f"{name}: 광택 차이", ps, usl=q["광택"], unit="GU", sev=6, basis=q["근거"], src=q["출처"], how="광택계 60도 (아주 무광은 85도)", det=3)
            if nx: s.add("색 바램", f"{name}: 햇빛·열 시험 뒤 재질별 누런빛 차이 Δb*", sorted({x for y in nx for x in y}), usl=q["Δb*"], unit="Δb*", sev=6, basis=q["근거"], src=q["출처"], how="제논 300 h, 70 °C 500 h 뒤 측색", det=7)
        metal = [n for n in s.face if K.family(s.meta[n]) in ("steel", "alu") and re.search("강판|SECC|STS|SPCC", s.meta[n].get("process", "") + s.meta[n].get("material", ""))]
        if metal:
            s.add("접지", f"손 닿는 금속판 {len(metal)}장 접지 저항", metal, usl=.1, unit="Ω", sev=9, basis="IEC 60335-1 27.5 (0.1 Ω 이하)", src="규격", how="접지 도통 시험 전수", proc="조립: 톱니 와셔, 맨 금속 자리", det=2)
            s.add("모서리", f"손 닿는 금속판 {len(metal)}장 모서리 버", metal, usl=.1, sev=9, basis="사용자가 다치는 위험 (손 베임)", src="가정", how="버 높이 측정, 접음(헴) 눈 검사", proc="프레스: 전단 간격·금형 연마 주기, 헴 접기")
        for n, a in s.face.items():
            m = s.meta[n]; fam = K.family(m); pr = m.get("process", "") + m.get("material", "")
            if fam == "plastic" and a >= 5:
                t = s.thick(n)
                if t: s.add("사출 외관", f"{s.ko(n)} 겉면 뒤 리브·보스 두께 비 (싱크 자국)", [n], nom=t[1] / t[0], usl=s.bc["사출"]["리브 두께 비"], unit="배", sev=7, checked=True, basis=f"겉면 살두께 {t[0]:.1f} mm, 뒤에 붙은 가장 두꺼운 리브·보스 {t[1]:.1f} mm. 리브는 살두께의 0.6배 이하가 통상 기준", src="가정", how="초물 단면 또는 CT, 겉면 싱크 눈 검사", at=t[2], proc="사출: 보압·게이트 위치·금형 온도차")
                sp = np.sort(s.M[n].extents)[::-1]
                if sp[0] > 100: s.add("겉면 휨", f"{s.ko(n)} 겉면 평면도 (길이 {sp[0]:.0f} mm)", [n], usl=s.bc["사출"]["평면도"], sev=7, basis="면 맞춤 ±0.5 를 지키려면 부품 휨이 그 안이어야 함", src="프로젝트", how="3차원 측정 또는 레이저 스캔", proc="사출: 금형 온도차 3 K 이하, 냉각 고르게", note="휨 해석이 있어야 예측됨")
    def thick(s, n):
        """앞에서 보이는 점마다 안쪽으로 쏘아 살두께를 재고, 두꺼운 자리(리브·보스)의 폭을 잰다. 반환: 살두께, 리브 폭, 자리"""
        from scipy import ndimage as ND
        I = s.img["앞"]; i = s.S.names.index(n); m = (I["ID"] == i) & (I["T"] < np.nanmedian(I["T"]) + 25); r, c = np.nonzero(m)
        if len(r) < 400 or match(n, s.app.get("리브 검사 제외", [])): return None
        o = np.zeros((len(r), 3)); o[:, I["iu"]], o[:, I["iv"]] = I["us"][c], I["vs"][r]; o[:, I["iw"]] = I["start"] + I["d"][I["iw"]] * (I["T"][r, c] + .02)
        _, t = G.one(s.S, i, o, I["d"]); tm = np.full(m.shape, np.nan); tm[r, c] = t; w0 = float(np.nanmedian(t))
        inner = ND.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * I["res"] > 4.0       # 옆벽(가장자리)은 뺌
        if w0 > 6: return None                                                     # 속까지 찬 덩어리 부품
        hot = inner & (tm > 1.6 * w0); w = ND.distance_transform_edt(hot) * I["res"] * 2
        if hot.sum() * I["res"] ** 2 < 6: return w0, 0.0, o[len(o) // 2]
        best = None; lab, nl = ND.label(hot); mx = ND.maximum_position(w, lab, range(1, nl + 1)); mx = sorted(mx, key=lambda k: -w[k])[:12]
        for k in mx:                                                               # 두꺼운 자리마다 0.1 mm 로 다시 잼
            g = np.arange(-7, 7, .1); uu, vv = np.meshgrid(I["us"][k[1]] + g, I["vs"][k[0]] + g); o = np.zeros((uu.size, 3)); o[:, I["iu"]], o[:, I["iv"]] = uu.ravel(), vv.ravel(); o[:, I["iw"]] = I["start"]
            h, t0 = G.one(s.S, i, o, I["d"]); o[:, I["iw"]] += I["d"][I["iw"]] * (np.nan_to_num(t0) + .02); h2, t1 = G.one(s.S, i, o, I["d"]); hh = (h & h2 & (np.nan_to_num(t1) > 1.6 * w0)).reshape(uu.shape)
            l2, _ = ND.label(hh); c0 = l2[70, 70] or (l2[60:80, 60:80].max()); ww = float(ND.distance_transform_edt(np.pad(l2 == c0, 1)).max() * .2) - .1 if c0 else 0
            p = np.zeros(3); p[I["iu"]], p[I["iv"]] = I["us"][k[1]], I["vs"][k[0]]
            if best is None or ww > best[1]: best = (w0, ww, p)
        return best
    # ------------------------------------------------------------ 2. 움직이는 것
    def move(s):
        s.mv = {}
        for m in s.bc.get("움직임", []):
            b = [n for n in s.M if match(n, m["부품"])]
            if not b: continue
            mm = dict(type=m["종류"], axis=m["축"], point=m.get("중심", [0, 0, 0]), bodies=b); s.mv[m["이름"]] = mm
            j = {tuple(sorted(k)) for k in itertools.product(b, b)}
            sk = [(x, y) for x in b for y in s.M if match(y, m.get("원래 닿음", [])) or (match(x, m.get("원래 닿음", [])) and x.startswith("hinge_pin")) or any(match(x, a) and match(y, b_) for a, b_ in m.get("닿아도 되는 쌍", []))]
            R = Mo.sweep(s.net, mm, np.arange(*m["범위"]), near=m.get("살필 거리", 5.0), skip=set(sk)); need = m["최소 간격"]; grp = {}
            for (x, y), r in sorted(R.items(), key=lambda q: q[1][0]):
                k = re.sub(r"(_\d+)+$", "", y) + "|" + re.sub(r"(_\d+)+$", "", x)
                if k not in grp: grp[k] = (x, y, r)
            for x, y, (d, sv, p, q_, T) in grp.values():
                st = None
                if p is not None:
                    Ti = np.linalg.inv(T); p0 = Ti[:3, :3] @ p + Ti[:3, 3]; v = q_ - p; L = np.linalg.norm(v); v = v / L if L > 1e-3 else np.array([0, 1.0, 0]); st = s.net.stack(s.par.get(x, x), y, p, v, s.temps)
                u = "도" if m["종류"] == "회전" else " mm"
                s.add("움직임 간격", f"{m['이름']}: {wa(s.ko(x))} {s.ko(y)} 최소 간격 ({sv:g}{u}에서)", [x, y], nom=d, lsl=need, st=st, sev=m.get("심각도", 8), basis=m.get("근거", "움직일 때 닿지 않아야 함"), src=m.get("출처", "가정"), how="필러 게이지, 끝까지 천천히 움직여 봄", at=p, note="부딪힘" if d < 0 else "", axis="간격")
        s.log("움직임", len(s.ctf))
    def remove(s):
        """사용자가 빼는 부품: 문 각도마다 끝까지 뺄 수 있는지"""
        for r in s.bc.get("빼기", []):
            b = [n for n in s.M if match(n, r["부품"])]
            if not b: continue
            dm = s.mv.get(r.get("함께 여는 것")); top = max([m["범위"][1] for m in s.bc["움직임"] if m["이름"] == r.get("함께 여는 것")] or [999]); angs = [a for a in r.get("각도", [0]) if a <= top] if dm else [0]; carry = r.get("원래 닿음", []); free, hit = [], {}
            import fcl
            body = [n for n in s.M if n not in b and not match(n, carry) and not (dm and n in dm["bodies"])]
            def clash(mv, off, tgt, T):
                w = 0
                for x in mv:
                    A = s.net.bb[x] + off
                    for y in tgt:
                        B = s.net.bb[y] if T is None else Mo.bounds(s.net.bb[y], T)
                        if K.boxdist(A, B) > 0: continue
                        oa = fcl.CollisionObject(s.net.g[x], fcl.Transform(off)); ob = fcl.CollisionObject(s.net.g[y], fcl.Transform() if T is None else fcl.Transform(T[:3, :3], T[:3, 3]))
                        c = fcl.CollisionResult(); fcl.collide(oa, ob, fcl.CollisionRequest(num_max_contacts=200, enable_contact=True), c)
                        e = max((k.penetration_depth for k in c.contacts), default=0)
                        if e > .5: return y, float(np.linalg.norm(off)), e
                return None
            path, o = [], np.zeros(3)
            for d, L in r["경로"]:
                d = np.array(d, float); path += [o + d * t for t in np.arange(4, L + 1, 4)]; o = o + d * L
            def sure(q, tgt, T):
                """딱 맞닿은 면을 부딪힘으로 잘못 세지 않게, 빼는 방향에 직각으로 0.3 mm 비켜 봐도 모두 닿을 때만 걸림"""
                h = clash(b, q, tgt, T)
                if not h: return None
                dr = np.abs(np.array(r["경로"][0][0], float)); w = [np.eye(3)[k] * sg * .3 for k in range(3) if dr[k] < .5 for sg in (-1, 1)]
                return h if all(clash(b, q + o_, tgt, T) for o_ in w) else None
            h0 = next((h for q in path if (h := sure(q, body, None))), None)
            for a in angs:
                T = Mo.pose(dm, a) if dm else None; h = next((h for q in path if (h := sure(q, dm["bodies"], T))), None) if dm else None
                (free.append(a) if h is None else hit.setdefault(a, h))
            nm = r["이름"]
            if h0: s.add("빼기 경로", f"{nm}: {h0[1]:.0f} mm 뺐을 때 {s.ko(h0[0])}에 걸림", b + [h0[0]], nom=-h0[2], lsl=0, sev=8, basis="사용자가 청소하려고 빼는 부품", src="계산", how="실물 10회 빼고 넣기")
            if dm:
                ok = f"{min(free)}~{max(free)}도" if free else "없음"; w = sorted({s.ko(h[0]) for h in hit.values()}); need = r.get("필요 각도", 0); good = [a for a in free if a >= 0]
                s.add("빼기 경로", f"{nm}: 빠지는 문 각도 {ok}" + (f", 그 밖에는 {', '.join(w)}에 걸림" if w else ""), b + sorted({h[0] for h in hit.values()}), nom=len(free) / len(angs) * 100, lsl=100 if r.get("모든 각도") else 1, unit="% 각도", sev=8, checked=True, basis=r.get("근거", ""), src="계산", how="문을 여러 각도에 두고 실물로 빼 보기")
        s.log("빼기", len(s.ctf))
    def probe_start(s):
        """손가락 탐침은 오래 걸려 다른 계산과 나란히 돌린다"""
        import probe, multiprocessing as mp
        s.pr = []
        for h in s.bc.get("손 끼임", []):
            m = next(m for m in s.bc["움직임"] if m["이름"] == h["움직임"]); door = [n for n in s.M if match(n, m["부품"])]; soft = [n for n in s.M if match(n, h.get("고무", []))]
            reg = {n: x for n, x in s.M.items() if x.bounds[0][1] < 6 and not match(n, h.get("무른 부품", [])) and (n in door or not K.SOFT.search(n) or n in soft)}; door = [n for n in door if n in reg]
            s.pool = s.__dict__.get("pool") or mp.get_context("fork").Pool(2)
            for rub, sh in [(r, (0, 0)) for r in ([True, False] if soft else [True])] + [(True, tuple(x)) for x in h.get("틀어짐", [])]:
                D_ = h["손가락"] if not any(sh) else h.get("틀어짐 손가락", h["손가락"])
                s.pr.append((h, door, bool(soft), rub, sh, [s.pool.apply_async(probe.run, (reg, door, tuple(m["중심"][:2]), h["높이"], min(h["최대 각도"], m["범위"][1]), soft, rub), dict(half=h.get("위아래", 126), reach=h.get("축에서", 40), back=float(h.get("앞판 바닥", 0)), shift=sh, step=float(h.get("시작 간격", 4)), dias=tuple(D_[k::2]))) for k in (0, 1)]))
    def pinch(s):
        """문을 여닫는 동안 손가락 탐침이 피하지 못하고 눌리는 자리 (여는 방향과 닫는 방향을 따로)"""
        for h, door, has, rub, sh, jobs in s.pr:
            every = sorted((r for job in jobs for r in job.get()), key=lambda r: r[1])
            for way in ("열 때", "닫을 때"):
                R = [r[1:] for r in every if r[0] == way]; n = sum(r[1] for r in R); w = max(R, key=lambda r: r[1]); d = [f"Ø{r[0]} {r[1]}점 {min(r[2]):.0f}~{max(r[2]):.0f}도" for r in R if r[1]]
                s.add("손 끼임", f"{h['움직임']} {way} 경첩 쪽에서 눌리는 손가락 자리" + (f" (문이 {'앞판 쪽' if sh[1] else '옆'}으로 {sh[1] or sh[0]:+g} mm 틀어지고 {-sh[2]:g} mm 처질 때)" if any(sh) else "") + (f" (고무 막이 {'있음' if rub else '없음'})" if has else ""), [x for x in door if match(x, h["부품"])] + ([x for x in s.M if match(x, h.get("고무", []))] if has else []), nom=n, usl=0, unit="격자점", sev=10, checked=True, basis=h["근거"] + (". " + ", ".join(d) if d else ""), src=h["출처"], how="손가락 모형 (Ø5.6~25) 을 대고 천천히 열기와 닫기를 따로" + (", 고무 막이를 빼고 한 번 더" if has else ""), at=w[3])
        if s.pr: s.pool.close()
    def hand(s):
        """문 여는 손끝 자리"""
        for h in s.bc.get("손잡이", []):
            m = s.mv.get(h["움직임"]);
            if not m: continue
            fr = [n for n in m["bodies"]]; v = "앞"; I = s.img[v]; P = [q for q in s.seam if q["view"] == v and ((q["a"] in fr) != (q["b"] in fr))]
            hid = [n for n in s.M if n not in fr]; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
            def sc(ns): c = rs.EmbreeScene(); TriangleMesh(c, np.concatenate([s.M[n].triangles for n in ns]).astype(np.float32)); return c
            A, B = sc(fr), sc(hid); best = None
            for q in P:
                n = q["n"] * (-1 if q["a"] in fr else 1); O = q["p"] + n * h["손끝 깊이"]; O[:, 1] = I["start"]; D = np.tile(I["d"], (len(O), 1)).astype(np.float32)
                x = B.run(O.astype(np.float32), D, output=True); ok = x["primID"] >= 0
                if not ok.any(): continue
                Q = O[ok] + I["d"] * (x["tfar"][ok, None] - .001); y = A.run(Q.astype(np.float32), -D[ok], output=True); g = np.where(y["primID"] >= 0, y["tfar"], 99)
                k = int(np.argmax(np.where(g < 99, g, 0)))
                if best is None or g[k] > best[0]: best = (float(g[k]), q["p"][ok][k])
            if best: s.add("손 닿음", f"{h['이름']}: 가장자리에서 {h['손끝 깊이']} mm 안쪽 손끝 공간", fr[:3], nom=best[0], lsl=h["최소"], sev=7, basis=h["근거"], src=h["출처"], how="손가락 모형 게이지", at=best[1], checked=True)
    # ------------------------------------------------------------ 3. 경계조건에서 오는 기능
    def seals(s):
        for r in s.bc.get("실", []):
            for n in [x for x in s.M if match(x, r["부품"])]:
                nb = sorted((d, a if b == n else b) for (a, b), d in s.net.contacts.items() if n in (a, b)); nb = [x for _, x in nb if not K.SOFT.search(x)]
                ax = int(np.argmin(s.M[n].extents)); d = np.eye(3)[ax]; c = s.M[n].bounds.mean(0); pr = None
                want = r.get("사이"); nb = [x for x in (want if want and all(w in s.M for w in want) else nb)]
                for x, y in itertools.combinations(nb, 2):
                    st = None; q = c.copy(); u = int(np.argsort(s.M[n].extents)[-1])
                    for sg in (-1, 1):
                        p = q.copy(); p[u] += sg * s.M[n].extents[u] / 2; t = s.net.stack(x, y, p, d, s.temps)
                        if t and (st is None or t["rss"] > st["rss"]): st, at = t, p
                    if st and (pr is None or st["rss"] < pr[2]["rss"]): pr = (x, y, st, at)
                s.add("실 눌림", f"{s.ko(n)} 눌림량 ({s.ko(pr[0])}–{s.ko(pr[1])} 사이)" if pr else f"{s.ko(n)} 눌림량", [n] + (list(pr[:2]) if pr else []), nom=r["눌림"], lsl=r["범위"][0], usl=r["범위"][1], st=pr[2] if pr else None, sev=8, basis=r["근거"], src=r["출처"], how=r["확인"], at=pr[3] if pr else None, note=r.get("메모", ""), axis="눌림")
    def loads(s):
        lo, hi = np.min([b[0] for b in s.net.bb.values()], 0), np.max([b[1] for b in s.net.bb.values()], 0)
        for r in s.app.get("바깥 치수", []):
            k = r["축"]; ends = [min(s.M, key=lambda n: s.net.bb[n][0][k]), max(s.M, key=lambda n: s.net.bb[n][1][k])]
            s.add("바깥 치수", f"제품 {r['이름']}", ends, nom=float(hi[k] - lo[k]), usl=r["최대"], sev=r["심각도"], checked=True, basis=r["근거"], src=r["출처"], how="완성품 줄자·높이 게이지", note=f"양 끝: {s.ko(ends[0])}, {s.ko(ends[1])}")
        for r in s.app.get("정한 틈", []):
            """부서가 자리와 한도를 정한 틈. 자리에서 방향 앞뒤로 광선을 쏘아 두 부품 묶음 사이를 재고, 자리마다 산포를 구해 가장 나쁜 곳을 올린다. 위치만: 틈 대신 도면 자리에서 벗어나는 양"""
            A, B = [[n for n in s.M if match(n, q)] for q in r["사이"]]; v = np.array(r["방향"], float); worst = None
            for p in np.array(r["자리"], float):
                near = lambda ns, w: min([(float(t), n) for n in ns for h in [s.M[n].ray.intersects_location([p], [w], multiple_hits=False)[0]] if len(h) for t in [np.linalg.norm(h[0] - p)]], default=None)
                x, y = ((0.0, A[0]), (0.0, B[0])) if r.get("위치만") and len(A) == len(B) == 1 else (near(A, -v), near(B, v))
                if x is None or y is None: s.log(f"정한 틈 {r['이름']}: {p.tolist()} 에서 면을 못 찾음", 0); continue
                st = s.net.stack(y[1], x[1], p, -v, s.temps); g = r.get("설계값", 0.0) if r.get("위치만") else x[0] + y[0]; m = min(g - r.get("최소", -np.inf), r.get("최대", np.inf) - g) - (st["rss"] if st else 0)
                if worst is None or m < worst[0]: worst = (m, g, st, p, [x[1], y[1]])
            if worst: s.add("정한 틈", r["이름"], worst[4], nom=worst[1], lsl=r.get("최소"), usl=r.get("최대"), st=worst[2], sev=r["심각도"], basis=r["근거"], src=r["출처"], how=r["확인"], at=worst[3], axis="간격", checked=True)
        for r in s.bc.get("기능 요구", []) + s.app.get("기능 요구", []):
            ps = [n for n in s.M if match(n, r["부품"])]
            if not ps: continue
            x = s.add("기능 요구", r["이름"], ps, nom=r.get("지금 값"), lsl=r.get("최소"), usl=r.get("최대"), unit=r["단위"], sev=r["심각도"], basis=r["근거"], src=r["출처"], how=r["확인"], note=r.get("메모", ""), det=r.get("검출", 5))
            x["drivers"] = [dict(d, 부품=[n for n in s.M if match(n, d["부품"])]) for d in r.get("좌우하는 것", [])]
    # ------------------------------------------------------------ 4. 부품 치수로 내려보내기
    def flow(s, target=1.33):
        order = {"확인됨": 5, "잡아 주는 자리 없음": 0.5, "기준 벗어남": 0, "공차로 못 맞춤": 1, "빠듯함": 2, "예측 못 함": 3, "여유 있음": 4}
        s.ctf.sort(key=lambda r: ({"A": 0, "B": 1, "C": 2}[r["grade"]], order[r["verdict"]], -r["rpn"]))
        for i, r in enumerate(s.ctf, 1): r["id"] = f"F{i:03d}"
        Q = {}
        for r in s.ctf:
            if r["grade"] == "C": continue
            st = r["stack"]; sc = 1.0
            if st:
                fix = r["action"].startswith(("설계값", "위치를")) 
                if r["cpk"] is not None and not fix: sc = min(1.0, r["cpk"] / target)
                acc = 0
                for c in sorted(st["parts"], key=lambda c: -c["share"]):
                    if acc >= .75 or c["share"] < .08: break
                    acc += c["share"]; ax = r.get("axis", "")
                    if c["type"] == "치수": key = ("치수", c["part"], c.get("frm") or ""); base = c["tol"]; nm = f"{s.ko(c['part'])}: " + (f"기준점에서 {s.ko(c['frm'])} 체결점까지 위치" if c.get("frm") else "기준점에서 이음새 모서리까지 치수"); nom = c["L"]
                    else: key = ("조립", *sorted((c["part"], c["to"]))); base = c["tol"]; nm = f"{s.ko(c['part'])}–{s.ko(c['to'])} 조립 위치 ({ {'screw':'나사 구멍 여유','snap':'걸쇠 여유','pin':'핀 여유','contact':'맞댐','weld':'용접','slide':'미끄럼 자리 여유'}[c['kind']] })"; nom = 0.0
                    q = Q.setdefault(key, dict(type=c["type"], part=[c["part"]] + ([c["to"]] if c["type"] == "조립" else []), name=nm, nom=round(nom, 1) or None, tol=round(base, 2), need=9e9, parents=[], share=0, infl=0.0, sev=0, unit="mm", how="3차원 측정" if c["type"] == "치수" else "지그 위치·구멍 위치도 측정"))
                    q["need"] = min(q["need"], base * sc); q["infl"] += c["share"] * r["sev"] / 7; q["parents"].append(r["id"]); q["share"] = max(q["share"], round(c["share"] * 100)); q["sev"] = max(q["sev"], r["sev"])
            for d in r.get("drivers", []):
                q = Q.setdefault(("요인", d["특성"]), dict(type=d.get("종류", "부품"), part=d["부품"], name=d["특성"], nom=d.get("값"), tol=None, need=None, spec=d.get("기준"), parents=[], share=None, sev=0, unit="", how=d.get("확인", "")))
                q["parents"].append(r["id"]); q["sev"] = max(q["sev"], r["sev"])
            if r.get("proc"):
                q = Q.setdefault(("공정", r["proc"]), dict(type="공정", part=[], name=r["proc"], nom=None, tol=None, need=None, spec=None, parents=[], share=None, sev=0, unit="", how="공정 조건 기록"))
                q["part"] = sorted(set(q["part"]) | set(r["parts"])); q["parents"].append(r["id"]); q["sev"] = max(q["sev"], r["sev"])
        s.ctq = sorted(Q.values(), key=lambda q: (-(q.get("infl") or (2.5 if q["sev"] >= 9 else .8)), q["name"]))
        for i, q in enumerate(s.ctq, 1):
            q["id"] = f"Q{i:03d}"; q["parents"] = sorted(set(q["parents"]))
            if q.get("need") is not None: q["need"] = round(q["need"], 2); q["tight"] = q["need"] < q["tol"] - .005
    def save(s, out):
        os.makedirs(out, exist_ok=True); J = []
        for r in s.ctf:
            r = dict(r); st = r.pop("stack"); r.pop("seam", None); r.pop("drivers", None)
            r["chain"] = [s.ko(x) for x in st["path"]] if st else None; r["parts_ko"] = [s.ko(x) for x in r["parts"]]; J.append(r)
        cand = s.raw; d = dict(case=s.app["제품"], rule_hits={r["번호"]: s.use.get(r["번호"], 0) for r in s.rules.values()}, parts=len(s.M), seams=len(s.seam), counts=dict(후보=cand, A=sum(r["grade"] == "A" for r in s.ctf), B=sum(r["grade"] == "B" for r in s.ctf), CTQ=len(s.ctq)),
                 no_material=s.nometa, ctf=J, ctq=[{**q, "part_ko": [s.ko(x) for x in q["part"]]} for q in s.ctq], sec=round(time.time() - s.t0))
        json.dump(d, open(f"{out}/result.json", "w"), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        I = s.img["앞"]; np.savez_compressed(f"{out}/front.npz", ID=I["ID"].astype(np.int16), T=I["T"].astype(np.float32), us=I["us"], vs=I["vs"], names=np.array(I["names"]))
        s.log(d["counts"]); return d

def fill(x, v):
    """경계조건 안의 대문자 이름표를 외관 사양의 '값' 으로 바꾼다"""
    if isinstance(x, dict): return {k: fill(y, v) for k, y in x.items()}
    if isinstance(x, list): return [fill(y, v) for y in x]
    return v.get(x, x) if isinstance(x, str) else x

def main(app, bc, out):
    a = yaml.safe_load(open(app)); s = Run(a, fill(yaml.safe_load(open(bc)), a.get("값", {})))
    s.probe_start(); s.surface(); s.finish(); s.move(); s.remove(); s.pinch(); s.hand(); s.seals(); s.loads(); s.dedup(); s.flow(); return s, s.save(out)
if __name__ == "__main__":
    s, d = main(*sys.argv[1:4])
    for r in d["ctf"]:
        if r["grade"] != "C": print(r["id"], r["grade"], r["verdict"], r["title"], "|", r["nom"], r["lsl"], r["usl"], "±", r["rss"], "cpk", r["cpk"])
