"""건조기 전장 칩 선정 계산. 실행: python3 chip_calc.py -> chip_calc.json
값 출처: 데이터시트 대표값(typ), 모터 전류는 압축기 사양이 없어 범위로 계산. 측정값 아님."""
import json, math, os
import numpy as np
rt2, pi = math.sqrt(2), math.pi
VB = 385.0
out = {}
# ---------- 1. 인버터 손실 (정현파, 스위칭 에너지는 전류·버스 전압에 비례, 고온 x1.4)
def igbt(I, fs, V0, r, Vf, rf, E, Iref, Vref, m=0.7, pf=0.95, hot=1.4, dpwm=1.0):
    p = I * rt2
    ct = V0*p*(1/(2*pi)+m*pf/8) + r*p*p*(1/8+m*pf/(3*pi))
    cd = Vf*p*(1/(2*pi)-m*pf/8) + rf*p*p*(1/8-m*pf/(3*pi))
    sw = E/Iref*p*VB/Vref*hot/pi*fs*dpwm
    return dict(cond=6*(ct+cd), sw=6*sw, total=6*(ct+cd+sw), perT=ct+sw, perD=cd)
def mos(I, fs, R, E, Iref, Vref, hotR=1.9, hot=1.2, dpwm=1.0):
    p = I*rt2; c = 3*I*I*R*hotR; s = 6*E/Iref*p*VB/Vref*hot/pi*fs*dpwm
    return dict(cond=c, sw=s, total=c+s, perT=(c+s)/6, perD=0.0)
IPM = {"STGIB10CH60TS-L (IGBT)": lambda I, f, d: igbt(I, f, 0.95, .055, 0.95, .047, 425e-6, 10, 300, dpwm=d),
       "STIB1060DM2T-L (SJ MOSFET)": lambda I, f, d: mos(I, f, .18, 865e-6, 15, 300, dpwm=d),
       "IM564-X6D (IGBT, PFC 내장)": lambda I, f, d: igbt(I, f, 0.95, .04, 1.1, .055, 1020e-6, 20, 300, hot=1.2, dpwm=d)}
out["compressor_ipm_W"] = {n: {f"{I} Arms, {fs//1000} kHz{', 2상 변조' if d<1 else ''}": round(g(I, fs, d)["total"], 1)
     for I in (1.8, 2.4, 4.0) for fs, d in ((10000, 1.0), (6000, .55))} for n, g in IPM.items()}
SM = {"STGIPQ3H60T (IGBT)": lambda I, f: igbt(I, f, 1.45, .7, 0.95, .4, 33e-6, 1, 300),
      "STIPQ3M60T (SJ MOSFET)": lambda I, f: mos(I, f, 1.35, 51e-6, 1.5, 300),
      "DRV7308 (GaN)": lambda I, f: mos(I, f, .205, 12e-6, 1.5, 300, hotR=1.5)}   # GaN 스위칭 에너지는 데이터시트에 없어 가정
out["fan_or_drum_ipm_W_at_0.35A_16kHz"] = {n: round(g(.35, 16000)["total"], 2) for n, g in SM.items()}
out["fan_120W_0.6A_16kHz"] = {n: round(g(.6, 16000)["total"], 2) for n, g in SM.items()}
# ---------- 2. PFC (CCM 부스트 65 kHz)
def pfc(Vac, Pbus, Rds, Eoss, fs=65e3, L=500e-6, Rs=.015, Rl=.09, Vfb=.85, dio=(0.95, .07), Qc=17e-9, tsw=35e-9, Rntc=.0, Remi=.12):
    eta = .95
    for _ in range(20):
        Pin = Pbus/eta; I = Pin/Vac/.99; Ip = I*rt2
        th = np.linspace(1e-3, pi-1e-3, 2000); v = Vac*rt2*np.sin(th); i = Ip*np.sin(th); D = 1-v/VB
        ms = np.mean(i*i*D); ma = np.mean(i*(1-D)); mr = np.mean(i*i*(1-D))
        loss = dict(bridge=2*(Vfb*np.mean(i)*0.95), mosfet_cond=ms*Rds, mosfet_sw=(.5*VB*np.mean(i)*tsw*2+Eoss+VB*Qc)*fs,
                    diode=dio[0]*ma+dio[1]*mr, inductor=I*I*Rl+1.2, shunt=I*I*Rs, emi=I*I*Remi)
        T = float(sum(loss.values())); eta = Pbus/(Pbus+T)
    return dict(I_rms=round(I, 2), I_pk=round(Ip, 1), eta=round(eta, 4), loss={k: round(float(x), 2) for k, x in loss.items()}, total=round(T, 1),
                sink=round(float(loss["bridge"]+loss["mosfet_cond"]+loss["mosfet_sw"]+loss["diode"]), 1))
# (Rds 150 °C, Eoss, 접합-방열판 열저항: 접합-케이스 + 절연 패드)
M = {"IPA60R120P7": (.234, 4e-6), "IPW60R099P7": (.180, 5e-6)}; RJS = {"IPA60R120P7": 4.49+.5, "IPW60R099P7": 1.07+1.0}
out["pfc"] = {f"{m} {va} V {p} W": pfc(va, p, *M[m]) for m in M for va, p in ((98, 750), (115, 620), (230, 520))}
# ---------- 3. 방열판 온도 (QA 12-23 CFD: 60x60x28 핀 방열판, 팬 2 CFM 1.43 K/W, 6 CFM 0.97)
rows = []
for nm, va, pb, I in (("에코 정상 230 V", 230, 520, 1.8), ("북미 정상 115 V", 115, 520, 1.8), ("북미 데우기 115 V", 115, 620, 2.4), ("북미 최저 98 V", 98, 750, 2.6)):
    pf = pfc(va, pb, *M["IPW60R099P7"]); ip = IPM["STGIB10CH60TS-L (IGBT)"](I, 6000, .55); tot = pf["sink"]+ip["total"]
    for tag, R in (("현재 60x60, 2 CFM", 1.43), ("현재 60x60, 6 CFM", .97), ("제안 60x100, 3 CFM", 1.23*.6)):
        Ts = 45+tot*R; Tc = Ts+ip["total"]*.3; Tj = Tc+ip["perT"]*2.26
        rows.append(dict(case=nm, sink=tag, heat_W=round(tot, 1), ipm_W=round(ip["total"], 1), sink_C=round(Ts, 1), ipm_case_C=round(Tc, 1), ipm_Tj_C=round(Tj, 1),
                         mos_Tj_C=round(Ts+(pf["loss"]["mosfet_cond"]+pf["loss"]["mosfet_sw"])*RJS["IPW60R099P7"], 1),
                         mos_Tj_fullpak_120P7=round(Ts+(lambda q: q["loss"]["mosfet_cond"]+q["loss"]["mosfet_sw"])(pfc(va, pb, *M["IPA60R120P7"]))*RJS["IPA60R120P7"], 1), ok=bool(Tc < 95)))
out["thermal"] = rows
# ---------- 4. 라벨 영향 (EU 230 V): 서버 모델에는 압축기 인버터·PFC·정류 손실이 없음
SEC = .46*7**.63*1.0; SEC = 1.567
t7, t35 = 169.7/60, 88.6/60; w = .24*t7+.76*t35; base = .915
p230 = pfc(230, 520, *M["IPW60R099P7"])["total"]; inv = IPM["STGIB10CH60TS-L (IGBT)"](1.8, 6000, .55)["total"]
def eei(W): return round((base+W*w/1000)/SEC*100, 1)
out["label"] = dict(weighted_hours=round(w, 3), W_allowed_for_C=round((.6*SEC-base)/w*1000, 1), pfc_W_230=p230, inverter_W=round(inv, 1), EEI_now=eei(0),
    EEI_with_inverter_only=eei(inv), EEI_with_inverter_and_pfc=eei(inv+p230), EEI_if_inverter_10kHz_3phase=eei(IPM["STGIB10CH60TS-L (IGBT)"](1.8, 10000, 1)["total"]+p230),
    EEI_plus_GaN_fan_drum=eei(inv+p230-2*(SM["STGIPQ3H60T (IGBT)"](.35, 16000)["total"]-SM["DRV7308 (GaN)"](.35, 16000)["total"])),
    EEI_with_SJ_ipm=eei(IPM["STIB1060DM2T-L (SJ MOSFET)"](1.8, 6000, .55)["total"]+p230))
# ---------- 5. PFC 없이 230 V 를 쓰면? 콘덴서 입력 정류의 고조파 (IEC 61000-3-2 Class A)
def capinput(P=620, C=330e-6, V=230, f=50, Ls=.6e-3, Rs=.4):
    dt = 2e-6; n = int(.1/dt); v = V*rt2-15; i = 0; I = np.zeros(n)
    for k in range(n):
        vs = V*rt2*math.sin(2*pi*f*k*dt); a = abs(vs); di = (a-v-Rs*i-1.7)/Ls*dt; i = max(0, i+di); v += (i-P/v)/C*dt; I[k] = i*np.sign(vs)
    s = I[-int(.04/dt):]; F = np.abs(np.fft.rfft(s))/len(s)*rt2
    return {h: round(float(F[2*h]), 2) for h in (1, 3, 5, 7, 9, 11, 13)}
LIM = {3: 2.30, 5: 1.14, 7: .77, 9: .40, 11: .33, 13: .21}
h = capinput(); out["harmonics_no_pfc"] = {str(k): dict(A=h[k], limit=LIM[k], ok=h[k] <= LIM[k]) for k in LIM}
# ---------- 6. 버스 콘덴서, PFC 전류 한계, 부스트 인덕터
C = 330e-6*.8
out["bus"] = dict(C_uF=330, ripple_Vpp_98V60Hz=round(750/(2*pi*60*2*0+2*pi*120*C/1)/VB, 1), holdup_ms=round(.5*C*(375**2-300**2)/750*1000, 1),
    ripple_current_100Hz_Arms=round(750/VB/rt2, 2), L_uH=500, dI_max=round(VB/(4*500e-6*65e3), 2))
rs = .015; ipk = pfc(98, 750, *M["IPW60R099P7"])["I_pk"]
out["ucc28180_sense"] = dict(Rs_mohm=15, need_pk_A=round(ipk+out["bus"]["dI_max"]/2, 1), soft_limit_min_A=round(.259/rs, 1), peak_limit_A=(round(.345/rs, 1), round(.438/rs, 1)))
# ---------- 7. Y 콘덴서 (북미 누설 0.5 mA, 프로젝트 기준), 120 V + 10 %
out["ycap"] = dict(max_total_nF=round(.5e-3/(2*pi*60*120*1.1)*1e9, 1), chosen="2 x 2.2 nF", leak_mA=round(2*pi*60*132*4.4e-9*1.2*1000, 2))
# ---------- 8. 보조 전원 부하
ld = dict(펌프=12, 보조팬_고속=6, IPM팬=1.5, 표시부_WiFi=2.5, 센서_제어=.4, 릴레이=.4, 구동전원_모터MCU=1.6)
out["aux"] = dict(peak_W=round(sum(ld.values()), 1), peak_in_W=round(sum(ld.values())/.85, 1), loads=ld, limit_W={"ICE5QR4780BG": (15, 28), "ICE5QR2280BG": (23, 42), "ICE5QR1680BG": (27, 50), "ICE5QR0680BG": (42, 77)})
# ---------- 9. 온도 센서와 화재 하드웨어 차단 (NTC 10k 1 %, B3950 1 %, 저항 1 %, 비교기 오프셋 7 mV, 기준은 비율식)
rng = np.random.default_rng(1); N = 200000
def ntc(T, R=1e4, B=3950.): return R*np.exp(B*(1/(T+273.15)-1/298.15))
def inv_(R, R0=1e4, B=3950.): return 1/(np.log(R/R0)/B+1/298.15)-273.15
u = lambda p: 1+rng.uniform(-p, p, N)
Rp = 2200.0
rth = ntc(97.0); thr = rth/(rth+Rp)
V = thr*u(.01)*1.0; V = thr+(thr*(1-thr))*(rng.uniform(-.01, .01, N)-rng.uniform(-.01, .01, N))+rng.uniform(-7e-3, 7e-3, N)/5
Rx = Rp*u(.01)*V/(1-V); Tr = inv_(Rx, 1e4*u(.01), 3950*u(.01))
out["fire_hw"] = dict(setpoint_C=97, trip_min=round(float(Tr.min()), 1), trip_max=round(float(Tr.max()), 1), firmware_C=90)
def adc_err(T, bits=12, lsb=4):
    r = ntc(T, 1e4*u(.01), 3950*u(.01)); x = r/(r+Rp*u(.01)); x = np.round(x*2**bits+rng.uniform(-lsb, lsb, N))/2**bits
    return inv_(x/(1-x)*Rp)-T
out["ntc_err_C"] = {str(T): round(float(np.percentile(abs(adc_err(T)), 99.7)), 2) for T in (25, 45, 64, 67, 90, 105)}
# ---------- 10. 수분 전극: 입력 바이어스 전류가 만드는 오차 (전극 직렬+바이어스 저항, 5 V)
def moist(Ib, Rb=10e6, Vs=5.0):
    return {f"{int(r/1e6)} MΩ": round(100*Ib*(r*Rb/(r+Rb))/(Vs*Rb/(r+Rb)), 1) for r in (1e6, 5e6, 20e6, 50e6)}
out["moist_err_pct"] = {"LMV358 (최대 250 nA)": moist(250e-9), "LMV358 (대표 15 nA)": moist(15e-9), "TLV9002 (대표 5 pA)": moist(5e-12)}
out["electrode_touch_uA"] = round(5/(1e6)*1e6, 1)
# ---------- 11. 모터 MCU: 실행 시간 (FOC 1회 1800 클록 가정), 신호 수
out["mcu"] = dict(load_pct=round(100*(6000+8000+16000)*1800/120e6, 1), pwm=18, three_phase_units_needed=3, rx26t_units="MTU3 2 + GPTW 3", adc_needed=3+1+1+1+3+1+1, adc_64pin=15, adc_100pin=22,
    gpio=18+3+11+dict(pfc_en=1, relay=1, uart=2, sto_fb=2, led=1, debug=5)["debug"]+7)
# ---------- 12. 네트워크 대기 전력
sb = dict(flyback_무부하=.10, 버스_감지저항=.06, X콘덴서_방전=.05, WiFi_평균=.35/.8/.85, 제어MCU=.03)
out["standby_W"] = dict(sum=round(sum(sb.values()), 2), items={k: round(x, 2) for k, x in sb.items()}, limit_networked=2.0, limit_off_2027=.3)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chip_calc.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
