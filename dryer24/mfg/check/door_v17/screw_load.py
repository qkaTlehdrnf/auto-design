import sys; sys.argv=['x']; exec(open('/root/mfg/check/door_v17/glass_open.py').read().split("if __name__")[0])
s=(26,45,75,105,135,165,195,225,255,285,315,334); C=trim(s)
for g in(1.45,1.8):
  for s25 in(25,35):
    u,w,f,F,_=run(C,g,s25); print(g,s25,'합',round(F),'나사별 (가까운 접촉 몫)',{a:round(sum(f[i] for i in range(N) if min(s,key=lambda b:min(abs(deg[i]-b),360-abs(deg[i]-b)))==a)) for a in s})
