"""돌출면 바깥 모서리를 0.3 m 더 넓힌 최종 윤곽(L2, T2) 직접 해석"""
from s5_final_map import *
B=.3
T2=rail_poly(-1.3,S+1.3,D,[(-W1/2-B,S+W1/2+B)],TH); L2=rail_poly(-1.3,S+1.3,D,[(-W1/2-B,W1/2),(S-W1/2,S+W1/2+B)],TH)
def j2(a):
    k,z,o=a; SetNumThreads(1); return dict(k=k,z=z,dx=0,phi=0,h=.025,o=o,**solve({'T2':T2,'L2':L2}[k],1.87e6,z,h=.025,ho=o))
if __name__=='__main__':
    Z=[-1.,-.85,-.7,-.55,-.4,-.3,-.2,-.1,0,.1,.2,.3,.45,.6,.75,.9,1.05,1.15,1.2,1.23,1.25]
    with Pool(2) as p: r=p.map(j2,[(k,z,2) for k in('L2','T2') for z in Z],chunksize=3)
    json.dump([d for d in json.load(open('final_map.json')) if d['k'] not in('T2','L2')]+r,open('final_map.json','w'))
    for d in r: print(d['k'],d['z'],round(d['Fx'],3),round(d['Fz'],3),round(d['M'],3))
