# 본체(앞판)만 옮김. SY>0 = 앞판이 뒤로 = 문이 앞판에서 멀어짐. 문에 고정된 막이·받침은 그대로
job(){ SX=$1 SY=$2 DIR=$3 MOVE=$4 python3 probe.py s > sh_$1_$2_$3_$4.log 2>&1; }
export -f job
{ for v in "0 .4" "0 .75" "0 -.4" "0 -.75" "0 1.1" ".4 0" "-.4 0" ".75 0" "-.75 0"; do for d in open close; do echo $v $d body; done; done; } | xargs -P 4 -L1 bash -c 'job $0 $1 $2 $3'
