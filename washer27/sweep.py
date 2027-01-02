import dyn,math,numpy as np,itertools
from multiprocessing import Pool
from spec import *
def setg(A,DX):
    T=[];Bt=[]
    for a in (A,540-A):
        for y in (230.,520.):
            x,z=CX+R_LUG*math.cos(math.radians(a)),CZ+R_LUG*math.sin(math.radians(a)); T.append((x,y,z)); Bt.append((x+(-DX if a<270 else DX),y,52.))
    dyn.DT=np.array(T)/1000; dyn.DB=np.array(Bt)/1000
def f(p):
    (A,DX,Fd,gap),c=p; setg(A,DX); dyn.GAP_D=gap
    o,G,R,sh=dyn.case(*c,Fd=Fd); D=o[:,13:].reshape(len(o),-1,3)*1000; i=o[:,0]>1; st=o[-3000:]
    return p,(round(D[i][:,:4,0].min(),1),round(D[i][:,:4,0].max(),1)),round(np.abs(D[i][:,:,1]).max(),1),(round(D[i][:,:,2].min()),round(D[i][:,:,2].max())),round(np.abs(st[:,9]-st[:,9].mean()).max())
if __name__=='__main__':
    yf=dyn.yf; C=[(.8,yf,500,9),(.3,yf,1300,9)]
    P=[((A,DX,Fd,g),c) for (A,DX) in ((238,130),(225,75),(232,105)) for Fd in (110,160) for g in (2.,4.) for c in C]
    with Pool(4) as po:
        for r in po.imap(f,P,1): print(r)
