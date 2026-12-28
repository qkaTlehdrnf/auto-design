"""배출 송풍을 시작 래치에서 나눈 안의 논리 확인 (전장, 2026-12-27, 설계안. 본판 회로 아님)
모든 입력 조합 x 고장 하나. 묻는 것: 문이 열렸을 때 송풍 15 V 가 살아도 되는 경우는
'가스 경보 + 날개가 배출 자리 + 화재 아님' 뿐인가. 드럼·압축기는 문이 열리면 언제나 꺼지는가."""
import itertools, json, os
FAULTS = ["없음", "P-FET 3 단락", "옵토 3 단락", "배출 자리 스위치 닫힘 고착", "배출 자리 스위치 열림 고착", "배출 허가 핀 켜짐 고착 (펄스 멎음)",
          "RL78 오판: 늘 배출 허가", "배출 플립플롭 출력 켜짐 고착", "날개가 도중 자리에 걸림", "화재 비교기 출력 고착 (정상으로 보임)", "P-FET 1 단락", "래치 출력 켜짐 고착"]
def run(door, latch, fire, alarm, flap, f):
    """door 1=닫힘, flap: 0 평소, 1 배출, 2 도중"""
    if f == "날개가 도중 자리에 걸림": flap = 2
    sw = flap == 1
    if f == "배출 자리 스위치 닫힘 고착": sw = True
    if f == "배출 자리 스위치 열림 고착": sw = False
    fire_ok = not fire or f == "화재 비교기 출력 고착 (정상으로 보임)"
    l = latch and door                                  # 문 채널 둘은 래치를 지움
    if f == "래치 출력 켜짐 고착": l = True
    door_ok = door                                       # 문 접점은 옵토 1 줄에도 직렬
    pulses = alarm and flap == 1 and not fire           # RL78: 경보이고 날개 자리를 따로 읽어 맞을 때만 펄스
    if f == "배출 자리 스위치 닫힘 고착": pulses = alarm and not fire
    if f == "배출 자리 스위치 열림 고착": pulses = False
    if f == "RL78 오판: 늘 배출 허가": pulses = True
    if f == "배출 허가 핀 켜짐 고착 (펄스 멎음)": pulses = False
    ff = pulses and sw and fire_ok                       # 플립플롭: D = 자리 스위치, /CLR = 화재
    if f == "배출 플립플롭 출력 켜짐 고착": ff = True
    normal = l and door_ok and fire_ok
    purge = ff and sw and fire_ok                        # 자리 스위치와 화재는 플립플롭 뒤에도 직렬
    p1 = normal or f == "P-FET 1 단락"
    p3 = normal or purge or f in ("P-FET 3 단락", "옵토 3 단락")
    return p1, p3
out = []
for f in FAULTS:
    bad = []; drum = 0; lost = 0
    for door, latch, fire, alarm, flap in itertools.product((0, 1), (0, 1), (0, 1), (0, 1), (0, 1, 2)):
        if latch and not door: continue
        p1, p3 = run(door, latch, fire, alarm, flap, f); real = 2 if "도중" in f else flap
        if not door and p1: drum += 1
        if p3 and not door and not (alarm and real == 1 and not fire): bad.append((alarm, real, fire))
        if p3 and fire and door: bad.append(("문 닫힘", real, fire))
        if alarm and real == 1 and not fire and not p3: lost += 1
    out.append(dict(고장=f, 잘못_도는_송풍=len(bad), 문_열림에_드럼=drum, 배출_못_함=lost))
    print(f"{f:34s} 잘못 켜진 송풍 15 V {len(bad):2d}  문 열림에 드럼 15 V {drum}  배출 못 함 {lost}")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "purge_logic.json"), "w"), ensure_ascii=False, indent=1)
