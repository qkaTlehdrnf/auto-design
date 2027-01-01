// 자동 생성: service/codes/gen_codes.py <- codes.csv. 손으로 고치지 말 것
#pragma once
#include <stdint.h>
enum { C_OK = 0,
  C_FILTER = 1,   // H01 보풀 필터 막힘 (운전 끝 식힘 송풍의 회전수가 공장 기준보다 8 % 넘게 높은 것이 3번 이어짐). 또는 운전 10분부터 10분 평균이 공장 기준보다 15 % 넘게 높거나 최고 회전수에 60초 붙음 (이르면 운전 20분, 멈추지 않음, fw_patch25)
  C_TANK = 2,   // H02 물통이 가득 참, 또는 물이 물통에 안 들어감 (바닥 물받이가 펌프 60초 뒤에도 높거나 30분 안에 세 번 높아짐, fw_patch27). 막힘일 때는 물통을 뺐다 끼우고 시작을 눌러야 이어지고, 같은 운전에서 또 그러면 E21. 물통이 빠진 것은 H69 (아날로그 홀로 가름, 12-27). 센서 값이 범위 밖 (선 끊김) 이면 H02 로 멈춤 (QA 확정 12-27)
  C_DOOR = 3,   // H03 문이 열려 있음 (살짝 열린 것 포함: 걸쇠 열림·홀 닫힘은 일시정지, 잠기지 않음)
  C_COIL = 4,   // H04 바닥 스펀지나 열교환기에 보풀이 쌓임. 또는 H01 이나 H09 경고 뒤에도 회전수가 높은 운전이 3번 이어짐 (횟수 잠정. 필터를 뺀 기록은 쓰지 않음). 송풍 회전수로만 켬: 기동 횟수, 과열 횟수, 방 온도로 켜지 않음 (법률 12-27, V-Zug EP2333149)
  C_HOT_ROOM = 5,   // H05 시작할 때부터 실내 35 °C 초과. 방 온도만으로 켬. 토출 과열로 멈췄을 때 방이 35 °C 를 넘으면 E34 대신 이 번호 (E34 는 기록에만, 법률 12-27 확인). 화면 글은 계속 돌 때와 멈춘 때 모두 맞게 적음. 가열이 자꾸 꺼져 끝나면 방 온도와 상관없이 H67. 앱 문구는 덜 마른 채 끝났을 때만 (인증 35절)
  C_VENT = 6,   // H06 운전 중 실내가 35 °C 를 넘음 (환기 부족). 방 온도만으로 켬. 가열이 자꾸 꺼져 끝나면 방 온도와 상관없이 H67. 앱 문구는 덜 마른 채 끝났을 때만 (인증 35절)
  C_TIMEOUT = 7,   // H07 최대 운전 시간 (420분, 고지대 460분, fw_patch25) 까지 다 마르지 않음 (문·물통 정지 제외, 시간 건조 제외, 시간 건조는 240분까지)
  C_NO_FILTER = 8,   // H08 보풀 필터가 없음
  C_BLOW_ONLY = 9,   // H09 막힘이 심함 (식힘 송풍 끝 1분의 회전수가 공장 기준보다 15 % 넘게 높고, 다음 시작 처음 60초에 다시 재어도 높음). 가열하지 않고 송풍만. 시작 때 재어 풀림 문턱 아래면 바로 가열. 시작 문턱은 시험으로 정함
  C_DOOR_CHECK = 60,   // H60 문이 닫혔는지 확인하지 못함 (홀 센서가 닫힘에 붙어 열림을 못 본 때 포함)
  C_COLD_ROOM = 61,   // H61 시작할 때 온도 센서 하나라도 5 °C 미만이거나, 추위 뒤 펌프 확인에서 물을 못 옮기거나, 첫 30분 안에 바닥 물받이 수위가 높음 (펌프가 아직 얼어 있음). 센서는 정상
  C_NTC_AIR_IN = 10,   // E10 드럼 입구 공기 온도 센서 고장
  C_NTC_AIR_OUT = 11,   // E11 드럼 출구 공기 온도 센서 고장
  C_NTC_FIRE = 12,   // E12 화재 감지 온도 센서 고장
  C_NTC_EVAP_IN = 13,   // E13 증발기 입구 관 온도 센서 고장
  C_NTC_SUCTION = 14,   // E14 흡입관 온도 센서 고장
  C_NTC_COND = 15,   // E15 응축 관 온도 센서 고장
  C_NTC_DISCHARGE = 16,   // E16 토출관 온도 센서 고장
  C_NTC_AMB = 17,   // E17 실내 온도 센서 고장
  C_NTC_IPM = 18,   // E18 구동 소자 온도 센서 고장. 대기 중 값이 없으면 시작을 거부 (방이 5 °C 미만이면 H61 이 먼저)
  C_MOIST = 19,   // E19 수분 전극의 선이나 커넥터 끊김. 시작할 때와 운전 중 10분마다 확인 (QA 12-27 KST). 자동 코스는 시작을 거부하고 운전 중이면 식힘 뒤 끝냄. 시간 건조만 허용하고 한 번에 최대 150분, 섬세 코스 60분 (QA 잠정). 시간 건조 중 끊기면 멈추지 않고 표시만. 오염은 여기에 넣지 않음
  C_PUMP_OPEN = 20,   // E20 배수 펌프 단선
  C_PUMP_JAM = 21,   // E21 배수 펌프가 물을 못 옮김. 바닥 물받이 수위가 5초 넘게 높아 압축기를 끄고, 펌프를 60초 더 돌려도 높거나 30분 안에 세 번 높아지면 먼저 H02 로 멈추고, 물통을 다시 끼운 뒤 같은 운전에서 또 그러면 E21 (fw_patch27. 대기 중이면 펌프를 한 번 돌린 뒤에도 높음). 추위로 막힌 뒤 첫 30분이면 H61, H61 로 두 번 이어 멈추면 E21
  C_BELT = 22,   // E22 드럼 벨트가 끊어졌거나 미끄러짐. 모터 축은 도는데 3초 동안 드럼 신호가 없거나, 41판부터 20초 평균 회전이 지령의 85 % 아래로 같은 방향에서 두 번 이어짐 (44~53 % 는 E47, 인증 227·228절. 85 % 는 시제품에서 확정). 드럼이 서고 송풍으로 식힘
  C_DRUM_JAM = 23,   // E23 드럼이 걸림 (운전 중이면 드럼 회전이 3초 넘게 안 보이고 모터가 걸림)
  C_DRUM_MOTOR = 24,   // E24 드럼 모터가 돌지 않음
  C_BLOWER = 25,   // E25 송풍기가 돌지 않음 (운전 중이면 식힐 바람이 없어 모두 바로 끔). 권선 온도 140 °C 초과로 끊긴 것도 포함
  C_IPM_FAN = 26,   // E26 방열판 팬이 돌지 않음 (운전 중 회전 신호 없음 또는 400 rpm 미만, 팬 품번 뒤 다시 정함, 전장 36판). 다른 번호가 없을 때만 보이고, 다시 돌면 지워짐. 방열판이 105 °C 를 넘으면 E42 로 멈춤
  C_AUX_FAN = 27,   // E27 보조 팬이 돌지 않음 (켜라고 했는데 회전 신호 없음, 또는 자가 점검 때 전류 40 mA 미만). 섬세가 덜 마른 채 끝났고 팬이 멈춰 있었으면 H05·H06 대신 이 번호 (전장 40판 예정, 12-31). 방이 더운 것을 까닭으로 말하지 않음
  C_FLOAT = 28,   // E28 물 높이 플로트 걸림
  C_DOOR_SENSOR = 29,   // E29 운전 중 "걸쇠 닫힘·홀 열림" 이 2초 넘음, 또는 한 채널이 여닫음 3번 동안 열림을 못 봄 (첫 번째는 H60). 걸쇠 열림·홀 닫힘은 문이 살짝 열린 것이라 H03
  C_COMP_NOSTART = 30,   // E30 압축기가 돌지 않음
  C_REFC = 31,   // E31 냉매 회로 불합격 (누설이나 막힘). E32 (막힘 의심) 를 먼저 판정하고, E32 가 아닌데 냉매 회로 값이 문턱을 넘으면 이 번호 (전장 40판). 누설로 보고 다룸. 뜨는 길은 셋이고 기록도 나눔: (1) 기사 점검 = T20 마개 안 서비스 버튼을 함께 쓴 자가 점검 (버튼 조합만으로는 안 돎). {저압 스위치가 펌웨어와 CAD 에 들어간 뒤: (2) 켜기 전 = 저압 스위치가 10초 이어서 열림. (3) 운전 중 = 켠 뒤 60초를 지나 30초 이어서 열림, 첫 번째에 바로 (인증 186절, 41판. 다시 켜 보지 않음). 스위치가 다시 닫혀도, 전원을 뽑았다 꽂아도 E31 이 남음. (2)(3) 은 고객 혼자 있는 집에서 뜸. 선 끊김·합선은 따로 번호이고, 못 가르거나 전에 열림 기록이 있으면 E31.} 뜨면 압축기 즉시 정지, 드럼과 주 송풍기 정지, 보조 팬은 최대로 계속 (QA 12-27 KST). 전원을 다시 넣어도 이어짐을 전장이 확인할 것
  C_CAPILLARY = 32,   // E32 냉매 관 막힘 의심
  C_DIS_OVERHEAT = 34,   // E34 토출관 과열이 여러 번 일어남. 두 번 이어지거나 E49 (몸통 과열) 와 이어지면 (H05·H06 이 켜진 운전은 빼고) 다음 시작을 막음 (펌웨어 40판): 시작을 누르면 돌지 않고 E34 가 5초 나오고, 가만히 있을 때는 안 보임. 예약·원격도 거절, 전원을 뽑아도 남음. 다 마르고 끝난 운전이 사이에 있으면 0, 문을 열어 그만둔 운전은 0 으로 안 돌림
  C_HP_OPEN = 35,   // E35 운전 중 고압 스위치가 작동해 열림 (수동 복귀 필요)
  C_HP_WIRING = 36,   // E36 압축기가 돈 기록 없이 처음부터 고압 스위치가 열려 있음 (스위치·배선)
  C_COMP_STOPS = 37,   // E37 압축기가 이유를 모르게 (과전류, 탈조, 구동 칩 재시작) 한 운전에 5번 멈춤. 회전 잃음, 느린 과부하, 기동 실패, 순간 과전류는 2번째 멈추면 바로 (다시 시도는 한 번뿐, QA 확정) (QA 잠정, 12-27 KST). 가열을 끝내고 식힘 송풍 뒤 끝냄. 1~2번째 운전은 잠그지 않음. 3번 운전 연속이면 (E39·E49 도 함께 셈) 가열만 잠금: 전원을 껐다 켜도 안 풀리고, 시작하면 압축기 없이 식힘·송풍만 돌며 E37 을 계속 보임. 서비스 모드에서만 풂 (서버·키 없음). 전원 끊김으로 설명되는 멈춤은 H38
  C_POWER_UNSTABLE = 38,   // H38 짧은 전원 끊김이나 전압 저하로 압축기가 한 운전에 10번 넘게 멈춤 (QA 잠정). 가열을 끝내고 식힘 송풍 뒤 끝냄. 고장으로 세지 않음
  C_COMP_TRIP = 39,   // E39 하드웨어 과전류 차단이 압축기 전원을 끊고 붙듦 (QA 12-27 KST). 다시 시도하지 않고 가열을 끝내 식힘 뒤 멈춤. 본체 시작 버튼을 누를 때만 풀리고 예약·원격·자가 점검으로는 안 풀림. E39 로 끝난 운전이 2번 연속이거나, E37·E49 와 섞여 3번 연속이면 E37 과 같은 가열 잠금 (사이에 정상 운전이 있으면 다시 셈). 몸통 밖 보호기는 없음. 번호는 서비스가 정함, 펌웨어 대기
  C_LINE = 40,   // E40 전원 전압이 범위를 벗어남 (90~264 V)
  C_IPM = 41,   // E41 구동 소자 고장
  C_IPM_HOT = 42,   // E42 구동 소자 과열 (105 °C 초과)
  C_REED = 43,   // E43 필터 감지 스위치 고장
  C_SAFE_CIRCUIT = 44,   // E44 시작 전 안전 차단 회로 점검이 어긋나거나 확인하지 못함 (문 두 채널은 서로 같음). 온도 퓨즈 끊김·미리 쓴 화재 표시·화재 비교기 기록이 하나라도 있으면 E44 가 아니라 E50 (QA 12-27)
  C_FIRE_TEST = 45,   // E45 화재 비교기 자가 시험 실패 (화재 온도 센서 값은 정상)
  C_SAFE_LOST = 46,   // E46 전기가 들어와 있는데 운전 중 안전 차단 전원 15 V 를 잃거나 두 MCU 통신이 끊김 (0.3초 넘는 정전은 고장이 아니라 대기로 감: app_events.csv, QA 12-27 KST. 화재 조건은 E50)
  C_DRUM_HALL = 47,   // E47 드럼 회전 신호가 절반 안팎 (지령의 44~53 %, 41판) 으로 읽힘: 드럼 자석 하나가 떨어졌거나, 드물게 벨트가 절반쯤 미끄러짐. 기판은 둘을 못 가름. 멈추지 않고 운전을 끝까지 한 뒤 알림 (인증 227·228절). 지움: 신호가 정상인 채 합쳐 30분 이상 돌고 끝난 운전 한 번, 또는 기사 (횟수 기록은 남음. 인증 229절). 저절로 지워져도 앱은 "해결됨" 이나 "정상" 이라고 하지 않음 (법률 63절). 덜 마른 끝 (H05·H06·H07·H67) 이면 이 번호만 보이고 H07 은 H57 의 세 번 세기에만 넣음. 자가 점검에서는 모터와 벨트가 정상인데 홀 신호가 없을 때도 이 번호
  C_PRESSURE = 48,   // E48 대기압 센서 고장 (응답 없음, 60~108 kPa 밖, 또는 값이 굳음). 풍량은 마지막 정상값으로 계속
  C_SHELL_HOT = 49,   // E49 압축기 몸통 온도가 하드웨어 차단 문턱 115 ±3 °C 를 넘어 압축기 전원을 끊음 (QA 12-27 KST). 다시 시도하지 않고 가열을 끝내 식힘 뒤 멈춤. 더운 방 안내로 가리지 않음. 몸통이 80 °C 아래로 식은 뒤 본체 시작 버튼으로만 풀림. 그 전에 누르면 거절하고 E49 유지, 횟수에 넣지 않음 (3초 동안 온도계 그림과 지금 몸통 온도, 그 뒤 E49). 2번 연속이거나 E37·E39 와 섞여 3번 연속이면 E37 과 같은 가열 잠금 (사이에 정상 운전이 있으면 다시 셈). 펌웨어 대기
  C_FIRE = 50,   // E50 화재 정지 (잠김): 드럼 출구 90 °C 초과, 화재 비교기 작동, 또는 15 V 를 잃을 때나 직전 10초 안에 화재·드럼 출구 센서가 85 °C 이상이거나 화재 센서 단선, 또는 85 °C 를 넘은 순간 전원이 끊긴 뒤 복귀 (E53 이 아님, 보수 기판의 "안 잠김" 쓰기로 안 지워짐, QA 12-27), 또는 잠금 기록 두 벌이 다르거나 깨짐, 또는 드럼 출구 온도 퓨즈 (117 °C 급, 한 번) 끊김 (QA 12-27)
  C_NTC_SHELL = 51,   // E51 압축기 몸통 온도 센서 단선, 단락, 또는 몸통에서 떨어진 것으로 의심 (토출관보다 훨씬 낮게 읽힘. 압축기가 20분 넘게 이어 돈 뒤 토출관보다 40 K 넘게 낮을 때, QA 잠정). 까닭 1 단선, 2 단락, 3 떨어짐을 기록에 남김 (QA 12-27 KST). 하드웨어가 압축기를 끄는 쪽으로 동작. 시작 전이면 시작 거부, 운전 중이면 식힘 뒤 멈춤. 센서를 고치면 풀림. 펌웨어 대기
  C_COMP_SWITCH = 52,   // E52 압축기 전원을 끊는 스위치 (P-FET 2) 단락. 차단 0.2초 뒤에도 압축기 15 V 가 살아 있음 (QA 12-27 KST). 전체 차단으로 끊고 한 번에 바로 잠금 (QA 확정). 잠긴 동안 송풍·식힘만. E44 와 나눈 까닭: 이미 과전류나 과열이 난 뒤라 다시 시작을 권하면 안 되고 냄새·연기 문장이 필요. 펌웨어 대기
  C_LOCK_BLANK = 53,   // E53 가열 잠금 기록 두 벌, 미리 쓴 화재 표시, 출하 완료 표시가 모두 빈 새 기판일 때만 (QA·인증 12-27). 표시가 남았거나 두 벌이 다르거나 깨졌으면 E50 (까닭 c04, c07). 다만 E50 c07 을 해제한 뒤 풀기 순서를 마칠 때까지도 이 번호가 나옴 (서비스 모드 까닭 c01 새 기판, c07 풀이 대기. 껐다 켜도 남음, fw_patch24. {41판부터: c08 출고 지역 없음이나 깨짐, c09 지역과 전원 전압이 안 맞음}). 보수 기판은 잠금 기록이 빈 채로 출고하므로 (41판부터 지역만 공장에서 씀) 새 기판에서는 풀기 전까지 정상 (QA 확정 12-27 KST). 제품은 안전 쪽으로 가열을 잠금. 고객 화면에도 이 번호가 나옴 (E37 로 보이면 압축기 부품을 싣고 헛방문, QA). 대기 중 error 0 + 53. 잠깐 쓰던 E76 은 거둠 (70번대는 고객 화면에 못 냄). {41판부터: 출고 지역을 못 읽는 기판도 이 번호로 시작을 막음 (인증 182절)}
  C_NTC_MIXUP = 54,   // E54 제품 온도가 고를 때만 하는 점검 (공장 첫 전원, 서비스 모드 끝, 평소에는 다른 센서들이 서로 3 K 안일 때, QA 12-27) 에서 드럼 입구, 드럼 출구, 송풍기 권선 온도 센서끼리 온도가 맞지 않음. 커넥터를 바꿔 꽂았거나 자리와 다른 저항의 센서를 끼움 (QA·생산기술 12-27. fw_patch25 에 넣음. 서비스 모드 까닭 c01 드럼 입구, c02 드럼 출구, c03 송풍기 권선, c04 둘 이상, c05 아직 확인 못 함 (고객 화면은 H64, 24시간 안에 안 풀리면 E54). 권선 자리만 어긋나면 10분 뒤에 나옴). 순서는 불의 증거가 하나라도 있으면 E50, 그다음 E53·E31, E54, 일반 고장 (QA)
  C_SHORT_CYCLE = 55,   // E55 H67 로 끝난 다음 운전에서도 같은 까닭 (응축 온도 제한 5번 또는 압축기 기동이 한 시간에 6번 초과) 으로 끝남 (QA·법률 12-27). 필터 막힘으로 판정하지 않음. 안전 정지가 아니므로 다음 운전을 막지 않고 기록만 남김. 같은 운전에서 냉매나 센서의 E 코드가 먼저 나오면 E55 는 안 나옴. 번호는 서비스가 정함, 펌웨어 대기
  C_REPAIR_CHECK = 56,   // E56 냉매 모듈을 바꾼 뒤 냉매 점검에 합격하지 않은 채 시작을 누름 (E31 이 없었던 때만. E31 이 있었으면 늘 E31 이 먼저). 전원을 꺼도 남음. 번호는 서비스가 정함 (12-28), 전장 36판 뒤 펌웨어 대기
  C_NOT_DRY = 57,   // H57 최대 운전 시간까지 다 마르지 않음 (H07) 이 되풀이됨: 필터 안내 (H01·H09) 가 없던 H07 이 두 번이면, H01·H09 가 섞여 있으면 H07 이 모두 세 번째에 켜짐. H04 가 나온 운전은 셈. 시간 건조와 H05·H06·H67·물통 안내가 나온 운전은 세지도 0 으로 돌리지도 않음 (인증 100절, 법률 12절). 이때는 H57 만 보이고 H01·H09 는 함께 보이지 않음. 다음 시작은 막지 않음. 다 마르고 끝난 운전 한 번이나 기사가 지우면 0 (기사가 지운 것은 기록에 남김). 필터 그림과 F 글자 없음 (법률 11절). 펌웨어 40판 (인증 98절, 디자인 12-31)
  C_LPS_WIRING = 58,   // E58 저압 스위치의 선 끊김 (1 MΩ 이상), 합선 (100 Ω 아래), 또는 닫힘 (2.0~2.4 kΩ) 도 열림 (11.5~13 kΩ) 도 아닌 값. 저항은 직렬 2.2 kΩ + 나란히 10 kΩ. 누설인지 가를 수 없어 압축기를 켜지 않음. 운전 중이면 압축기만 끄고 식힘 송풍을 끝까지 돌린 뒤 막음 (인증 163절). 저압 스위치가 열린 기록이 한 번이라도 있으면 이 번호 대신 E31 (법률 44-5절). 보이는 순서: E50, E31, E58 (인증 159·186절)
  C_POWER_HOT = 63,   // H63 정전으로 멈출 때 드럼 출구가 50 °C 를 넘었음. 식힘 없이 멈춰 빨래에 열이 남음 (기름 묻은 빨래는 스스로 데워질 수 있음, QA 12-27 KST). 문을 열면 사라짐
  C_NTC_WAIT = 64,   // H64 서비스 모드를 끝냈거나 주 기판을 바꾼 뒤, 제품이 고르게 식어 온도 센서 확인이 끝날 때까지 (서비스 모드에서는 E54 c05). 시작하면 송풍만 돌고 확인되면 같은 운전에서 가열로 이어짐 (압축기 70 °C 에서 약 15분, 계산값. 시제품 확인 전). 전원이 이어진 채 24시간 안에 확인 안 되면 E54 (전장 fw_patch26). QA 조건 (12-27): H64 가 기다려 주는 것은 권선 센서 확인뿐. 드럼 입구·출구 센서가 확인되지 않으면 가열로 넘어가지 않고 출구가 30 K 넘게 낮게 읽히면 바로 E54. 앱_ 칸은 송풍이 도는 동안의 문구이고 시작 전에는 화면_ 칸 문구를 씀. 약 15분은 시제품에서 재기 전에는 인쇄 설명서에 넣지 않음 (인증 12-27 조건부 합격)
  C_WIND_COOL = 65,   // H65 시작을 눌렀을 때 송풍기 권선이 110 °C 이상. 고장이 아니라 식는 중이며 105 °C 아래로 식으면 사라짐. 30분에도 안 식으면 E25 (인증 12-27, 전장 fw_patch27. 끊김·단락은 기다리지 않고 바로 E25)
  C_DELICATE_HOT = 66,   // H66 섬세 코스나 저온 시간 건조의 시작을 눌렀을 때 방이 38 °C 를 넘음 (QA·마케팅 12-27, 부서 판정). 시작만 거부, 고장 기록에 안 남김. 다른 코스로 저절로 바꾸지 않음 (법률). 앞 운전 뒤 60분 안이면 앞 운전 시작 때의 방 온도와 견줘 낮은 쪽을 씀 (전장 12-27). 다른 코스로 돌리거나 방이 36 °C 아래로 내려가면 사라짐. 보통 온도 시간 건조는 막지 않음 (성능·QA·마케팅 12-27). 법률 확인 12-27
  C_HEAT_CYCLING = 67,   // H67 응축 온도 제한이 5번 이어지거나 압축기 기동이 한 시간에 6번을 넘어 운전을 끝냄. 방 온도와 상관없이 이 안내 하나만 쓰고 까닭을 판정하지 않음 (법률·QA 12-27). 냉매나 센서의 E 코드가 있으면 그것이 먼저. 다음 운전에서도 같으면 E55
  C_TANK_CHECK = 68,   // H68 물통을 끼운 뒤 펌프가 약 130번 넘게 돌았는데 (QA 12-27: 막는 면까지 6.67 L ÷ 한 번 최소 51 mL, 정상 최대 111번보다 17 % 위) 가득 신호가 한 번도 없었음. 가득 센서가 못 읽거나 배수 호스를 쓰는 경우 (QA 12-27). 고객 글에 "고장이 아니다" 라고 적지 않음 (인증 12-27: 물통을 쓰는데 나오면 센서 고장일 수 있음). 배수 호스로 맞춰져 있으면 안 나옴. 누적 양은 이 판정에만 쓰고 빨래 양, 함수율, 남은 시간에 쓰지 않음 (법률). 배수 호스 맞춤은 가득 신호가 한 번 나오면 저절로 풀림. 맞춤은 운전 중이 아니면 언제든, 문을 닫고 "건조 정도" + "예약" 5초 (P 1 / P 0). 맞춤 중에도 물받이 높음, 넘침 전극, H02 는 그대로 멈춤 (QA 확정 12-27). 지금은 멈추고, 시작을 누르면 그 운전 끝까지 다시 안 멈춤. 넘친 물이 물받이로 돌아와 H02·E21 로 멈추는 시험에 합격하면 멈추지 않는 안내로 바꾸고 고객 글도 "건조는 계속됩니다" 로 고침. 물통을 안 비우고 끼우면 0 부터 세므로 그때는 넘침이 물받이로 돌아와 H02 로 막음 (시험 필수)
  C_TANK_OUT = 69,   // H69 물통이 빠져 있거나 덜 끼워짐 (아날로그 홀이 물통 뺌과 가득을 가름, QA 12-27). 시작 때와 운전 중 모두. 물통이 가득해 H02 로 멈춘 뒤 물통을 빼도 이 안내로 바뀜 (QA 확정 12-27, 33판. 뺀 동안 펌프가 안 도는지 같이 시험). 물통 걸쇠는 다시 미정 (12-27 20:25Z). 글은 걸쇠가 있든 없든 맞는 말로 둠
  C_PREHEAT_BAN = 70,   // E70 압축기 예열 금지가 켜짐 (E31 뒤, 모듈 교체, 주 기판이나 조작 기판을 바꾸면 새것·중고와 상관없이 항상)
  C_CAL_DIFF = 71,   // E71 주 기판과 조작 기판의 풍량 계수·회전수 기준 또는 제품 일련번호가 다름
  C_CAL_NONE = 72,   // E72 공장 풍량 계수가 없음 (두 기판 교체, 송풍기 교체, 사본 깨짐), 또는 조작 기판에서 되살린 계수가 잰 풍량 어림과 안 맞음 (정상 운전 3번 뒤부터, 다시 잴 때까지 공장 계수를 계속 씀). 정상인데 뜨는 경우 약 1.2 % (전장 모형). 회전수 기준을 다시 재면 표시는 사라지고 기록만 남음
  C_BLOWER_ASK = 73,   // E73 송풍기 특성 기록이 공장 때보다 10 % 넘게 갑자기 달라짐 (제어에는 안 씀)
  C_DISCHARGE = 74,   // E74 운전 끝 방전 시험이 연속 3번 실패
  C_COIL_SERVICE = 75,   // E75 최근 90회의 최저 회전수가 기준보다 4 % 이상 높음 (코일·스펀지 점검)
  C_NTC = 10 };   // 10 + 센서 번호

typedef struct { uint8_t num; const char* show; const char* ko; const char* en; } CodeText;
static const CodeText CODE_TEXT[] = {
  { 1, "H01", "필터 1 (보풀) 을 비워 주세요", "Clean the lint filter (1)" },
  { 2, "H02", "물통을 비워 주세요", "Empty the water tank" },
  { 3, "H03", "문을 닫아 주세요", "Close the door" },
  { 4, "H04", "필터 2 (바닥) 를 청소하고, 필터 1 (보풀) 도 비워 주세요", "Clean the lower filter (2) and empty the lint filter (1)" },
  { 5, "H05", "방이 더워 건조가 느리거나 일찍 끝날 수 있습니다", "Hot room. Drying is slow or may end early" },
  { 6, "H06", "방이 더워졌습니다. 환기해 주세요", "Room is heating up. Open a door" },
  { 7, "H07", "덜 말랐습니다. 필터 1, 필터 2, 빨래 양, 탈수를 보세요", "Still damp. Check filter 1, filter 2, load size, spin" },
  { 8, "H08", "필터 1 (보풀) 을 끼워 주세요", "Insert the lint filter (1)" },
  { 9, "H09", "필터 1 (보풀) 을 비우세요. 그래도 나오면 필터 2 (바닥) 를 청소하세요", "Empty the lint filter (1). If it repeats, clean the lower filter (2)" },
  { 60, "H60", "문을 활짝 열었다 닫아 주세요", "Open the door fully and close it" },
  { 61, "H61", "너무 추워 시작 못 함. 5 °C 이상에서 쓰고 물통의 얼음을 확인하세요", "Too cold to start. Use above 5 °C (41 °F). Check the water tank for ice" },
  { 10, "E10", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 11, "E11", "서비스에 연락해 주세요", "Contact service" },
  { 12, "E12", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 13, "E13", "서비스에 연락해 주세요", "Contact service" },
  { 14, "E14", "서비스에 연락해 주세요", "Contact service" },
  { 15, "E15", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 16, "E16", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 17, "E17", "서비스에 연락해 주세요", "Contact service" },
  { 18, "E18", "시작할 수 없습니다. 서비스에 연락해 주세요", "Cannot start. Please contact service" },
  { 19, "E19", "마른 정도를 못 잽니다. 시간 건조만 됩니다", "Cannot sense dryness. Use Timed Dry only" },
  { 20, "E20", "서비스에 연락해 주세요", "Contact service" },
  { 21, "E21", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 22, "E22", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 23, "E23", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 24, "E24", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 25, "E25", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 26, "E26", "안쪽 식힘 팬이 멈췄습니다. 서비스에 연락하세요", "An inner cooling fan has stopped. Call service" },
  { 27, "E27", "건조를 돕는 팬이 멈췄습니다. 서비스에 연락하세요", "A fan that helps drying has stopped. Call service" },
  { 28, "E28", "서비스에 연락해 주세요", "Contact service" },
  { 29, "E29", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 30, "E30", "서비스에 연락해 주세요", "Contact service" },
  { 31, "E31", "문 열지 말고 집 밖에서 연락하세요", "Do not open the door. Leave home, then call" },
  { 32, "E32", "서비스에 연락해 주세요", "Contact service" },
  { 34, "E34", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 35, "E35", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 36, "E36", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 37, "E37", "가열이 멈춰 끝냈습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Heating stopped. If no burning smell or smoke, take laundry out" },
  { 38, "H38", "전원이 불안정합니다. 설명서 H38을 보세요", "Unstable power. See H38 in the manual" },
  { 39, "E39", "가열이 멈춰 끝냈습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Heating stopped. If no burning smell or smoke, take laundry out" },
  { 40, "E40", "서비스에 연락해 주세요", "Contact service" },
  { 41, "E41", "서비스에 연락해 주세요", "Contact service" },
  { 42, "E42", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 43, "E43", "서비스에 연락해 주세요", "Contact service" },
  { 44, "E44", "안전 점검 실패. 다시 해도 같으면 서비스 연락", "Safety check failed. If it repeats, call service" },
  { 45, "E45", "안전 점검 실패. 다시 해도 같으면 서비스 연락", "Safety check failed. If it repeats, call service" },
  { 46, "E46", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 47, "E47", "운전이 끝났습니다. 점검 전에는 쓰지 말고 서비스에 연락하세요", "Cycle finished. Do not use until checked. Call service" },
  { 48, "E48", "서비스에 연락해 주세요", "Contact service" },
  { 49, "E49", "가열이 멈춰 끝냈습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Heating stopped. If no burning smell or smoke, take laundry out" },
  { 50, "E50", "과열로 멈춤. 문을 열지 마세요", "Overheated. Do not open the door" },
  { 51, "E51", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 52, "E52", "멈췄습니다. 타는 냄새·연기 없으면 빨래를 꺼내세요", "Stopped. If no burning smell or smoke, take laundry out" },
  { 53, "E53", "가열이 잠겼습니다. 문을 열지 말고 서비스에 연락하세요", "Heating is locked. Do not open the door. Call service" },
  { 54, "E54", "시작할 수 없습니다. 서비스에 연락해 주세요", "Cannot start. Please contact service" },
  { 55, "E55", "가열이 자꾸 꺼집니다. 서비스에 연락하세요", "Heating kept restarting. Call service" },
  { 56, "E56", "수리 뒤 점검이 끝나지 않았습니다. 서비스에 연락하세요", "The check after a repair is not finished. Call service" },
  { 57, "H57", "빨래가 마르지 않았습니다. 쓰지 말고 서비스에 연락하세요.", "Laundry did not dry. Stop using the dryer and call service." },
  { 58, "E58", "다시 켜지 말고 서비스에 연락하세요", "Do not turn it on again. Call service" },
  { 63, "H63", "타는 냄새·연기 없으면 빨래를 꺼내 펼치세요", "If no burning smell or smoke, take laundry out and spread it" },
  { 64, "H64", "점검 뒤 첫 운전입니다. 시작을 누르면 먼저 바람이 돕니다", "First use after service. Press Start. Air runs first." },
  { 65, "H65", "식는 중입니다. 잠시 뒤 다시 시작하세요", "Cooling down. Start again in a few minutes" },
  { 66, "H66", "방이 더워 이 코스를 못 씁니다", "Room too warm for this cycle" },
  { 67, "H67", "가열이 자꾸 꺼져 끝냈습니다", "Heating kept turning off. See manual" },
  { 68, "H68", "물통을 확인해 주세요", "Check the water tank" },
  { 69, "H69", "물통을 끼워 주세요", "Put the water tank in" },
  { 70, "E70", "압축기 예열이 꺼져 있습니다. 냉매 누설을 확인하고 입력하세요", "Compressor preheat is off. Check for refrigerant leaks, then confirm" },
  { 71, "E71", "두 기판의 저장값이 다릅니다. 쓸 값을 고르세요", "Stored values differ between boards. Choose which to use" },
  { 72, "E72", "풍량 기준을 다시 재세요", "Measure the airflow baseline again" },
  { 73, "E73", "송풍기 교체 확인", "Check: was the blower replaced?" },
  { 74, "E74", "방전 경고. 전압을 재고 작업하세요", "Discharge warning. Measure voltage before work" },
  { 75, "E75", "코일·스펀지 점검", "Check coil and sponge filter" },
};
enum { CODE_TEXT_N = 72 };

// 펌웨어 상태 -> 화면 코드 하나. error 1~5 는 안에서만 쓰는 번호이며 화면에 내지 않는다. 0 = 표시 없음, 255 = 표에 없는 조합 (시험에서 불합격)
// hot: 0 없음, C_HOT_ROOM, C_VENT. fault = ST_FAULT, tank = 물통 일시정지 (1 가득·막힘, 2 물통 빠짐), door = 문 일시정지, lint = 운전 중 warn_lint (운전 끝 알림은 코드 없이 문구만)
static inline uint8_t code_show(uint8_t error, uint8_t detail, uint8_t fault, uint8_t tank, uint8_t door, uint8_t hot, uint8_t lint, uint8_t blow_only, uint8_t warn_filter, uint8_t warn_sponge) {
  if (error == 4) return C_FIRE;
  if (error == 5) return C_IPM_HOT;
  if (detail == C_LPS_WIRING) return C_LPS_WIRING;   // 41판부터. E50 다음이고 물통·문·필터 안내보다 먼저 (인증 159절). E31 은 펌웨어가 먼저 봄
  if (error == 2) { if (detail == C_DIS_OVERHEAT) return hot ? hot : C_DIS_OVERHEAT; return (detail == C_HP_OPEN || detail == C_HP_WIRING) ? detail : 255; }   // 더운 방이면 34 는 기록에만. 35·36 은 가리지 않음
  if (error == 1) return (detail == C_REFC || detail == C_DOOR_SENSOR || detail == C_NTC_SHELL || detail == C_COMP_SWITCH || detail == C_PUMP_JAM || detail == C_BELT || detail == C_BLOWER || detail == C_DRUM_HALL || detail == C_DRUM_MOTOR || detail == C_DRUM_JAM || detail == C_SAFE_CIRCUIT || detail == C_FIRE_TEST || detail == C_SAFE_LOST || detail == C_NTC_MIXUP || (detail >= 10 && detail <= 18)) ? detail : 255;
  if (fault) return 255;
  if (error == 3 && (detail == C_NOT_DRY || detail == C_COMP_STOPS || detail == C_SHORT_CYCLE || detail == C_POWER_UNSTABLE || detail == C_COMP_TRIP || detail == C_SHELL_HOT || detail == C_COMP_SWITCH || detail == C_MOIST)) return detail;   // 운전을 식힘 뒤 끝냄. 더운 방·물통 안내에 가려지지 않음
  if (detail == C_POWER_HOT) return C_POWER_HOT;   // 정전 뒤 뜨거운 빨래. 물통·필터 안내보다 먼저, 문을 열면 펌웨어가 지움
  if (tank) return tank == 2 ? C_TANK_OUT : C_TANK;
  if (door) return C_DOOR;
  if (detail == C_DOOR_SENSOR || detail == C_DOOR_CHECK) return C_DOOR_CHECK;   // 대기 중에는 고객 안내, 3번 이어지면 error 1 과 함께 E29
  if (lint == 2) return C_NO_FILTER;
  if (detail == C_NTC_MIXUP || detail == C_NTC_WAIT || detail == C_WIND_COOL || detail == C_DELICATE_HOT) return detail;   // 이때도 송풍만 돌아 blow_only 가 켜짐. H09 (필터) 로 보이면 안 됨
  if (blow_only) return C_BLOW_ONLY;
  if (detail == C_COLD_ROOM) return C_COLD_ROOM;   // 시작 거부. 센서 고장이면 17 이 대신 나옴
  if (detail == C_NTC_AMB || detail == C_MOIST || detail == C_LOCK_BLANK || detail == C_REPAIR_CHECK) return detail;   // 센서 고장은 더운 방 안내보다 먼저
  if (error == 3 && (detail == 4 || detail == C_HEAT_CYCLING)) return C_HEAT_CYCLING;   // 응축 온도 제한 5번 (안쪽 번호 4), 기동 6번 초과. 방 온도로 가르지 않음 (법률 12-27)
  if (detail == C_TANK_CHECK) return C_TANK_CHECK;   // 안내만, 건조는 계속. 시작을 막는 안내보다 뒤
  if (hot) return hot;
  if (error == 3) return C_TIMEOUT;
  if (error) return 255;
  if (detail) return 255;
  if (lint == 1 || warn_filter) return C_FILTER;
  if (warn_sponge) return C_COIL;
  return 0;
}
