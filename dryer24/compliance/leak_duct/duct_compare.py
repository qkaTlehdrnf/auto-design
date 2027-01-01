import numpy as np,sys,os
# 캐비닛 공기 0.118 m3 를 높이에 고르게 둔 대신 면적 (원 복셀 파일 없음), 원 결과와 먼저 맞춰 봄
if not os.path.exists('/tmp/leak_reg.npz'):
    nz=165;n=int(0.118/(0.825*25e-6));r=np.zeros((n,1,nz),bool);r[:,:,1:]=True;np.savez('/tmp/leak_reg.npz',reg=r)
sys.path.insert(0,'/mnt/project-files/dryer24/hp10/r290_leak');sys.dont_write_bytecode=True
import leak_sim as L
base=list(L.OPEN_CAB)
rest=base[8:]
new=[(83+15*i,47e-4/8) for i in range(8)]+rest
for nm,op in(('원 구멍',base),('막힌 통',new)):
    L.OPEN_CAB[:]=op
    for m,zs,mode in((70,225,'stop'),(112,225,'stop'),(112,225,'run')):
        c,ce,ze,h,sn=L.run(m,zs,mode,dt=1.0);w=np.max([a for a,_ in sn],axis=0)*100
        over=L.zc[w>.85].max();print(nm,m,mode,'0.85 넘는 높이',over,{z:round(float(np.interp(z,L.zc,w)),2) for z in(25,60,100,150,200,250,290,340,538)},flush=True)
