"""주 기판 2층 판정: 면적, 전류 통로 온도, 스위칭 고리 인덕턴스, 원가. 어림 계산이며 배선도·측정 아님. 치수 mm."""
import json, math, os
mu0 = 4e-7*math.pi; out = {}
# 1. 방열판(100x60)이 덮는 곳 밖에 놓아야 하는 키 큰 부품과 회로 (자리, 가로x세로)
P = {"PFC 인덕터 500 uH (포화 29 A)": 42*42, "버스 콘덴서 330 uF 450 V": 36*36, "플라이백 변압기": 28*25, "돌입 릴레이": 30*13, "돌입 NTC": 18*8, "퓨즈·바리스터": 25*12+16*8,
     "송풍·드럼 IPM 2개": 2*32*22, "RX26T 와 주변": 30*30, "RL78 과 주변": 24*24, "커넥터 (전원·모터 3·센서·조작부·부하)": 1000, "보조 전원 주변": 25*25, "절연 띠 8 mm": 108*8, "옵토·부하 스위치": 20*25}
a = sum(P.values())/100; hs = 60.0; board = 108*140/100
out["면적_cm2"] = dict(부품_자리=round(a, 1), 방열판_자리=hs, 지금_기판=round(board, 1), 방열판_밖=round(board-hs, 1), 필요_기판_배치율60=round(hs+a/.6), 필요_기판_배치율70=round(hs+a/.7), 전기함_최대_108x190=round(108*190/100, 1))
# 2. IPC-2221 외층: I = 0.048 dT^0.44 A^0.725 (mil^2)
def width(I, oz, dT=20): return (I/(.048*dT**.44))**(1/.725)/(1.378*oz)*.0254
out["입력_8.3A_20K_도체폭_mm"] = {f"{o} oz": round(width(8.3, o), 1) for o in (1, 2)}
# 3. PFC 스위칭 고리 (MOSFET-다이오드-필름 콘덴서): 길이 60, 폭 12 도체. 귀로가 아래 층 (2층 1.5 mm, 4층 0.2 mm), 부품 다리 약 15 nH
loop = {n: mu0*h*.060/.012*1e9+15 for n, h in (("2층", 1.5e-3), ("4층", .2e-3))}
out["PFC_고리_nH"] = {k: round(v, 1) for k, v in loop.items()}
out["꺼질_때_튀는_전압_V (13 A, 30 ns)"] = {k: round(v*1e-9*13/30e-9, 1) for k, v in loop.items()}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcb_2layer.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
