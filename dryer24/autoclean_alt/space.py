# 보풀 통 자리 찾기: hp10 STL 표면을 5 mm 칸에 찍어 앞 아래 모서리의 빈 상자를 찾음 (속이 찬 부품의 속은 안 봄)
import struct,glob,os,sys,numpy as np
P="../hp10/out/parts/"; H=5.0
lo=np.array([0,0,245.]); hi=np.array([600,330,480.]); n=((hi-lo)/H).astype(int)
occ=np.zeros(n,bool); 
for f in glob.glob(P+"*.stl"):
    nm=os.path.basename(f)
    if nm.startswith("hold_"): continue
    b=open(f,"rb").read(); k=struct.unpack("<I",b[80:84])[0]
    if k==0 or len(b)<84+50*k: continue
    a=np.frombuffer(b[84:84+50*k],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))['v'].reshape(-1,3,3).astype(float)
    m=((a.max(1)>lo)&(a.min(1)<hi)).all(1); a=a[m]
    for t in a:
        L=max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]))
        s=int(min(300,max(1,np.ceil(L/(H*.7)))))
        i,j=np.meshgrid(np.arange(s+1),np.arange(s+1)); q=i+j<=s; u=i[q]/s; v=j[q]/s
        p=t[0]+u[:,None]*(t[1]-t[0])+v[:,None]*(t[2]-t[0])
        c=((p-lo)//H).astype(int); g=((c>=0)&(c<n)).all(1); c=c[g]; occ[c[:,0],c[:,1],c[:,2]]=True
I=np.pad(occ.astype(int).cumsum(0).cumsum(1).cumsum(2),((1,0),)*3)
def cnt(x0,x1,y0,y1,z0,z1): return (I[x1,y1,z1]-I[x0,y1,z1]-I[x1,y0,z1]-I[x1,y1,z0]+I[x0,y0,z1]+I[x0,y1,z0]+I[x1,y0,z0]-I[x0,y0,z0])
for name,xr in (("왼",(0,30)),("오른",(90,120))):
    best=[]
    for x0 in range(xr[0],xr[1]-5,2):
     for x1 in range(x0+5,xr[1]+1,2):
      for y0 in range(0,20,2):
       for y1 in range(y0+4,min(n[1],y0+50)+1,2):
        for z0 in range(0,n[2]-6,2):
         z1=z0+6
         if cnt(x0,x1,y0,y1,z0,z1): continue
         while z1<n[2] and cnt(x0,x1,y0,y1,z0,z1+1)==0: z1+=1
         V=(x1-x0)*(y1-y0)*(z1-z0)*H**3/1e6; best.append((V,x0*5,x1*5,y0*5,y1*5,z0*5+245,z1*5+245))
    best.sort(reverse=True); print(name,best[:3])
