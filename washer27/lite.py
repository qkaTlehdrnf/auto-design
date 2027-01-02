"""추를 줄였을 때의 흔들림 (dyn.py 그대로, 추 질량만 바꿈)"""
import sys,dyn,json
from multiprocessing import Pool
V={'지금':{},'윗추 -3':{'cw_top':3},'윗추 -5':{'cw_top':5},'앞추 -2, 윗추 -3':{'cw_top':3,'cw_front_L':.95,'cw_front_R':1.05}}
import numpy as np, cadquery as cq
def sub(P,cut):
    (m,c,I),R=P; tot=m; C=c*m; 
    L=[]
    for n,d in cut.items():
        s=cq.importers.importStep(f'cad/parts/{n}.step').val(); L.append((d,np.array(s.Center().toTuple())/1000,np.array(cq.Shape.matrixOfInertia(s))*d/s.Volume()*1e-6))
    M=m-sum(a for a,_,_ in L); c2=(c*m-sum((a*b for a,b,_ in L),np.zeros(3)))/M
    d=c-c2; J=I+m*(d@d*np.eye(3)-np.outer(d,d))
    for a,b,i in L: d=b-c2; J=J-i-a*(d@d*np.eye(3)-np.outer(d,d))
    return [(M,c2,J),R]
def go(a):
    v,k=a; dyn.PR=sub(P0,V[v]); _,r,t=dyn.one(('Z '+k[2:],dyn.CS[k])); return v,k,r,t
P0=dyn.PR
if __name__=='__main__':
    K=[k for k in dyn.CS if k[0] in 'AEF']; J=[(v,k) for v in V for k in K]
    with Pool(4) as p:
        for v,k,r,t in p.imap(go,J,1): print(v,'|',k[:1],'|',t.split('|',1)[1][:330])
