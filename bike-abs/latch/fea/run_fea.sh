#!/bin/bash
# 새 래치 부품 응력 해석 (CMU quick-fea 스킬). 단위 mm, N, MPa.
FEA=/home/user/.agents/skills/quick-fea/scripts/fea.py
P=/mnt/project-files/bike-abs/cad/parts
r(){ out=$1; shift; timeout 900 python3 -I $FEA "$@" --out $out > $out.json 2>/dev/null; python3 -c "import json; r=json.load(open('$out.json')); s=r['static']; print('$out', r['mesh']['elements'],'el | disp',round(s['max_disp_mm'],4),'| vmmax',round(s['max_von_mises_MPa'],1),'| p99',round(s['p99_von_mises_MPa'],1),'| eq%',round(s['equilibrium_error_pct'],3))" 2>/dev/null || echo "$out failed"; }
# 2단 레버: 피벗 구멍 + 꼬리 접촉면 고정, 롤러 축 구멍에 +X 800 N
for h in 0.8 0.55; do r sear2_h$h $P/sear2_lever.step --E 205000 --nu 0.29 --fix "((x[0]-40)**2+(x[2]-58)**2 < 2.6**2) | ((x[0] < 36.501) & (x[2] > 67.5))" --load "(x[0]-55.2)**2+(x[2]-57.5)**2 < 2.1**2" --force=800,0,0 --size $h; done
# 앵커+톱니: 배럴 자리 +X 벽 고정, 톱니 면(롤러 닿는 띠)에 -X 800 N
for h in 0.8 0.55; do r anchor_h$h $P/cable_anchor_slider.step --E 205000 --nu 0.29 --fix "(x[0] > 56.99) & (x[0] < 57.01)" --load "(x[0] > 50.199) & (x[2] > 56.5) & (x[2] < 58.5)" --force=-800,0,0 --size $h; done
# 1단 레버: 피벗 구멍 고정, 롤러 축 구멍에 -X 38 N (사점 하중) + 트리거 반력은 작아 생략
for h in 0.5 0.35; do r sear1_h$h $P/sear1_lever.step --E 205000 --nu 0.29 --fix "(x[0]-19)**2+(x[2]-68.5)**2 < 1.6**2" --load "(x[0]-33)**2+(x[2]-68.5)**2 < 1.6**2" --force=-38,0,0 --size $h; done
