import cadquery as cq,numpy as np
from scipy.integrate import quad
d='/mnt/project-files/dryer24/design/step_d2_hp10/'
for n in('filter2_lips_free','filter2_lips'):
    o=min(cq.importers.importStep(d+n+'.step').val().Solids(),key=lambda s:s.BoundingBox().ymin)
    f=o.intersect(cq.Workplane().box(20,20,.02).translate((434+4,17,143.3)).val()).faces() if False else o.intersect(cq.Solid.makeBox(14,20,.02,cq.Vector(434,8,143.3)))
    fa=[q for q in f.Faces() if abs(q.normalAt().z)>.9][0]
    print(n,len(f.Solids()),[(round(v.X-436,2),round(v.Y,2)) for v in fa.outerWire().Vertices()])
    for x in(1,3,4,5,5.5,6,6.5):
        c=o.intersect(cq.Solid.makeBox(.02,20,.02,cq.Vector(436+x,8,143.3)))
        if c.Volume()>0:b=c.BoundingBox();print('  바깥',x,'y',round(b.ymin,2),round(b.ymax,2))
mu,W,dp=1.8e-5,.96,140.;den=.62*(2*dp/1.2)**.5
def A(gap,a,b):      # 점성 저항과 구멍 저항을 이음 (제곱합)
    I=quad(lambda x:1/gap(x)**3,a,b,points=[0] if a<0<b else None,limit=200)[0]*1e6      # 1/mm3*mm -> m^-2
    v=dp*W/(12*mu*I)/den*1e6;o=W*1e3*min(gap(x) for x in np.linspace(a,b,201));return v,1/(1/v**2+1/o**2)**.5
for h in(.05,.07):
    print('물결',h)
    print('  옛 끝 0.7 나란함',[round(q) for q in A(lambda x:h,0,.7)],' 발 1.5 나란함',[round(q) for q in A(lambda x:h,0,1.5)])
    for off in(.5,1.):
        th=np.radians(7.5*off);print('  눌림이',off,'다름, 기울기',7.5*off,'도: 끝 0.7',[round(q) for q in A(lambda x:h+th*x,0,.7)],'납작 발',[round(q) for q in A(lambda x:h+th*x,0,1.5)],end=' ')
        for R in(6,10):
            s=min(R*np.sin(th),.75);print('볼록 R',R,[round(q) for q in A(lambda x:h+x*x/2/R,-.75-s,.75-s)],end=' ')
        print()
print('=== 7차 자유 모양 그대로: 2.0 눌리면 발이 15도 기울어 닿음')
th=np.radians(15)
for h in(.05,.07): print(h,'납작 발 15도',[round(q) for q in A(lambda x:h+th*x,0,1.5)])
for R,w in((10,1.5),(10,2.0),(8,2.0)):
    for h in(.05,.07):
        r=[]
        for off in(0,.5,1.):
            s=min(R*np.sin(np.radians(7.5*off)),w/2);r.append(round(A(lambda x:h+x*x/2/R,-w/2-s,w/2-s)[1]))
        print('볼록 R',R,'폭',w,'물결',h,'눌림 차이 0/0.5/1.0:',r)
