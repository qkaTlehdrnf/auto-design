import sys; sys.path.insert(0,'/mnt/project-files/dryer24/breakeven')
import breakeven as b
def mx(cut,us=1499,on=.7,bn=0,bp=1099,mode='그대로',e=4,cons=True,keep=20,ramp=1,dist=True,extraE=None):
    T={};c=cut
    for m in b.OWN:
        P=us if m=='US' else max(b.UP[m],b.floor(m,c,keep,'직접'))
        ref=b.BASE[m] if cons else b.UP[m]
        T[m]=(P,b.Q0[m]*on*((P/ref)**-e),b.con(m,P,'직접',c))
    for m in b.DIST:
        P=max(b.BASE[m],b.floor(m,c,keep));T[m]=(P,b.Q0[m]*(P/b.BASE[m])**-e if dist else 0,b.con(m,P,'매장',c))
    if bn:T['B2B']=(bp,bn,b.b2b(bp,c))
    n=sum(t[1] for t in T.values())*ramp;g=sum(t[1]*t[2] for t in T.values())*ramp
    f=b.fixed(n,mode)+(b.SALES if bn else 0)
    return round((g-f)/1e4),{m:(round(t[0]),round(t[1]*ramp),round(t[2])) for m,t in T.items()}
print('원래',mx(15,bn=3000,mode='맞춤',cons=False))
for e in(2,3,4):print('가격 탄력성 일관',e,mx(15,bn=3000,mode='맞춤',e=e))
for e in(2,4):print(' 간접비 그대로',e,mx(15,bn=3000,e=e)[0],' 건물0',mx(15,e=e,mode='맞춤')[0],' 1000$',mx(15,bn=3000,bp=1000,mode='맞춤',e=e)[0],'900$',mx(15,bn=3000,bp=900,mode='맞춤',e=e)[0],'건물1500',mx(15,bn=1500,mode='맞춤',e=e)[0], '56:',mx(56,bn=3000,mode='맞춤',e=e)[0],mx(56,bn=3000,e=e)[0])
for u in(1299,1399,1499,1599,1699):print(u,mx(15,us=u,bn=3000,mode='맞춤',e=4)[0],mx(15,us=u,bn=3000,mode='맞춤',e=2)[0])
print('b2b',[ (P,round(b.b2b(P,15)),round(b.b2b(P,56))) for P in(800,900,950,1000,1099)])
