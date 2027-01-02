"""27인치 H01: 회전수 상한 2,800 에 60초 붙는 규칙이 어느 막힘에서 걸리는지. fan27.py 의 식 그대로, 어림"""
import sys; sys.path.insert(0,"/mnt/project-files/dryer27/perf/fan"); sys.dont_write_bytecode=True
import fan27 as F
THR=2780.
def cross(w,q,thr=THR,**k):
    lo,hi=0.,.97
    if F.rpm_at(q,w,lint=0,**k)>=thr: return 0
    for _ in range(30):
        m=(lo+hi)/2
        if F.rpm_at(q,w,lint=m,**k)<thr: lo=m
        else: hi=m
    return 100*hi
for wn,w in F.W:
    print(wn)
    for e in (0,.02,.03,.05):
        q=354*(1+e)/3600; r=F.rpm_at(q,w); print("  풍량 오차 +%d%%: 깨끗 %d rpm 축 %.0f W, H01 막힘 %.0f %%; 빨래 저항 2배면 깨끗 %d"%(e*100,r,F.pt(q,r,w)["shaft_W"],cross(w,q),F.rpm_at(q*1.,w,extra=45)))
    for Q in (354,345,340,330):
        q=Q/3600; r=F.rpm_at(q,w); print("  목표 %d: 깨끗 %d, 입력 %d, 여유 %.1f %%, H01 막힘 %.0f %%"%(Q,r,F.pt(q,r,w)["elec_W"],100*(2780/r-1),cross(w,q)))
    q=.6*354/3600; r0=F.rpm_at(q,w,laundry=False)
    print("  식힘 60 %% 풍량: 깨끗 %d, 비"%r0,["%d%%:%.2f"%(100*l,F.rpm_at(q,w,lint=l,laundry=False)/r0) for l in (.5,.7,.8,.9,.95)])
    p=F.pt(354/3600,F.rpm_at(354/3600,w),w); print("  토크 N·m 깨끗 %.3f, 50%% %.3f"%(p["shaft_W"]/(p["rpm"]*.10472),(lambda z:z["shaft_W"]/(z["rpm"]*.10472))(F.pt(354/3600,F.rpm_at(354/3600,w,lint=.5),w,lint=.5))))
