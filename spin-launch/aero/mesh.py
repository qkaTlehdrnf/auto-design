"""축대칭(2D) 또는 회전시킨 3D 반모델 구조 격자를 SU2 형식으로 쓴다. 형상은 겉모양만(둥근 앞끝 R50, 원뿔 2.6 m, 원통 D0.8, 전장 10 m, 선택: 꼬리 치마)."""
import numpy as np
import os
RN,LC,R0,LT=.05,2.6,.4,float(os.environ.get("LT",10.))
def profile(flare=None,n=40001):
    # 구-원뿔 접점: 원뿔 반각 th, 앞끝 x=0
    from scipy.optimize import brentq
    g=lambda th:(R0-RN*np.cos(th))/np.tan(th)-(LC-RN*(1-np.sin(th)))
    th=brentq(g,.05,.5); a=np.linspace(0,np.pi/2-th,2000); xs=RN*(1-np.cos(a)); rs=RN*np.sin(a)
    X=[*xs,LC]; R=[*rs,R0]
    if flare: D,L=flare; X+= [LT-L,LT]; R+=[R0,D/2]
    else: X+=[LT]; R+=[R0]
    X=np.array(X);R=np.array(R); s=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(R)))]
    return s,X,R,th
def cluster(n,first,total):
    from scipy.optimize import brentq
    r=brentq(lambda r:first*(r**n-1)/(r-1)-total,1.0001,3); d=first*r**np.arange(n); return np.r_[0,np.cumsum(d)]/total
def body(ns,nn,y1,flare=None,visc=True):
    s,X,R,th=profile(flare); S=s[-1]
    # 표면 간격: 앞끝, 원뿔/원통 경계, 꼬리에 모음
    q=np.linspace(0,S,20000); h=1/np.minimum.reduce([.0022+.045*q,.02+.06*abs(q-np.interp(LC,X,s)),(.012 if flare else .03)+.06*abs(q-(np.interp(LT-(flare[1] if flare else 0),X,s))),.004+.12*abs(S-q),np.full_like(q,.09)])
    c=np.r_[0,np.cumsum((h[1:]+h[:-1])/2*np.diff(q))]; sg=np.interp(np.linspace(0,c[-1],ns+1),c,q)
    xb,rb=np.interp(sg,s,X),np.interp(sg,s,R)
    # 반직선 방향: 표면 법선을 부드럽게
    a=np.where(sg<RN*(np.pi/2-th),np.pi/2-sg/RN,0.); ang=np.interp(sg,[0,RN*(np.pi/2-th)],[np.pi,np.pi/2+th]) 
    ic=np.interp(LC,X,s); m=sg>RN*(np.pi/2-th); ang[m]=np.pi/2+th*np.clip((ic+1.2-sg[m])/2.4,0,1)**1. if True else 0
    ang[m]=np.pi/2+th*(1-np.clip((sg[m]-(ic-1.2))/2.4,0,1))
    d=.035+.23*sg**1.0; d=np.minimum(d,2.6)
    P=np.zeros((ns+1,nn+1,2)); 
    for i in range(ns+1):
        t=cluster(nn,y1*(1 if sg[i]>.3 else .6),d[i]) if visc else cluster(nn,d[i]/nn/6,d[i])
        P[i,:,0]=xb[i]+d[i]*t*np.cos(ang[i]); P[i,:,1]=rb[i]+d[i]*t*np.sin(ang[i])
    P[0,:,1]=0; return P,sg
def write2d(fn,ns,nn,y1,nw=90,nb=70,flare=None,wake=True,Lw=8.):
    P,sg=body(ns,nn,y1,flare); pts=[];
    idA=np.arange((ns+1)*(nn+1)).reshape(ns+1,nn+1); pts=list(P.reshape(-1,2)); el=[]
    for i in range(ns):
        for j in range(nn): el.append((idA[i,j],idA[i+1,j],idA[i+1,j+1],idA[i,j+1]))
    mk={'body':[(idA[i,0],idA[i+1,0]) for i in range(ns)],'axis':[(idA[0,j],idA[0,j+1]) for j in range(nn)],'far':[(idA[i,nn],idA[i+1,nn]) for i in range(ns)]}
    if wake:
        rb=P[-1,0,1]; t=cluster(nb,8*y1/rb*1.,1.); rl=rb*(1-t[::-1])  # 0 -> rb, 바깥쪽에 모음
        rl[0]=0; col=np.r_[rl[:-1],P[-1,:,1]]; xw=LT+Lw*cluster(nw,.0015/Lw,1.); N=len(col); idW=np.zeros((nw+1,N),int); k=len(pts)
        for i in range(nw+1):
            for j in range(N):
                if i==0 and j>=nb: idW[i,j]=idA[ns,j-nb]
                else: idW[i,j]=k; pts.append((xw[i],col[j])); k+=1
        for i in range(nw):
            for j in range(N-1): el.append((idW[i,j],idW[i+1,j],idW[i+1,j+1],idW[i,j+1]))
        mk['base']=[(idW[0,j],idW[0,j+1]) for j in range(nb)]; mk['axis']+=[(idW[i,0],idW[i+1,0]) for i in range(nw)]
        mk['far']+=[(idW[i,N-1],idW[i+1,N-1]) for i in range(nw)]; mk['out']=[(idW[nw,j],idW[nw,j+1]) for j in range(N-1)]
    else: mk['out']=[(idA[ns,j],idA[ns,j+1]) for j in range(nn)]
    with open(fn,'w') as f:
        f.write(f'NDIME= 2\nNELEM= {len(el)}\n'); f.write('\n'.join('9 %d %d %d %d'%e for e in el)); f.write(f'\nNPOIN= {len(pts)}\n'); f.write('\n'.join('%.12g %.12g'%tuple(p) for p in pts))
        f.write(f'\nNMARK= {len(mk)}\n')
        for k_,v in mk.items(): f.write(f'MARKER_TAG= {k_}\nMARKER_ELEMS= {len(v)}\n'+'\n'.join('3 %d %d'%e for e in v)+'\n')
    return len(el)
def write3d(fn,ns,nn,nphi,flare=None):
    """비점성 반모델(y>=0, 받음각은 xz 평면). 축은 프리즘/쐐기로 닫음. 꼬리에서 끝(초음속 유출)."""
    P,sg=body(ns,nn,None,flare,visc=False); ph=np.linspace(0,np.pi,nphi+1); pts=[];ax=np.zeros(nn+1,int)
    for j in range(nn+1): ax[j]=len(pts); pts.append((P[0,j,0],0,0))
    I=np.zeros((ns+1,nn+1,nphi+1),int); I[0]=ax[:,None]
    for i in range(1,ns+1):
        for j in range(nn+1):
            for k in range(nphi+1): I[i,j,k]=len(pts); pts.append((P[i,j,0],P[i,j,1]*np.sin(ph[k]),-P[i,j,1]*np.cos(ph[k])))
    el=[];mk={m:[] for m in('body','sym','far','out')}
    for i in range(ns):
        for j in range(nn):
            for k in range(nphi):
                a=[I[i,j,k],I[i+1,j,k],I[i+1,j+1,k],I[i,j+1,k]]; b=[I[i,j,k+1],I[i+1,j,k+1],I[i+1,j+1,k+1],I[i,j+1,k+1]]
                if i==0: el.append((13,a[0],a[1],b[1],a[3],a[2],b[2]))
                else: el.append((12,*a,*b))
    def q(m,*v):
        u=list(dict.fromkeys(v)); mk[m].append((9 if len(u)==4 else 5,*u))
    for i in range(ns):
        for k in range(nphi): q('body',I[i,0,k],I[i+1,0,k],I[i+1,0,k+1],I[i,0,k+1]); q('far',I[i,nn,k],I[i+1,nn,k],I[i+1,nn,k+1],I[i,nn,k+1])
        for j in range(nn):
            for k in (0,nphi): q('sym',I[i,j,k],I[i+1,j,k],I[i+1,j+1,k],I[i,j+1,k])
    for j in range(nn):
        for k in range(nphi): q('out',I[ns,j,k],I[ns,j+1,k],I[ns,j+1,k+1],I[ns,j,k+1])
    with open(fn,'w') as f:
        f.write(f'NDIME= 3\nNELEM= {len(el)}\n'+'\n'.join(' '.join(map(str,e)) for e in el)+f'\nNPOIN= {len(pts)}\n'+'\n'.join('%.10g %.10g %.10g'%p for p in pts)+f'\nNMARK= {len(mk)}\n')
        for m,v in mk.items(): f.write(f'MARKER_TAG= {m}\nMARKER_ELEMS= {len(v)}\n'+'\n'.join(' '.join(map(str,e)) for e in v)+'\n')
    return len(el)
