# 모터 예제 코드의 사용 조건 (전장, 2026-12-26. 공개 문서만, 법률 판단 아님)

| 대상 | 공개 문서에서 확인한 것 | 상태 |
|---|---|---|
| RX Driver Package (주변 장치 드라이버, BSP, Smart Configurator 생성 코드, QE 도구) | GitHub renesas/rx-driver-package 의 README 와 license.md: BSD-3-Clause. 1.46 이하는 MIT | 확인. 저작권 문구를 제품 문서에 넣으면 제품에 쓸 수 있다고 적힘 |
| "Renesas Middleware" | 같은 표에 BSD-3-Clause | 모터 라이브러리 모듈이 여기 들어가는지는 **미확인** |
| 센서리스 벡터 제어 예제 (응용 노트 R01AN6858, RX26T 지원) | 소개에 "참고용이며 동작을 보장하지 않는다". 사용 조건 문구는 읽은 범위에서 못 찾음 | **미확인.** 내려받은 압축 파일의 소스 머리말을 봐야 함 |
| 예제에 딸린 미리 만든 라이브러리 (.lib) | 못 봄 | 미확인. 고칠 수 없고 재배포 조건이 다를 수 있음 |

- 지금 우리 코드에 르네사스 예제에서 가져온 줄은 없다. RX26T 코드는 아직 쓰지 않았다.
- 확인 전 원칙: 예제는 읽고 비교하는 데만 쓰고 제품 코드에 붙여 넣지 않는다. 드라이버 (BSD-3) 는 써도 되고, 저작권 문구 목록을 처음부터 만든다. BSD-3 에는 특허 허락 문구가 없다.
- 르네사스에 물을 것 (사용자 승인 뒤): 예제 소스와 .lib 를 고쳐 양산품에 넣어도 되는지, 르네사스 칩 전용 조건인지, 특허 허락 범위, 클래스 B 자가 시험 라이브러리 조건.

출처: https://github.com/renesas/rx-driver-package , https://github.com/renesas/rx-driver-package/blob/master/license.md , https://www.renesas.com/en/document/apn/sensorless-vector-control-permanent-magnet-synchronous-motor-mck-rev120
