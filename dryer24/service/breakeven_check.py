"""서비스 부서: 적자 대책 스레드의 보증·부속 가정 확인 (12-27). SVC_OUT=out10 python3 -B breakeven_check.py
10 kg, 제품 교환 방침, 미국·캐나다 1년 + 압축기 부품 5년, 한국 1년 + 모듈 3년. 배수 = 고장이 기준의 몇 배인지 (2 첫 출시 예상, 3 나쁜 경우)."""
import warranty as w
K = "히트펌프 모듈"; A = w.A; pm = w.P[K][2]
NEWQ = .001            # 온도 퓨즈·NTC 와 송풍기 권선 NTC 가 저마다 한 해 0.1 % 더 고장 난다고 봄 (자료 없음)
for reg in ("미국", "한국"):
    r = w.R[reg]; o = dict(r)
    fuse = r["visit"]*1.12+r["lab"]*(20+1.5*17.2)+r["pk"]*1.05; wind = w.call("송풍기 모터·임펠러", r, 1, 1); q = A["rate1"]*w.P[K][0]*(1+A["y2"]*(r["hp_yrs"]-1))
    for m in (2, 3):
        b = w.per_unit(reg, 1, 1, m)[0]; new = NEWQ*(fuse+wind)*m
        c5 = m*A["rate1"]*w.P[K][0]*.5*A["y2"]*4*.6*pm*r["pk"] if reg == "미국" else 0      # terms.py 와 같은 식 (공임은 고객)
        part, lab = m*q*r["pk"]*pm, m*q*w.SUP["cap"]; c5s = c5/2                          # 공급사 3년이 2~3년째 부품을 냄
        tot = b+new+c5; print(reg, f"{m}배", dict(기본=round(b, 1), 새부품=round(new, 1), 압축기5년=round(c5, 1), 합=round(tot, 1), 공급사_부품=round(part+c5s, 1), 공급사_작업비=round(lab, 1), 뒤_둘다=round(tot-part-lab-c5s, 1), 뒤_부품만=round(tot-part-c5s, 1)))
        if reg == "미국":
            r.update(yrs=3, hp_yrs=3); e = w.per_unit(reg, 1, 1, m)[0]-b; r.clear(); r.update(o)
            sup = m*A["rate1"]*w.P[K][0]*A["y2"]*2*(r["pk"]*pm+w.SUP["cap"]); claim = 1.3*(e-sup); P = 154   # 3년 계약 = 판매가 11 % (Warranty Week 2026-01), 고장 잦은 사람이 더 산다고 1.3배
            g = P*.97-claim-.15*P; kit = .3*(50*.97-12-8)-.3*m*A["rate1"]*.55*r["visit"]            # 쌓기 키트 50 $, 구입 30 %, 두 번째 사람
            print("  연장 보증 2~3년째 한 건 청구", round(claim), "남는 돈", round(g), "| 대당 벌이", {f"{a:.0%}": round(a*g+kit, 1) for a in (.1, .2, .36)}, "키트", round(kit, 1), "| 대행 수수료 30 % 만 받으면", {f"{a:.0%}": round(a*.3*P+kit, 1) for a in (.1, .2, .36)})
