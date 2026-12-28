# 드럼 접지가 떨어졌을 때 수분 판정 모형 (전장, 2026-12-26)
결론과 회로 조건은 ../harness_review.md 의 "접지 확정 값과 답". 결과는 result.txt.
돌리기: 본판 hp10/firmware 의 hp_ctrl.c 와 *.h 를 새 폴더에 복사하고 이 시험을 넣은 뒤
`gcc -DHP_10KG -std=gnu99 -O2 -w -I. test_moist_brush.c hp_ctrl.c -lm -o x && ./x`
모형이며 실제 전극과 빨래로 잰 값이 아니다.
