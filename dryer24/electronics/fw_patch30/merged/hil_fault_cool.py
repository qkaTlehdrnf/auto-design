"""12-26 인증·QA: 화재가 아닌 고장은 압축기만 끄고 식힘 (송풍 60 %, 드럼) 뒤 정지, 화재·문·IPM·드럼 출구 센서는 바로 전부 끔.
26 bar 고압 스위치 수동 복귀: 운전 중 첫 열림에 잠금, 전원 재투입에도 유지, 스위치가 닫혀야 서비스 해제. 실행: python3 hil_fault_cool.py"""
import ctypes as C, json, os, math
from hil_door import Rig, case, R
from hil_hp import lib
from hil_rpm_seq import HpLog
D = os.path.dirname(os.path.abspath(__file__)); L = HpLog.in_dll(lib, "hp_log")
R.clear()
_init = Rig.__init__
def _i(self):
    _init(self); self.i["filter_in"] = 255   # 린트 리드 스위치 없음으로 (여러 번 시작해도 송풍만 단계로 안 감)
Rig.__init__ = _i
def cool_case(name, **bad):
    r = Rig(); r.load_and_start(); r.go(300)
    r.go(2, **bad); st1 = r.st(); fan1 = r.o.fan_pct; comp1 = r.o.comp
    mv = 0
    for _ in range(30):
        r.go(2); mv |= r.o.drum_dir != 0
    case(name + " -> 압축기 끔, 식힘 송풍·드럼", st1 == "COOL" and fan1 == 60 and comp1 == 0 and mv, state=st1, fan=fan1, drum_moved=mv, error=r.o.error, detail=r.o.err_detail)
    r.go(700); case(name + " -> 식힘 뒤 고장 정지", r.st() == "FAULT" and r.o.fan_pct == 0, state=r.st())
    return r
cool_case("응축 센서 고장", t_cond=float("nan"))
cool_case("토출 센서 고장", t_dis=float("nan"))
r = Rig(); r.load_and_start(); r.go(300); r.go(2, t_cond=float("nan")); r.go(10, door_closed=0, door2=0)
case("식힘 중 문 열림 -> 바로 정지", r.st() == "FAULT" and r.o.drum_dir == 0 and r.o.fan_pct == 0, state=r.st())
r = Rig(); r.load_and_start(); r.go(300); r.go(2, t_cond=float("nan")); r.go(20); r.go(2, t_drum_out=95.0)
case("식힘 중 드럼 출구 95 °C -> 화재 정지, 전부 끔, 부저", r.st() == "FAULT" and r.o.error == 4 and r.o.fan_pct == 0 and r.o.alarm_fire == 1, state=r.st(), alarm=r.o.alarm_fire)
L.fire_lock = 0
for nm, kw in (("화재 95 °C", dict(t_drum_out=95.0)), ("드럼 출구 센서 고장", dict(t_drum_out=float("nan"))), ("IPM 110 °C", dict(t_hs=110.0))):
    r = Rig(); r.load_and_start(); r.go(300); r.go(2, **kw)
    case(nm + " -> 바로 전부 끔", r.st() == "FAULT" and r.o.fan_pct == 0 and r.o.drum_dir == 0 and r.o.comp == 0, state=r.st())
    L.fire_lock = 0
# 고압 스위치 수동 복귀
L.hps_lock = 0; L.comp_hot = 0   # 같은 프로세스에서 Rig 를 새로 만들면 static 이 안 지워져 (실제 전원 투입과 다름) 정전 대기 기록만 지움
r = Rig(); r.load_and_start(); r.go(300); assert r.o.comp, "압축기가 안 돎"
hz0 = r.o.comp_hz; r.go(4, hp_switch_ok=0)   # 제어 주기 2 s: 두 번째 호출에서 확인
case("운전 중 고압 스위치 열림 -> 4 s 안 잠금 (E35), 식힘", r.o.error == 2 and r.o.err_detail == 35 and L.hps_lock == 1 and r.st() == "COOL", state=r.st(), lock=L.hps_lock, tc=round(L.hps_tc, 1), hz=round(L.hps_hz, 1))
r.go(800); r2 = Rig(); r2.go(10, hp_switch_ok=1)
case("전원 다시 넣음 -> 잠김 유지", r2.st() == "FAULT" and r2.o.err_detail == 35, state=r2.st())
ok_open = lib.hp_service_clear_hps(0)
case("스위치 열린 채 서비스 해제 -> 거절", ok_open == 0 and L.hps_lock == 1, lock=L.hps_lock)
ok = lib.hp_service_clear_hps(1); r3 = Rig(); mv = r3.go(60)
case("스위치 복귀 + 서비스 해제 -> 풀리지만 누르기 전에는 안 돎", ok == 1 and r3.st() == "IDLE" and mv == 0, state=r3.st(), moved=mv)
r = Rig(); r.go(4, door_closed=0, door2=0, hp_switch_ok=0); r.go(4, door_closed=1, door2=1); r.press()
case("처음부터 스위치 열림 -> 시작 거절 E36", r.st() == "FAULT" and r.o.err_detail == 36 and r.o.fan_pct == 0, state=r.st(), detail=r.o.err_detail)
# 더운 방 안내
r = Rig(); r.i["t_amb"] = 38.0; r.load_and_start(); r.go(30); case("시작부터 실내 38 °C -> H05 안내, 운전 계속", r.o.warn_hot == 5 and r.st() == "RUN", hot=r.o.warn_hot)
r = Rig(); r.load_and_start(); r.go(30); r.go(30, t_amb=41.0); case("운전 중 센서 41 °C (방 36 °C 이상) -> H06", r.o.warn_hot == 6 and r.st() == "RUN", hot=r.o.warn_hot, amb_max=L.amb_max)
json.dump(R, open(os.path.join(D, "hil_fault_cool.json"), "w"), ensure_ascii=False, indent=1)
print(sum(x["pass_"] for x in R), "/", len(R))
