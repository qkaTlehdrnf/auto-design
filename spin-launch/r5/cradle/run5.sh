#!/bin/bash
# 비상 접촉의 동적 하중(dyn_contact.py): 사용 bash run_dyn.sh TAG m|h oa|ob|ia|ib '<두께 json 조각>'
# 5번째 인자 b를 주면 응력 대신 좌굴(h 60, 본체는 리브 사이가 이미 요소 4칸. 메모리 15 GB 한계)
# 주의: NT(코어 수)는 1로 둘 것. 여러 코어 SPOOLES는 한 칸만 튀는 변위와 가짜 좌굴 배율을 냈음(2026-12-25)
# o = 바깥 레일(가속 1.25배), i = 안쪽 멈춤 띠(가속 0.73배). a, b = 접촉력이 뒤쪽/앞쪽 끝으로 쏠림(끝에서 평균의 약 1.6배)
cd "$(dirname "$0")"
B='"yoff":1650,"ext":1900.0,"ra":38,"rk":80,"rows":[151.0,94.5,58.5,98.6],"trim":[0,0,0,0,0,0,0,-0.14]'
if [ $2 = m ]; then X='"mc":3.06,"mstrap":0.10'; S=0.0490; C=6.2e6; else X='"mc":10.7'; S=-0.0268; C=10.7e6; fi
if [ ${3:0:1} = n ]; then G=1373000; DA=0; DB=0; C=0; SH=; elif [ ${3:0:1} = o ]; then G=1720000; DA=0.41; DB=0.29; SH=',"sh":[548,698]'; else G=1000000; DA=0.2; DB=0.28; C=-$C; SH=; fi
[ ${3:1:1} = a ] && D=-$DA || D=$DB
BK=; T=$1$3; [ "$5" = b ] && BK=',"buckle":1,"h":'${HB:-60}',"ny":1,"nyx":1' && T=$1$3b
S=$(python3 -c "print(round($S+$D,4))")
python3 warm_r5.py "{$B,$X,\"nthr\":${NT:-1},\"g\":$G,\"slope\":$S,\"contact\":$C$SH,$4$BK}" $T > /tmp/$T.log 2>&1
