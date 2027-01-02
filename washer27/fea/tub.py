"""수조 (앞+뒤+베어링통 한 덩어리로 붙임): 베어링 힘을 두 방향 (옆, 위) 으로 주고, 나머지는 관성력으로 평형 (inertia relief).
추·모터는 자리 둘레 노드의 질량으로. PP-GF30 E 4,500 MPa (40 °C 쯤, 가정)."""
import sys,json,numpy as np; sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fe import *; from spec import *
D=json.load(open('../calc/dyn.json')); GE=json.load(open('../cad/geo.json')); PJ=json.load(open('../cad/parts.json')); P='../cad/parts/'
size=float(sys.argv[1]) if len(sys.argv)>1 else 14
t,X,E,com,vol=mesh([P+'tub_front.step',P+'tub_rear.step',P+'bearing_housing.step'],size,'tub',refine=(CX,BF['y0']+40,CZ,110,size*.45)); N=len(t); ix=np.full(t.max()+1,-1); ix[t]=np.arange(N)
x0=X-np.array([CX,0,CZ]); r=np.hypot(x0[:,0],x0[:,2]); al=min(vol,key=vol.get); print('nodes',N,vol,'al',al,flush=True)
m=np.zeros(N); reg={}
for k,(e,c) in E.items():
    ci=ix[c.astype(int)]; p=X[ci[:,:4]]; v=abs(np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0]))/6; rho=2.7e-6 if k==al else 1.14e-6
    np.add.at(m,ci.ravel(),np.repeat(v*rho/10,10)); q=np.zeros(N,bool); q[ci.ravel()]=1; reg[k]=q
def addm(sel,M): m[sel]+=M/sel.sum(); print('mass',round(M,2),'nodes',sel.sum())
addm((abs(X[:,1]-Y_TF)<.3)&(r>212)&(r<299),PJ['cw_front_L']['m']+PJ['cw_front_R']['m'])
addm((X[:,2]>CZ+330)&(abs(X[:,2]-(CZ+338))<.5),PJ['cw_top']['m'])
mo=np.zeros(N,bool)
for px,pz in GE['mb']: mo|=(np.hypot(X[:,0]-px,X[:,2]-pz)<4.2)
addm(mo,PJ['motor']['m'])
yb1,yb2=BF['y0']+BF['B']/2,BR['y0']+BR['B']/2
b1=(abs(r-BF['D']/2)<.2)&(abs(X[:,1]-yb1)<BF['B']/2+.1); b2=(abs(r-BR['D']/2)<.2)&(abs(X[:,1]-yb2)<BR['B']/2+.1); print('bore',b1.sum(),b2.sum())
def bore(sel,F,ax):
    u=x0[sel][:,ax]/r[sel]; w=np.clip(u*np.sign(F),0,None); w/=w.sum(); f=np.zeros((N,3)); f[sel,ax]=F*w; return f
cg=(m[:,None]*X).sum(0)/m.sum(); d=X-cg; print('M',m.sum(),'cg',cg)
Mm=np.zeros((6,6)); B=np.zeros((N,3,6)); B[:,0,0]=B[:,1,1]=B[:,2,2]=1
B[:,0,4]=d[:,2];B[:,0,5]=-d[:,1];B[:,1,3]=-d[:,2];B[:,1,5]=d[:,0];B[:,2,3]=d[:,1];B[:,2,4]=-d[:,0]
Mm=np.einsum('nia,n,nib->ab',B,m,B)
A=D[[k for k in D if k[0]=='A'][0]]; f1,f2=A['brg_front'][0],A['brg_rear'][0]; L=[]
for nm,ax in (('위',2),('옆',0)):
    f=bore(b1,f1,ax)+bore(b2,-f2,ax); G=np.einsum('nia,ni->a',B,f); ac=np.linalg.solve(Mm,G); f-=m[:,None]*np.einsum('nia,a->ni',B,ac); print(nm,'잔류',np.abs(f.sum(0)).max(),'가속',ac[:3]); L.append((nm,f))
# 최소 구속 3점 (앞 벽 바깥 둘레)
def near(p): return int(np.argmin(np.linalg.norm(X-np.array(p),axis=1)))
a,b,c=near((CX-300,Y_TF,CZ)),near((CX+300,Y_TF,CZ)),near((CX,Y_TF,CZ+300))
with open('tub.inp','w') as f:
    head(f,t,X,E); f.write('*NSET,NSET=SUP\n%d,%d,%d\n'%(t[a],t[b],t[c]))
    f.write('*MATERIAL,NAME=PP\n*ELASTIC\n4500,.36\n*MATERIAL,NAME=AL\n*ELASTIC\n71000,.33\n')
    for k in E: f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL={"AL" if k==al else "PP"}\n')
    f.write(f'*BOUNDARY\n{t[a]},1,3\n{t[b]},2,3\n{t[c]},2,2\n')
    for nm,q in L:
        f.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n'); 
        for j in range(3):
            s=np.abs(q[:,j])>1e-9; f.write('\n'.join(f'{n},{j+1},{v:.6g}' for n,v in zip(t[s],q[s,j]))+'\n')
        f.write('*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=SUP\nRF\n*END STEP\n')
print('solve',solve('tub',4),flush=True); R=frd('tub'); out={}
SS=[x for x in R if x[0]=='STRESS']; UU=[x for x in R if x[0]=='DISP']
pp=np.zeros(N,bool)
for k in E:
    if k!=al: pp|=reg[k]
for (nm,_),S,Ux in zip(L,SS,UU):
    v=np.zeros(N); i=ix[S[1]]; v[i]=vm(S[2]); q=np.zeros((N,3)); q[ix[Ux[1]]]=Ux[2][:,:3]
    far=pp&~reg[al]; w=v*far; p=int(w.argmax()); ax=2 if nm=='위' else 0
    fr=(abs(X[:,1]-Y_TF)<.3)&(r>200); rig=np.linalg.lstsq(B[fr].reshape(-1,6),q[fr].ravel(),rcond=None)[0]; rel=q-np.einsum('nia,a->ni',B,rig)
    tilt=(rel[b1][:,ax].mean()-rel[b2][:,ax].mean())/(yb1-yb2); Mo=f2*(yb2-yb1)
    out[nm]=dict(pp_max=float(w.max()),pp_p999=float(np.quantile(v[far],.999)),at=X[p].round(0).tolist(),al_max=float((v*reg[al]).max()),tilt=float(tilt),K_tilt_Nm=float(abs(Mo/tilt)/1000),rel_hub=float(np.abs(rel[b1]).max()))
    print(nm,out[nm]); np.savez(f'tub_{ax}.npz',t=t,X=X,v=v,q=rel)
json.dump(out,open('tub.json','w'),ensure_ascii=False,indent=1)
