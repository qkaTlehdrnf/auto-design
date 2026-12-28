# 윗판 앞 턱을 낮춘 구간 (x 17~149) 을 위에서 누를 때 휨·응력. CalculiX S8R, 큰 변형 + 탄소성.
import numpy as np, subprocess, os, sys
def run(name,lip,hat=0,F=100.,hem=False,lipfull=7.0,t=0.8):
    # 판 중간면 z=0, x 0~340 (오른쪽은 이어짐: 대칭 끝), y 0~200 (뒤는 고정에 가까움)
    X0,X1=17.,149.; h=4.0
    xs=np.unique(np.concatenate([np.linspace(0,17,5),np.linspace(17,149,41),np.linspace(149,340,41)]))
    ys=np.concatenate([np.linspace(0,60,17),np.linspace(60,200,17)[1:]])
    # 2차 요소용 중간 마디
    def dbl(a): return np.sort(np.concatenate([a,(a[1:]+a[:-1])/2]))
    XX,YY=dbl(xs),dbl(ys); nid={}; N=[]; 
    def nd(p):
        k=tuple(np.round(p,4))
        if k not in nid: nid[k]=len(N)+1; N.append(p)
        return nid[k]
    E={'PL':[],'DB':[]}
    def grid(A,B,f,keep,s='PL'):
        for i in range(0,len(A)-2,2):
            for j in range(0,len(B)-2,2):
                if not keep(A[i+1],B[j+1]): continue
                a=[(i,j),(i+2,j),(i+2,j+2),(i,j+2),(i+1,j),(i+2,j+1),(i+1,j+2),(i,j+1)]
                E[s].append([nd(f(A[p],B[q])) for p,q in a])
    grid(XX,YY,lambda x,y:(x,y,0.),lambda x,y:True)
    lm=lip-t/2; zz=[0,-lm/2,-lm] if lm<lipfull-t/2-.1 else [0,-lm/2,-lm]
    levels=sorted({0,round(lm,3),round(lipfull-t/2,3)}) ; Z=dbl(np.array(levels,float))
    grid(XX,Z,lambda x,z:(x,0.,-z),lambda x,z:(z<lm) or not(X0<x<X1))
    if hat:   # 얕은 모자 단면 덧쇠 0.8, 높이 hat (중간면 사이), 날개는 판에 붙음, y 7.5~52.5 근처
        yh=[YY[np.argmin(abs(YY-v))] for v in (15.,45.)]
        w=XX[(XX>=2)&(XX<=165)]
        if len(w)%2==0: w=w[:-1]
        iw=np.where(XX==w[0])[0][0]; iw+=iw%2; w=XX[iw:iw+ (len(w)//2)*2-1]
        in_=YY[(YY>=yh[0]-1e-6)&(YY<=yh[1]+1e-6)]
        grid(w,in_,lambda x,y:(x,y,-hat),lambda x,y:True,'DB')
        for yy in yh: grid(w,np.array([0,hat/2,hat]),lambda x,z:(x,yy,-z),lambda x,z:True,'DB')
    NN=np.array(N); bot=lipfull-t/2
    sup=[i+1 for i,p in enumerate(N) if (abs(p[1])<1e-6 and abs(p[2]+bot)<1e-3) or p[0]<1e-6 and abs(p[2])<1e-6]
    back=[i+1 for i,p in enumerate(N) if abs(p[1]-200)<1e-6]; sym=[i+1 for i,p in enumerate(N) if abs(p[0]-340)<1e-6]
    # 하중: 30 x 20 mm 손바닥 끝, x 83 y 0~20
    xc=83.; ld=[i+1 for i,p in enumerate(N) if abs(p[2])<1e-6 and abs(p[0]-xc)<=15 and p[1]<=20.5]
    with open(name+'.inp','w') as f:
        f.write('*NODE,NSET=ALL\n'+''.join(f'{i+1},{p[0]:.5f},{p[1]:.5f},{p[2]:.5f}\n' for i,p in enumerate(N)))
        e=0
        for s in E:
            if not E[s]: continue
            f.write(f'*ELEMENT,TYPE=S8R,ELSET={s}\n')
            for q in E[s]: e+=1; f.write(f'{e},'+','.join(map(str,q))+'\n')
        f.write('*MATERIAL,NAME=ST\n*ELASTIC\n205000,0.3\n*PLASTIC\n180,0\n300,0.15\n350,0.3\n')
        for s in E:
            if E[s]: f.write(f'*SHELL SECTION,ELSET={s},MATERIAL=ST\n{t}\n')
        for nm,l in (('SUP',sup),('BACK',back),('SYM',sym),('LD',ld)): f.write(f'*NSET,NSET={nm}\n'+''.join(f'{i},\n' for i in l))
        f.write('*BOUNDARY\nSUP,1,3\nBACK,1,3\nSYM,1,1\nSYM,5,5\n')
        for FF in (F,0.001):
            f.write(f'*STEP,NLGEOM,INC=200\n*STATIC\n0.1,1.,1e-5,0.2\n*CLOAD,OP=NEW\nLD,3,{-FF/len(ld):.6f}\n*NODE PRINT,NSET=LD,FREQUENCY=999\nU\n*EL PRINT,ELSET=PL,FREQUENCY=999\nPEEQ\n*END STEP\n')
    r=subprocess.run(['ccx','-i',name],capture_output=True,text=True)
    d=open(name+'.dat').read().split('displacements')[1:]
    out=[]
    for b in d:
        L=[l.split() for l in b.split('equivalent')[0].splitlines()[1:]]
        out.append(min(float(l[3]) for l in L if len(l)==4))
    pe=[max([float(l.split()[2]) for l in b.split('equivalent')[1].splitlines()[1:] if len(l.split())==3] or [0]) for b in d if 'equivalent' in b]
    print(f'{name}: 턱 {lip} 덧쇠 {hat} F {F:.0f} N  누를 때 {out[0]:.2f} mm, 뗀 뒤 {out[-1]:.2f} mm, 소성 {max(pe):.4f}, 단계 {len(out)}',flush=True)
if __name__=='__main__':
    os.chdir('/tmp'); 
    for F in (100,250):
        run('l70',7.0,0,F); run('l27',2.7,0,F); run('l27h',2.7,2.1,F)
