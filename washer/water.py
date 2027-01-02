"""수조 안 물 부피를 CAD 에서: 2.5 mm 격자에 부품을 그리고 드럼 안 점에서 넘쳐 들어가는 빈 자리를 셈. 물 높이별 L 과 중심, 빨래 밖 물. -> water.json"""
import json,os,vtk,numpy as np,cadquery as cq,occvol,pyvista as pv
from scipy import ndimage as nd
from spec import *
H=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H+'/cad/parts.json')); h=2.5
x=np.arange(30,571,h);y=np.arange(40,561,h);z=np.arange(120,721,h); g=pv.ImageData(dimensions=(len(x),len(y),len(z)),spacing=(h,)*3,origin=(x[0],y[0],z[0])); S=np.zeros((len(z),len(y),len(x)),bool)
for n in J:
    if J[n]['g'] in 'MR' or n in('door_gasket','door_bowl','hose_sump','hose_disp','filter_cap','pump'):
        s=cq.importers.importStep(f'{H}/cad/parts/{n}.step').val(); v,f=s.tessellate(.4,.2); m=pv.PolyData(np.array([p.toTuple() for p in v]),np.hstack([[3,*t] for t in f]))
        st=vtk.vtkPolyDataToImageStencil(); st.SetInputData(m.triangulate().clean()); st.SetOutputOrigin(g.origin); st.SetOutputSpacing(g.spacing); st.SetOutputWholeExtent(0,len(x)-1,0,len(y)-1,0,len(z)-1)
        im=pv.ImageData(dimensions=g.dimensions,spacing=g.spacing,origin=g.origin); im['a']=np.ones(im.n_points,np.uint8); k=vtk.vtkImageStencil(); k.SetInputData(im); k.SetStencilConnection(st.GetOutputPort()); k.SetBackgroundValue(0); k.Update()
        S|=pv.wrap(k.GetOutput())['a'].reshape(S.shape).astype(bool)
# 얇은 드럼 벽은 물이 지나가므로 상관없음. 바깥으로 새지 않게 수조 경계만 씀
Y,Z,X=y[None,:,None],z[:,None,None],x[None,None,:]; r=np.hypot(X-CX,Z-CZ)
IN=((r<R_TB+.5)&(Y>Y_TF+2)&(Y<Y_TR+2))|((X>206)&(X<394)&(Y>Y_TF+2)&(Y<452)&(Z>148)&(Z<260))|((r<R_TO)&(Y>62)&(Y<=Y_TF+3))
L,_=nd.label(IN&~S); i=(np.abs(z-430).argmin(),np.abs(y-250).argmin(),np.abs(x-300).argmin()); W=L==L[i]; W|=(np.isin(L,[k for k in np.unique(L[IN&~S])]))
d=h**3/1e6; out={}
DR=(r<R_DR)&(Y>Y_DF)&(Y<Y_DB)
for lv in (170,185,192,200,210,225,440,612,702):
    w=W&(Z<lv); V=w.sum()*d; c=[float((w*A).sum()/w.sum()) for A in (X,Y,Z)]; o=(w&~DR).sum()*d; out[lv]=dict(L=round(V,1),드럼밖_L=round(float(o),1),중심=[round(q,1) for q in c]); print(lv,out[lv])
json.dump(out,open(H+'/water.json','w'),ensure_ascii=False,indent=1)
