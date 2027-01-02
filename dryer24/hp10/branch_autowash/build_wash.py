# 가지: 증발기 자동 세척 (호주·유럽·영국 제품만, 01-01 18:1x UTC 설계 첫 그림). 본 조립체 (out/parts) 는 그대로 읽기만.
# 물: 응축수 펌프 출구 호스 (hose_pump_out, x60 구간) 에 3방 밸브 -> 세척 호스 -> 증발기 앞면 위 노즐 막대 (공기 길 안에는 노즐·관만, 인증 12-27)
import cadquery as cq, os, json, sys
sys.path.insert(0, '/mnt/project-files/dryer24/hp10')
from core import pipe
D = '/mnt/project-files/dryer24/hp10/out/parts/'
O = '/mnt/project-files/dryer24/hp10/branch_autowash/parts/'
V = cq.Vector
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def xtube(od, idd, x0, x1, y, z):
    s = cq.Solid.makeCylinder(od / 2, x1 - x0, V(x0, y, z), V(1, 0, 0))
    return s.cut(cq.Solid.makeCylinder(idd / 2, x1 - x0, V(x0, y, z), V(1, 0, 0))) if idd > 0 else s
NY, NZ = 142.5, 242.0
VY = 372.0
HX = 141.0
NEW = {}
# 2판 (01-01 20:0x UTC): 인증 272·272-1·274-3, 서비스 motor_swap_0101 ③, 생산기술 autowash2 ①~⑤ + 2_cert_conditions (D 꼴 그로밋 안 구멍, 막대 걸림 턱)
def dprof(r, flat, x0, x1):
    c = cq.Solid.makeCylinder(r, x1 - x0, V(x0, NY, NZ), V(1, 0, 0))
    return c.cut(box(x0 - 1, x1 + 1, NY - r - 1, NY + r + 1, NZ + flat, NZ + r + 1))
# 밸브: 전원 없으면 스프링으로 배수 쪽에 돌아옴 + 배수 자리 홀 신호 (인증 272-1). 받침에 딸깍 (생산기술 ④). 모듈 벽 (x70) 과 2 띄움
# 법률 82 ②: 밸브·받침은 모듈 벽에 기대거나 걸지 않음 (EP4039875B1) -> 바닥판에 선 받침, 모듈과 잇는 것은 호스뿐. 밸브 x46~66 (모듈 벽 x70 과 4 띄움)
NEW['wash_valve'] = (box(46.0, 66.0, VY - 14.0, VY + 14.0, 128.0, 152.0), 'PA66 GF 몸통 + 몰드 코일 24 V (코일 쪽 다이오드), 스프링 복귀 (전원 없음 = 배수), 배수 자리 홀 신호, 노즐 쪽 출구 하나',
    'COTS 3방 전환 밸브 (코일 + 스프링만; 모터로 도는 판·구역 나눔 금지, 법률 82 ③): 평소·전원 끊김 = 배수, 세척 때만 노즐. 호스 x60 구간에 끼움 (물림 턱 + 클립, 30 kPa 1분). 전장: 홀 신호로 배수 자리를 본 뒤 펌프')
_hd = box(44.0, 68.0, VY - 16.0, VY + 16.0, 124.0, 128.0).fuse(box(44.0, 46.0, VY - 16.0, VY + 16.0, 128.0, 134.0)).fuse(box(66.0, 68.0, VY - 16.0, VY + 16.0, 128.0, 134.0))
for _y0 in (VY - 16.0, VY + 12.0):
    _hd = _hd.fuse(box(48.0, 62.0, _y0, _y0 + 4.0, 21.2, 124.0)).fuse(box(46.0, 64.0, _y0 - 2.0, _y0 + 6.0, 21.2, 23.2))
    # 딸깍 발 (3판): 바닥판 반 뚫은 자리 Ø7 를 떼어 낸 구멍으로 두 갈래 발 Ø6.6 + 밑 걸림 Ø8 (판 밑 z20 아래)
    _fy = _y0 + 2.0
    _hd = _hd.fuse(cq.Solid.makeCylinder(3.3, 3.6, V(55.0, _fy, 17.8), V(0, 0, 1)).fuse(cq.Solid.makeCone(4.0, 3.3, 1.8, V(55.0, _fy, 16.0), V(0, 0, 1))).cut(box(54.4, 55.6, _fy - 5, _fy + 5, 15.0, 20.5)))
NEW['wash_valve_holder'] = (_hd.cut(cq.Solid.makeCylinder(3.6, 4.0, V(65.0, VY, 140.0), V(1, 0, 0))), 'PP GF20 딸깍 받침 (바닥판에 선 두 다리)',
    '밸브 받침 (생산기술 ④ + 법률 82 ②): 바닥판 구멍 둘에 딸깍 발 (세척 제품만 바닥판 구멍 있어도 공통 판에 미리 뚫고 마개 없이 둠 = 생산기술 판정), 위는 밸브를 눌러 끼우는 좌우 턱. 모듈 벽과 2 이상 떨어짐, 넘침 호스 (y366~374 z96~104) 는 두 다리 사이로')
# 호스: 밸브 오른쪽 출구 -> x141 (모듈 벽 옆, 전기함 뚜껑 위를 안 지남) -> 낮은 점 y330 -> 위·앞으로 -> 막대 왼 끝 꺾임 물림 턱 (y152~158) 에 -y 로 끼움
NEW['wash_hose'] = (pipe([(66.0, VY, 140.0), (HX, VY, 140.0), (HX, 330.0, 136.0), (HX, 300.0, 200.0), (HX, 175.0, NZ), (HX, 158.0, NZ)], 6.0, 4.0),
    'EPDM 호스 Ø6/4', '밸브 오른쪽 출구 -> x141 (전기함 뚜껑 x133.5 밖, 인증 272 ②) -> 낮은 점 y330 z136 -> 위·앞 -> 막대 꺾임 물림 턱에 -y 로 + 스프링 클립 (30 kPa 1분)')
# 노즐 막대: 왼 끝 꺾임 (x141, y142.5 -> 158, 물림 턱) 이 그로밋 밖에서 멈춤 턱 역할, 그로밋 안 구간 x144~154 D 꼴 (윗면 평평, 돌아가지 않아 37° 유지, 생산기술 ③), 벽 안쪽 걸림 턱 Ø7.5 x154.5~156 (빠짐 막기)
bar = dprof(3.0, 2.2, 144.0, 154.0).fuse(cq.Solid.makeCylinder(3.0, 424.0 - 154.0, V(154.0, NY, NZ), V(1, 0, 0)))
bar = bar.fuse(cq.Solid.makeSphere(3.0, V(424.0, NY, NZ))).fuse(cq.Solid.makeCylinder(3.0, 3.0, V(HX, NY, NZ), V(1, 0, 0))).fuse(cq.Solid.makeSphere(3.0, V(HX, NY, NZ)))
bar = bar.fuse(cq.Solid.makeCylinder(3.0, 158.0 - NY, V(HX, NY, NZ), V(0, 1, 0))).fuse(cq.Solid.makeCylinder(3.6, 1.5, V(HX, 155.0, NZ), V(0, 1, 0)))
bar = bar.fuse(cq.Solid.makeCylinder(3.75, 1.5, V(155.0, NY, NZ), V(1, 0, 0)).cut(box(150, 160, NY - 5, NY + 5, NZ + 2.2, NZ + 5)))
bar = bar.cut(cq.Solid.makeCylinder(2.0, 424.0 - HX, V(HX, NY, NZ), V(1, 0, 0))).cut(cq.Solid.makeCylinder(2.0, 158.5 - NY, V(HX, NY, NZ), V(0, 1, 0)))
# 4판 (01-02 성능·법률 89-5): 구멍 12개를 핀 폭 (x200~377.8) 안 x206~371, 15 mm 간격 (22.5 간격은 넷이 핀 밖). 예비 Ø0.9 x24 간격 7 (x206.5~367.5) 는 물감 시험에서 폭 80 % 아래일 때만
for k in range(12):
    x = 206.0 + k * 15.0
    bar = bar.cut(cq.Solid.makeCylinder(0.6, 6.0, V(x, NY, NZ), V(0, 0.6, -0.8)))
NEW['wash_nozzle_bar'] = (bar, 'PP 막대 Ø6/4 (V-0 급 PP), 구멍 Ø1.2 x12 (15 간격 x206~371, 아래 뒤로 37°)', '노즐 막대 3판 제법 (생산기술): 압출 PP 관 Ø6/4 + 사출 꺾임 끝 (물림 턱·D 꼴·걸림 턱) 을 초음파 용착 (+0.15 $), 구멍은 레이저. 2판 모양: 왼 끝 꺾임 + 물림 턱, 그로밋 안 D 꼴 (돌지 않음), 벽 안 걸림 턱. 라인: 왼 옆판 달기 전 그로밋 가운데 마개를 빼고 왼쪽에서 밀어 넣음 (증발기 관과 7.6 mm 옆: 안내 지그 자리 = 그로밋 왼쪽 x120~141 빈 곳). 서비스: 왼 옆판을 떼고 그로밋으로 왼쪽으로 뺌')
# 그로밋: 모든 나라 공통, 모듈 공급사가 끼워 헬륨·기밀 시험 (인증 274-3). 벽 위가 트인 U 홈에 얹혀 윗면 = 벽 윗면 (z245) 이라 모듈 고무를 안 자름 (인증 272 ①)
WX0, WX1 = 150.0, 153.0
_gr = cq.Solid.makeCylinder(5.0, WX1 - WX0, V(WX0, NY, NZ), V(1, 0, 0)).fuse(box(WX0, WX1, NY - 5.0, NY + 5.0, NZ, 245.0))
_gr = _gr.fuse(cq.Solid.makeCylinder(6.5, 1.0, V(WX0 - 1.0, NY, NZ), V(1, 0, 0))).fuse(cq.Solid.makeCylinder(6.5, 1.0, V(WX1, NY, NZ), V(1, 0, 0)))
_gr = _gr.cut(box(140, 160, NY - 10, NY + 10, 245.0, 252)).cut(box(WX1 - 0.01, 160, 147.3, 152, 230, 252))
NEW['wash_grommet'] = (_gr.cut(dprof(3.0, 2.2, 140.0, 160.0)), 'EPDM 그로밋 (D 꼴 안 구멍, 양쪽 입술)', '모듈 왼 벽 U 홈 (모든 나라 같은 그로밋, 공급사가 끼움). 세척 없는 제품은 가운데 마개 wash_grommet_plug 를 꽂은 채 출하')
NEW['wash_grommet_plug'] = (dprof(3.0, 2.2, 149.5, 153.5), 'EPDM 가운데 마개 (D 꼴, 그로밋과 얇은 살로 이어 성형 -> 뜯어냄)', '세척 없는 제품: 그대로. 세척 제품: 라인에서 빼고 막대를 넣음 (벽 실을 안 건드림)')
# 3판 (20:5x 생산기술 3_second_drawing): 앞 다리를 z238.6 까지 + 안쪽 턱 0.5 (막대 밑을 받침; 턱 없으면 274 외팔이 물 차면 약 2.8 처져 카세트에 닿음), 막대는 왼쪽에서 꿰어 넣음
# 윗하우징 앞 입술 (y146~148) 밑에 아래로 열린 ㄷ 고리 둘 (가운데 클립 없앰, 생산기술 ②): x255·x345
_hk = None
for _x in (255.0, 345.0):
    h = box(_x - 3.0, _x + 3.0, NY - 4.2, 148.0, NZ + 3.0, 247.5).fuse(box(_x - 3.0, _x + 3.0, NY - 4.2, NY - 3.0, 238.6, NZ + 3.0))
    _hk = h if _hk is None else _hk.fuse(h)
_hk = _hk.cut(cq.Solid.makeCylinder(3.0, 424.0, V(140.0, NY, NZ), V(1, 0, 0)))
UP = cq.importers.importStep(D + 'hp_module_upper.step').val()
UPm = UP   # 01-02 ㄷ 고리·입술은 본 조립체 (d2front 52절, 모든 나라 공통) 에 들어감
ML = cq.importers.importStep(D + 'hp_module_lower.step').val()   # 01-02 U 홈은 본 조립체에 (d2front 52절)
_ML_OLD = (cq.Solid.makeCylinder(5.0, 6.0, V(148.0, NY, NZ), V(1, 0, 0))).cut(box(148.0, 154.0, NY - 5.0, NY + 5.0, NZ, 250.0))
HP = cq.importers.importStep(D + 'hose_pump_out.step').val().cut(box(46.0, 66.0, VY - 14.0, VY + 14.0, 128.0, 152.0))
# 필터 스펀지 위 모서리 1 따기 (생산기술 ⑤)
SP = cq.importers.importStep(D + 'plinth_sponge.step').val()
# 필터 2 카세트 위 뒤 모서리 턱 2 x 3 (서비스 ③ 틈 0.8 -> 2 이상; 디자인·생산기술 부품, 모든 나라 공통 금형)
FC = cq.importers.importStep(D + 'plinth_filter_cassette.step').val()
BP = cq.importers.importStep(D + 'base_pan.step').val()
BPc = BP
for _y0 in (VY - 16.0, VY + 12.0):
    BPc = BPc.cut(cq.Solid.makeCylinder(3.5, 10.0, V(55.0, _y0 + 2.0, 15.0), V(0, 0, 1)))
# 21:2x 생산기술: ㄷ 고리 턱 0.5 로는 막대가 빠져 내려옴 -> 턱 지우고 살창 윗면에 평평한 받침 턱 둘 (x251~259·341~349, y140~146, 윗면 z238.9; 공통 부품)
EG = cq.importers.importStep(D + 'evap_guard.step').val()

MODS = {'evap_guard': EG, 'base_pan': BPc, 'hp_module_lower': ML, 'hose_pump_out': HP, 'hp_module_upper': UPm, 'plinth_sponge': SP, 'plinth_filter_cassette': FC}
PLUG_ONLY = ['wash_grommet_plug']

if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    for f in os.listdir(O): os.remove(O + f)
    meta = {}
    for k, (s, m, note) in NEW.items():
        cq.exporters.export(cq.Workplane().add(s), O + k + '.step')
        meta[k] = dict(material=m, note=note, volume_cm3=round(s.Volume() / 1000, 2), solids=len(s.Solids()))
    for k, sh in MODS.items():
        cq.exporters.export(cq.Workplane().add(sh), O + k + '.step')
        meta[k] = dict(material='본 조립체 + 세척 자리', note='2판: hp_module_lower 왼 벽 위가 트인 U 홈 (모든 나라 공통, 그로밋 공통); hp_module_upper 입술 밑 ㄷ 고리 둘 (공통 금형); plinth_sponge 위 모서리 1 따기 (공통); hose_pump_out 밸브 자리 (세척 제품만)', volume_cm3=0, solids=len(sh.Solids()))
    meta['_removed'] = []
    meta['_variant_only'] = PLUG_ONLY
    json.dump(meta, open(O + '../parts_branch.json', 'w'), ensure_ascii=False, indent=1)
    print({k: v['solids'] for k, v in meta.items() if not k.startswith('_')})
