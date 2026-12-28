# dyn5.py에서 고장 형태를 바꿔 넣을 수 있는 dyn5_fault.py를 만든다 (원래 계산식은 그대로)
s=open('dyn5.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
s=s.replace(',cache=True','').replace('(cache=True)','')
r("P='/home/user/w/v3/' if glob.glob('/home/user/w/v3/map_full_0.json') else './'","import os\nP='./'\nFK=int(os.environ.get('FK','0'))   # 0 꺼짐, 1 위로 최대로 붙음, 2 아래로 최대로 붙음, 3 반대 지령, 4 높이 센서 값이 멈춤\nTI=float(os.environ.get('TI','0')) # 고장 난 한 벌을 떼어 내고 나머지 한 벌이 넘겨받을 때까지 걸리는 시간 [s]")
r("m_=10974.","m_=float(os.environ.get('MASS','10974'))")
r("    N=int((Ltot/V+.0)/dt)","    N=int((Ltot/V+.0)/dt); zf=0.; vf=0.; pk=0.; pr=0.")
# 높이 제어가 쓰는 측정값: 4번 고장이면 고장 순간의 값에 멈춤
r("        a1=both<1 or t<td;","        flt=both==1 and t>=td and t<td+TI\n        if not flt: zf=q[1]; vf=v[1]\n        zq=zf if FK==4 else q[1]; vq=vf if FK==4 else v[1]\n        a1=both<1 or t<td;")
r("if both==1 and t>td+.02 and not decided:","if both==1 and t>td+max(.02,TI) and not decided:")
r("vr=max(min((zr-q[1])*6.,4.),-4.); fw=m_*14.*(vr-v[1])","vr=max(min((zr-zq)*6.,4.),-4.); fw=m_*14.*(vr-vq)")
r("fw=m_*(ar_+14*(vr-v[1])*1.4+100*(zr-q[1]))","fw=m_*(ar_+14*(vr-vq)*1.4+100*(zr-zq))")
r("            fw=min(max(fw,-cap),cap)","""            fw=min(max(fw,-cap),cap)
            if flt:
                if FK==0: fw=0.                       # 넘겨받기 전까지 힘 없음
                elif FK==1: fw=.8e6
                elif FK==2: fw=-.8e6
                elif FK==3: fw=-fw""")
r("act[2]+=al*(cm-act[2])","act[2]+=al*(cm-act[2]); pk=max(pk,abs(act[0]),abs(act[1])); pr=max(pr,abs(act[2]))")
r("v[3],q[3],v[4],q[4]])","v[3],q[3],pk,pr])")
open('dyn5_fault.py','w').write(s)
