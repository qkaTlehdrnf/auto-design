#!/bin/sh
# 본판을 임시 폴더에 새로 복사해 test_all.sh 를 돌린다. 원본은 안 건드림
# 12-26 21:14 부터 fw_patch10 은 본판에 합쳐졌다. fw_patch10/merged 를 다시 덮으면 설계가 그 뒤에 고친 예약·원격 코드가 사라지므로 덮지 않는다
set -e
E=$(cd "$(dirname "$0")/.." && pwd); D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
cp -r "$E"/../hp10/firmware/. "$D"
cp "$E"/../service/codes/test_reach.c "$E"/../service/codes/test_codes.c "$E"/../service/codes/gen_codes.py "$E"/../service/codes/*.csv "$D"/ext/service/
cd "$D"; sh test_all.sh
