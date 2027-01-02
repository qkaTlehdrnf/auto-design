import sys,os,math
sys.path.insert(0,'/mnt/project-files/dryer24/hp10');sys.dont_write_bytecode=True;os.chdir('/mnt/project-files/dryer24/hp10')
import perf_air as P
Q=285/3600
def rpm_at(Q,**k):
    need=sum(P.system(Q,**k).values());lo,hi=800,6000
    for _ in range(60):
        m=(lo+hi)/2
        if P.fan_dp(Q,m)[0]<need: lo=m
        else: hi=m
    return m,need
def q_at(rpm,**k):
    lo,hi=.005,.15
    for _ in range(60):
        m=(lo+hi)/2
        if P.fan_dp(m,rpm)[0]>sum(P.system(m,**k).values()): lo=m
        else: hi=m
    return m
def sh(Q,rpm): 
    dp,phi,_=P.fan_dp(Q,rpm);return Q*dp/P.fan_eff(phi)
ref,_=rpm_at(Q);refs,_=rpm_at(Q,laundry=False)
s=79/sh(Q,ref)
print('기준',round(ref),round(refs),'축 배율',round(s,3))
for nm,k in(('깨끗',{}),('린트50',dict(lint=.5)),('60',dict(lint=.6)),('70',dict(lint=.7)),('80',dict(lint=.8)),('80+스펀지50',dict(lint=.8,sponge_clog=.5))):
    r,dp=rpm_at(Q,**k);w=s*sh(Q,r);o=''
    if w>100:
        lo,hi=1000,r
        for _ in range(50):
            m=(lo+hi)/2;q=q_at(m,**k)
            if s*sh(q,m)>100: hi=m
            else: lo=m
        o=f'-> 100W: {m:.0f} rpm, {q*3600:.0f} m3/h, 비 {m/refs:.3f}, T={100/(m*math.pi/30):.3f}'
    print(nm,f'{r:.0f} rpm {dp:.0f} Pa 축 {w:.0f} 비 {r/refs:.3f} T={w/(r*math.pi/30):.3f}',o)
