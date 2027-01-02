"""단일 코드 표 codes.csv 에서 codes.h 를 만들고 검사한다 (QA 규칙 R47). 표만 고치고 이 파일을 돌릴 것.
  python3 gen_codes.py                         표 검사 + codes.h 만들기
  python3 gen_codes.py --check <hp_ctrl.h> ..  펌웨어 ERRD_ 번호가 표와 맞는지. 하나라도 틀리면 종료값 1 (빌드에 넣을 것)"""
# {대기시간}·{WAIT} 는 언 제품을 녹이는 시간. 시제품에서 재어 정함 (2시간은 짧아 철회, 값 미정)
# {신고번호}·{EMERGENCY} 는 제품을 설치한 나라의 번호
# 고장이 아닌 예약 취소는 manual_text.csv 133행
# 본체 앞면 화면 가까이 표시 문구는 door_label.csv (E50·E31 둘 다 앞면에 둠, QA 최종. 긴 문장은 codes.csv 안내_ 칸과 설명서): 번호만 10 mm 이상, 뜻 단어와 본문 5 mm 이상 (북미형 6.4 mm), 1 m 정면·좌우 45도에서 읽힘 (QA), 파는 나라 언어 (캐나다 영어+프랑스어), 문질러도 읽히는 재질. 북미 문구는 UL 2158 확인 전 (인증 12-26)
# E70~E79 는 서비스 모드에서만 보이는 상태 번호. 고객 화면에 내지 않음 (code_show 는 이 번호를 돌려주지 않음). 화면_ 문장은 수리 정보용. 서비스 모드 넘겨 보기 (QA 12-27 KST): 개수 n03 먼저, 순서 E74, 잠금 E50·E31·E35·E52·E37 (3번 연속)·E39 (2번 연속)·E49 (2번 연속)·E44·E45·E53, E70~E73, E75. 62, 33, 76 은 거둔 번호라 다시 안 씀
# 영국·호주·뉴질랜드 문구는 grounded 를 earthed 로 (인증 12-27 KST)
# E37 이 아닌 점검의 절연 저항 (QA 잠정): 말린 뒤 2 MΩ 아래면 바로 교체, 2~50 MΩ 이면 5~10분 한 번 돌리고 다시 재서 50 MΩ 이하면 교체. 과전류 기록이나 상 저항 차이가 있으면 돌리지 않음
# 예비 히터는 기본 판에 없음 (12-27 KST, 전장). 히터 고장 코드는 이 표에 없고, 히터를 넣는 판이 정해지면 새 번호로 추가
# 외부 비공개는 풀림 (법률 67절, 2027-01-01): 풀기 순서와 보수 기판 상자 글을 공개해도 됨. 기기마다의 키는 계속 비밀, 안전 순서는 그대로
# 앱은 없음 (2027-01-01 사용자가 와이파이를 뺌): codes.csv 의 앱_ 칸, app_events.csv, app_fr_ca.csv 는 기록으로만 두고 고치지도 검사하지도 않음. 새 번호는 앱_ 칸을 비움. 다시 무선을 넣으면 APP = True 로 하고 글을 안내_ 칸에 맞춰 새로 쓸 것
# 서비스 모드 입력 표시 (F, L, t, A, b)는 service_inputs.csv
# 압축기 멈춤 기록의 까닭 번호는 stop_reasons.csv (128, 64 를 먼저 떼고 읽음)
# 설명서에만 넣는 문장은 manual_text.csv (정전, E50, E31, 냉매 냄새)
# 화면 표시 방식은 display.csv (색만으로 뜻을 나누지 않음, QA 12-26). 화면_ 칸의 문장은 숫자 세 칸 화면에 못 띄우므로 설명서·안내표에 씀
# 추위 때 화면 (H61 상태와 압축기 예열)은 상태마다 화면 문구가 다름: cold_states.csv (H61 의 번호는 하나, 예열은 번호 없음). {남은시간}·{REMAINING} 은 펌웨어가 계산
import csv, os, re, sys
APP = False   # 앱이 있는 제품이면 True
H = os.path.dirname(os.path.abspath(__file__)); R = list(csv.DictReader(open(f"{H}/codes.csv", encoding="utf-8"))); bad = []
for k in ("번호", "표시", "이름", "원인"):
    v = [r[k] for r in R]; bad += [f"표: {k} 겹침 {x}" for x in sorted(set(v)) if v.count(x) > 1]
DISP = {d["표시"]: d for d in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "display.csv"), encoding="utf-8"))}
for r in R:
    if None in r or None in r.values(): bad.append(f"표: 칸 수 틀림 {r['번호']}"); continue
    if not re.fullmatch(r"[HE]\d\d", r["표시"]) or int(r["표시"][1:]) != int(r["번호"]): bad.append(f"표: 표시와 번호가 다름 {r['표시']}")
    if not r["원인"] or not (r["기사_조치"]): bad.append(f"표: 원인이나 조치가 빔 {r['표시']}")
    if r["표시"][0] == "H" and not (r["화면_한국어"] and r["화면_영어"] and r["고객_조치"]): bad.append(f"표: 고객 문구가 빔 {r['표시']}")
    if r["운전"] in ("멈춤", "잠금") and r["표시"][0] == "E" and not (r["화면_한국어"] and r["화면_영어"] and r["안내_한국어"] and r["안내_영어"]): bad.append(f"표: 운전 중 멈추는 코드에 빨래·화재 안내가 빔 {r['표시']}")   # 인증 12-26
    dr = DISP.get(r["표시"]) or (DISP["E*"] if r["표시"][0] == "E" else None)   # 화면은 숫자 세 칸 + 그림 (인증·서비스 12-26, 디자인 확인 중)
    if not dr or (r["표시"][0] == "E" and (dr["그림"] != "없음" or not (dr["번호_보이기"].startswith("항상") or (r["운전"].startswith("이어 돎") and dr["번호_보이기"] in ("남은 시간과 번갈아", "끝난 뒤 한 번"))))): bad.append(f"표: E 코드는 그림 없이 번호를 항상 보임, 모든 코드에 표시 방식 필요 {r['표시']}")
    if APP and (r["운전"] in ("멈춤", "잠금") or r["번호"] in ("44", "45")) and r["표시"][0] == "E" and not (r["앱_한국어"] and r["앱_영어"]): bad.append(f"표: 예약·원격 운전 때 쓸 앱 문구가 빔 {r['표시']}")   # 인증 12-26
    if APP and (("{신고번호}" in r["앱_한국어"]) != ("{설치주소}" in r["앱_한국어"]) or ("{EMERGENCY}" in r["앱_영어"]) != ("{ADDRESS}" in r["앱_영어"])): bad.append(f"표: 신고 번호와 건조기 주소는 함께 {r['표시']}")
# 펌웨어 이름이 가리켜야 하는 코드
FW = dict(ERRD_NTC_DRUM_IN=10, ERRD_NTC_DRUM_OUT=12, ERRD_NTC_COND=15, ERRD_NTC_DIS=16, ERRD_NTC_AMB=17, ERRD_DOOR_MISMATCH=29, ERRD_DOOR_NO_OPEN=60, ERRD_DIS_OVERHEAT=34, ERRD_HPS_STUCK=35, ERRD_HPS_WIRING=36, ERRD_SOFT_HP_END=4, ERRD_SAFE_CIRCUIT=44, ERRD_FIRE_TEST=45, ERRD_SAFE_LOST=46, ERRD_COLD_ROOM=61, ERRD_BELT=22, ERRD_DRUM_JAM=23, ERRD_DRUM_MOTOR=24, ERRD_BLOWER=25, ERRD_POWER_HOT=63, ERRD_COMP_STOPS=37, ERRD_POWER_UNSTABLE=38, ERRD_MOIST=19, ERRD_COMP_TRIP=39, ERRD_SHELL_HOT=49, ERRD_NTC_SHELL=51, ERRD_COMP_SWITCH=52, ERRD_LOCK_BLANK=53, ERRD_REPAIR_CHECK=56, ERRD_REFC=31, ERRD_NOT_DRY=57, ERRD_LPS_WIRING=58, ERRD_NTC_MIXUP=54, ERRD_NTC_WAIT=64, ERRD_WIND_COOL=65)
OLD = dict(ERRD_HPS_REPEAT="고압 스위치 수동 복귀 확정 (인증 12-26), 첫 열림에서 35 로 잠금")
if "--check" in sys.argv:
    for p in sys.argv[sys.argv.index("--check")+1:]:
        got = {n: int(v) for n, v in re.findall(r"\b(ERRD_\w+)\s*=\s*(\d+)", open(p, encoding="utf-8").read())}; got.pop("ERRD_NONE", None)
        for n, v in got.items():
            if n in OLD: bad.append(f"{p}: {n} = {v} 는 없앤 코드. {OLD[n]}"); continue
            if n not in FW: bad.append(f"{p}: {n} = {v} 이 표에 없음. 서비스에 번호 요청")
            elif FW[n] != v: bad.append(f"{p}: {n} = {v}, 표는 {FW[n]} ({next((r['표시']+' '+r['원인'] for r in R if int(r['번호']) == v), '없는 번호')} 로 보임)")
fr = {r[0] for r in list(csv.reader(open(f"{H}/fr_ca.csv", encoding="utf-8")))[1:]}   # 영어를 고치면 프랑스어도 고치게 함. 70번대는 기사용이라 뺌
bad += [f"{r['표시']}: {k} 의 캐나다 프랑스어가 fr_ca.csv 에 없음" for r in R if int(r["번호"]) < 70 for k in ("화면_영어", "안내_영어") if r[k] and r[k] not in fr]
afr = {r[0] for r in list(csv.reader(open(f"{H}/app_fr_ca.csv", encoding="utf-8")))[1:] if len(r) == 2 and r[1]}   # 앱 글의 캐나다 프랑스어 (codes.csv 와 app_events.csv)
bad += [f"앱 글의 캐나다 프랑스어가 app_fr_ca.csv 에 없음: {t[:60]}" for t in [r["앱_영어"] for r in R] + [r["앱_영어"] for r in csv.DictReader(open(f"{H}/app_events.csv", encoding="utf-8-sig"))] if APP and t and t not in afr]
if bad: print("\n".join(bad)); sys.exit(1)
if "--check" in sys.argv: print("합격"); sys.exit(0)
esc = lambda s: s.replace('"', '\\"')
o = ["// 자동 생성: service/codes/gen_codes.py <- codes.csv. 손으로 고치지 말 것", "#pragma once", "#include <stdint.h>", "enum { C_OK = 0,", *[f"  {r['이름']} = {r['번호']},   // {r['표시']} {r['원인']}" for r in R], "  C_NTC = 10 };   // 10 + 센서 번호", "",
 "typedef struct { uint8_t num; const char* show; const char* ko; const char* en; } CodeText;", "static const CodeText CODE_TEXT[] = {", *[f'  {{ {r["번호"]}, "{r["표시"]}", "{esc(r["화면_한국어"] or "서비스에 연락해 주세요")}", "{esc(r["화면_영어"] or "Contact service")}" }},' for r in R], "};", f"enum {{ CODE_TEXT_N = {len(R)} }};", "",
 "// 펌웨어 상태 -> 화면 코드 하나. error 1~5 는 안에서만 쓰는 번호이며 화면에 내지 않는다. 0 = 표시 없음, 255 = 표에 없는 조합 (시험에서 불합격)",
 "// hot: 0 없음, C_HOT_ROOM, C_VENT. fault = ST_FAULT, tank = 물통 일시정지 (1 가득·막힘, 2 물통 빠짐), door = 문 일시정지, lint = 운전 중 warn_lint (운전 끝 알림은 코드 없이 문구만)",
 "static inline uint8_t code_show(uint8_t error, uint8_t detail, uint8_t fault, uint8_t tank, uint8_t door, uint8_t hot, uint8_t lint, uint8_t blow_only, uint8_t warn_filter, uint8_t warn_sponge) {",
 "  if (error == 4) return C_FIRE;", "  if (error == 5) return C_IPM_HOT;",
 "  if (detail == C_LPS_WIRING) return C_LPS_WIRING;   // 41판부터. E50 다음이고 물통·문·필터 안내보다 먼저 (인증 159절). E31 은 펌웨어가 먼저 봄", "  if (error == 2) { if (detail == C_DIS_OVERHEAT) return hot ? hot : C_DIS_OVERHEAT; return (detail == C_HP_OPEN || detail == C_HP_WIRING) ? detail : 255; }   // 더운 방이면 34 는 기록에만. 35·36 은 가리지 않음",
 "  if (error == 1) return (detail == C_REFC || detail == C_PANEL_LOST || detail == C_DOOR_SENSOR || detail == C_NTC_SHELL || detail == C_COMP_SWITCH || detail == C_PUMP_JAM || detail == C_BELT || detail == C_BLOWER || detail == C_DRUM_HALL || detail == C_DRUM_MOTOR || detail == C_DRUM_JAM || detail == C_SAFE_CIRCUIT || detail == C_FIRE_TEST || detail == C_SAFE_LOST || detail == C_NTC_MIXUP || (detail >= 10 && detail <= 18)) ? detail : 255;", "  if (fault) return 255;", "  if (error == 3 && (detail == C_NOT_DRY || detail == C_COMP_STOPS || detail == C_SHORT_CYCLE || detail == C_POWER_UNSTABLE || detail == C_COMP_TRIP || detail == C_SHELL_HOT || detail == C_COMP_SWITCH || detail == C_MOIST)) return detail;   // 운전을 식힘 뒤 끝냄. 더운 방·물통 안내에 가려지지 않음", "  if (detail == C_POWER_HOT) return C_POWER_HOT;   // 정전 뒤 뜨거운 빨래. 물통·필터 안내보다 먼저, 문을 열면 펌웨어가 지움", "  if (tank) return tank == 2 ? C_TANK_OUT : C_TANK;", "  if (door) return C_DOOR;",
 "  if (detail == C_DOOR_SENSOR || detail == C_DOOR_CHECK) return C_DOOR_CHECK;   // 대기 중에는 고객 안내, 3번 이어지면 error 1 과 함께 E29",
 "  if (lint == 2) return C_NO_FILTER;", "  if (detail == C_NTC_MIXUP || detail == C_NTC_WAIT || detail == C_WIND_COOL || detail == C_DELICATE_HOT) return detail;   // 이때도 송풍만 돌아 blow_only 가 켜짐. H09 (필터) 로 보이면 안 됨", "  if (blow_only) return C_BLOW_ONLY;", "  if (detail == C_COLD_ROOM) return C_COLD_ROOM;   // 시작 거부. 센서 고장이면 17 이 대신 나옴", "  if (detail == C_NTC_AMB || detail == C_MOIST || detail == C_LOCK_BLANK || detail == C_REPAIR_CHECK) return detail;   // 센서 고장은 더운 방 안내보다 먼저", "  if (error == 3 && (detail == 4 || detail == C_HEAT_CYCLING)) return C_HEAT_CYCLING;   // 응축 온도 제한 5번 (안쪽 번호 4), 기동 6번 초과. 방 온도로 가르지 않음 (법률 12-27)", "  if (detail == C_TANK_CHECK) return C_TANK_CHECK;   // 안내만, 건조는 계속. 시작을 막는 안내보다 뒤", "  if (hot) return hot;", "  if (error == 3) return C_TIMEOUT;", "  if (error) return 255;", "  if (detail) return 255;",
 "  if (lint == 1 || warn_filter) return C_FILTER;", "  if (warn_sponge) return C_COIL;", "  return 0;", "}"]
open(f"{H}/codes.h", "w", encoding="utf-8").write("\n".join(o) + "\n"); print("표 합격", len(R), "개, codes.h 만듦")
