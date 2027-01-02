# 마지막 검사 모음: 파일마다 /tmp/r/<이름>.txt
mkdir -p /tmp/r; cd "$(dirname "$0")"
printf '%s\n' check "hold" scrhit screws heads doorswing "posecheck 1.2" disp_out "svc2 /tmp/svc_access.py" cost export gasket | xargs -P3 -I{} sh -c 'set -- {}; n=$1; shift; timeout 900 python3 $n.py $@ > /tmp/r/$n.txt 2>&1; echo "$n 끝 $?" >> /tmp/r/done.txt'
python3 full.py > /tmp/r/full.txt 2>&1; timeout 900 python3 posecheck.py 1.0 full > /tmp/r/posefull.txt 2>&1; echo posefull >> /tmp/r/done.txt
