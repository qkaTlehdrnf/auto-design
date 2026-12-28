"""선정 윤곽의 최종 힘 지도: w=1.2, S=2.5, 홈 40 mm, 뒤판 0.7 m. T=이송(매끈), L=고정(차로별 돌출면), 간격과 롤 민감도, B 이탈 뒤 A의 잔류 인력."""
from fem2d import *
from multiprocessing import Pool
W1,S,D,TH=1.2,2.5,.04,.7
T=rail_poly(-1.0,S+1.0,D,[(-W1/2,S+W1/2)],TH); L=rail_poly(-1.0,S+1.0,D,[(-W1/2,W1/2),(S-W1/2,S+W1/2)],TH); A=rail_poly(-1.0,1.0,0,None,.4)
RT=[(XF0-D-TH,-1.0,XF0-D,S+1.0),(XF0-D,-W1/2,XF0,S+W1/2)]
def j(a):
    k,z,dx,phi,h,o=a; SetNumThreads(1); return dict(k=k,z=z,dx=dx,phi=phi,h=h,o=o,**solve({'T':T,'L':L,'A':A}[k],1.87e6,z,dx,phi,h=h,ho=o))
if __name__=='__main__':
    Z=[-.4,-.3,-.2,-.1,-.05,0,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.08,1.15,1.2,1.23,1.25]
    q=[(k,z,0.,0.,.025,3) for k in 'TL' for z in Z]
    q+=[('L',z,dx,0.,.025,3) for z in(0,.5,1.25) for dx in(-.03,-.015,.015,.03)]
    q+=[('L',z,0.,p,.025,3) for z in(0,.5,1.15) for p in(-.01,.01)]
    q+=[('A',z,0,0,.025,3) for z in(2.2,2.35,2.5)]+[('L',z,0,0,.015,3) for z in(1.15,.6,0)]
    with Pool(2) as p: r=p.map(j,q,chunksize=4)
    json.dump(r,open('final_map.json','w'))
    for d in r: print(d['k'],d['z'],d['dx'],d['phi'],d['h'],round(d['Fx'],3),round(d['Fz'],3),round(d['M'],3))
