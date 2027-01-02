# 원형 가속 우주 발사 시스템 (여기부터 읽기)
- 현재 기준 치수: baseline.md (맨 위 r5 표, 그다음 r4.7, 아래는 폐기된 r3). 이전 판: r0/, r1/baseline_r1.md, r2/baseline_r2.md
- 결정, 이유, 버린 안, 실패 기록: LOG.md (항목 D1~D97)
- 보고서: https://claude.ai/artifact/WBpFb1vHCQ64X85aKCgNGv
- **r5/README.md: 발사체 본체, 안감, 요람 보강, 남은 문제, 경제성 (2027-01-02, QA 검토 전)**. CAD는 cad/r5/ (vehicle_r5.step 발사체, spin_launch_r5.step 전체)
- 3D 모델: https://claude.ai/artifact/MYWjnXuFMoMuydQE5U5kjb , STEP과 그림: cad/ (원본 글 파일 cad/partdown_source)
- 계산: calc/(방식 비교, r2 수치), flight/(궤도 투입), aero/(CFD, 안정성, 최종 페이로드), accel/(가속, 제어, 분기, 경사로), accel/verify/(3D 자기장 독립 검증), fea/(응력)
- r3/: 2차로 분기(switch), 독립 검증(verify), 썰매 구조(struct), 비상 레일과 제동(safety)
- r3/qa: QA용 실행 묶음과 고장 형태별 재계산. spin_launch_qa_inputs_r3.zip에 필요한 파일을 모두 모음
- r3/gapctl: 가속 중 간격 제어기 고장과 코일 회로 상실, 공개 고장률 자료
- r3/force_exp: 힘-전류 관계 2D/3D, r3/ctrlpower: 간격 제어 전력과 무게
- r4/struct/: r4.7 요람, 코일 상자, 링크 응력 해석과 구조 무게 되먹임(지름 6.4 km). cad/r4_7/: 새 CAD(STEP, 원본). r4_6은 앞쪽 끝 리브 좌굴로 폐기. cad/의 나머지는 r3, r4_4는 좌굴로, r4_5는 안쪽 접촉으로 폐기
- r4/: 새 크기 비교, 자속 보존, 고장 동역학. r4/README.md부터
- program/: 비용(cost.py), 위험표(fmea.csv), 요약(summary.md)
- 다음 과제: r5의 QA 독립 확인(요람 oa 탄소성 붕괴 먼저) -> 제어 전원 전체 상실 대책(벽 고정 코일 후보) -> 넓힌 코일 자리와 끝 링크를 CAD에 반영 -> 티타늄 고리 여유 -> 고체 질소 층과 링크 크리프 시험 계획 -> 얇은 레일로 비용 절감 -> 탁상 시험기
주의: 전부 계산값이며 실물 시험은 없음. STEP은 제작 전에 자격 있는 기술자의 검토가 필요함.
