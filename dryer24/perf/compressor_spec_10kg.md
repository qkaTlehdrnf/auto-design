# 10 kg 압축기·드럼 모터 요구 사양 (성능 부서, 2026-12-26)

> 12-26: 압축기 견적 요청은 rfq_compressor_10kg.md (구매 공통 양식) 가 대신함. 아래 1장의 "10 cc 1순위"·72 rps 문장은 7 cc 유지 합의 전 값.

성능 부서가 주인입니다. 공급사 답이 오기 전까지 아래 "가정값"을 전장·구매·설계가 씁니다. 가정값은 출처가 있는 것과 업계 일반 범위 어림(출처 없음)을 나눠 적었습니다.

## 1. 압축기 성능 요구 (10 kg, R290 140 g 이하, 열교환기 7 kg 과 같음)

| 항목 | 요구 | 근거 |
|---|---|---|
| 형식 | R290 BLDC 인버터 로터리, 밀폐형, 저유량·저용해도 기름 | 북미 충전량, P-07 |
| 배제 용적 | 후보 A 7 cc (지금과 같음) / 후보 B 9~10 cc | 아래 비교 |
| 운전 범위 | 35~72 rps 연속, 57~64 rps 연속 운전 금지 대역은 펌웨어가 피함 | 뒤 조립체 60 Hz 모드 |
| 최대 냉방 능력 | 증발 15 °C / 응축 62 °C / 과열 10 K / 과냉 4.5 K 에서 Qe ≥ 1,610 W, 입력 ≤ 650 W (모터 포함, 구동기 제외) | hpmodel 7 cc 72 rps 값 |
| 저속 성적 | 같은 조건, 45 rps 에서 COP(가열) ≥ 3.5 | 표준 코스가 45~49 rps 위주 |
| 운전 한계 | 응축 67 °C 연속, 토출 105 °C 이하, 주위 43 °C | 정격 실내 판정 |
| 소음 | 45·49 rps, 무향실, 음향 파워 dB(A) 값 제출 | 마케팅 소음 필수 64 dB(A) |
| 외형·질량 | 쉘 Ø110 mm 이하, 쉘 윗면 지금보다 8 mm 이하 높게 (설계 z256 까지), 외형도·다리 3점 간격·질량 제출 (어림 9.5 kg) | 설계 12-26, 더 크면 롤러 브래킷 이동 |
| 칼로리미터 | ISO 917 또는 ASHRAE 23, 25/35/45/49 rps (7 cc 는 72 rps 도) × (Te10/Tc55, Te15/Tc62, Te20/Tc67) | P-07 |

hpmodel 비교 (회전수와 무관한 효율 가정이라 저속은 낙관적):

| 안 | 조건 Te15/Tc62 | Qe | 입력 |
|---|---|---|---|
| 7 cc 72 rps | 최대 | 1,610 W | 605 W |
| 7 cc 55 rps | 표준 코스 | 1,230 W | 462 W |
| 9 cc 50 rps 또는 10 cc 45 rps | 같은 능력을 낮은 회전수로 | 1,438 W | 540 W |
| 10 cc 55 rps | 최대 | 1,757 W | 660 W |

QA 조건 (12-26): 뒤 구조 모드 69.9·74.8 Hz, 43 °C 26 bar 여유 0.8 bar → 72 rps 는 실내 30 °C 이하·Tc 60 °C 이하에서만, 10 kg 모달 재확인 뒤. 그래서 7 cc 는 사실상 최대 약 66 rps 로 봐야 합니다.

성능 의견: 10 kg 에서는 같은 능력을 낮은 회전수로 내는 9~10 cc 가 소음(마케팅이 시간보다 우선)과 실제 저속 효율에서 유리할 가능성이 큽니다. 두 안 모두 견적과 성적을 받아 칼로리미터 값으로 고릅니다.

회전수 창 (QA 12-26 뒤 구조 모드 52.6~53, 60~61, 69.9, 74.8 Hz, ±4 % 회피): 쓸 수 있는 연속 대역은 약 25~49 rps 와 65~66 rps 뿐입니다. 그래서 10 cc 를 1순위로 바꿉니다 (49 rps 에서 Qe 약 1,565 W, 요구의 97 %; 9 cc 는 49 rps 에서 약 1,410 W 로 12 % 부족). 고온 실내를 위해 최저 회전수 25 rps 이하(기름 회수 보장)를 요구합니다. 10 cc 35 rps 는 7 cc 50 rps 와 같은 열이라 43 °C 가 7 cc 보다 나빠지기 때문입니다.

(이전 안) 최대 회전수 묶음: 10 cc 는 55 rps, 9 cc 는 약 56 rps 를 넘지 않게 펌웨어로 묶어 최대 입력 700 W(버스 950 W) 안에 둡니다. 그 회전수에서 Qe 1,610 W 이상이 나오므로 능력은 7 cc 72 rps 와 같습니다.

## 2. 압축기 전기 사양 (전장용 가정값)

| 항목 | 가정값 | 출처 |
|---|---|---|
| 전동기 | 3상 BLDC (IPM 회전자), 센서리스 FOC | GMCC R290 인버터 로터리 공개 목록: "DC brushless, three-phase", 12~120 rps ([areacooling](https://areacooling.com/compressors-hermetic-rotary/compressors-hermetic-rotary-r290-inverter/)) |
| 건조기용 R290 압축기 범위 | 2.0~15.6 cc, 220~240 V 50 Hz / 115~120 V 60 Hz, 정속·인버터 | Highly 건조기용 압축기 소개 ([naturalrefrigerants.com](https://naturalrefrigerants.com/product/compressors-for-heat-pump-dryers/)) |
| 최대 입력 (구동기 제외) | 700 W (Te20/Tc67, 72 rps, 7 cc 668 W + 여유) | hpmodel |
| 상전류 실효값 | 연속 약 2.2 A (선간 200 V, 역률 0.95) → 설계 기준 3.5 A 연속, 6 A 최대 2초 | 계산 + 여유, 공급사 값으로 교체 |
| 역기전력 상수 Ke | 30~45 V(선간 실효)/1,000 rpm | 업계 일반 범위 어림, 출처 없음 |
| 극쌍수 | 2 또는 3 (72 rps 에서 전기 144 또는 216 Hz) | 어림, 출처 없음 |
| 상저항 (선간, 20 °C) | 1~3 Ω | 어림, 출처 없음 |
| Ld / Lq | 8~25 mH, Lq/Ld 1.3~2 | 어림, 출처 없음 |
| 72 rps 역기전력 | Ke 45 이면 약 195 V 선간 → DC 버스 380 V 에서 약한 계자 없이 가능 | 계산 |

## 3. 드럼 모터 (10 kg, 드럼 Ø556, 젖은 빨래 16 kg)

perf_mech.py 식을 10 kg 으로 바꾼 값입니다. 드럼 46 rpm, 벨트비 약 31.5, 벨트 효율 0.95, 실 마찰 합 2.4 N·m.

| 항목 | 값 |
|---|---|
| 운전 드럼 토크 | 약 20.2 N·m (들어올림 17.0 + 실 2.4 + 롤러 0.8) |
| 운전 축 동력 | 약 97 W → 모터 출력 약 102 W |
| 최악 기동 드럼 토크 | 약 36.6 N·m (빨래 한쪽 뭉침 0.75 R + 정지 마찰 1.5배) |
| 모터 축 요구 | 기동 1.5 N·m 이상 3초, 연속 0.7 N·m 약 1,400 rpm |
| 연속 정격 | 120 W 이상 (지금 75 W 는 부족), 주위 60 °C |
| 울 코스 | 드럼 20~30 rpm 정역 회전 (QA 조건) |
| 기동 전류 | 공급사 Kt 로 계산. Kt 0.5 N·m/A 가정이면 기동 약 3 A 최대 3초 |

## 4. 모터 버스 합계 (전장 950 W 기준)

압축기 최대 700 W + 송풍기 약 100 W + 드럼 약 115 W + 여유 = 약 920 W 로 950 W 안입니다. 압축기를 9~10 cc 로 해도 최대 회전수를 능력 기준(Qe 1,610 W)으로 묶으면 같은 범위입니다.

## 5. 공급사 문의서 초안 (사용자 승인 후 구매가 발송)

Subject: RFQ – R290 inverter rotary compressor for 10 kg heat pump tumble dryer

Dear [Supplier],

We are developing a 10 kg (rated load) ventless heat pump tumble dryer for global markets (North America, Korea, EU/UK). We request a quotation and technical data for an R290 BLDC inverter rotary compressor with the following requirements.

1. Refrigerant R290, system charge ≤ 140 g (≤ 114 g variant for North America). Please state oil type, oil charge and R290 solubility.
2. Displacement: please quote three variants separately in the same format: about 7 cc, about 9 cc and about 10 cc.
3. Speed range: continuous 25–50 rps is required (65–72 rps optional). Please state the minimum speed with guaranteed oil return; ≤ 25 rps is required for high-ambient operation.
4. Operating limits: condensing 67 °C continuous, discharge ≤ 105 °C, ambient 43 °C.
5. Calorimeter data (ISO 917 or ASHRAE 23) at 25/35/45/49 rps (7 cc variant also 66 and 72 rps) for Te/Tc = 10/55, 15/62, 20/67 °C, superheat 10 K, subcooling 4.5 K: capacity, input power, current, discharge temperature.
6. Motor data for our own sensorless FOC drive: pole pairs, phase resistance, Ld, Lq, back-EMF constant, rated and maximum phase current, demagnetization current limit, DC bus range (we use about 380 V with PFC).
7. Envelope limits: shell diameter ≤ 110 mm; shell top no more than 8 mm higher than our current 7 cc unit (we will send our mounting plane drawing). Please provide the outline drawing (diameter, height, three-foot mounting pattern), mass (we estimate about 9.5 kg), suction and discharge positions, sound power at 45 rps and 49 rps, and vibration data.
8. Safety approvals: UL 984 / UL 60335-2-34 and IEC 60335-2-34 for R290.
9. Price at 30,000 units per year, LME copper basis, lead time, sample availability.

Best regards,
[Name, company]

## 12-26 추가 요구 (전장·성능)
- 역기전력 상수 Ke: 필수 ≥30 V/krpm, 권장 45~55 (전장·성능 12-26 합의). 필수 판정은 Ke 가 아니라 25·45 rps 칼로리미터 COP. 드럼 모터 Kt ≥1.3 N·m/A.
- 권선 예열 (운반 뒤 냉매 고임 제거, 회전 없이 직류):
  - 상저항 선간 2.0~3.0 Ω (25 °C). 예열 때문에 저항 큰 압축기를 고르지 않음 (3.5 Ω 은 운전 손실 약 +9 W). 2.0 Ω 이면 4.5 A 로 30 W, 예열 약 85~105분 (상한 120분 안).
  - 멈춘 채 직류 4.5 A 를 120분 흘려도 권선 절연 등급 안 (실내 −25~+40 °C).
  - 권선 절연 F종 (155 °C) 이상 (QA 12-26: 예열 고장 시 권선 계산 140 °C, B종 130 °C 초과). QA 시험: 냉매 없는 모듈 120분 예열.
  - 감자 (자석 약해짐) 안 되는 전류: −25 °C 와 +130 °C 양쪽에서 ≥9 A (최대 상전류 6 A 의 1.5배). 페라이트·네오디뮴 어느 쪽인지 표기.
  - 근거 (성능 어림, 몸체 열용량 5.2 kJ/K, hA 0.5~1.0 W/K): −25 °C 보관 뒤 20 °C 방에서 40 W 면 55~67분 + 고인 액 100 g 증발 15분, 27 W 면 70~90분 + 23분.

- R290 점화원 (전장·QA 12-26): 몸통 밖 바이메탈 보호기와 기동기 없음 (인버터 구동 칩이 보호). 있다면 몸통 안 내장형 또는 IEC 60079-15 성적서품만.
- 첫 모델은 예비 PTC 히터를 달지 않음 (릴레이·단자 미실장, 기판 빈 자리만).
