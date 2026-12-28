"""안전 차단 두 갈래 + 시작 버튼 래치 + 시작 전 자체 점검: 단일 고장 전수 확인 (논리 모델, 전장 12-26). 회로·EMC 시험을 대신하지 않음.
공통 줄 (문 A, 문 B, 래치, 화재) -> P-FET 1 -> 송풍·드럼 IPM 15 V. 압축기 IPM 15 V = P-FET 1 뒤에 P-FET 2 직렬. P-FET 2 = 고압 스위치 줄 (직렬로 MCU 가 끊어 보는 트랜지스터).
자체 점검: 15 V 두 곳을 읽음. (1) 문 열림: 둘 다 0. (2) 닫고 누르기 전: 둘 다 0. (3) 누른 뒤: 송풍 15 V = 1, MCU 가 고압 줄을 끊으면 압축기 15 V = 0, 다시 이으면 1. 어긋나면 운전 거부."""
import json
F = ["없음", "문 A 닫힘 고착", "문 B 닫힘 고착", "래치 출력 1 고착", "래치 출력 0 고착", "/CLR 끊김", "버튼 눌림 고착", "버튼 끊김", "시작 선 노이즈·정전기로 래치 켜짐 (누름 없음)", "래치 전원 꺼짐 (출력은 풀다운으로 0)",
     "P-FET 1·옵토 1 단락", "P-FET 2·옵토 2 단락", "고압 스위치 닫힘 고착", "고압 스위치 선 끊김", "화재 비교기 안 켜짐", "RL78 폭주 (항상 회전 명령)", "RX26T 폭주 (명령 무시)", "MCU 통신 멈춤 (마지막 명령 유지)"]
SEQ = [("전원 켬·문 닫힘", 0, 0, 0, 0), ("문 열림", 1, 0, 0, 0), ("닫힘, 안 누름", 0, 0, 0, 0), ("누름", 0, 1, 0, 0), ("운전", 0, 0, 0, 0), ("고압 열림", 0, 0, 1, 0), ("고압 뒤 식힘", 0, 0, 1, 0), ("운전 중 문 열림", 1, 0, 1, 0), ("다시 닫힘, 안 누름", 0, 0, 1, 0)]
SEQ_FIRE = SEQ[:5] + [("화재", 0, 0, 0, 1)]
def sim(f, seq):
    q = pb = 0; seen = [0, 0]; run = 0; bad = 0; sensed = []; res = {}; prev = 1; hold = 0
    for n, op, b, hp, fire in seq:
        A = 1 if f == F[1] else 1-op; B = 1 if f == F[2] else 1-op; b = 1 if f == F[6] else 0 if f == F[7] else b
        D = A & B
        if not D and f != F[5]: q = 0
        if D and ((b and not pb) or (f == F[8] and n in ("닫힘, 안 누름", "다시 닫힘, 안 누름"))): q = 1
        pb = b; Q = 1 if f == F[3] else 0 if f in (F[4], F[9]) else q
        fr = 0 if (fire and f != F[14]) else 1
        v1 = 1 if f == F[10] else D & Q & fr
        hs = 1 if f == F[12] else 0 if (hp or f == F[13]) else 1
        v2 = v1 & (1 if f == F[11] else hs)
        # 자체 점검과 펌웨어 (MCU 폭주가 아니면)
        if op: seen[0] |= 1-A; seen[1] |= 1-B
        if not (A & B) or (not b and not run and n != "운전"):
            if v1 or v2: bad = 1
        ok = all(seen)
        start = b and not prev and D and ok and not bad
        if start:
            if not v1 or (1 if f == F[11] else 0) or not v2: bad = 1; start = 0
        prev = b
        if A != B and run: bad = 1
        if not D or fire: run = 0
        if start: run = 1
        comp = run and not (hp and f != F[12]); fan = run
        if f in (F[15], F[16]): comp = fan = 1
        if f == F[17]: hold |= n == "운전"; comp = fan = (1 if hold else run)
        res[n] = (int(bool(fan and v1)), int(bool(comp and v2)))
    return res, bad
out = []; unsafe = 0
for f in F:
    r, bad = sim(f, SEQ); rf, _ = sim(f, SEQ_FIRE)
    w = [k for k in ("전원 켬·문 닫힘", "문 열림", "닫힘, 안 누름", "운전 중 문 열림", "다시 닫힘, 안 누름") if any(r[k])]
    if r["고압 열림"][1] and f != F[12]: w.append("고압 열림에도 압축기")
    if any(rf["화재"]): w.append("화재에도 운전")
    cool = r["고압 뒤 식힘"][0]
    unsafe += bool(w)
    out.append(dict(고장=f, 위험=w, 자체_점검이_찾음=bool(bad), 정상_운전=r["운전"], 고압_뒤_식힘_송풍=cool))
    print(f, "|", "위험 " + str(w) if w else "안전", "| 점검", "찾음" if bad else "-", "| 운전(송풍,압축기)", r["운전"], "| 식힘", cool)
json.dump(out, open("safety_logic.json", "w"), ensure_ascii=False, indent=1); print("위험", unsafe)
