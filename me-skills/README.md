# CMU Mechanical Engineering Skills: 설치 및 ABS 적용 점검 (2026-12-04)

출처: https://github.com/BaratiLab/mechanical-engineering-skills (MIT, 커밋 119b1a9)
설치: `npx skills add BaratiLab/mechanical-engineering-skills --all -y` → 33개 모두 설치됨.
이 폴더의 `skills/` 는 설치본 사본입니다 (클라우드 작업 환경은 사라지므로 보관용).
다음에 쓸 때: `skills/` 를 `~/.claude/skills/` 또는 작업 폴더의 `.claude/skills/` 로 복사.

필요 패키지: `pip install scipy matplotlib pandas gmsh scikit-fem cadquery`,
quick-fea 는 추가로 `apt-get install libglu1-mesa libxcursor1 libxinerama1 libxft2`.
LLM API 키는 필요 없음 (에이전트 자신이 판단, 스크립트는 계산만).
query2cad-freecad 는 FreeCAD 가 있어야 해서 이번엔 실행 안 함.

## ABS 부품에 실제로 돌려 본 결과

| 스킬 | 대상 | 결과 |
|---|---|---|
| quick-fea | 단순 외팔보 (도구 검증) | 처짐 0.196 mm vs 손계산 0.195 mm. 도구 정상 |
| quick-fea | cad/parts/sear1_lever.step | **해석 실패 → CAD 결함 발견.** 레버 높이 3 mm 에 지름 3.2 mm 피벗 구멍을 뚫어 레버가 두 조각(20 mm³ + 158 mm³)으로 끊겨 있음 (build_cad.py 142행). |
| machine-element-sizing spring | 축방향 스프링 (선경 0.8, 평균경 19, 유효 5권) | 스프링 지수 C = 23.8 로 권장 범위 4~12 초과 (너무 무르고 좌굴/제작 문제). 응력 여유는 충분 (10배). |
| machine-element-sizing gear | 피니언 20T, 모듈 1, 폭 3 mm | 가정 토크 300 N·mm, 2800 rpm, POM(Sy 60 MPa) 기준 안전율 1.3 (목표 2), 치폭도 권장 9.4 mm 미만. **토크와 재질은 내가 가정한 값**이라 확정 아님. |
| tolerance-stackup, design-review-package, material-selection | 예제 데이터 | 정상 실행 |

## ABS 설계에 쓸 만한 스킬
- 바로 유용: quick-fea, machine-element-sizing, tolerance-stackup (시어 걸림량), design-review-package (FMEA), dfm-review, agentscad-fdm-dfam (3D 프린팅용 수정), material-selection
- 프로젝트 목표(자동 설계)에 참고: cadsmith-text-to-cad (말 → CAD + 자동 검증 루프), parametric-part-cad, engineering-calc-report
- 관련 적음: 금속 적층제조(LPBF), 로켓, CFD, 격자 구조 등 연구 특화 스킬
