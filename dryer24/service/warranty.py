"""서비스 부서 9) 보증 비용과 보수 부품. 계산값이지 실적이 아님. python3 warranty.py
근거 있는 입력: 1년차 고장 방문율 2.67~2.90 % (Yale Appliance, Miele·Bosch 소형 HP 건조기), HP 계통 24 % (Right to Repair), 미국 방문비 119.95 $ (Yale), 분해 시간 out/disasm*.json, 단가 viewer/dryer24_bom.csv.
나머지(고장 몫, 시간당 공임, 두 번 방문 비율, 사용자 원인 방문)는 가정이며 A 에 모아 둠."""
import json, csv, os, math
H = os.path.dirname(os.path.abspath(__file__)); J = lambda p: json.load(open(os.path.join(H, p)))
O = os.environ.get("SVC_OUT", "out")   # out = 7 kg 분해 시간, out10 = 10 kg (카트리지 비교는 7 kg 만)
T0 = J(f"{O}/disasm.json"); CART = J("out/disasm_mod.json") if O == "out" else T0; T1 = T0   # 카트리지는 원가 1.35 $ > 절감이라 기본에서 뺌 (구매 12-26). 넣어 보려면 T1 = CART
SUP = dict(cap=100, prem=(1.0, 1.5))   # 모듈 공급사 3년 보증: 모듈값 + 현장 작업비 상한 100 $ (상한은 가정), 단가 인상은 구매 추정
C = {r["id"]: float(r["cost_usd"] or 0) for r in csv.DictReader(open(os.path.join(H, "../viewer/dryer24_bom.csv"), encoding="utf-8-sig"))}
mc = J("../purchasing/out/module_cost.json"); MFG = mc["total"]; VAR = MFG/1.12 - 13.5 - 4; HPM = mc["module_price"]
A = dict(rate1=.028, new=2.0, worst=3.0, field=1.5, diag=20, second=.30, second_new=.12, user=.25, user_new=.12, y2=.7)
#  이름: (고장 몫, 분해 시간 키, 부품값 $, 전문가 목록, 사용자 구입)
P = {
 "히트펌프 모듈": (.24, "밀봉 히트펌프 모듈", HPM, "전문", ""),
 "주 기판": (.13, "주 기판", C["main_pcb"]+C["ipm_heatsink"], "전문", ""),
 "조작부 기판": (.05, "조작부 기판·문 스위치", C["controller_pcb"], "전문", ""),
 "문 스위치·걸쇠": (.04, "조작부 기판·문 스위치", C["door_switch"]+C["door_catch"], "전문", "사용자"),
 "응축수 펌프": (.14, "응축수 펌프", C["condensate_pump"], "전문", ""),
 "드럼 벨트·아이들러": (.07, "드럼 벨트", C["drum_belt"]+C["idler_pulley"], "전문", ""),
 "드럼 모터": (.04, "드럼 모터", C["drum_motor"]+C["drum_motor_pulley"], "전문", ""),
 "드럼 롤러": (.04, "드럼 롤러 (2개)", 2*C["drum_roller_1"], "전문", ""),
 "드럼 베어링": (.02, "드럼 뒤 베어링", C["bearing_6204"], "전문", ""),
 "펠트 실 앞뒤": (.04, "뒤 펠트 실", C["front_felt_seal"]+C["rear_felt_seal"], "전문", ""),
 "송풍기 모터·임펠러": (.08, "송풍기 모터·임펠러", C["fan_motor_extrotor"]+C["fan_impeller_FC170x80"], "전문", ""),
 "보조 팬": (.03, "보조 팬", C["aux_fan_120"], "전문", ""),
 "방열판 팬": (.02, "방열판 팬", C["ipm_fan"], "전문", ""),
 "온도·수분 센서": (.04, "린트하우징·수분 전극·드럼 출구 NTC", C["ntc_air_out"]+C["moisture_bars"], "전문", ""),
 "문 가스켓·문": (.02, None, C["door_gasket"], "전문", "사용자"),
}
assert abs(sum(v[0] for v in P.values())-1) < 1e-9
R = dict(미국=dict(visit=120, lab=1.5, pk=1.5, ship=70, duty=.25, swap=150, yrs=1, hp_yrs=1, price=1399, war=.03),
         한국=dict(visit=25, lab=.5, pk=1.2, ship=0, duty=0, swap=50, yrs=1, hp_yrs=3, price=880000/1.1/1340, war=.02),
         유럽=dict(visit=93, lab=1.2, pk=1.3, ship=42, duty=0, swap=90, yrs=2, hp_yrs=2, price=549*1.16/1.2, war=.03))
def call(n, r, mod, swap):
    _, key, part, *_ = P[n]; sec = A["second_new"] if mod else A["second"]
    t = (T1 if mod else T0)[key]["minutes"] if key else 5
    field = r["visit"]*(1+sec) + r["lab"]*(A["diag"]+A["field"]*t) + r["pk"]*part
    if n == "히트펌프 모듈":
        unit = VAR + r["ship"] + r["duty"]*MFG*1.1
        if swap: return unit + r["swap"] + r["visit"]*.5                       # 새 제품으로 맞바꿈, 회수품 가치 0 으로 봄
        return field + r["visit"] + .15*(unit + r["swap"])                     # 부품 주문 뒤 두 번째 방문, 15 % 는 끝내 교환 (가정)
    return field
def per_unit(reg, mod=False, swap=True, mult=1.):
    r = R[reg]; user = A["user_new"] if mod else A["user"]; tot = 0; det = {}
    for n, v in P.items():
        yrs = r["hp_yrs"] if n == "히트펌프 모듈" else r["yrs"]
        q = A["rate1"]*v[0]*(1+A["y2"]*(yrs-1))*mult
        det[n] = q*call(n, r, mod, swap); tot += det[n]
    u = A["rate1"]*user*(1+A["y2"]*(r["yrs"]-1))*mult*(r["visit"]+r["lab"]*A["diag"]); det["고장 아닌 방문"] = u
    return tot+u, det
def ltb(share, N=10000, yrs=5):
    """판매 1만 대당, 생산이 끝난 뒤 10년 동안 필요한 개수. 고장률은 나이에 따라 2.8 % → 해마다 +0.2 %p, 고쳐 쓰는 비율은 100 % → 11년차 이후 30 % (가정). 잔존율 해마다 −4 %."""
    q = 0
    for s in range(yrs):
        for y in range(10):
            age = y + (yrs-1-s) + 1; q += N/yrs*(.96**age)*(.020+.002*age)*share*max(.3, 1-.07*age)
    return q, math.ceil(q+1.645*math.sqrt(q+(.25*q)**2))
if __name__ == "__main__":
    out = dict(assump=A, VAR=round(VAR, 1), HPM=round(HPM, 1), MFG=MFG)
    print("변동 원가", round(VAR), "모듈", round(HPM))
    for reg, r in R.items():
        o = {}
        for lab, mod, swap in (("지금·모듈 교환 수리", 0, 0), ("지금·제품 교환", 0, 1), ("개선·모듈 교환 수리", 1, 0), ("개선·제품 교환", 1, 1)):
            o[lab] = [round(per_unit(reg, mod, swap, m)[0], 1) for m in (1, A["new"], A["worst"])]
        o["구매 가정"] = round(r["price"]*r["war"], 1); o["HP 한 건"] = [round(call("히트펌프 모듈", r, 1, s)) for s in (0, 1)]; o["송풍기 한 건"] = [round(call("송풍기 모터·임펠러", r, m, 1)) for m in (0, 1)]
        d = per_unit(reg, 1, 1)[1]; o["몫"] = {k: round(100*v/sum(d.values())) for k, v in sorted(d.items(), key=lambda t: -t[1])[:6]}
        out[reg] = o; print(reg, json.dumps(o, ensure_ascii=False))
    for reg, r in R.items():
        q = A["rate1"]*P["히트펌프 모듈"][0]*(1+A["y2"]*(r["hp_yrs"]-1)); cr = q*(r["pk"]*HPM+SUP["cap"])
        T1 = T0; full = [per_unit(reg, 1, 1, m)[0] for m in (1, 2, 3)]
        T1 = CART; cart = [round(full[i]-per_unit(reg, 1, 1, m)[0], 2) for i, m in enumerate((1, 2, 3))]; T1 = T0
        out[reg]["공급사 보증"] = [round(cr*m, 1) for m in (1, 2, 3)]; out[reg]["공급사 보증 뒤"] = [round(full[i]-cr*(i+1), 1) for i in range(3)]; out[reg]["카트리지 절감"] = cart
        print(reg, "충당", [round(x, 1) for x in full], "공급사 몫", out[reg]["공급사 보증"], "뒤", out[reg]["공급사 보증 뒤"], "카트리지 절감", cart)
    rows = []
    for n, v in P.items():
        q, L = ltb(v[0]); rows.append(dict(부품=n, 원가_USD=round(v[2], 2), 전문_수리점="예", 일반_사용자="예" if v[4] else "", 십년_예상_1만대당=round(q), 마지막_주문_1만대당=L, 권장_상한가_USD=round(v[2]*1.3 if n == "히트펌프 모듈" else max(5, min(v[2]*4 if v[2] < 30 else v[2]*2.5, 300)))))   # 모듈 1.3배: EU 2024/1799 수리를 막지 않는 값
    for n, c in (("보풀 필터", C["lint_filter"]), ("필터 카세트·스펀지", C["plinth_filter_cassette"]+C["plinth_sponge"]), ("물통", C["water_tank"]), ("문 묶음", sum(C[k] for k in ("door_outer", "door_inner_bowl", "door_gasket"))+2*(C["hinge_door_leaf_1"]+C["hinge_pin_1"])), ("노브·버튼", C["knob"]+C["button_cap_1"])):
        rows.append(dict(부품=n, 원가_USD=round(c, 2), 전문_수리점="예", 일반_사용자="예", 십년_예상_1만대당="", 마지막_주문_1만대당="금형 보관", 권장_상한가_USD=round(max(5, c*4))))
    # 12-26 D2-B 외형: 경첩 옆 손끼임을 막는 유일한 방벽. 원가는 구매 어림 (사출 0.35), 교체는 전문 수리점, 갈고 나면 손끼임 재확인. CAD·부품표에 아직 없음
    rows.append(dict(부품="손끼임 막이 (finger_guard + 마개 4 + 금속 슬리브 4, 안전 부품. 구매 어림)", 원가_USD=.48, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="금형 보관", 권장_상한가_USD=5))
    rows.append(dict(부품="드럼 홀 센서 조립품 (센서 + 리드선 + 커넥터, 안전 부품. 구매 어림)", 원가_USD=.45, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=5))
    rows.append(dict(부품="압축기 몸통 온도 센서 묶음 (NTC + 새 고정 클립 + 열전도 패드 + 커넥터, 안전 부품. 구매 어림)", 원가_USD=.6, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=6))
    rows.append(dict(부품="[예비안] 문 걸쇠 스위치 (유리 밀봉 리드 + 자석. 1안은 지금 스위치 + 점화원 평가서, 안전 부품. 구매 어림, 낱개 포장 포함)", 원가_USD=0.95, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=5))
    rows.append(dict(부품="물받이 플로트 센서 (홀 센서, 수지로 채움 + 자석 플로트 + 커넥터. 구매 어림)", 원가_USD=1.3, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=6))
    rows.append(dict(부품="물통 가득 센서 (홀 센서, 수지로 채움 + 4핀 커넥터. 리드 스위치에서 바뀜 12-27. 구매 어림)", 원가_USD=1.4, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=5))
    for n in ("물통 플로트 통 기본형 (고무 고리, 플로트, 자석 포함)", "물통 플로트 통 주황 \"3 L\" (쌓은 설치용. 고무 고리, 플로트, 막대, 자석 포함)", "배수 호스 한 벌 (제품 쪽 꽂음 이음 포함)", "쌓기 키트 바깥 역류 막이 밸브 (세탁기 배수와 합칠 때. 제품 안 밸브의 30 kPa 시험 합격 전까지 필수)", "뒤쪽 배수 이음과 역류 막이 밸브 (밀어 넣으면 열리는 꽂음식, 뒤 위쪽 바닥에서 800 mm, 뒤에서 교체)", "뒤쪽 짧은 고리 호스 (물통으로 돌아가는 길)", "물통 물 구멍 마개 (끼우면 열림, 스프링과 고무 포함. 물통 6f 채택 때만)", "펌프 입구 거름망 0.5 mm", "[보류, QA 판정 대기] 물통 걸쇠 (U자 SUS301, 물통 하우징에 끼움. 물통을 빼고 윗판을 열어 교체, 기사용)", "펌프 배수 호스의 사이펀 끊기 밸브 (공기만 들어감)", "사이펀 끊기 밸브의 되돌림 호스 (Ø6/4 실리콘)", "펌프 배수 호스 걸이 6개 한 벌", "구동 고압 묶음 덮개와 나사 2개 (V-0, 안전 부품, 같은 재질만)", "실내 온도 센서 10 kΩ B 3977 (파랑 2핀, 드럼 입구 센서와 값이 같으니 포장에 자리 표시)", "실내 온도 센서 전선 (약 1.3 m)", "드럼 모터 접지 스프링과 받침"): rows.append(dict(부품=n + ". 값 대기", 원가_USD="", 전문_수리점="예", 일반_사용자="" if n[:2] in ("펌프", "드럼") or "걸쇠" in n else "예", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=""))   # 12-27 쌓은 설치
    rows.append(dict(부품="린트 필터 센서 (홀 센서, 수지로 채움 + 커넥터. 구매 어림)", 원가_USD=1.0, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=5))
    rows.append(dict(부품="E50 해제 버튼 (자석 + 홀 센서, 안전 부품. 구매 어림, 낱개 포장 포함)", 원가_USD=1.2, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=5))
    rows.append(dict(부품="[조건부, 특허 검토 대기] 모듈 둘레 막음재 (모듈 서비스 키트에 포함. 미리 자른 닫힌 기포 스펀지 띠, 70 °C 넘는 습한 공기에서 압축 영구 줄음 시험 통과품, 접착 굳힘 없음. 모듈 교체 때 늘 새것)", 원가_USD="", 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=""))
    rows.append(dict(부품="드럼 출구 온도 퓨즈 + 화재 감지 NTC 한 벌 (4핀 커넥터까지. NTC 10 kΩ, 포장과 커넥터에 kΩ 표시. 퓨즈 117 °C 급, 한 번 끊김, 30 V 6.4 mA 평가품, 안전 부품. 늘 함께 교체. 구매 어림)", 원가_USD=1.05, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=""))
    rows.append(dict(부품="드럼 입구 온도 센서 10 kΩ B 3977 (품번 끝 -10K. 포장, 전선 꼬리표에 kΩ 와 자리 표시. 구매 어림: 낱개 포장 원가 1.5~2.0 $ 의 가운데, 부품값 2.0~2.6 $, 출장비·운임 별도)", 원가_USD=1.75, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=2.6))
    rows.append(dict(부품="드럼 출구 온도 센서 (제어용) 1.5 kΩ B 3528 (품번 끝 -1K5. 포장, 전선 꼬리표에 kΩ 와 자리 표시. 구매 어림: 낱개 포장 원가 1.5~2.0 $ 의 가운데, 부품값 2.0~2.6 $, 출장비·운임 별도)", 원가_USD=1.75, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=2.6))
    for n, c, p in (("뒤쪽 전선 세 줄 한 벌", 3.5, 4.5), ("드럼 입구 NTC 전선 (2심 약 1.8 m)", 1.25, 1.6), ("드럼 홀 전선 (3~4심 약 1.8 m)", 1.35, 1.8), ("보조 팬 전선 (6칸 가운데 3칸 사용)", 1.6, 2.1)):   # 12-27 생산기술 합의: 이음 12자리, 이 세 줄은 부품 옆에서 한 번. 값은 구매 어림
        rows.append(dict(부품=n + ". 주 기판 단자부터 부품 옆 커넥터까지, 고정 클립 포함 (구매 어림, 낱개 포장 포함)", 원가_USD=c, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=p))
    rows.append(dict(부품="문 바깥 유리 한 벌 (평면 강화유리 3.2 mm, 지름 451, 1.28 kg, 열 담금품, 가장자리 검은 인쇄. 앞 완충 띠와 옆 자리잡이 6개를 공장에서 붙인 새 문 테, 뒤 폼 고리, ST2.9 x 9.5 나사 12개와 예비 2개, 0.3 mm 틈새 게이지 포함. 깨지지 않는 포장 포함 약 2 kg, 구매 어림, 운임 별도)", 원가_USD=10.55, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="", 권장_상한가_USD=13))   # 12-27 디자인 v17. 교체 약 7분 (손 어림)
    rows.append(dict(부품="드럼 자석 2개 + 홀더 세트 (안전 부품. 구매 어림)", 원가_USD=.35, 전문_수리점="예", 일반_사용자="", 십년_예상_1만대당="", 마지막_주문_1만대당="금형 보관", 권장_상한가_USD=3))
    for r in rows:
        if r["부품"] == "주 기판": r["부품"] = "주 기판 (가열 잠금 기록이 빈 채 출고. 포장 표시: 설치 뒤 누설 확인과 풀기 필요, 안 하면 가열 안 됨 / Leak check and unlock required after installation. No heat until done. / 캐나다, 번역가 검수 전: Vérification de fuite et déverrouillage requis après l'installation. La sécheuse ne chauffe pas tant que ce n'est pas fait.)"
        if r["부품"] == "드럼 벨트·아이들러": r["부품"] = "드럼 벨트·아이들러 (벨트는 ISO 1813 대전 방지 표시품만, 안전 부품. 인증·QA 12-27. 값은 대전 방지 등급 반영 전)"
        if r["부품"] == "물통": r["부품"] = "물통 (+5 mm 확정판, 용량 표기는 실측 뒤) 한 벌 (자석 10x8x6 플로트, 뚜껑, 고무 고리, 큰 상자 포함. 구매 어림 6.5~8 $)"; r["원가_USD"] = 7.0; r["권장_상한가_USD"] = 14
    csv.DictWriter(f := open(os.path.join(H, "spare_parts.csv" if O == "out" else os.path.join(O, "spare_parts.csv")), "w", newline="", encoding="utf-8-sig"), rows[0]).writeheader(); csv.DictWriter(f, rows[0]).writerows(rows); f.close()
    out["parts"] = rows; json.dump(out, open(os.path.join(H, O, "warranty.json"), "w"), indent=1, ensure_ascii=False)
    for r in rows: print(*r.values())
