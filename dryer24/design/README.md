건조기 디자인 부서 D1 외형 제안 (2026-12-26 KST). hp2 CAD 에는 아직 반영 안 됨.
- concept.py <hp2 STEP 폴더> <출력>: 제안 부품 CAD. check_concept.py: 정적 겹침 + 문 각도별 물통·카세트 빼기 검사. check.json: 결과 (현재/제안).
- render.py: Blender(bpy) 렌더. img/: 결과 그림.
- 보고서: https://claude.ai/artifact/QEcSMfhXHBMnJpu5r8XAbu

## D2 (2026-12-26, 제안. 사용자 선택 전)
- concept_d2.py <hp2 STEP> <출력>: D2 CAD. step_d2/ 가 결과
- check_d2.py: 겹침, 문 0~125도, 물통·아래 판 검사. 결과 check_d2.json. 남은 겹침은 조작부 배선(harness_ui) 3곳
- render_d2.py: 세탁실 렌더링. img_d2/ 가 결과. hero=A, hero_ink=B, hero_black=C
- B안의 검은 띠는 렌더 재질로만 나눔 (z 777 위). CAD 부품은 A안과 같음
