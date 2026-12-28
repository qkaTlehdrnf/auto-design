"""12-26 인증·QA: 문·시작 버튼 안전 경로 시험 (IEC 60335-2-11 20.104 요약 기준). 플랜트 없이 펌웨어만 한 걸음씩.
조건: 문을 열었다 닫거나 물통으로 멈춘 뒤 시작을 새로 누르기 전에는 드럼·팬·압축기가 10분 동안 0, 붙은 버튼은 시작 아님,
정전 복귀 뒤 자동 운전 없음, 문 두 채널 불일치 2 s 면 고장·시작 불가, 지난 운전 뒤 문 열림을 못 봤으면 시작 거부.
실행: python3 hil_door.py -> hil_door.json (항목마다 pass)"""
import ctypes as C, json, os
from hil_hp import HpIn, HpOut, lib, STATES
D = os.path.dirname(os.path.abspath(__file__))
class Rig:
    def __init__(s):
        s.c = C.create_string_buffer(1024); s.t = 0; s.o = HpOut()
        s.i = dict(t_drum_in=30.0, t_cond=45.0, t_dis=60.0, t_hs=50.0, v_in=230.0, t_amb=23.0, t_drum_out=30.0, moist_pct=60.0,
                   door_closed=1, tank_full=0, hp_switch_ok=1, start_pressed=0, fan_rpm=2750.0, door2=1, filter_in=1)
        lib.hp_init(s.c, 0)
    def st(s): return STATES[s.c.raw[1]]
    def go(s, sec, **kw):
        s.i.update(kw); moved = 0
        for _ in range(int(sec / 2)):
            s.t += 2000; h = HpIn(t_ms=s.t, **s.i); lib.hp_step(s.c, C.byref(h), C.byref(s.o))
            if s.o.drum_dir or s.o.fan_pct or s.o.comp: moved = 1
        return moved
    def press(s):   # 사람 누름: 2 s 눌렀다 뗌
        s.go(2, start_pressed=1); s.go(2, start_pressed=0)
    def load_and_start(s):
        s.go(4, door_closed=0, door2=0); s.go(4, door_closed=1, door2=1); s.press()
R = []
def case(name, ok, **info): R.append(dict(name=name, pass_=bool(ok), **info)); print(("PASS " if ok else "FAIL ") + name, info)
if __name__ == "__main__":
    # 1 정상 시작
    r = Rig(); r.load_and_start(); case("빨래 넣고 시작 -> 운전", r.st() == "RUN", state=r.st())
    # 2 운전 중 문 열었다 닫음, 누르지 않음 -> 10분 정지
    r.go(60); r.go(10, door_closed=0, door2=0); mv = r.go(600, door_closed=1, door2=1)
    case("문 다시 닫은 뒤 10분, 누르지 않음 -> 움직임 0", mv == 0 and r.st() == "PAUSE_DOOR", state=r.st(), moved=mv)
    r.press(); case("닫은 뒤 새 누름 -> 재개", r.st() == "RUN", state=r.st())
    # 3 붙은 버튼: 누른 채 문을 열고 닫음
    r.go(10, start_pressed=1); r.go(10, door_closed=0, door2=0); mv = r.go(600, door_closed=1, door2=1)
    case("버튼 붙은 채 문 닫음 -> 움직임 0", mv == 0, state=r.st(), moved=mv)
    r.go(2, start_pressed=0); r.press(); case("버튼 풀린 뒤 새 누름 -> 재개", r.st() == "RUN", state=r.st())
    # 4 버튼을 누른 채 문을 닫음 (닫히기 전 누름은 무효)
    r.go(10, door_closed=0, door2=0); r.go(2, start_pressed=1); mv = r.go(300, door_closed=1, door2=1)
    case("누른 채 문 닫음 -> 시작 아님", mv == 0, moved=mv); r.go(2, start_pressed=0)
    # 5 물통 만수 -> 비움 (문 열고 닫음 없이 / 있이), 누르지 않음
    r = Rig(); r.load_and_start(); r.go(60); r.go(10, tank_full=1)
    mv = r.go(600, tank_full=0); case("물통 비움 (문 닫힘), 누르지 않음 -> 10분 움직임 0", mv == 0 and r.st() == "PAUSE_TANK", state=r.st(), moved=mv)
    r.press(); case("물통 비운 뒤 새 누름 -> 재개", r.st() == "RUN", state=r.st())
    r.go(10, tank_full=1); r.go(10, door_closed=0, door2=0); r.go(10, tank_full=0); mv = r.go(600, door_closed=1, door2=1)
    case("만수 -> 문 열고 비움 -> 닫음, 누르지 않음 -> 움직임 0", mv == 0, state=r.st(), moved=mv)
    # 6 정전 복귀
    r = Rig(); r.load_and_start(); r.go(120); lib.hp_init(r.c, 0); mv = r.go(600, start_pressed=0)
    case("운전 중 정전 뒤 복귀 -> 대기, 움직임 0", mv == 0 and r.st() == "IDLE", state=r.st(), moved=mv)
    r2 = Rig(); r2.i["start_pressed"] = 1; mv = r2.go(300); case("전원 켤 때 버튼이 눌려 있음 -> 시작 아님", mv == 0, moved=mv)
    # 7 문 열림을 못 본 다음 운전 (센서 단락 의심)
    r = Rig(); r.press(); case("전원 켠 뒤 문 열림 없이 시작 -> 거부", r.st() == "IDLE", state=r.st(), err_detail=r.o.err_detail)
    r.go(4, door_closed=0, door2=0); r.go(4, door_closed=1, door2=1); r.press(); case("문 열었다 닫은 뒤 시작 -> 운전", r.st() == "RUN", state=r.st())
    r.go(300, moist_pct=-2.0)   # 끝날 때까지는 길어서 FAULT 아닌 상태 그대로 둠: 다음 운전 확인은 hp_init 없이 IDLE 로 돌아가는 경로가 없어 생략
    # 8 두 채널 불일치
    r = Rig(); r.load_and_start(); r.go(30); r.go(6, door2=0)
    case("둘째 채널만 열림 -> 즉시 정지 (OR) 후 2 s 넘으면 고장", r.st() == "FAULT" and r.o.drum_dir == 0 and r.o.comp == 0, state=r.st(), err_detail=r.o.err_detail)
    mv = r.go(60, door2=1); r.press(); mv |= r.go(30); case("고장 뒤 누름 -> 움직임 0", mv == 0, state=r.st(), moved=mv)
    r = Rig(); r.go(4, door_closed=0, door2=0); r.go(4, door_closed=1, door2=0); r.press(); mv = r.go(30)
    case("둘째 채널 열림 붙음 -> 시작 불가", mv == 0, state=r.st(), err_detail=r.o.err_detail)
    r = Rig(); r.load_and_start(); r.go(30); mv = r.go(2, door_closed=0)   # 첫째 채널만 열림: 같은 걸음에서 드럼 0
    case("첫째 채널만 열림 -> 그 걸음에 드럼·압축기 0", r.o.drum_dir == 0 and r.o.comp == 0, state=r.st())
    # 9 (QA 12-26) 대기 중 불일치는 잠그지 않음
    r = Rig(); r.go(4, door_closed=0, door2=0); r.go(10, door_closed=1, door2=0)   # 문을 살짝 연 채 (한 채널만 닫힘)
    case("대기 중 한 채널만 닫힘 10 s -> 고장 아님, 문 안내 (H60·29)", r.st() == "IDLE" and r.o.err_detail == 29, state=r.st(), err_detail=r.o.err_detail)
    r.press(); case("그 상태 누름 -> 시작 거부", r.st() == "IDLE", state=r.st())
    r.go(4, door_closed=1, door2=1); r.press(); case("열었다 닫지 않고 채널만 맞음 -> 아직 거부", r.st() == "IDLE", state=r.st())
    r.go(4, door_closed=0, door2=0); r.go(4, door_closed=1, door2=1); r.press(); case("문 열었다 닫고 2 s 뒤 누름 -> 운전", r.st() == "RUN", state=r.st())
    from hil_rpm_seq import HpLog
    L = HpLog.in_dll(lib, "hp_log"); L.door_mis_n = 0
    r = Rig()
    for k in range(3):
        r.go(4, door_closed=0, door2=0); r.go(6, door_closed=1, door2=0); r.go(4, door_closed=0, door2=0); r.go(4, door_closed=1, door2=1)
    case("대기 중 불일치 3 회 -> 기록만, 잠금 없음 (QA 12-26)", r.st() == "IDLE" and L.door_mis_n == 3, state=r.st(), n=L.door_mis_n)
    r = Rig()
    for k in range(3):
        r.go(2, door_closed=0, door2=1); r.go(2, door_closed=1, door2=1); r.press()   # QA 12-26: 닫고 시작을 누른 때만 셈. 둘째 채널이 짧은 여닫음 3 번 동안 열림을 못 봄 (2 s 불일치 아래)
    case("같은 채널이 여닫음 3 번 열림 못 봄 -> E29", r.st() == "FAULT" and r.o.err_detail == 29, state=r.st(), err_detail=r.o.err_detail)
    L.door_mis_n = 0
    json.dump(R, open(os.path.join(D, "hil_door.json"), "w"), ensure_ascii=False, indent=1)
    print(sum(x["pass_"] for x in R), "/", len(R))
