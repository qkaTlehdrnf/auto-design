exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
for n in BD:
    q=BD[n]
    if q[1][0]>35 and q[0][0]<125 and q[1][2]>70 and q[0][2]<120 and q[0][1]<16: print(n,[round(float(v),1) for v in (q[0][0],q[1][0],q[0][1],q[1][1],q[0][2],q[1][2])])
c=L('service_cap')
print('마개 단면 (y마다)',[(y,[bb(s)[0:2]+bb(s)[4:] for s in c.intersect(B(30,120,y,y+.1,70,120)).Solids()]) for y in(-1.5,-.8,-.1,.4,.9,1.5,3,5,8)])
for d in(1.5,2.0): print('강판 뒤로',d,'누른 자리 뒤',hit(B(45,101,.8,.8+d,82,108),('front_panel',)))
import subprocess
fp=L('front_panel'); print('앞판 구멍',[bb(s) for s in B(30,130,.1,.7,20,130).cut(fp).Solids()])
import glob
for f in glob.glob(P+'../fasteners.json'): 
    import json; j=json.load(open(f)); print([v for v in (j.items() if isinstance(j,dict) else j) if 'service' in str(v)])
for y in(-1.6,-.6): 
    k=L('kick_flap'); print('덮개 뒷면', [bb(s) for s in k.intersect(B(45,101,-20,5,82,108)).Solids()])
