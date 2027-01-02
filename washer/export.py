"""조립 STEP (부품 이름·색 유지) 과 미리보기 GLB"""
import cadquery as cq, occvol,json,os
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); A=cq.Assembly(name='washer24_W10')
for n in J:
    c=J[n]['color'].lstrip('#'); A.add(cq.importers.importStep(f'{H0}/cad/parts/{n}.step'),name=n,color=cq.Color(*[int(c[i:i+2],16)/255 for i in (0,2,4)]))
A.export(H0+'/cad/washer24_W10.step'); A.export(H0+'/cad/washer24_W10.glb',tolerance=.5,angularTolerance=.3)
