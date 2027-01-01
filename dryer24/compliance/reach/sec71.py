# 오른 옆판·윗판을 y 면으로 잘라 걸이 (x583~588.2, z846.8~848) 와의 겹침을 봄
import numpy as np
D='/mnt/project-files/dryer24/hp10/qa_inputs/d2_1228/'
def rd(n):
    b=open(D+n+'.stl','rb').read(); k=int.from_bytes(b[80:84],'little')
    return np.frombuffer(b[84:84+50*k],dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))['v'].astype(float)
def sec(T,ax,c,box):
    o=[i for i in range(3) if i!=ax]; R=set()
    for t in T:
        d=t[:,ax]-c
        if d.min()>0 or d.max()<0: continue
        p=[]
        for i in range(3):
            j=(i+1)%3
            if d[i]*d[j]<0: s=d[i]/(d[i]-d[j]); q=t[i]+s*(t[j]-t[i]); p.append(tuple(q[o].round(2)))
        if len(p)==2 and all(box[0]<=q[0]<=box[1] and box[2]<=q[1]<=box[3] for q in p): R.add(tuple(sorted(p)))
    return sorted(R)
for n in('side_panel_R','top_panel'):
    T=rd(n)
    for y in(10,16.51,30,60): print(n,'y',y,sec(T,1,y,(560,602,835,852)))
    print(n,'x586.5',sec(T,0,586.5,(-2,60,835,852)))
    print(n,'x592',sec(T,0,592.03,(-2,60,835,852)))
