import numpy as np, sys
CX,CZ,DZ=300.,538.,530.; R=277.4
h=1.0
x=np.arange(20,580,h)+h/2; z=np.arange(256,820,h)+h/2
X,Z=np.meshgrid(x,z,indexing='ij'); r=np.hypot(X-CX,Z-CZ); rd=np.hypot(X-CX,Z-DZ)
def lift():
    m=np.zeros_like(X,bool)
    for a in (90,210,330):
        t=np.radians(a); ux,uz=np.cos(t),np.sin(t)
        rr=(X-CX)*ux+(Z-CZ)*uz; tt=-(X-CX)*uz+(Z-CZ)*ux; d=R+0.6-rr
        m|=(d>0)&(d<45)&(abs(tt)<18-12*d/45)
    return m
L=lift(); V={}
def vol(y0,y1,mask): return mask.sum()*h*h*(y1-y0)/1e6
def calc(y1=563.5):
    d=vol(96,y1,r<R)-L.sum()*h*h*(y1-20-115)/1e6*1.0+vol(95,96,r<263)
    # front space y61..95: inside felt r<258 ; lint housing blocks x150..450,z<352,y61.5..91
    lh=(X>150)&(X<450)&(Z<352)
    f=vol(61,91,(r<258)&~lh)+vol(91,95,r<258)
    th=vol(36,61,rd<188)
    an=vol(0,36,(rd<188)&(rd>175))
    return d,f,th,an
a=calc(); print([round(v,2) for v in a], "DOE",round(sum(a),1),"L",round(sum(a)/28.3168,3),"cu ft"); print("lifters",round(L.sum()/1e6*428.5,2),"L")
print("drum only (no lifters)",round(vol(95,563.5,r<R),1))
print("if door inner glass flat at y0:",round(sum(a)+vol(0,36,rd<=175),1), " bowl to y20:",round(sum(a)+vol(20,36,rd<=175),1))
print("incl. lint window recess (y61-91 below)",round(vol(61,91,(r<246)&(X>157)&(X<443)&(Z>258)&(Z<345)),2))
print("drum 458 (햇 채널 안으로, -12):",round(sum(calc(551.5)),1))
