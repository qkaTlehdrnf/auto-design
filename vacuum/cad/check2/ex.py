import sw2 as S, check as C, numpy as np
from check import R
def hit(grp,tf,skip,poses,oth=None,tfo=None):
    W={}
    for p in poses:
        for g in grp:
            for m0 in S.M(g):
                m=tf(m0,p,g); b=S.bb(m)
                for o in (oth or R):
                    if o in grp or o in skip: continue
                    for x in S.M(o):
                        if tfo: x=tfo(x)
                        if C.bbo(b,S.bb(x)):
                            v=(m^x).volume()
                            if v>.05:
                                w=W.setdefault((g,o),[0,None,0]); w[2]+=1
                                if v>w[0]: w[0]=v;w[1]=p
    return {k:(round(v[0],2),v[1],v[2]) for k,v in W.items()}
CUP=C.CUP
print('컵 뒤로 0~3',hit(CUP,lambda m,p,g:m.translate((-p,0,0)),['cup_latch'],[.5,1,1.5,2,2.5,3]))
print('윗뚜껑 돌리기',hit(['top_cap'],lambda m,p,g:m.rotate((0,0,p)),[],[1,2,4,6,8,10,12,14,16,18,20]))
print('망 통 돌리기 +',hit(['shroud_core','shroud_mesh'],lambda m,p,g:m.rotate((0,0,p)),CUP+['tip_seal'],range(3,61,3)))
print('커넥터, 몸통 +60',hit(['pcb_conn','pcb_conn_m'],lambda m,p,g:m.translate((p,0,0)),[],range(1,21),[n for n in R if R[n]['grp'] in('본체','모터','먼지통','필터')],lambda x:x.translate((60,0,0))))
for n in ('belt_front','neck_cover'):
  for o in ('chassis','neck','neck_glue','head'):
    print(n,o,[round(C.vol(C.L(n).translate(C.cq.Vector(0,0,z)),C.L(o)),3) for z in (0,1,2,10,36)])
