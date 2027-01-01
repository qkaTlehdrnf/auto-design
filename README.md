# 자동 설계

AI와 함께 진행한 설계 프로젝트의 산출물 모음입니다 (CAD, 시뮬레이션, 펌웨어, 부서별 검토 자료).

> **주의: 설계 연습입니다.** AI로 설계가 어디까지 되는지 보려고 만든 자료이고, 실제로 만들거나 시험한 제품이 아닙니다. 수치는 계산과 모의 결과입니다.
> - 이 자료로 제품을 만들거나 수리하지 마세요. 건조기 설계의 냉매 R290(프로판)은 불이 붙는 가스이고, 고전압 회로도 들어 있습니다.
> - 법률, 특허, 인증, 안전에 관한 글은 전문가 의견이 아닙니다.
>
> **Design exercise only.** Nothing here has been built or tested. Do not build or repair anything from these files: the dryer uses R290 (propane), a flammable refrigerant, and high voltage. Nothing here is professional legal, patent, certification or safety advice.

| 폴더 | 내용 |
|---|---|
| `bike-abs/` | 자전거용 간이 ABS (잠김 방지 브레이크 장치) |
| `dryer24/` | 24인치 의류 건조기. 최신 설계는 `hp10/` (10 kg 히트펌프), 이전 판은 `cad/`, `detail/`, `hp/`, `hp2/` |
| `ctq/` | 자동 CTF·CTQ 추출기와 판별 CAD 스냅숏 |
| `spin-launch/` | 회전 가속 우주 발사체 개념 설계 |
| `space-dc/` | 우주 태양광 데이터센터 위성 |
| `knowledge/` | 부서별 규칙·노하우 표준 보관소 |
| `me-skills/` | 기계공학 스킬 사본 (출처: BaratiLab/mechanical-engineering-skills, MIT, [허가 글](me-skills/LICENSE)) |
| 최상위 `*_qa_*`, `qa_rules*`, `supplier_qa_*` | QA 부서 시험 결과와 규칙 |

## 올리면서 뺀 것
- 캐시 (`__pycache__`, `*.pyc`, `*.nbc`, `*.nbi`)
- 안의 파일이 모두 폴더에 그대로 있는 묶음 zip 14개
- `dryer24/hp2_package.zip` (134 MB, GitHub 파일 한도 100 MB 초과). 폴더에 없는 옛 판 파일만 `dryer24/hp2_package_1225_old/` 에 풀어 두었습니다.
