import json
from mech3d import run
cases=[('dry',0,120),('dry',0,200),('wet',0,150),('gravel',0,150),('ice',0,150),('dry',100,150),('wet',60,150),('dry',150,150)]
out=[]
for s,Tf,Tr in cases:
    a=run(s,wheel_pos='rear',Tfront=Tf,Tmax=Tr,t_end=15,record_every=1000)
    n=run(s,wheel_pos='rear',Tfront=Tf,Tmax=Tr,t_end=15,record_every=1000,abs_on=False)
    row=dict(surface=s,Tfront=Tf,Trear=Tr,abs_dist=a['dist'],abs_trips=a['trips'],abs_lock=a['max_lock'],no_dist=n['dist'],no_lock=n['max_lock'],delays=a['delays_ms'][:4])
    out.append(row); print(row,flush=True)
# false trigger check: rear moderate braking without lock on dry, and stationary
for Tr in (40,60):
    a=run('dry',wheel_pos='rear',Tmax=Tr,t_end=8,record_every=1000); print('dry rear',Tr,'trips',a['trips'],'lock',a['max_lock'],'dist',a['dist'])
a=run('dry',wheel_pos='rear',Tmax=200,stationary=True,t_end=2,record_every=1000); print('stationary trips',a['trips'])
json.dump(out,open('rear.json','w'))
