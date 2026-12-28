# R290 누설 모의 (설계 12-26, QA·인증 확정 조건): 충전량 50 % (70 g) 또는 80 % (112 g) 를 1시간 동안
# 전기함에 가장 가까운 배관 이음에서 흘리고, 멈춤과 운전 중 불리한 쪽. 합격: 각 자리 농도 < 0.85 % 부피 (하한 1.7 % 의 50 %).
#
# 방법: CAD 5 mm 복셀 (harness/route.py, /tmp/harness_vox.npz) 에서 캐비닛 공기 (드럼·덕트·밀봉 모듈 안 = 건조 공기 길은 뺌)
# 의 높이별 면적 A(z) 를 얻고, "채워지는 상자" 1차원 성층 모형 (Baines & Turner 1969, Germeles 1975 방식) 으로 푼다:
#   - 누설점에서 아래로 떨어지는 무거운 기둥 (Morton-Taylor-Turner, 끌어들임 alpha 0.1) 이 층마다 주변 공기를 끌어들여
#     자기와 밀도가 같아지는 높이 (또는 바닥) 에 내려앉는다.
#   - 벽 구멍 (뒤판 루버, 축 구멍, 고정 핀 구멍, 이음 틈) 은 안팎 정수압 차로 흐른다 (Cd 0.6). 무거운 공기는 아래 구멍으로 빠짐.
#   - 수평으로는 고르다고 본다 (무거운 층이 퍼지는 속도 sqrt(g' h) ~ 5 cm/s 라 캐비닛을 한 바퀴 도는 데 수십 초, 1시간보다 훨씬 짧음).
#   - 전기함 안은 따로 1차원 기둥 (바닥 물빠짐 구멍, 앞 루버, 왼쪽 흡입 루버로 캐비닛과 이어짐).
# 운전 중 (보조 팬 꺼짐): 방열판 팬 3 CFM 이 전기함 흡입 루버 높이의 캐비닛 공기를 빨아 앞 루버로 내보냄.
# 운전 중 (보조 팬 켜짐): 뒤 루버로 바깥 공기 40 m3/h 가 들어와 섞음 (세로 섞임 계수 5e-3 m2/s 가정).
# 한계: 기둥이 부품에 부딪혀 흩어지는 것, 압축기 몸통 열 대류, 드럼 모터 바람은 안 넣음 (멈춤 쪽은 보수적). 수평 고름 가정은
# 누설점 바로 밑 (압축기 칸) 에서 낮게 잡을 수 있음 -> 압축기 칸은 기둥 중심 농도를 따로 적음.
import numpy as np, json, sys, os
D = os.path.dirname(os.path.abspath(__file__))
P = 5.0; Z0 = 20.0
g = 9.81; RHO_A = 1.20; RHO_P = 1.83; K = RHO_P / RHO_A - 1.0     # 순 R290 (20 °C)
LFL = 1.7; LIM = 0.85                                              # % 부피 (인증: 하한 1.7 %)
reg = np.load('/tmp/leak_reg.npz')['reg']
NZ = reg.shape[2]; dz = P / 1000
zc = (np.arange(NZ) + 0.5) * P + Z0                                 # mm
A = reg.sum(axis=(0, 1)) * (P / 1000) ** 2                           # m2
KF = int(np.argmax(A > 0.05))                                       # 바닥판 윗면 (z25 칸) 아래는 고체
A = np.maximum(A, 1e-4)
# 캐비닛 -> 바깥 구멍 (높이 mm, 면적 m2). CAD rear_panel, base_pan
OPEN_CAB = [(65 + 18 * i, 9.5e-4) for i in range(8)]               # 뒤판 루버 8개 95 x 10
OPEN_CAB += [(538, 28.3e-4),                                        # 뒤판 축 구멍 Ø60 (덮개 없음으로 봄)
             (100, 0.3e-4),                                         # 뒤판 Ø16 (호스 둘레 틈)
             (21, 0.785e-4),                                        # 바닥판 위치 핀 구멍 Ø10 (60,330) (다른 하나는 받침판 밑)
             (30, 1.0e-4),                                          # 바닥판 테 - 옆판 이음 틈 (둘레 2.5 m x 0.04 mm 상당, 가정)
             (845, 10e-4)]                                          # 윗판 이음 틈 (가정)
# 전기함 (x20~132.5, y40~290, z21.2~151) 기둥
EB_Z = (21.2, 151.0); EB_A = 0.1125 * 0.25
OPEN_EB = [(22, 1.6e-4),                                            # 바닥 물빠짐 긴 구멍 20 x 4 x2
           (59, 20e-4),                                             # 앞벽 방열판 출구 루버 5줄 (갓 안)
           (126, 12e-4)]                                            # 왼쪽 벽 흡입 루버 (12-26 새로, 모듈 반대쪽)
FAN_IPM = 3 * 0.000472                                              # 3 CFM
CD = 0.6; ALPHA = 0.1

def flows(c, z_mm, area_open, Qnet, c_out=None, zgrid=None, kmin=0):
    """정수압 차로 구멍 흐름. c: 안 농도 (부피비) 높이별. 바깥은 c_out (None = 맑은 공기). 반환 Q (+ 밖으로) 목록."""
    zg = zgrid if zgrid is not None else zc
    dzg = (zg[1] - zg[0]) / 1000
    cin = np.cumsum(c) * dzg
    cout = np.zeros_like(cin) if c_out is None else np.cumsum(c_out) * dzg
    ks = [min(len(zg) - 1, max(kmin, int(np.searchsorted(zg, z)))) for z in z_mm]
    def tot(p0):
        q = []
        for k, a in zip(ks, area_open):
            dp = p0 - g * RHO_A * K * (cin[k] - cout[k])
            q.append(np.sign(dp) * CD * a * np.sqrt(2 * abs(dp) / RHO_A))
        return np.array(q)
    lo, hi = -50.0, 50.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if tot(m).sum() > Qnet: hi = m
        else: lo = m
    return tot(0.5 * (lo + hi)), ks

def plume(c, zs_mm, Qs):
    """떨어지는 기둥. 반환: (층별 끌어들임 부피 flux 배열, 내려앉는 층 번호, 내려앉는 농도, 내려앉는 flux)."""
    ks = int((zs_mm - Z0) // P)
    ent = np.zeros(NZ)
    # 순수 기둥 초기값 (원천 아래 1 cm)
    B = g * K * Qs
    s0 = 0.01
    Q = 0.1153 * B ** (1 / 3) * s0 ** (5 / 3) + Qs
    cp = Qs / Q
    w = (B / s0) ** (1 / 3) * 1.0
    M = Q * w
    k = ks
    while k > KF:
        ca = c[k]
        gp = g * K * (cp - ca)
        b2 = Q * Q / M if M > 0 else 1e-6
        dQ = 0.83 * 2 * ALPHA * np.sqrt(np.pi) * np.sqrt(M) * dz    # 부피 flux. 0.83 = 맑은 공기에서 MTT 순수 기둥 식과 맞춤 (보수 쪽)
        dM = (Q * gp / max(M, 1e-12)) * Q * dz * 1.0          # 운동량 (아래 + 쪽)
        if M + dM <= 1e-10:                                   # 뜨는 힘이 다함: 이 층에 내려앉음
            break
        ent[k] += dQ; cp = (Q * cp + dQ * ca) / (Q + dQ); Q += dQ; M = M + dM
        k -= 1
    return ent, k, cp, Q

def advect(c, V, dV, dm, dt, lo=0):
    F = np.cumsum(dV)
    mass = c * V + dm * dt
    for k in range(lo, len(c) - 1):
        f = F[k] * dt
        if f > 0: mv = f * c[k]; mass[k] -= mv; mass[k + 1] += mv
        else: mv = -f * c[k + 1]; mass[k + 1] -= mv; mass[k] += mv
    return np.clip(mass / V, 0, 1)

def run(m_g, zs, mode, hours=1.0, dt=0.5):
    Qs = m_g / 1000 / RHO_P / (hours * 3600)        # 순 R290 부피 m3/s
    c = np.zeros(NZ); V = A * dz
    # 전기함 기둥 (1 mm 칸)
    ze = np.arange(EB_Z[0] + 0.5, EB_Z[1], 1.0); ce = np.zeros(len(ze)); Ve = EB_A * 0.001
    out = []; T = int(hours * 3600 / dt); worst = {}
    Kmix = 5e-3 if mode == 'run_aux' else 2e-5
    zop = [o[0] for o in OPEN_CAB]; aop = [o[1] for o in OPEN_CAB]
    k_in = int((126 - Z0) // P); k_ret = int((59 - Z0) // P)
    hist = []; snaps = []
    for it in range(T):
        t = it * dt
        src = Qs if t < hours * 3600 else 0.0
        dV = np.zeros(NZ); dm = np.zeros(NZ)     # 부피 변화, R290 부피 변화
        if src > 0:
            ent, kd, cp, Qp = plume(c, zs, src)
            dV -= ent; dm -= ent * c
            kd = max(kd, KF); dV[kd] += Qp; dm[kd] += Qp * cp
        # 바깥 구멍
        Qnet = src
        if mode == 'run_aux':
            Qnet += 40 / 3600     # 보조 팬이 들여보냄
        q, ks = flows(c, zop, aop, Qnet, kmin=KF)
        for kk, qq in zip(ks, q):
            if qq > 0: dV[kk] -= qq; dm[kk] -= qq * c[kk]
            else: dV[kk] -= qq            # 맑은 공기 들어옴
        if mode == 'run_aux':
            for i in range(8):
                kk = int((65 + 18 * i - Z0) // P); dV[kk] += 40 / 3600 / 8
        if mode in ('run', 'run_aux'):   # 방열판 팬: 흡입 루버 높이에서 빨아 앞 루버 높이로
            dV[k_in] -= FAN_IPM; dm[k_in] -= FAN_IPM * c[k_in]
            dV[k_ret] += FAN_IPM; dm[k_ret] += FAN_IPM * ce[int(59 - EB_Z[0])]
        c = advect(c, V, dV, dm, dt, KF)
        # 섞임 (세로 확산)
        lam = Kmix * dt / dz ** 2
        if lam > 0:
            n_sub = int(np.ceil(lam / 0.4)); l2 = lam / n_sub
            for _ in range(n_sub):
                fl = l2 * np.diff(c) * np.minimum(A[:-1], A[1:])
                c[:-1] += fl / A[:-1]; c[1:] -= fl / A[1:]
        # 전기함
        cab_at = np.interp(ze, zc, c)
        if mode in ('run', 'run_aux'):
            # 흡입 루버로 들어와 섞이고 (팬이 안을 휘저음) 앞 루버로 나감
            cin = np.interp(126, zc, c)
            ce += (FAN_IPM * dt / (EB_A * (EB_Z[1] - EB_Z[0]) / 1000)) * (cin - ce)
        else:
            qe, kse = flows(ce, [o[0] for o in OPEN_EB], [o[1] for o in OPEN_EB], 0.0, c_out=cab_at, zgrid=ze)
            dVe = np.zeros(len(ze)); dme = np.zeros(len(ze))
            for kk, qq in zip(kse, qe):
                if qq > 0: dVe[kk] -= qq; dme[kk] -= qq * ce[kk]
                else: dVe[kk] -= qq; dme[kk] -= qq * cab_at[kk]
            ce = advect(ce, np.full(len(ze), Ve), dVe, dme, dt)
            # 안에서 무거운 쪽이 아래로 (정렬, 부피 보존)
            ce = np.sort(ce)[::-1]
        if it % int(60 / dt) == 0:
            snaps.append((c.copy(), ce.copy()))
            hist.append((t / 60, float(c[KF] * 100), float(ce.max() * 100)))
    snaps.append((c.copy(), ce.copy()))
    return c, ce, ze, hist, snaps

POINTS = {   # 이름: (x, y, z 아래, z 위, 어디)
    "전기함 안 (릴레이·기판, z33~151)": ("eb", 33, 151),
    "전기함 바닥 물빠짐 구멍 (z21)": ("cab", 21.5, 25),
    "전기함 앞 고압 구멍 (x114, z128)": ("cab", 118, 138),
    "전기함 앞 저압 구멍 (x36, z128)": ("cab", 118, 138),
    "전기함 뒤 전원 구멍 (x40, z60)": ("cab", 52, 68),
    "전기함 왼쪽 흡입 루버 (z112~140, 새)": ("cab", 112, 140),
    "E50 버튼 (전기함 앞, z91~99)": ("cab", 91, 99),
    "물받이 플로트 (z30~105)": ("cab", 30, 105),
    "고압 스위치 (z290~310)": ("cab", 290, 310),
    "린트 필터 리드 (z290~305)": ("cab", 290, 305),
    "문 걸쇠 스위치 (z522~538)": ("cab", 522, 538),
    "물통 리드 (z632~642)": ("cab", 632, 642),
    "본체 시작 버튼 (조작부, z780~810)": ("cab", 780, 810),
    "드럼 접지 판 스프링/브러시 (축 끝, z508~568)": ("cab", 508, 568),
    "압축기 단자 (보호기 없음, z150~200)": ("cab", 150, 200),
}

def table(c, ce, ze):
    r = {}
    for n, (w, z0, z1) in POINTS.items():
        if w == "eb":
            m = (ze >= z0) & (ze <= z1); v = float(ce[m].max() * 100)
        else:
            m = (zc >= z0) & (zc <= z1); v = float(c[m].max() * 100) if m.any() else float(np.interp(0.5 * (z0 + z1), zc, c) * 100)
        r[n] = round(v, 3)
    return r

if __name__ == "__main__":
    SRC = {"S1 증발기 흡입관 이음 (x443, z255, 전기함에서 가장 가까움)": 255.0,
           "S2 압축기 흡입 이음 (x480, z225)": 225.0}
    res = {}
    for m_g in (70, 112):
        for sn, zs in SRC.items():
            for mode in ("stop", "run", "run_aux"):
                c, ce, ze, hist, snaps = run(m_g, zs, mode)
                tb = [table(a, b, ze) for a, b in snaps]; worst = {k: max(t[k] for t in tb) for k in tb[0]}
                key = f"{m_g} g | {sn} | {mode}"
                res[key] = {"자리 (% 부피, 1시간 중 최대)": worst, "바닥 높이별": {int(z): round(float(np.interp(z, zc, c) * 100), 3) for z in (25, 40, 60, 100, 150, 200, 300, 400, 538, 700, 840)},
                            "시간별 (분, 바닥 %, 전기함 최대 %)": hist[::10]}
                print(key, {k[:12]: v for k, v in res[key]["자리 (% 부피, 1시간 중 최대)"].items()})
    json.dump(res, open(os.path.join(D, "leak_result.json"), "w"), ensure_ascii=False, indent=1)
