"""문 재시작 방지 래치: 단일 고장 전수 확인 (논리 모델, 인증 12-26 요청). 실제 회로·EMC 시험을 대신하지 않음.
회로 (안전 저압 24 V 쪽): D 플립플롭 1개 (74HC74 급). D = 문 두 채널 직렬 (닫힘 1), CLK = 시작 버튼 누름 에지 (RC 지연·슈미트), /CLR = 문 두 채널 직렬 + 전원 켤 때 리셋.
IPM 15 V 허용 = 문 채널 A 직렬 문 채널 B 직렬 래치 출력 (옵토 LED 한 줄). MCU 는 래치 상태를 읽고 끌 수만 있음 (켤 수 없음)."""
import json
F = ["없음", "문 A 닫힘 고착", "문 B 닫힘 고착", "래치 출력 1 고착", "래치 출력 0 고착", "/CLR 끊김 (문 열어도 안 지워짐)", "버튼 눌림 고착", "버튼 끊김", "옵토·P-FET 단락 (15 V 안 꺼짐)", "RL78 폭주 (항상 회전 명령)", "RX26T 폭주 (명령 무시하고 회전)", "MCU 통신 멈춤 (마지막 회전 명령 유지)"]
def sim(f, latch=True):
    q = clk0 = 0; run = 0; last = 0; res = {}
    # (이름, 문 열림?, 버튼)
    seq = [("전원 켬·문 닫힘", 0, 0), ("문 열림", 1, 0), ("문 닫힘", 0, 0), ("누름", 0, 1), ("운전", 0, 0), ("운전 중 문 열림", 1, 0), ("다시 닫힘 (안 누름)", 0, 0), ("10분 뒤", 0, 0), ("새로 누름", 0, 1), ("다시 운전", 0, 0)]
    prev_b = 1; seen = 1; fault = 0
    for n, op, b in seq:
        A = 1 if f == F[1] else 1 - op; B = 1 if f == F[2] else 1 - op
        b = 1 if f == F[6] else 0 if f == F[7] else b
        D = A & B
        if not D and f != F[5]: q = 0
        if b and not clk0 and D: q = 1
        clk0 = b
        Q = 1 if f == F[3] else 0 if f == F[4] else q
        en = (A & B & Q) if latch else (A & B)
        if f == F[8]: en = 1
        # 펌웨어 (정상일 때): 한 채널이라도 열리면 정지, 닫힌 뒤 새 에지로만 운전
        if A != B: fault = 1
        if not (A & B): run = 0
        elif b and not prev_b and not fault: run = 1
        prev_b = b
        cmd = 1 if f == F[9] else run
        if f == F[11]: cmd = last = 1 if n == "운전" or last else run
        if f == F[10]: cmd = 1
        res[n] = int(bool(cmd and en))
    return res
out = []
for lt in (False, True):
    for f in F:
        r = sim(f, lt); bad = [k for k in ("전원 켬·문 닫힘", "문 닫힘", "운전 중 문 열림", "다시 닫힘 (안 누름)", "10분 뒤") if r[k]]
        out.append(dict(래치=lt, 고장=f, 위험=bad, 정상_운전=r["운전"]))
        print("래치 있음" if lt else "래치 없음", "|", f, "|", "위험: " + ", ".join(bad) if bad else "안전", "| 운전", r["운전"])
json.dump(out, open("door_latch.json", "w"), ensure_ascii=False, indent=1)
