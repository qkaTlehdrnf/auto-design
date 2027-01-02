cd /home/user/w5/src
TH='"tb":6,"ts":2.4,"td":2.1,"tr":8,"ti":10,"fex":1,"ydb":[-5950,4000],"pd":6,"bh":5,"te":16,"et":5,"tp":1'
for c in ob oa; do bash run5.sh d m $c "$TH" b; done
for c in ob oa ib ia n; do bash run5.sh d m $c "$TH,\"h\":48"; done
for c in ib ia n; do bash run5.sh d m $c "$TH" b; done
echo done > lane5.done
