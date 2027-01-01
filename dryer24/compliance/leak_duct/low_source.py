import re
s=open('/mnt/project-files/dryer24/compliance/leak_duct/duct_compare.py').read()
s=s.split("for nm,op in")[0]
exec(s)
L.OPEN_CAB[:]=new
for m,zs,mode in((70,225,'stop'),(70,60,'stop'),(112,225,'stop'),(112,60,'stop'),(112,60,'run')):
    c,ce,ze,h,sn=L.run(m,zs,mode,dt=1.0);w=np.max([a for a,_ in sn],axis=0)*100
    print(m,zs,mode,'0.85 넘는 높이',L.zc[w>.85].max() if (w>.85).any() else None,{z:round(float(np.interp(z,L.zc,w)),2) for z in(25,60,100,150,200,250,290)},flush=True)
