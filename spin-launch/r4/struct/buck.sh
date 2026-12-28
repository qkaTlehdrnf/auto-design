#!/bin/bash
# 좌굴 (비상 접촉 하중에서). 사용: bash buck.sh TAG m|h '<두께>'
cd "$(dirname "$0")"
B='"yoff":1650,"ext":1900.0,"ra":38,"rk":80,"rows":[151.0,94.5,58.5,98.6],"g":1575000.0,"nthr":1,"ydb":[-4700,-1800],"trim":[0,0,0,0,0,0,0,-0.14],"buckle":1'
if [ $2 = m ]; then X='"mc":3.2,"slope":-0.0523,"contact":6.2e6'; else X='"mc":10.7,"slope":-0.0268,"contact":10.7e6'; fi
python3 warm_r4.py "{$B,$X,\"sh\":[548,698],$3}" $1 > /tmp/$1.log 2>&1
