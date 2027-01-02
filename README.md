# 자동 설계

AI와 함께 진행한 설계 프로젝트의 산출물 모음입니다 (CAD, 시뮬레이션, 펌웨어, 부서별 검토 자료). 지금은 의류 건조기, 세탁기, 무선 청소기를 설계하고 있습니다.

*An experiment in how far AI can take product design: heat pump dryers, washers and a cordless vacuum, designed by AI "departments" that check each other's work. CAD, simulation and firmware only. No physical product exists.*

> **주의: 설계 연습입니다.** AI로 설계가 어디까지 되는지 보려고 만든 자료이고, 실제로 만들거나 시험한 제품이 아닙니다. 수치는 계산과 모의 결과입니다.
> - 이 자료로 제품을 만들거나 수리하지 마세요. 건조기 설계의 냉매 R290(프로판)은 불이 붙는 가스이고, 고전압 회로도 들어 있습니다.
> - 법률, 특허, 인증, 안전에 관한 글은 전문가 의견이 아닙니다.
>
> **Design exercise only.** Nothing here has been built or tested. Do not build or repair anything from these files: the dryer uses R290 (propane), a flammable refrigerant, and high voltage. Nothing here is professional legal, patent, certification or safety advice.

![24인치 건조기 외형 D2](dryer24/design/img_d2/hero_hp10_1229.jpg)

*24인치 히트펌프 건조기. 이 문서의 제품 그림은 모두 CAD로 그린 것이며 실물 사진이 아닙니다.*

## 지금 설계하는 제품

2027년 1월 2일 기준입니다. 숫자는 모두 설계 값이나 계산 값입니다.

| 제품 | 크기와 용량 | 특징 | 단계 |
|---|---|---|---|
| [24인치 히트펌프 건조기](dryer24/) | 폭 600 × 높이 850 mm, 10 kg | 배기구가 필요 없음, 냉매 R290, 인버터 압축기 | 가장 앞선 제품. 조립 CAD와 펌웨어를 부서들이 검토하며 고치는 중 |
| [27인치 히트펌프 건조기](dryer27/) | 폭 686 × 높이 990 mm, 한국 17 kg 표시 계획 | 24인치와 문 구조, 물통, 기판을 함께 씀 | 조립 CAD와 계산까지 |
| [24인치 세탁기](washer/) | 600 × 850 × 600 mm, 10 kg, 1,400 rpm | 건조기와 나란히 놓는 짝 | 3차 CAD까지 |
| [27인치 세탁기](washer27/) | 폭 686 × 높이 990 mm, 약 5.0 cu ft 급, 1,300 rpm | 27인치 건조기와 문을 함께 씀 | CAD를 QA가 검토하는 중 |
| [무선 스틱 청소기](vacuum/) | 2.4 kg, 배터리 86 Wh | 최대 세기로 15분을 목표로 한 설계 | 15판 CAD를 고치는 중 |

건조기 용량은 세탁기에서 탈수한 빨래를 마른 무게로 잰 값입니다.

세탁기와 청소기, 27인치 건조기는 도면과 계산까지만 진행하고, 금형은 만들지 않는 것이 지금 마케팅 부서의 판정입니다.

### 현재 디자인

**24인치 세탁기(왼쪽)와 건조기(오른쪽).** 같은 검은 유리 띠, 다이얼, 둥근 문을 씁니다.

![24인치 세탁기와 건조기](dryer24/design/img_d2/washer24_pair_v2.jpg)

**27인치 세탁기(왼쪽)와 건조기(오른쪽).**

![27인치 세탁기와 건조기](dryer24/design/img_d2/pair27.jpg)

**무선 청소기.** 건조기와 같은 흰색과 먹색입니다.

![무선 청소기 외형 D2](vacuum/design/vs1_d2.jpg)

| 27인치 건조기 내부 | 27인치 세탁기 단면 | 청소기 단면 |
|---|---|---|
| <img src="dryer27/cad/view_inside.png" width="260" alt="27인치 건조기 내부 CAD"> | <img src="washer27/img/section.png" width="260" alt="27인치 세탁기 단면 CAD"> | <img src="vacuum/cad/out/hand_cut.png" width="260" alt="청소기 단면 CAD"> |

외형 그림은 CAD보다 늦게 바뀌므로 작은 부분은 최신 CAD와 다를 수 있습니다.

## 어떤 방향으로 설계하나

1. **한 나라가 아니라 여섯 시장을 봅니다.** 미국, 캐나다, 한국, 호주, 유럽, 영국의 전압, 규격, 집 구조를 처음부터 함께 봅니다. 몸통은 되도록 같이 쓰고, 꼭 필요한 곳만 나라별로 다르게 합니다.
2. **설치하기 쉬운 건조기를 만듭니다.** 배기구가 없는 집에서도 쓸 수 있게 히트펌프로 말립니다. 북미의 24인치 제품은 240 V 콘센트 없이 120 V로 씁니다.
3. **폭은 지키고 용량을 키웁니다.** 24인치 제품은 폭 600 mm를 넘기지 않고 10 kg을 말리는 것이 기준입니다.
4. **하루 종일 보이는 물건으로 디자인합니다.** 건조기는 하루에 한두 시간 쓰지만 하루 종일 보입니다. 흰 몸통, 먹색 문, 검은 유리 띠를 제품들이 함께 씁니다.
5. **와이파이와 앱을 넣지 않습니다.** 모든 제품을 본체에서만 조작합니다.
6. **편의 기능은 시장을 보고 정합니다.** 멋있는 기능이라도 비용과 경쟁품을 견주어 나라마다 넣을지 정합니다. 예를 들어 24인치 건조기의 증발기 물 세척은 호주, 유럽, 영국 제품에만 넣습니다.
7. **원가보다 안전이 먼저입니다.** 냉매 누설, 과열, 손 끼임, 넘침을 막는 부품은 원가를 줄이려고 빼지 않습니다.
8. **모르는 것은 모른다고 적습니다.** 시험하지 않은 성능은 광고 문구로 쓰지 않습니다.

## 부서는 어떻게 일하나

사람이 방향을 정하고 중요한 선택을 합니다. 나머지 일은 부서마다 하나씩 맡은 AI가 나누어 합니다. 부서는 자기 기준으로 판정하고, 다른 부서의 설계에 반대할 수 있습니다.

```mermaid
flowchart TD
    P["사람: 방향과 중요한 선택"] --> C["코디네이터: 일을 나누고 전달"]
    C --> D["설계: CAD와 계산"]
    M["마케팅: 시장별 목표 제품"] --> D
    D --> R["부서 검토: 성능, 전장, 디자인, 생산기술,<br>구매, 인증, 서비스, 법률"]
    R -->|고칠 것| D
    R --> Q["QA: 따로 다시 계산해 판정"]
    Q -->|불합격| D
    Q -->|합격| B["새 판으로 기록"]
    B --> K["배운 것을 규칙으로 보관"]
    K --> D
```

| 부서 | 맡은 일 | 기록 |
|---|---|---|
| 설계 | 구조, CAD, 부품 겹침 검사. 원가를 깎는 설계는 따로 맡은 팀이 가지에서 먼저 그려 봄 | [`dryer24/hp10/`](dryer24/hp10/), [`dryer24/costcut/`](dryer24/costcut/) |
| 성능 | 건조 시간, 전기 사용량, 바람과 열 계산 | [`dryer24/perf/`](dryer24/perf/) |
| 전장 | 회로, 칩, 펌웨어, 안전 차단 | [`dryer24/electronics/`](dryer24/electronics/) |
| 디자인 | 외형, 색, 화면, 손이 닿는 곳 | [`dryer24/design/`](dryer24/design/) |
| 생산기술 | 금형과 조립이 되는지, 공장 검사 | [`dryer24/mfg/`](dryer24/mfg/) |
| 구매 | 재료와 부품 값 어림 | [`dryer24/purchasing/`](dryer24/purchasing/) |
| 마케팅 | 시장 조사, 나라별 목표 제품과 출시 판정, 이 README 관리 | [`dryer24/marketing/`](dryer24/marketing/) |
| 인증·규제 | 나라별 안전 규격과 에너지 표시 | [`dryer24/compliance/`](dryer24/compliance/) |
| 서비스 | 고장 진단, 수리 순서, 설명서 글 | [`dryer24/service/`](dryer24/service/) |
| 법률·특허 | 겹치는 특허 찾기, 판매 글 확인 | [`dryer24/legal/`](dryer24/legal/) |
| QA | 강도, 낙하, 틈, 안전을 따로 계산해 합격과 불합격을 정함 | [`knowledge/rules/QA.yaml`](knowledge/rules/QA.yaml) |

일하는 규칙은 이렇습니다.

- **설계한 쪽이 스스로 합격을 주지 않습니다.** QA가 따로 계산해 판정하고, 불합격이면 설계로 돌아갑니다.
- **새 안은 가지에서 먼저 그립니다.** 부서 판정을 거친 뒤에 본 설계에 넣고, 버린 안도 까닭과 함께 남깁니다.
- **시험이 필요한 것은 미확인으로 남깁니다.** 계산만으로 합격이라고 하지 않고, 시제품에서 확인할 일로 적습니다.
- **배운 것은 규칙으로 모읍니다.** 부서가 직접 규칙을 더하고, 맞지 않게 된 규칙은 까닭을 적어 폐기합니다. 지금 440여 개가 [`knowledge/`](knowledge/)에 있고 다음 제품을 시작할 때 다시 씁니다.
- **밖으로 연락하지 않습니다.** 설계 연습이므로 공급사나 시험 기관에 문의하거나 견적을 받지 않았습니다. 원가는 공개 자료로 한 어림입니다.

## 폴더

| 폴더 | 내용 |
|---|---|
| `dryer24/` | 24인치 의류 건조기. 최신 설계는 `hp10/` (10 kg 히트펌프), 이전 판은 `cad/`, `detail/`, `hp/`, `hp2/` |
| `dryer27/` | 27인치 히트펌프 건조기 |
| `washer/`, `washer27/` | 24인치, 27인치 드럼 세탁기 |
| `vacuum/` | 무선 스틱 청소기 |
| `knowledge/` | 부서별 규칙·노하우 표준 보관소 |
| `ctq/` | 자동 CTF·CTQ 추출기와 판별 CAD 스냅숏 |
| `bike-abs/` | 자전거용 간이 ABS (잠김 방지 브레이크 장치) |
| `spin-launch/` | 회전 가속 우주 발사체 개념 설계 |
| `space-dc/` | 우주 태양광 데이터센터 위성 |
| `me-skills/` | 기계공학 스킬 사본 (출처: BaratiLab/mechanical-engineering-skills, MIT, [허가 글](me-skills/LICENSE)) |
| 최상위 `*_qa_*`, `qa_rules*`, `supplier_qa_*` | QA 부서 시험 결과와 규칙 |

### 올리면서 뺀 것
- 캐시 (`__pycache__`, `*.pyc`, `*.nbc`, `*.nbi`)
- 안의 파일이 모두 폴더에 그대로 있는 묶음 zip 14개
- `dryer24/hp2_package.zip` (134 MB, GitHub 파일 한도 100 MB 초과). 폴더에 없는 옛 판 파일만 `dryer24/hp2_package_1225_old/` 에 풀어 두었습니다.
- `dryer27/cad/dryer27_assembly.step` (168 MB, 같은 한도)은 압축해 `dryer27/cad/dryer27_assembly.step.gz` 로 올렸습니다. 부품별 STEP은 `dryer27/cad/parts/` 에 있습니다.
