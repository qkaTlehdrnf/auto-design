from fem import *
"""힘 지도: z(대칭 이용, 중심 1.25), 홈 깊이, 간격 이동, 롤. 전류 1.9 MA와 1.7 MA(기준점만)."""
SetNumThreads(1)
gr=float(sys.argv[1]); tb=float(sys.argv[2]); tag=sys.argv[3]
Z=np.array([-.45,-.3,-.15,0,.15,.3,.5,.7,.9,1.1,1.25])
m=M2(rail2d('lane',groove=gr,tb=tb),.05,3); out=[]
for k,z in enumerate(Z):
    row=[]
    for d,r,I in((0,0,1.9e6),(-.025,0,1.9e6),(.03,0,1.9e6),(0,.005,1.9e6),(0,0,1.65e6)):
        if tag=='thin' and (d,r,I)!=(0,0,1.9e6): continue
        f=m.solve(I,d,z,r); row.append([d,r,I,*f[:3]])
    out.append(dict(z=float(z),rows=[[float(q) for q in w] for w in row])); print(gr,z,np.round(np.array(row)[:,3:]/1e6,3).tolist(),flush=True)
    json.dump(out,open('/home/user/w/v3/map_%s_%g.json'%(tag,gr*1e3),'w'))
