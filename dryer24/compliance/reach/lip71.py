# 오른 옆판 위 턱 (0.8 mm, x584.2~600, y13.3~, 구석 직각으로 단순화) 과 밀어 거는 걸이의 응력. 선형 탄성, 2차 육면체.
import numpy as np, sys
from skfem import *
from skfem.models.elasticity import linear_elasticity, lame_parameters
from skfem.helpers import *
def run(xs,ys,zs,keep,fix,load,F,box=None,name=''):
    m=MeshHex.init_tensor(np.array(xs),np.array(ys),np.array(zs)); c=m.p[:,m.t].mean(1)
    m=m.restrict(np.nonzero(keep(c))[0]); e=ElementVector(ElementHex2()); B=Basis(m,e)
    la,mu=lame_parameters(2.05e5,.3); K=linear_elasticity(la,mu).assemble(B)
    fc=m.facets_satisfying(load,boundaries_only=True); fb=FacetBasis(m,e,facets=fc)
    A=Functional(lambda w:1+0*w.x[0]).assemble(fb)
    b=LinearForm(lambda v,w:F/A*v[2]).assemble(fb)
    D=B.get_dofs(m.facets_satisfying(fix,boundaries_only=True)).all()
    u=solve(*condense(K,b,D=D)); U=B.interpolate(u); g=U.grad; s=np.zeros_like(g); tr_=g[0,0]+g[1,1]+g[2,2]
    for i in range(3):
        for j in range(3): s[i,j]=mu*(g[i,j]+g[j,i])+(la*tr_ if i==j else 0)
    vm=np.sqrt(.5*((s[0,0]-s[1,1])**2+(s[1,1]-s[2,2])**2+(s[2,2]-s[0,0])**2)+3*(s[0,1]**2+s[1,2]**2+s[0,2]**2))
    dx=B.dx; X=B.global_coordinates().value; o=vm
    k=np.unravel_index(vm.argmax(),vm.shape)
    print(name,'면적',round(A,1),'최대 처짐',round(abs(u[B.nodal_dofs[2]]).max(),3),'최대 응력',round(vm.max()),'자리',X[:,k[0],k[1]].round(1),'200 넘는 부피 mm3',round(dx[vm>200].sum(),2), '99.5% ',round(np.percentile(vm,99.5)))
    return vm,X
g=lambda a,b,h:list(np.linspace(a,b,max(1,round((b-a)/h))+1))
j=lambda *p:sorted(set(np.round(sum(p,[]),4)))
if 1:
    ys=j(g(13.3,14,.7),g(14,19,1),g(19,40,1.5),g(40,110,7)); zs=j(g(790,840,5),g(840,848.4,1.4),g(848.4,849.2,.4))
    xs=j(g(584.2,588.2,1),g(588.2,599.2,1),g(599.2,600,.4))
    kp=lambda c:(c[2]>848.4)|(c[0]>599.2)
    for nm,x0,x1 in(('고르게',584.2,588.2),('걸이 끝 1 mm',587.2,588.2),('턱 가장자리 1 mm',584.2,585.2)):
        run(xs,ys,zs,kp,lambda x:np.isclose(x[2],790)|np.isclose(x[1],110),lambda x:np.isclose(x[2],848.4)&(x[0]>x0)&(x[0]<x1)&(x[1]>14)&(x[1]<19),50.,name='옆판 턱 '+nm)
    # 걸이 폭을 넓힘 y14~44
    for w in(34,44,64): run(xs,j(g(13.3,14,.7),g(14,w,1.5),g(w,110,6)),zs,kp,lambda x:np.isclose(x[2],790)|np.isclose(x[1],110),lambda x:np.isclose(x[2],848.4)&(x[0]<588.2)&(x[1]>14)&(x[1]<w),50.,name=f'옆판 턱, 걸이 y14~{w}')
    # 걸이: y2 에서 앞 턱에 고정
    run(j(g(553,583,1.5),g(583,588.2,.65)),j(g(2,14,1),g(14,19,.5)),g(846.8,848,.4),lambda c:(c[0]<583)|(c[1]>14),lambda x:np.isclose(x[1],2),lambda x:np.isclose(x[2],848)&(x[0]>584.2)&(x[1]>14),50.,name='걸이')
