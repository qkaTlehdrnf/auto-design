"""벨트 경로: 원 여러 개를 감는 폐곡선 (부호 있는 반지름: +는 루프 안쪽, -는 바깥쪽 = 벨트 등면 접촉).
반시계 방향으로 순서대로 지나간다. 피치선 기준."""
import math

def tangent(cA, rA, cB, rB):
    Dx, Dy = cB[0] - cA[0], cB[1] - cA[1]
    L = math.hypot(Dx, Dy); phi = math.atan2(Dy, Dx)
    th = phi - math.asin((rB - rA) / L)
    d = (math.cos(th), math.sin(th)); nL = (-d[1], d[0])
    pA = (cA[0] - rA * nL[0], cA[1] - rA * nL[1])
    pB = (cB[0] - rB * nL[0], cB[1] - rB * nL[1])
    return pA, pB

def loop(circles, n_arc=60):
    """circles: [((x,z), r_signed)].  반환: 점 목록, 길이, 각 원의 감김각(도)."""
    N = len(circles)
    segs = [tangent(circles[i][0], circles[i][1], circles[(i + 1) % N][0], circles[(i + 1) % N][1]) for i in range(N)]
    pts, length, wraps = [], 0.0, []
    for i in range(N):
        c, r = circles[i]
        p_in = segs[i - 1][1]; p_out = segs[i][0]
        a0 = math.atan2(p_in[1] - c[1], p_in[0] - c[0]); a1 = math.atan2(p_out[1] - c[1], p_out[0] - c[0])
        if r > 0:   # 반시계로 돈다
            da = (a1 - a0) % (2 * math.pi)
        else:
            da = -((a0 - a1) % (2 * math.pi))
        wraps.append(math.degrees(abs(da)))
        R = abs(r)
        for k in range(n_arc + 1):
            a = a0 + da * k / n_arc
            pts.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a)))
        length += R * abs(da)
        length += math.dist(segs[i][0], segs[i][1])
    return pts, length, wraps

if __name__ == "__main__":
    t = 2.4
    for IX, IZ in [(290, 70), (300, 60), (320, 55), (330, 50), (340, 48), (310, 45)]:
        circ = [((300, 460), 270 + t / 2), ((IX, IZ), -(25 + t / 2)), ((380, 100), 7.5)]
        pts, L, w = loop(circ)
        print(IX, IZ, round(L), [round(x) for x in w])
