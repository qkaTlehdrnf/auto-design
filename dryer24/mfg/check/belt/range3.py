"""인증 223절 범위 (-19~+12도, 벨트 2176 ±0.5 %) 에서 걸기 여유, 귀·커넥터·몸통과 옆판"""
import math,sign as s,cadquery as cq
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;H=(565.,90.)
for L in(2176,2174,2172,2178,2180): print(L,'각도 범위 짧음~늘어남', end=' ');g=lambda T:min((abs(s.length(s.rt(s.MOT,t/10))[0]-T),t/10) for t in range(-260,200))[1];print([g(L*.995),g(L),g(L*1.005*1.01)])
P=(550.,282.)
def rt(p,t):
    c,q=math.cos(math.radians(t)),math.sin(math.radians(t));return(P[0]+(p[0]-P[0])*c-(p[1]-P[1])*q,P[1]+(p[0]-P[0])*q+(p[1]-P[1])*c)
k=s.DF
for pin in(-19,-21):
    for d in(0,25): s.DF=rt(k,d);print('핀',pin,'내림',d,'짧은 벨트 2165.1 여유',round(2165.1-s.length(s.rt(s.MOT,pin))[0],1))
s.DF=k
L=lambda n:cq.importers.importStep(D+n+'.step').val()
S={n:L(n) for n in('side_panel_R','hp_module_lower','hp_module_upper','pipe_aux_out','pipe_discharge','drum_shell')}
R=lambda b,t:b.rotate(V(H[0],0,H[1]),V(H[0],-1,H[1]),t)
cyl=lambda d,a,b,x,z:cq.Solid.makeCylinder(d/2,b-a,V(x,a,z),V(0,1,0))
body=cyl(100,386,510,525,125)
con=lambda a:cq.Workplane('XY').box(14,40,36).translate((56,440,0)).val().rotate(V(0,0,0),V(0,-1,0),a).translate(V(525,0,125))
IT={'몸통':body,'커넥터75':con(75),'커넥터90':con(90),'귀550':cyl(20,378,381,550,246),'귀525':cyl(20,378,381,525,243)}
for n,b in IT.items():
    for t in(-21,-19,0,12,14):
        q=R(b,t);print(n,t,sorted((round(q.distance(x),1),m) for m,x in S.items())[:2],flush=True)
for x in(525,550): print('귀 자리',x,[[round(v) for v in s.rt((x,243 if x==525 else 246),t)] for t in(-19,0,12)])
