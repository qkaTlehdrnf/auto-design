"""전 세계 동시 출시 (사용자 결정 2026-12-26) 판매가 계획. 지금 원가와 목표 원가 422 $ (구매 부서, 사용자 '원가 줄이기' 선택) 두 경우. 실행: python3 -B global_launch.py"""
import price_check as p
# 판매가 제안 (현지 통화): 지금 원가에서 팔아도 대당 손해가 나지 않는 값
PLAN = dict(US=1399, CA=1299, AU=1249, KR=949000, EU=779, UK=679)
SHELF = dict(US=(1169, 1399), CA=(1195, 1195), AU=(999, 1449), KR=(650000, 760000), EU=(374, 374), UK=(329, 529))  # 비교 시판가
UNITS = dict(US=7000)  # 구매 모델 가정, 다른 나라는 자료 없음
now = p.FULL, p.VAR, p.FIX
def be(m): return round(p.breakeven(m))
for name, full in (("지금", now[0]), ("목표", 422.0)):
    p.FULL, p.VAR = full, now[1] - (now[0] - full) / 1.12
    print(f"== {name} 원가 {full:.0f} 변동 {p.VAR:.0f}")
    for m, pr in PLAN.items():
        print(m, pr, "대당", round(p.unit(m, pr)), "손익분기", be(m), "시판가에서", [round(p.unit(m, x)) for x in SHELF[m]])
    fix = p.FIX = (p.FULL - p.VAR) * 30000
    print("고정비", round(fix), "미국 7,000대 뒤 남는 고정비", round(fix - 7000 * p.unit("US", 1399)))
