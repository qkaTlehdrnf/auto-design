import sys; sys.argv=['x']; exec(open('/root/mfg/check/door_v17/glass_open.py').read().split("if __name__")[0])
B=(45,75,105,135,225,255,285,315)
for n,s in {'8':B,'12':B+(26,165,195,334)}.items():
    C=trim(s)
    for m,t in((1,'짧은 시간'),(3,'오래 눌림: ABS 1/3 로 물러짐')):
        for s25 in(20,35,45): u,_,_,F,_=run(C*m,1.45,s25); print(n,t,s25,'테 최대 %.2f 폼 힘 %.0f'%(abs(u).max(),F))
    u0,w0,*_=run(C,1.8,20)
    for at in(180,0): u,w,*_=run(C,1.8,20,3.0,100,at); print('  %d도 100N 테 %.2f 유리 %.2f'%(at,abs(u-u0).max(),(w-w0)[at]))
    print('  명목 1.8, 폼 20/45: %.0f / %.0f N'%(run(C,1.8,20)[3],run(C,1.8,45)[3]))
