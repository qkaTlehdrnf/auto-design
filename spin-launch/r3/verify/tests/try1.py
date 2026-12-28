from dyn5 import *
import time
print('EXPO',EXPO,'FC',FC/1e6,'I_A',1.9*(FC/(-strip(-.1,0.,0.,.024)[0]*LEFF))**(1/EXPO))
z=np.zeros((1,8))
for nm,a in dict(nom=(0,0,0),nocmd=(4,0,0),one=(0,.5,1),two=(0,.5,2),loss=(1,0,0)).items():
    for sd in range(3):
        t=time.time(); r=sim(sd,a[0],a[1],a[2],5e-4,.95,.001745,1155.,0.,z); print(nm,np.round(r,4),round(time.time()-t,2))
rec=np.zeros((2200,8)); sim(0,0,0.,0,5e-4,.95,.001745,1155.,0.,rec); print(np.round(rec[::120],4))
