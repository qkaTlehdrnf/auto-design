"""코일 끝 반원 돌림(둥근 형상) y-z 평면응력 모델. 도체(깊이 88)와 앞뒤 Ti 판(합 t_pl), 바깥 끝 띠를 같은 절점에 겹쳐 놓음.
전체 썰매 모델은 끝을 네모로 단순화해 안쪽 구석에 가짜 응력이 생기므로 이것으로 따로 확인. 단위 mm, N, MPa."""
import numpy as np,gmsh,sys,json
import scipy.sparse as sp; from scipy.sparse.linalg import spsolve
def run(h,band=30.,tp=15.,tpe=None,Fend=5.5e6,uf=.85,sliceL=2000.):
    yc=4000-band-330; y0=yc-sliceL; top=698.; g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',1); o=g.model.occ
    pl=o.addRectangle(y0,0,0,4000-y0,top)
    def track(R): 
        a=o.addDisk(yc,360,0,R,R); b=o.addRectangle(y0,360-R,0,yc-y0,2*R); return o.fuse([(2,a)],[(2,b)])[0]
    b1=track(330.+band); b1=o.intersect(b1,[(2,pl)],removeTool=False)[0]
    c=track(330.); i=track(240.); f=o.addRectangle(y0,8,0,yc+60-y0,22.); w=o.addRectangle(y0,0,0,4000-y0,8.); t=o.addRectangle(y0,690,0,4000-y0,8.)
    o.fragment([(2,pl)],b1+c+i+[(2,f),(2,w),(2,t)]); o.synchronize()
    F=g.model.mesh.field; k=F.add('Ball'); [F.setNumber(k,a,v) for a,v in dict(XCenter=yc,YCenter=360,Radius=400,Thickness=300,VIn=h,VOut=3*h).items()]; F.setAsBackgroundMesh(k); g.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0); g.option.setNumber('Mesh.ElementOrder',2); g.model.mesh.generate(2)
    tg,x,_=g.model.mesh.getNodes(); X=x.reshape(-1,3)[:,:2]; mp=np.zeros(int(tg.max())+1,int); mp[tg.astype(int)]=range(len(tg)); E=mp[np.concatenate([q for e,q in zip(*[g.model.mesh.getElements(2)[j] for j in(0,2)]) if e==9]).astype(int).reshape(-1,6)]; g.finalize()
    C=X[E[:,:3]].mean(1); y,z=C.T; d=np.where(y>yc,np.hypot(y-yc,z-360),abs(z-360)); cond=(d>240)&(d<330); bnd=(d>330)&(d<330+band)&(y>yc); web=(z<8)|(z>690); fil=(z>8)&(z<30)&(y<yc+60)&~cond&~bnd
    tpv=np.where(y>yc-400,tpe or tp,tp); tTi=tpv+89.*(bnd|web)+74.*(fil&~web&~bnd); tC=88.*cond; tTi=np.where(cond,tpv,tTi)
    def D(E_,nu): return E_/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
    DT,DC=D(114e3,.34),D(1e5,.3); n=len(E); B_=[];S=[]
    Ke=np.zeros((n,12,12))
    for r,s in((1/6,1/6),(2/3,1/6),(1/6,2/3)):
        l=1-r-s; dr=np.array([1-4*l,4*r-1,0,4*(l-r),4*s,-4*s]); ds=np.array([1-4*l,0,4*s-1,-4*r,4*r,4*(l-s)])
        P=X[E]; J=np.einsum('ia,nad->nid',np.array([dr,ds]),P); dj=np.linalg.det(J); G=np.einsum('nij,ja->nia',np.linalg.inv(J),np.array([dr,ds]))
        B=np.zeros((n,3,12)); B[:,0,0::2]=G[:,0]; B[:,1,1::2]=G[:,1]; B[:,2,0::2]=G[:,1]; B[:,2,1::2]=G[:,0]; B_.append(B)
        DD=tTi[:,None,None]*DT+tC[:,None,None]*DC; Ke+=np.einsum('nji,njk,nkl->nil',B,DD,B)*(abs(dj)/6)[:,None,None]
    dof=np.stack([2*E,2*E+1],-1).reshape(n,12); K=sp.csr_matrix((Ke.ravel(),(np.repeat(dof,12,1).ravel(),np.tile(dof,(1,12)).ravel()))); f=np.zeros(2*len(X))
    # 하중: 도체 안쪽 가장자리
    p=Fend/(2*240.); 
    for a,b,m in((0,1,3),(1,2,4),(2,0,5)):
        N=E[:,[a,b,m]][cond]; q=X[N]; on=(abs(np.where(q[...,0]>=yc-1e-6,np.hypot(q[...,0]-yc,q[...,1]-360),abs(q[...,1]-360))-240)<.02).all(1); q,N=q[on],N[on]
        L=np.linalg.norm(q[:,1]-q[:,0],axis=1); M=q[:,2]; arc=M[:,0]>yc
        dirv=np.where(arc[:,None],(M-[yc,360])/240.,np.c_[0*L,np.sign(M[:,1]-360)]); pp=np.where(arc,p,np.where(M[:,1]<360,5823*uf,2418*uf))
        for k,wt in((0,1/6),(1,1/6),(2,2/3)):
            for c_ in(0,1): np.add.at(f,2*N[:,k]+c_,wt*L*pp*dirv[:,c_])
    fx=np.r_[2*np.where(X[:,0]<y0+.01)[0],2*np.where(X[:,1]<.01)[0]+1]; fr=np.setdiff1d(np.arange(2*len(X)),fx); u=np.zeros(2*len(X)); u[fr]=spsolve(K[fr][:,fr].tocsc(),f[fr])
    sT=np.zeros(n);sCm=np.zeros(n)
    vm=lambda s:np.sqrt(s[:,0]**2-s[:,0]*s[:,1]+s[:,1]**2+3*s[:,2]**2)
    for B in B_:
        e=np.einsum('nij,nj->ni',B,u[dof]); sT=np.maximum(sT,vm(e@DT)); sCm=np.maximum(sCm,vm(e@DC))
    far=y>y0+150; r=dict(h=h,band=band,tp=tp,tpe=tpe,nodes=len(X),FyMN=float(f[0::2].sum()/1e6),plate=float(sT[far&~bnd&~web&~fil].max()),plate_at=np.round(C[far&~bnd&~web&~fil][sT[far&~bnd&~web&~fil].argmax()]).tolist(),band_max=float(sT[bnd].max()),band_at=np.round(C[bnd][sT[bnd].argmax()]).tolist(),web_max=float(sT[far&web].max()),cond_max=float(sCm[cond&far].max()),cond_mid_leg=float(np.median(sCm[cond&(y<yc-800)&far])),plate_mid=float(np.median(sT[(y<yc-800)&far&(z>200)&(z<500)])),umax=float(abs(u).max()))
    return r,(X,E,sT,cond)
if __name__=='__main__':
    o=[]
    for a in (dict(h=16),dict(h=8),dict(h=4),dict(h=8,band=45),dict(h=8,band=45,tpe=25)): r,_=run(**a); o.append(r); print(r,flush=True)
    json.dump(o,open('/home/user/w/fea2/end2d.json','w'),indent=1)
