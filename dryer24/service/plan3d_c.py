"""보조 팬: 스냅 핀(갈래 화살촉)을 눌러 앞으로 32 mm 뺀 자리에서 시작해 밖으로 나오는지"""
import sys, numpy as np, plan3d_b as B, plan3d as P3
W = P3.W
def test(rem, y0):
    o = np.array([0, y0, 0.]); blk = {}
    for h, ps in W.G.items():
        if h != "보조팬" and h not in rem:
            for b in ps:
                if W.hit("aux_fan_120", b, o): blk[h] = b
    for d in ("+x", "+z", "-y"):
        r = {}
        for s in range(4, 700, 6):
            for h, ps in W.G.items():
                if h == "보조팬" or h in rem or h in r: continue
                for b in ps:
                    if W.hit("aux_fan_120", b, o + np.array(W.DIR[d]) * s): r[h] = (s, b); break
        print(rem, y0, "시작 자리", blk, d, r)
for y in (-28, -36, -44): test(["오른옆판"], y)
