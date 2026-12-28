"""물량 기준 원가·손익 (구매 12-26). 기본 물량 = 마케팅 시장별 합 (약 1.4~1.6만 대/년). 추정치.
고정비/년 = 직접 인원(생산기술 대수별) + 지그·설비 46만/5년 + 부품 금형/5년 + 인증·EMC/5년 + 간접비 고정분(간접 12 % 의 60 %, 3만 대 때 금액 고정)
실행: python3 -B volume_scn.py"""
import json, os, global_scn as g, sales_model as s
H = os.path.dirname(os.path.abspath(__file__))
mc = json.load(open(os.path.join(H, 'out', 'module_cost.json')))
FULL30 = mc['total']; LAB30 = 23.8 * 37.3 / 35.5; JIG = 460000; CERT = 140000 + 85000 + 48000 + 80000   # 유럽 8.5만 = CB 4만 + EMC 1.2만 + 무선 보안 1.5만 + 에너지·소음 1.8만 (12-26 인증); 유럽·영국을 빼도 CB 4만 (+EMC 1.2만) 남아 미루는 돈 3.3만~4.5만, EU 만 빼면 1.5만
TOOL_PARTS = mc['tool_total'] - JIG
SERVICE_FIX_YR = 440000 + 30000   # 서비스 12-26: 수리망 US 15 CA 3 AU·KR·UK 각 6 EU 8만 + 보안 업데이트 3만/년 (±50 %, 견적 아님)
OH_FIX_YR = FULL30 / 1.12 * 0.12 * 0.6 * 30000
VAR = FULL30 - LAB30 - JIG / 150000 - TOOL_PARTS / 150000 - CERT / 150000 - OH_FIX_YR / 30000
JIG_V = lambda V: 21500   # +1,500 상자 라벨 인쇄기 (접지 시험 설비는 생산기술 표에 포함); 카메라 8천은 생산기술 표에 포함됨; 12-26 16:06: 생산기술 지그·설비는 LAB 에 대당으로 포함, 여기는 구매 몫만 (비위험장소 평가 1만 + 노즐 교정 연 2천 x 5)
# 12-26 15:43 생산기술 (운전 시험 무인 배치, QA 조건부 동의): 인건비+지그 대당 6k 40.4, 10k 29.7 (+잔업 0.7), 14k 29.1, 15k 30.8, 16k 28.9 → 지그 몫 (JIG_V/5/V) 을 빼서 인건비만
_TOT = {6000: 43.1, 10000: 31.4 + 0.8, 14000: 30.2, 14800: 30.1, 15000: 30.2,   # 6명+잔업 나쁜 조건 (12-26 21:07, 1.5만 대까지; 전기함 완성품·하네스 홈 납품 조건; 첫해 숙련·결근 대체 없음)
         16000: 29.9, 30000: 29.3}   # 12-26 21:05 생산기술 대수별 인원 (dryer24_process_pack.xlsx, 접지 시험 설비·좌우 지그 포함; 1만 대 잔업·점검 0.8 별도)
LAB = dict(_TOT)
def fix_yr(V):
    lab = min(LAB, key=lambda k: abs(k - V)); return LAB[lab] * V + (JIG_V(V) + TOOL_PARTS + CERT) / 5 + OH_FIX_YR + SERVICE_FIX_YR + 14000 + 34000 + 0   # 문 방향 잘못 산 경우 충당 연 3.4만 (북미 8,000대 x 2 % x 건당 평균 213 $: 미개봉 교환 180 50 %, 서비스 방문 160 30 %, 개봉 교환 375 20 %; 12-26 서비스 값); (조건부) 해외 공급사 감사 2만/년 — 미국 사전 판정 전에는 0 (수입 검사 인원은 생산기술 관리비 3.2 $/대에 포함, 12-26); 북미 좌·우 재고 연 1.4만 (12-26, 안전 재고 150대)
def full(V): return VAR + fix_yr(V) / V
WARRANTY = dict(US=42.0 + 0.4, CA=33.1, KR=29.6, EU=42.2, UK=42.2, AU=42.2)   # 12-27 서비스: 7 kg 값 → 10 kg 값 (CA 29.8→33.1, KR 26.8→29.6, EU·UK·AU 38.4→42.2; US 는 서비스 값 대기)   # 서비스 12-26 3배 충당금 (7 kg, $/대), US +0.4 = 35 °C 초과 방 안내 있을 때 고장 아닌 방문 (AU 1.2 는 유통사 마진 +0.2 %p); 가격 % 보증 대신
DIST = ['EU', 'UK', 'AU']   # 첫해 보증까지 맡는 수입 유통사 (마진 +10 %p, 보증 0), CA·KR 직접
for _m in s.M:
    s.M[_m]['war'] = 0.0; s.M[_m]['log'] += 0 if _m in DIST else WARRANTY[_m]
    if _m in DIST: s.M[_m]['mg'] += dict(EU=0.131, UK=0.128, AU=0.102)[_m]   # UK 폐가전 상한 40~47 £/대 는 본 숫자 밖 (마케팅 12-27 합의, 넣으면 연 −9.6만, UK=0.192), EU +1.1 %p = 폐가전 분담금 가중 약 6 €/대 (FR 12.85, IT 6.0, AT 9.7 또는 0.47 분류 미확인, DE 미조사; 12-27 인증), 12-26 인증: EU 수리권·3년 보증 +2 %p, 영국 6년 청구 기한 대당 약 21 $ = +2.8 %p
SERVICE_FIX_YR = 180000 + 90000   # 직접 수리망 US 15 + CA 3 + KR 6 + 보안 3만
QMKT0 = dict(US=7000, CA=1000, AU=1300, KR=2500, EU=1000, UK=2000)   # 12-26 마케팅 target_pnl Q['보통'] (1.48만 대) = 옛 계획, 마케팅 12-27 폐기
QPLAN = dict(US=4450, CA=550, KR=1140, AU=940, EU=330, UK=1500)   # 12-27 13:19 마케팅 확정 계획 (3년째부터 연, 합 8,910; 범위 7,600~9,900; 5년 합 약 3.65만 = 첫해 40 %·2년째 70 %). 안 비교·금형 나누기는 3.65만 대
BASE_UNITS = int(os.environ.get('BASE_UNITS', sum(QPLAN.values())))
QMKT = {k: v * BASE_UNITS / sum(QPLAN.values()) for k, v in QPLAN.items()}
def profit(var, e=4, lift=1.0):
    s.MFG_VAR = var; s.MFG_FULL = var + 70; s.VARIANT['inverter'] = 0.0
    tc = tu = 0
    for m, P in g.PRICE.items():
        q = QMKT[m] * (P / g.PRICE[m]) ** (-e) * lift   # 마케팅 '보통' 물량 (제안가 기준)
        c = s.unit(m, P, 'inverter')[2] - (11.5 * 1.25 if m == 'US' else 11.5 if m == 'CA' else 0)
        tc += c * q; tu += q
    return tc - fix_yr(tu), tu
def be_var(e=4, lift=1.0):
    lo, hi = 250, 500
    for _ in range(40):
        x = (lo + hi) / 2; lo, hi = (x, hi) if profit(x, e, lift)[0] > 0 else (lo, x)
    return x
if __name__ == '__main__':
    out = dict(VAR=round(VAR, 1), FIX_parts=dict(jig=JIG, tool_parts=round(TOOL_PARTS), cert=CERT, oh_fix_yr=round(OH_FIX_YR)),
               full={V: round(full(V), 1) for V in (10000, 15000, 20000, 30000)}, cases={})
    for e, l in ((4, 1.0), (4, 1.15), (6, 1.0)):
        p, u = profit(VAR, e, l); b = be_var(e, l)
        out['cases'][f'e{e}_lift{l}'] = dict(units=round(u), profit_now=round(p), be_var=round(b, 1), cut_needed=round(VAR - b, 1), full_at_units_now=round(full(u), 1), full_at_units_be=round(b + fix_yr(u) / u, 1))
    json.dump(out, open(os.path.join(H, 'out', 'volume_scn.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
