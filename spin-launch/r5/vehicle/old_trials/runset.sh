#!/bin/bash
# runset.sh TAG '추가 JSON(중괄호 없이)' 경우들... : 한 번에 3개씩
T=$1;X=$2;shift 2;cd $(dirname $0)
for c in "$@"; do while [ $(jobs -rp | wc -l) -ge ${NJ:-3} ];do sleep 1;done; ( python3 veh.py $c ${T}_$c "{$X}" > ${W:-/home/user/w5}/o_${T}_$c.txt 2>&1 ) & done; wait
for c in "$@"; do echo "== $c"; grep -v 접촉 ${W:-/home/user/w5}/o_${T}_$c.txt|sed 's/.*"stage1_dry/"stage1_dry/'; done
