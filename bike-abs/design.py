import sys, json; sys.path.insert(0,'.')
from sim import run, SURF, g, R
G=10.0; If=1.0e-4; aref=1.0
Tpre=If*G*aref*g/R
P=dict(G=G, If=If, Tpre=Tpre, theta_trip=0.04, tau_app=0.3, tau_rel=0.01, resid=0.0, knee=0.03, relatch='angle', dt=5e-5, tend=40)
print("Tpre N*mm", round(Tpre*1000,1), "flywheel rpm @35kmh", round(35/3.6/R*G*60/6.283))
def expert(s, v0):
    lo,hi=5,400
    for _ in range(16):
        m=(lo+hi)/2; r=run(s,v0_kmh=v0,Tmax=m,abs_on=False,tend=40,dt=5e-5)
        if r['max_lock']>0.0 or r['flip']: hi=m
        else: lo=m
    return run(s,v0_kmh=v0,Tmax=lo,abs_on=False,tend=40,dt=5e-5)['dist']
out=[]
for v0 in (15,25,35):
  for s in SURF:
    ex=expert(s,v0)
    lk=run(s,v0_kmh=v0,Tmax=400,abs_on=False,tend=40,dt=5e-5)
    a2=run(s,v0_kmh=v0,Tmax=250,**P); a4=run(s,v0_kmh=v0,Tmax=400,**P)
    rec=dict(v0=v0,s=s,expert=ex,locked=lk['dist'],locked_lock=lk['max_lock'],locked_flip=lk['flip'],abs250=a2['dist'],abs400=a4['dist'],lock250=a2['max_lock'],lock400=a4['max_lock'],flip250=a2['flip'],flip400=a4['flip'],hz=round(max(a2['trips']/a2['time'],a4['trips']/a4['time']),1),hzmin=round(min(a2['trips']/a2['time'],a4['trips']/a4['time']),1))
    out.append(rec); print(rec)
# false trigger: normal hard braking without lock
for Tm in (100,150,180):
    r=run('dry',Tmax=Tm,**P); print('dry normal',Tm,'trips',r['trips'],'flip',r['flip'])
json.dump(out,open('design.json','w'))
