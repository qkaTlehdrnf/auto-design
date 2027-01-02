"""27인치: 풍량 목표 340, 회전수 상한만으로 입력 160 W 를 지키는지. fan27.py 식, 어림"""
import sys; sys.path.insert(0,"/mnt/project-files/dryer27/perf/fan"); sys.dont_write_bytecode=True
import fan27 as F
def at(cap,w,l,e=0.,**k):
    q=340*(1+e)/3600; n=F.rpm_at(q,w,lint=l,**k)
    if n>cap: n=cap; q=F.q_at(cap,w,lint=l,**k)
    return n,q*3600,F.pt(q,n,w)["shaft_W"]
if __name__=="__main__":
  for cap in (2800,2780,2760,2740):
    for nm,w in F.W:
        L=[i/100 for i in range(0,97)]; best=max(((at(cap,w,l)[2]),l) for l in L); h=next(l for l in L if at(cap,w,l)[0]>=cap-20)
        c=F.rpm_at(340/3600,w); print(cap,nm[:5],"축 최대 %.0f W (막힘 %d%%), 입력 효율.78 %.0f / .80 %.0f; 깨끗 %d 여유 %.1f%%; H01 %d%%; +5%%기계 깨끗 %d, 빨래 저항 2배 %d; 80%% 풍량 %.0f, 95%% %.0f"%(best[0],best[1]*100,best[0]/.78,best[0]/.8,c,100*((cap-20)/c-1),h*100,at(9999,w,0,.05)[0],at(9999,w,0,extra=45)[0],at(cap,w,.8)[1],at(cap,w,.95)[1]))
  # 입력 상한 160 W 를 함께 둘 때: 입력에 먼저 걸려 회전수가 상한-20 에 못 가는 막힘 구간
  for nm,w in F.W:
    z=[]
    for i in range(0,97):
        n,q,s=at(2800,w,i/100)
        if s/.78>160:
            lo,hi=1500,n
            for _ in range(40):
                m=(lo+hi)/2; qq=min(F.q_at(m,w,lint=i/100),q/3600); 
                if F.pt(qq,m,w)["shaft_W"]/.78>160: hi=m
                else: lo=m
            if lo<2780: z.append((i,round(lo)))
    print(nm[:5],"입력에 먼저 걸림:",z[:1],z[-1:])
