import sys;F=sys.argv[1];sys.argv=['x','none']
exec(open('/root/mfg/check/filter_marks/trap.py').read().split("f={'o'")[0])
from scipy import ndimage as nd
s=L(F)
X=np.r_[np.arange(160.53,168,.5),np.arange(169.03,432,3.03),np.arange(433.03,440,.5)];Y=np.arange(-1.03,142,.5);Z=np.r_[np.arange(41.57,49,.5),np.arange(50.57,237,3.01),np.arange(238.07,246,.5)]
a=solid(s,X,Y,Z);A=np.logical_or.accumulate
f=A(a,1);b=A(a[:,::-1],1)[:,::-1];u=A(a[:,:,::-1],2)[:,:,::-1]
x,y,z=np.meshgrid(X,Y,Z,indexing='ij');inside=(x>166)&(x<434)&(z>47)&(y>25.5)
t=~a&f&b&(u|~inside)      # 위로 빼는 코어는 필터 속에서만
w=np.gradient(X)[:,None,None]*.5*np.gradient(Z)[None,None,:]*np.ones(t.shape);print(F.split('/')[-1],'못 빠지는 자리 cm3',round((w*t).sum()/1000,2))
l,n=nd.label(t,np.ones((3,3,3)));v=nd.sum(w,l,range(1,n+1)) if n else []
for i in np.argsort(-np.array(v))[:12]:
    q=np.argwhere(l==i+1);print('  ',round(v[i]),'mm3',*[(A_,V_[q[:,k].min()].round(1),V_[q[:,k].max()].round(1)) for k,(A_,V_) in enumerate((('x',X),('y',Y),('z',Z)))])
