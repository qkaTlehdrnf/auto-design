# 통: 매달린 각도, 창이 보이는지 (문 부품 빼고 눈에서 창까지 빛을 쏨), 손가락 자리
import trimesh,numpy as np,glob,os,math
H=os.path.dirname(os.path.abspath(__file__)); B=H+"/parts/"; D=H+"/../out/parts/"
b=trimesh.load(B+"lint_bin.stl"); print("물샘 없는 메시",b.is_watertight)
c=b.center_mass; py,pz=32.5,333
for n,m,cy,cz in(("빈 통",0,0,0),("보풀 23 g 고르게",23,23,290)):
    M=b.volume/1000+1.4; y=(c[1]*M+m*cy)/(M+m); z=(c[2]*M+m*cz)/(M+m)
    print(n,"무게 중심 y%.1f z%.1f -> 열린 면이 위로 %.0f도"%(y,z,math.degrees(math.atan2(py-y,pz-z))))
ms=[]
for f in glob.glob(D+"*.stl"):
    k=os.path.basename(f)[:-4]
    if k.startswith(("door_","glass","FAST__")) or k in("lint_housing","lint_filter","lint_filter_magnet","hp_module_upper"): continue
    m=trimesh.load(f); lo,hi=m.bounds
    if lo[1]<130 and hi[2]>330: ms.append((k,m))
w=trimesh.util.concatenate([m for _,m in ms]+[trimesh.load(B+"lint_housing.stl"),b])
for eye in ((300,-350,1550),(300,-200,1300),(250,-100,900)):
    for x0 in range(168,400,24):
        if 254<x0+10<346: continue
        P=np.array([(x,y,329.3) for x in np.linspace(x0+2,x0+22,5) for y in np.linspace(15,31,5)]); d=np.array(eye)-P
        L=np.linalg.norm(d,axis=1); hit=np.zeros(len(P),bool)
        loc,ri,_=w.ray.intersects_location(P,d/L[:,None],multiple_hits=False)
        hit[ri]=True; print(eye,"x",x0,"보이는 몫 %d%%"%round(100*(~hit).mean()),end=" | ")
    print()
