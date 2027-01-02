"""물이 가득 찬 수조의 처짐과 앞뒤 기울기: 스프링 4 + 댐퍼 멈춤 (40 mm) 4. 물 중심은 수조 안 모양의 평균."""
import numpy as np, json
from spec import *
K=K_SPR*2/1000            # 앞 쌍, 뒤 쌍 N/mm
W=1560.0                  # 더해진 물 (N), 스프링만이면 52 mm
out={}
for yw in (365,385,405):
    z=np.zeros(2); ks=400.0
    for it in range(200):
        A=np.zeros((2,2)); b=np.array([W,W*(yw-Y0)]) if (Y0:=sum(Y_SP)/2) else 0
        for y in Y_SP: r=np.array([1,y-Y0]); A+=K*np.outer(r,r)
        for y in Y_DM:
            r=np.array([1,y-Y0])
            if r@z>40: A+=ks*np.outer(r,r); b=b+ks*40*r
        n=np.linalg.solve(A,b)
        if np.abs(n-z).max()<1e-6: break
        z=.5*z+.5*n if it>20 else n
    st=[round(max(0,ks*((z@[1,y-Y0])-40))/2) for y in Y_DM]
    out[yw]=dict(sag=round(z[0],1),deg=round(np.degrees(z[1]),2),y90=round(z@[1,90-Y0],1),y670=round(z@[1,670-Y0],1),stop_N_each=st,it=it); print(yw,out[yw])
json.dump(out,open('calc/flood.json','w'))
