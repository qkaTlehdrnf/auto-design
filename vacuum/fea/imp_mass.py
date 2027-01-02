import re,json,os,time,math
t0=time.time(); src=open('/mnt/project-files/vacuum/cad/build_cad.py').read(); a=src.index('FAN=dict('); b=src.index('DIF=dict('); pre=src[:src.index('# ----------')]
g={'__name__':'x','__file__':'/mnt/project-files/vacuum/cad/build_cad.py'}; exec(pre+src[a:b],g); s,_=g['impeller'](); import cadquery as cq; v=s.val(); I=cq.Shape.matrixOfInertia(v); r=2.81e-6
d=dict(m=v.Volume()*r,Ip=I[2][2]*r,It=(I[0][0]+I[1][1])/2*r,z=v.Center().z,덩이=len(v.Solids()),무효=not v.isValid()); print(d,time.time()-t0); json.dump(d,open(os.path.expanduser('~/w/v/imp_mass.json'),'w')); cq.exporters.export(s,os.path.expanduser('~/w/v/imp.step'))
