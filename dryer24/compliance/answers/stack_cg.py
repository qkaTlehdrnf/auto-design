import json,re,sys,math
sys.path.insert(0,'/tmp')
src=open('hp10/tools/weight_table.py').read().split("tot = sum")[0].replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))","'/mnt/project-files/dryer24/hp10'")
exec(src)
import cadquery as cq,os
P0='/mnt/project-files/dryer24/hp10/out/parts/';S=[0,0,0,0];door=[0,0,0,0];miss=0
for kg,n in rows:
    if kg<.02:continue
    b=P[n].get('bbox');f=P0+n+'.step';c=None
    try:
        s=cq.importers.importStep(f).val();c=cq.Shape.centerOfMass(s) if len(s.Solids())==1 else cq.Compound.makeCompound(s.Solids()).Center();c=c.toTuple()
    except Exception as e:miss+=kg;continue
    T=door if n.startswith(('door','glass','hinge_m')) and 'hall' not in n and 'catch' not in n else S
    T[0]+=kg
    for i in range(3):T[i+1]+=kg*c[i]
g=lambda T:[round(T[0],2)]+[round(v/T[0],1) for v in T[1:]] if T[0] else T
print('본체',g(S),'문',g(door),'못 읽음',round(miss,2)); json.dump([S,door],open('/tmp/cg.json','w'))
