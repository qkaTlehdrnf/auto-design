"""PFC 부스트 시간 영역 해석 (주기 평균 인덕터 전류 + 스위칭 맥동 해석식). UCC28180 의 저속 전압 루프, 피크 제한(최소값), 최대 듀티 96 %를 반영.
기동 -> 정상 -> 부하 급변 -> 순간 정전 한 번을 돌린다. python3 pfc_sim.py"""
import math, json, os
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
VR, L, C, FS, RS = 385.0, 500e-6, 330e-6*.8, 65e3, .015
def run(Vac, f, P, T=.6):
    dt = 1/FS; n = int(T/dt); v = Vac*math.sqrt(2)*.99; i = 0.; vi = 0.; t = np.arange(n)*dt
    V = np.empty(n); I = np.empty(n); D = np.empty(n); G0 = P/.93/Vac**2; vf = v; ss = 0.
    for k in range(n):
        dip = .45 <= t[k] < .46                                   # 10 ms 순간 정전
        vin = 0. if dip else max(abs(Vac*math.sqrt(2)*math.sin(2*math.pi*f*t[k]))-1.7, 0)
        p = P if (t[k] > .2 and v > 300) else 60.                 # 0.2 s 에 전부하 투입
        vf += (v-vf)*dt*2*math.pi*20; e = VR-vf; ss = min(1., ss+dt/.08)
        vi = min(max(vi+e*G0*.35*dt, 0.), 2.0*G0); g = min(max(vi+.028*G0*e, 0), 2.2*G0*ss)
        if v > 1.09*VR: g = 0.
        ref = min(g*vin, .259/RS)
        d = min(max(1-vin/v+(ref-i)*L/(v*dt)*.35, 0.), .96)
        i = max(i+(vin-.15*i-(1-d)*v)/L*dt, 0.); i = min(i, .345/RS)
        v += (i*(1-d)-p/v)/C*dt; V[k], I[k], D[k] = v, i, d
    vin = np.maximum(abs(Vac*math.sqrt(2)*np.sin(2*math.pi*f*t))-1.7, 0); rip = vin*D/L/FS
    s = slice(int(.45/dt)-int(round(3/f/dt)), int(.45/dt)); x = I[s]*np.sign(np.sin(2*math.pi*f*t[s])); F = abs(np.fft.rfft(x))/len(x)*math.sqrt(2)
    irms = math.sqrt(np.mean(x*x)); h1 = F[3]; thd = math.sqrt(max(irms**2-h1**2, 0))/h1
    r = dict(Vac=Vac, P=P, bus_min=round(V[s].min(), 1), bus_max=round(V[s].max(), 1), bus_max_all=round(V.max(), 1), bus_min_after_dip=round(V[int(.44/dt):].min(), 1),
             bus_min_step=round(V[int(.2/dt):int(.4/dt)].min(), 1), I_rms=round(irms, 2), I_pk_with_ripple=round(float((I+rip/2)[s].max()), 1), I_pk_all=round(float((I+rip/2).max()), 1), THD_pct=round(100*thd, 1),
             harm={h: round(float(F[3*h]), 3) for h in (3, 5, 7, 9, 11, 13)})
    return r, t, V, I
if __name__ == "__main__":
    fig, ax = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True); R = []
    for (a, f, p, c) in ((98, 60, 750, "#c2410c"), (115, 60, 620, "#0f766e"), (230, 50, 520, "#1d4ed8"), (264, 50, 520, "#6b7280")):
        r, t, V, I = run(a, f, p); R.append(r); print(r)
        if a in (98, 230):
            ax[0].plot(t, V, c=c, lw=1.2, label=f"{a} V, {p} W"); ax[1].plot(t, I, c=c, lw=.7, label=f"{a} V")
    ax[0].axhline(450, c="k", ls=":", lw=.8); ax[0].set_ylabel("DC bus [V]"); ax[1].set_ylabel("Inductor current [A]"); ax[1].set_xlabel("time [s]")
    ax[1].axhline(.259/RS, c="k", ls=":", lw=.8)
    for a in ax: a.legend(frameon=False, loc="lower right"); a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.25)
    here = os.path.dirname(os.path.abspath(__file__)); fig.tight_layout(); fig.savefig(here+"/pfc_sim.png", dpi=130); json.dump(R, open(here+"/pfc_sim.json", "w"), indent=1)
