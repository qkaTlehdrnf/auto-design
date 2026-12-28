# 철심 레일 자석 독립 검증 (NGSolve 3D/2D)
순서: mag3d.py 2d, sweep2d.py, final3d.py A 1.9 .05 1 / C 1.9 .06 0, loss.py, collect.py, fig.py. 결과 results.json.
주의: 끝부분 와전류 손실은 정자장 해의 표면장으로 계산한 1D 확산 추정이며, 과도 3D 와전류 해석이 아님. loss.py와 fig.py는 /home/user/w/ver/A.npz(표면장, final3d.py가 만듦)를 읽음.
