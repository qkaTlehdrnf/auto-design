"""조건부 줄까지 넣은 최신 손익 표. 실행: python3 -B latest_pnl.py -> latest_pnl.md. 본 손익은 compete_table.py 와 같은 식. 모두 어림, 견적 없음."""
import os
import compete_table as t
k, f, S, NM = t.k, t.f, t.SHIFT, t.NM; MS = list(NM)
VF = 1.05                                   # 부품 1 $ 가 변동비 1.05 $ 가 됨 (구매 조건부 13.0 → 13.66 과 같은 비율)
C4 = [(u, e) for u in (1399, 1499) for e in (2, 4)]
BASE_TOTAL = float(os.environ.get('BASE_TOTAL') or t.b.w.FULL30)   # 본 원가 = 구매 module_cost.json total 을 그대로 읽음 (533.27, 범위 531~540, 2027-01-01 13:48 UTC 판; 바닥 줄 용접 너트는 여기로 옮겨 옴). 다른 값으로 볼 때만 환경값
BASE = BASE_TOTAL - t.b.w.FULL30           # 구매 본 숫자가 바뀌면 저절로 줄어 두 번 세지 않음
UNIT = {'포장 보강 (인증 109절)': 1.2, '모듈 강도 조건 (인증 108절)': .3, '옆판 확인 구멍·덮개': .205, '방 온도 센서': .10, '필터 2 원판': .06, '필터 글자·손잡이 금형': .03, '증발기 앞 막이 (변동비 .73)': .73 / VF, '필터 2 앞뒤 혀·실': .21, '포장 기둥·슬리브': .4, '문 갈고리 고정 (T20 M4 둘, 조립 9초 포함 .12~.15)': .13, '모듈 나사 낮은 머리 .08 + 고압선 열수축 관 .09 (인증 대기)': .17, '부저 (보통 소리 + 예비 화재 경보, .15 → .20)': .05, 'E50 스피커 (방수 막 없이, 통 세 조각 1.30~1.48; 화재 부저는 예비로 남김, 인증 165절; 선 포함)': 1.58, '나사 물림 너트·가공 (설계에 든 몫 뺌, 로트 토크 시험 .02 포함)': 1.32, '송풍기 판 탭 (아이들러 축은 본 원가에 듦)': .03, '120 V 전원선 14 AWG (.4, 북미만 = 물량의 약 절반)': .2, '퓨즈 H 차단·드럼 모터 권선 온도·축 끝 (.2~.55, 안전)': .35, '작은 부품에서 빠진 몫 (.55~2.0)': 1.1, '저압 스위치 (슈레더 포트 -.8 은 본 원가에 들었으므로 여기서 안 뺌)': 2.87 / VF, '고압 스위치 T 붙은 토출관 한 부품 (.18~.41; 87 bar 성적·클립·헬륨 포함, 인증 169절)': .26, '경첩 핀 M3·무두나사·쇠 머리 핀 최종 (인증 158절, 압조 + 연삭 .17~.37)': .27, '냉매 관 양산 검사 (인증 130·140절, 구매 .81~1.38)': 1.1, '모듈 로트·현장 교체 추적 (구매·생산기술 변동)': .18 / VF, '용접 너트': .043, '공정관 색 띠': .03, '통신 모듈 8 MB (구매 .1~.2)': .15, '통신 모듈 C6 전환 (전장 확인 대기)': -.6}
ONE = (15.05, 32.15)                            # 한 번 드는 돈: 열교환기 압력 시험 1.5~3.5, 운송 시험 1.6~2.7, 증발기 앞 막이 금형 1.4~2.2, 로트 추적 (모듈 공급사) .5~1.0, 냉매 관 형식 시험 3~7 + 가스 검지기 1~2, 검지 컵·지그 .3~1.0, 회수 조 교육 1.9~3.8, 네 유통사 시장 기사 R290 교육 1.6~3.75, 경첩 핀·금형 .3~.8, E50 소리 마이크 .2~.5, 스피커 통 금형 1.2~2.6, 스피커 시험품 .05~.15, 나사 물림 금형 .1~.35, 필터 2 고리 금형 .4~.8 (만 $). 5년으로 나눔
COM = (5.9, 17.4)                           # 통신 온 비용 (구매 wifi_three_cost.md 가1 바닥 전용, 2027-01-01): (지원 39.8~81.8 - 고정비에 든 15 + 웹앱·서버 개발 3~6 + 나쁜 경우 기댓값 1.6~14.0) / 5. EU 만 2037, 나머지 2032 시작. 모두 2037 이면 6.1~18.8
STK = (.87, 1.89)                           # 모듈 재고 .35~.6, 교환 완제품 .1, 문 방향 .33~.98, EU·영국 의무 부품 재고·배송 .04~.14, 추적 해마다 .05
LPONE = (.12 + .3, .84 + .5)   # 저압 스위치 묶음 (인증 155절 확정, 2번 줄부터): 대당은 UNIT 에 (+2.87 에서 슈레더 -.8; 이 묶음에만 씀), 한 번 .6~4.2만 $ 을 5년으로. 뒤 값은 누설 아닌 E31 의 보증 방문과 소방 출동비 (서비스 e31_switch.py 보통 .5만, 어림 폭), 연 만 $
OLD, REF, OFF = 14.88 + 1.2, (2.0, 3.1), 11.8 + 1.25 + .1      # 앞서 있던 부품 조건부 합 + 공급사 리콜 보험 조건으로 오르는 모듈 값 (구매 .6~1.8), 환급 (연 만 $), 상쇄 후보 합 (C6 뺌; 드럼 모터 100 W 1.25 포함, 공급사 성적 필요)
LEAK = 22.2; LK = dict(US=31.3, CA=28, KR=7.3, AU=20.7, EU=20.7, UK=21.8)   # 누설 가+ 보통. 미국은 서비스 값, 나머지는 recover.json 비율로 늘린 어림
STAIR = dict(US=11, CA=9, KR=1.9, AU=6, EU=10.5, UK=9.5)   # 계단 가중 대당, 두 사람 + 전동 계단 손수레 (인증 122절 반영, 구매 범위의 가운데: 6~16, 5~13, .8~3, 3~9, 5~16, 5~14)
HOME = dict(AU=45, EU=55, UK=48)                      # 유통사가 두 사람 집 배송을 자기 몫에서 안 맡을 때 (구매 범위 50~90, 50~100, 45~90 의 가운데 - 지금 25/20/20)
CADIST, CAHOME = 128, 80                    # 캐나다는 보증까지 맡는 유통사가 사서 수입 (canada_dist.py 나-2; 인증 124절, 법률 32절): 대당 109~147 의 가운데, 1번 줄부터. 유통사가 안 맡을 때의 방 안 배송 60~100 의 가운데는 4번 줄부터. 계단·압축기 5년은 유통사 몫
CAFIX = (-2.8, -2.5)                        # 캐나다 직접 수리망 -3.0 + 유통사 감독 .2~.5 (연 만 $), 모든 줄
SCAN = dict(US=.4, KR=.4)                    # 현장 교체 때 번호 찍는 기사 시간 2~5분 (서비스 .17~.65, 우리가 고치는 시장만)
def X(i, m):
    if m == 'CA': return CADIST + (CAHOME if i >= 3 else 0)
    return (COMP5.get(m, 0) + SCAN.get(m, 0) if i >= 1 else 0) + (STAIR[m] if i >= 1 and m not in HOME else 0) + (HOME[m] + STAIR[m] if i >= 3 and m in HOME else 0)
def xyr(i, u, e): return sum(x[1] * X(i, m) for m, x in k.run(0, us=u, e=e, detail=1)[2].items()) / 1e4
def yr(v, F, i=0): return [k.run(16.7 - S - v * VF, us=u, e=e) - x - xyr(i, u, e) for u, e in C4 for x in F]
def need(v, F, i=0):
    r = []
    for u, e in C4:
        for x in F: r.append(next(c for c in range(0, 700) if k.run(c - v * VF, us=u, e=e) - x - xyr(i, u, e) >= 0) + S)
    return min(r), max(r)
RECALL = (4.0, 14.0)                       # 연 만 $: 리콜 보험 한도 500만 $ 3~10 + 생산물 배상 위쪽 1~4 (구매 volume_scn.RECALL_INS, 견적 없음). 4번 줄부터. RECALL_INS 를 켜면 두 번 셈
CALL = (.4, 1.2)                            # 연 만 $: 24시간 안전 전화, 미국·한국만 (구매 volume_scn.call_standby 'USKR', 켜면 두 번 셈). 첫 판매일부터라 2번 줄부터. 유통사가 안 받으면 여섯 시장 'ALL' 1.0~3.3
SURGE = (1.25, 4.5)                          # 연 만 $: 회수 조 30~60조로 늘리는 대기료 없는 기본 계약 (구매 volume_scn.SURGE 나, 켜면 두 번 셈). 2번 줄부터. 주말·휴일 포함 24시간 안 회수 (인증 146절)
TRAIN = (.58, 1.25)                        # 연 만 $: 유럽·영국·호주·캐나다 유통사 기사 R290 교육 유지, 우리가 냄 (구매 volume_scn.EU_REPAIR·TRAIN3, 켜면 두 번 셈). 2번 줄부터
VISIT = (.3, 1.5)                           # 연 만 $: 방문 기록 프로그램 (서비스, 미국·한국 직접 수리만; 현장 교체 추적 칸 포함). 2번 줄부터
IOR = (5.0, 11.2)                          # 연 만 $: 미국 A (외국 수입자 + CTPAT 관세사, 구매 volume_scn.IOR, 법률 28·30절). 담보 제한이 시행되면 +1~3 (표 밖). volume_scn.IOR_MODE 를 켜면 두 번 셈이 되니 0 으로
COMP5 = dict(US=3.1)                        # 압축기 부품 5년 보증 (서비스, 고장 3배). 캐나다는 유통사 보증 몫 안
add = lambda *a: tuple(sum(x[i] for x in a) for i in (0, 1))
un = sum(UNIT.values()); one = tuple(x / 5 for x in ONE); L2 = (LEAK, LEAK)
ST = [('1. 본 손익 (확정)', 0, CAFIX, 0), ('2. + 오늘 밤 새 줄 (통신 포함)', un, add(CAFIX, LPONE, CALL, VISIT, SURGE, TRAIN, one, COM, STK), 0),
      ('3. + 누설 안전 약속 가+', un, add(CAFIX, LPONE, CALL, VISIT, SURGE, TRAIN, one, COM, STK, L2), 1), ('4. + 앞서 있던 판정 대기 부품·환급', un + OLD, add(CAFIX, LPONE, CALL, VISIT, SURGE, TRAIN, one, COM, STK, L2, REF, IOR, RECALL), 1),
      ('5. 상쇄 후보까지 모두 성공', un + OLD - OFF, add(CAFIX, LPONE, CALL, VISIT, SURGE, TRAIN, one, COM, STK, L2, REF, IOR, RECALL), 1)]
ST = [(n_, v_ + BASE / VF, F_, k_) for n_, v_, F_, k_ in ST]   # 본 원가 바로잡음은 다섯 줄 모두에
if __name__ == '__main__':
    n, y, T = k.run(16.7 - S, detail=1); o = ['| 쌓는 순서 | ' + ' | '.join(NM.values()) + ' | 연 적자 (만 $) | 본전에 필요한 절감 ($) |', '|' + '---|' * 9]
    fx = (f.fix(n, '위탁', 650000, 1, 0) + k.CS) / n
    for i, (nm, v, F, lk) in enumerate(ST):
        Y = yr(v, F, i); a, b = need(v, F, i); mid = sum(F) / 2 - (LEAK if lk else 0)
        d = {m: T[m][2] - v * VF - fx - mid * 1e4 / n - (LK[m] if lk else 0) - X(i, m) for m in MS}
        o.append(f'| {nm} | ' + ' | '.join(f'{d[m]:+.0f}' for m in MS) + f' | {-max(Y):.0f}~{-min(Y):.0f} | {a:.0f}~{b:.0f} |')
    n2, _, _ = k.run(56 - S, detail=1)
    o += ['', f'오늘 밤 새 부품 줄 합 {un + .6:.2f} $ (C6 전환까지 되면 {un:.2f} $; 본 원가 바로잡음 {BASE:+.1f} 는 따로).', '절감 56 $ 까지 이루면 (미국 1,399 $, 탄력성 2): ' + ', '.join(f'{nm.split(".")[0]}번 {k.run(56 - S - v * VF) - sum(F) / 2 - xyr(i, 1399, 2):.0f}만' for i, (nm, v, F, _) in enumerate(ST[:4])) + ' (연 손익)']
    s = '\n'.join(o); open(os.path.join(t.H, 'latest_pnl_table.md'), 'w').write(s + '\n'); print(s)
