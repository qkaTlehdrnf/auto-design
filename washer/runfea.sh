cd /root/w; python3 fea/tub.py 7 > fea/tub.log 2>&1
python3 fea/rotor.py 4.2 > fea/rm.log 2>&1; cd fea; (time OMP_NUM_THREADS=4 timeout 900 ccx rotor) > ccx.log 2>&1; cd ..; python3 fea/rotor_post.py > fea/rotor.log 2>&1
(python3 fea/cabinet.py cab_alone > fea/cab1.log 2>&1 &  python3 fea/cabinet.py cab_stack > fea/cab2.log 2>&1; wait)
