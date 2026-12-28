# R290 누설 모의 2판: 건조 공기 길 (루프) 안 누설 (설계 12-26, QA·인증·성능 조건)
# 루프 = 드럼 + 문 볼 + 린트 하우징 + 받침 카세트 + 모듈 안 + 송풍기 + 뒤 덕트. 부피 0.2 m3 (CAD 어림) 와 0.3 m3 (성능 어림) 두 값.
# 운전 중은 송풍기 285 m3/h 로 루프가 몇 초에 한 번 돌아 고르게 섞인다고 봄 (한 바퀴 약 2.5~3.8 s). 멈춤은 섞임 없음 -> 드럼 바닥 층 (아래 참고).
# 루프 -> 캐비닛·방 새는 양 Q_l (문 가스켓, 펠트 실, 린트 창, 서랍): 모름 -> 1, 3, 10 m3/h 세 값 (시제품 연기 시험으로 잼).
# 센서 (사용자 결정 전, 자리 검토용): 하한 20 % 에서 판단, T90 20 s (1차 지연 tau = T90/2.3) + 판정 2 s + 날개 5 s -> 배출 (방 공기가 뒤 덕트로 들어와 드럼·코일을 지나 송풍기 뒤에서 방 위쪽으로).
# 배출 풍량 285 m3/h (젖은 빨래·드럼 멈춤에서 실제 값은 시제품), 송풍기가 "밀어냄" -> 루프 안은 플러그 흐름에 가깝지만 보수적으로 고르게 섞임 (출구 농도 = 루프 농도) 으로 봄.
# 방: 고르게 섞임 (5 m3 작은 방, 20 m3 보통 방), 환기 0.5 회/h. 바닥 층은 따로 (아래 문 열기).
import numpy as np, json, os
D = os.path.dirname(os.path.abspath(__file__))
RHO_P = 1.83; LFL = 1.7
def pct(m_g, V): return m_g / 1000 / RHO_P / V * 100   # g -> % 부피

def loop_case(m_g, t_leak, Vl, Ql_h, sensor=True, purge_q=285.0, room=5.0, tmax=1800, dt=0.1, running=True):
    """누설 m_g 를 t_leak 초 동안 고르게. 반환 시간 이력과 요약."""
    Ql = Ql_h / 3600; Qp = purge_q / 3600; tau = 20 / 2.3
    m_loop = 0.0; m_room = 0.0; c_sens = 0.0; t_trip = None; t_purge = None
    rate = m_g / t_leak
    out = {"t_LFL": None, "peak_loop": 0.0, "peak_room": 0.0, "peak_outlet": 0.0, "t_over_LFL": 0.0, "t_over_half": 0.0}
    hist = []
    for k in range(int(tmax / dt)):
        t = k * dt
        src = rate if t < t_leak else 0.0
        c = m_loop / 1000 / RHO_P / Vl                        # 부피비
        q_out = Ql + (Qp if (t_purge is not None and t >= t_purge) else 0.0)
        flow_g = c * q_out * RHO_P * 1000                      # g/s 루프 밖으로
        m_loop += (src - flow_g) * dt
        m_room += (flow_g - m_room * (0.5 / 3600)) * dt
        c_sens += (c - c_sens) * dt / tau
        if sensor and t_trip is None and c_sens * 100 >= 0.2 * LFL: t_trip = t; t_purge = t + 7.0
        cl = c * 100; cr = pct(m_room, room)
        if out["t_LFL"] is None and cl >= LFL: out["t_LFL"] = round(t, 1)
        if cl >= LFL: out["t_over_LFL"] += dt
        if cl >= LFL / 2: out["t_over_half"] += dt
        out["peak_loop"] = max(out["peak_loop"], cl); out["peak_room"] = max(out["peak_room"], cr)
        if t_purge is not None and t >= t_purge: out["peak_outlet"] = max(out["peak_outlet"], cl)
        if k % int(10 / dt) == 0: hist.append((round(t), round(cl, 3), round(cr, 3)))
    out["t_trip"] = t_trip; out["t_purge"] = t_purge
    # 배출 끝: 루프 10 % 하한 아래
    out["t_end_10pct"] = next((h[0] for h in hist if t_purge and h[0] > t_purge and h[1] < 0.17), None)
    for k in ("peak_loop", "peak_room", "peak_outlet", "t_over_LFL", "t_over_half"): out[k] = round(out[k], 2)
    return out, hist

def standby_full(m_g, Vl, Ql_h, hours=8.0):
    """꺼진 동안 충전량 전부가 루프로 (느리게, 8 h). 섞임 없음 -> 고르게 본 평균 + 바닥 층 어림. 그 뒤 시작 전 송풍 확인."""
    Ql = Ql_h / 3600; m = 0.0; rate = m_g / (hours * 3600); dt = 10
    for k in range(int(hours * 3600 / dt)):
        c = m / 1000 / RHO_P / Vl; m += (rate - c * Ql * RHO_P * 1000) * dt
    c0 = m / 1000 / RHO_P / Vl * 100
    # 시작 전 송풍 (드럼 안 돎, 압축기 안 돎): 센서가 보고 바로 배출 285 m3/h. 하한 10 % 아래까지 시간 (고르게 섞임, 지수)
    Qp = 285 / 3600; t10 = Vl / Qp * np.log(max(c0, 1e-9) / (0.1 * LFL)) if c0 > 0.1 * LFL else 0.0
    return round(c0, 2), round(t10, 1)

def door_open(m_g_loop_pct, Vl_drum=0.12):
    """문 열기 (2~4 s): 드럼 안 기체 (농도 c) 가 문 구멍 (Ø380) 으로 쏟아져 앞 바닥에 깔림.
    무거운 기체 쏟아짐의 앞 바닥 농도는 처음 c 의 약 30~60 % (lock-exchange 섞임, Hall & Simpson 류 실험 범위) 로 어림."""
    c = m_g_loop_pct
    return round(0.3 * c, 2), round(0.6 * c, 2)

if __name__ == "__main__":
    res = {}
    for Vl in (0.2, 0.3):
        for Ql in (1, 3, 10):
            for case, (m, tl) in {"관 벽 112 g/10분": (112, 600), "관 파단 140 g/1분": (140, 60)}.items():
                for sens in (False, True):
                    for room in (5.0, 20.0):
                        o, h = loop_case(m, tl, Vl, Ql, sensor=sens, room=room)
                        res[f"{case} | 루프 {Vl} m3 | 샘 {Ql} m3/h | 센서 {'있음' if sens else '없음'} | 방 {room:.0f} m3"] = o
    for Vl in (0.2, 0.3):
        for Ql in (0.1, 0.3, 1.0):
            c0, t10 = standby_full(140, Vl, Ql)
            res[f"대기 중 140 g 전량 (8 h) | 루프 {Vl} m3 | 꺼진 동안 샘 {Ql} m3/h"] = {"시작 때 루프 평균 %": c0, "시작 전 송풍 배출로 하한 10 % 까지 s": t10, "문을 열면 앞 바닥 %": door_open(c0)}
    # 문 열기 2판 조건 (인증): 112 g 누설, 30분 대기 (섞임 없음, 꺼진 동안 샘 0.3 m3/h) 뒤 2~4 s 에 열기
    for Vl in (0.2, 0.3):
        m = 112.0; Ql = 0.3 / 3600
        for k in range(180): c = m / 1000 / RHO_P / Vl; m -= c * Ql * RHO_P * 1000 * 10
        c30 = pct(m, Vl); res[f"문 열기: 112 g, 30분 대기 | 루프 {Vl} m3"] = {"루프 평균 %": round(c30, 2), "앞 바닥 % (30~60 %)": door_open(c30)}
    json.dump(res, open(os.path.join(D, "loop_result.json"), "w"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, v)
