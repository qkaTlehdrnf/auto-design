cd /home/user/w5/src
R='"h":30,"nth":36'
for c in contact meop spin spinbrake; do python3 veh.py $c r_$c "{$R}" > o_r_$c 2>&1; done
for c in exit burn; do python3 veh.py $c r_$c "{$R,\"buck\":1}" > o_r_$c 2>&1; done
echo done > fin.done
