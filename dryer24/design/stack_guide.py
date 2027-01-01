"""쌓기 키트 안내 그림 (초안). python stack_guide.py → img_d2/stack_guide.png. 그림만으로 뜻이 통하게, 글은 나라별로 바꿈"""
import os,math
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); FONT='KR.otf' if os.path.exists('KR.otf') else os.path.expanduser('~/work/KR.otf')
LIM=95      # 세탁기 허용 무게 kg (인증 112절). 제품 무게가 정해지면 이 숫자만 고침
S=3; W,H=1650,1180; im=Image.new('RGB',(W*S,H*S),'#FFFFFF'); d=ImageDraw.Draw(im)
K,G,O,B='#1D1E20','#C9C5BE','#E8742A','#4C8FBF'
T=lambda x,y,t,n=26,c=K,a='lm': d.text((x*S,y*S),t,font=ImageFont.truetype(FONT,n*S),fill=c,anchor=a)
def L(p,c=K,w=4,cl=False):
    q=[(x*S,y*S) for x,y in p]+([(p[0][0]*S,p[0][1]*S),(p[1][0]*S,p[1][1]*S)] if cl else []); d.line(q,fill=c,width=int(w*S),joint='curve')
    if not cl: [d.ellipse([(x-w/2)*S,(y-w/2)*S,(x+w/2)*S,(y+w/2)*S],fill=c) for x,y in(p[0],p[-1])]
def R(x0,y0,x1,y1,r=8,c=K,w=4,f=None): d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],r*S,outline=c,width=int(w*S) if c else 0,fill=f)
def E(x,y,r,c=K,w=4,f=None): d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],outline=c,width=int(w*S),fill=f)
def A(p,c=K,w=5,h=15):
    L(p,c,w); (x0,y0),(x1,y1)=p[-2:]; a=math.atan2(y1-y0,x1-x0); d.polygon([((x1+h*.5*math.cos(a)-h*q*math.cos(a+s))*S,(y1+h*.5*math.sin(a)-h*q*math.sin(a+s))*S) for q,s in((0,0),(1.4,.5),(1.4,-.5))],fill=c)
def bez(p0,p1,p2,p3,n=40): return [tuple(sum(k*q[i] for k,q in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),(p0,p1,p2,p3))) for i in(0,1)) for t in[j/n for j in range(n+1)]]
def head(x,n,a,b): E(x+24,70,24,None,0,K); T(x+24,69,str(n),28,'#FFFFFF','mm'); T(x+62,56,a,29); T(x+62,92,b,20,'#5A5A5A')
def dryer(x,y,s,tank=None):      # 앞모습: 위 검은 띠, 왼쪽 물통, 문
    R(x,y,x+s,y+s*1.4,8,K,4,'#FFFFFF'); R(x+4,y+4,x+s-4,y+s*.17,4,None,0,K); R(x+4,y+4,x+s*.25,y+s*.26,3,K,3,tank or '#FFFFFF'); R(x+s*.06,y+s*.07,x+s*.2,y+s*.115,3,None,0,'#FFFFFF'); E(x+s*.54,y+s*.72,s*.36,K,4,'#3A3D42'); E(x+s*.54,y+s*.72,s*.27,G,2)
def washer(x,y,s): R(x,y,x+s,y+s*1.4,8,K,4,'#FFFFFF'); L([(x+4,y+s*.2),(x+s-4,y+s*.2)],K,3); E(x+s*.78,y+s*.1,s*.05,K,3); E(x+s*.5,y+s*.78,s*.31,K,4,'#E9EDF0'); E(x+s*.5,y+s*.78,s*.22,G,3)
# 1. 배수 호스
head(50,1,'기본은 배수 호스입니다','물통을 비울 필요가 없습니다')
X=235; dryer(X,150,215,G); washer(X,456,215)
h=X-70; R(h-18,722,h+18,754,2,None,0,'#D6E6F0'); L(bez((X-2,172),(X-60,172),(h,200),(h,300)),B,9); L([(h,300),(h,610)],B,9); R(h-21,600,h+21,757,4,K,4,'#FFFFFF'); L([(h,610),(h,668)],B,9); [L([(h+q,682),(h+q,692)],B,4) for q in(-5,5)]; L([(h-18,722),(h+18,722)],B,3); L([(h-55,456),(h-55,172)],'#8A8780',2); L([(h-63,456),(h-47,456)],'#8A8780',2); L([(h-63,172),(h-47,172)],'#8A8780',2); T(h-62,314,'80 cm',18,'#5A5A5A','rm') if 0 else T(h-55,145,'약 80 cm',18,'#5A5A5A','mm')
E(X+262,205,24,None,0,'#3C8D5A'); L([(X+251,206),(X+260,215),(X+274,196)],'#FFFFFF',6)
T(290,782,'물통은 그대로 끼워 두세요',22,K,'mm'); T(290,812,'호스 끝은 건조기 뒤 배수 이음보다 낮게, 물에 잠기지 않게',19,K,'mm')
# 2. 주황 3 L
x0=600; head(x0-20,2,'주황 통이 끼워져 있는지 확인','쌓으면 늘 주황 통을 씁니다. 기사가 끼웁니다')
bx,by=x0+20,480      # 물통 (비스듬히 본 상자)
L([(bx,by),(bx+300,by),(bx+300,by+200),(bx,by+200)],K,4,True); L([(bx,by),(bx+70,by-75),(bx+370,by-75),(bx+300,by)],K,4); L([(bx+370,by-75),(bx+370,by+125),(bx+300,by+200)],K,4); R(bx+3,by+112,bx+297,by+197,3,None,0,'#D6E6F0'); L([(bx+3,by+112),(bx+297,by+112)],B,4)
def ell(x,y,a,b,c=K,w=4,f=None): d.ellipse([(x-a)*S,(y-b)*S,(x+a)*S,(y+b)*S],outline=c,width=int(w*S),fill=f)
hx,hy=bx+125,by-38; ell(hx,hy,34,15,K,4,'#EDEBE7'); ell(bx+255,by-38,52,22)
def cyl(x,y,r,h,f): d.rectangle([(x-r)*S,y*S,(x+r)*S,(y+h)*S],fill=f); ell(x,y+h,r,r*.42,K,4,f); d.rectangle([(x-r+3)*S,(y+h-10)*S,(x+r-3)*S,(y+h)*S],fill=f); L([(x-r+2,y),(x-r+2,y+h)]); L([(x+r-2,y),(x+r-2,y+h)]); ell(x,y,r+5,(r+5)*.42,K,4,f); L([(x-r*.7,y),(x+r*.7,y)],K,7)
d.rectangle([(hx-26)*S,(hy+4)*S,(hx+26)*S,(hy+150)*S],fill=O); ell(hx,hy+150,26,11,K,4,O); d.rectangle([(hx-23)*S,(hy+138)*S,(hx+23)*S,(hy+150)*S],fill=O); L([(hx-24,hy+4),(hx-24,hy+150)]); L([(hx+24,hy+4),(hx+24,hy+150)]); ell(hx,hy,34,15,K,4,O); L([(hx-12,hy+8),(hx+12,hy-8)],K,7); T(hx,hy+80,'3 L',25,'#FFFFFF','mm')
E(hx,250,58,O,5); ell(hx,236,34,15,K,4,O); L([(hx-12,244),(hx+12,228)],K,7); T(hx,272,'3 L',22,O,'mm'); L([(hx,310),(hx,hy-22)],O,4); E(hx+50,204,20,None,0,'#3C8D5A'); L([(hx+41,205),(hx+48,212),(hx+60,196)],'#FFFFFF',5)
cyl(hx+185,236,26,52,'#6A6C70'); T(hx+185,322,'검은 통은 보관',20,K,'mm'); T(hx+185,349,'(바닥에 내려 쓸 때 다시)',17,'#5A5A5A','mm')
T(bx+185,by+226,'물이 약 3 L 차면 멈춥니다',22,K,'mm'); T(bx+185,by+262,'씻은 뒤에는 누르고 시계 방향으로 끝까지',19,'#5A5A5A','mm'); T(bx+185,by+300,'없으면 쓰지 말고 서비스에 연락하세요',21,'#B3261E','mm')
# 3. 도중에 비우기
x0=1140; head(x0-10,3,'도중에 한두 번 비웁니다','호스 없이 약 4 kg 넘을 때 (물통을 비우고 시작한 경우)')
R(x0,150,x0+440,265,8,None,0,'#0A0B0D'); q=(x0+85,212); w='#F3B65B'
L([(q[0]-34,q[1]-22),(q[0]-34,q[1]+32),(q[0]+34,q[1]+32),(q[0]+34,q[1]-22)],w,6); L([(q[0]-34,q[1]+6),(q[0]-16,q[1]-2),(q[0],q[1]+5),(q[0]+16,q[1]+12),(q[0]+34,q[1]+5)],w,5); A([(q[0],q[1]-42),(q[0],q[1]-18)],w,5,13)
T(x0+260,208,'H02',64,'#FFF4E2','mm'); T(x0+220,292,'물통 그림이 깜박이고 소리가 나면',20,'#5A5A5A','mm')
def step(x,y,n,t): E(x,y,17,K,3); T(x,y-1,n,20,K,'mm'); T(x+30,y,t,23)
step(x0+20,345,'a','두 손으로 수평으로 꺼냅니다'); step(x0+20,395,'b','비우고 끝까지 밀어 넣습니다'); step(x0+20,445,'c','시작을 누르면 이어서 말립니다')
sx,sy=x0+30,500; R(sx+190,sy+130,sx+400,sy+215,10,K,4); L([(sx+170,sy+130),(sx+420,sy+130)],K,5)      # 싱크
c,s=math.cos(math.radians(35)),math.sin(math.radians(35)); rot=lambda u,v:(sx+62+u*c-v*s,sy-28+u*s+v*c)
L([rot(*q) for q in((0,0),(180,0),(180,80),(0,80))],K,4,True); a=rot(180,8); L(bez(a,(a[0]+38,a[1]+2),(a[0]+48,a[1]+20),(a[0]+48,sy+196)),B,10); cx,cy=rot(52,40); L([rot(45,24),rot(45,56)],O,16)
T(x0+10,752,'무겁습니다. 물통이 눈높이보다 높으면 튼튼한',19); T(x0+10,780,'발판에 서서 꺼내세요. 세탁기나 열린 문을',19); T(x0+10,808,'딛지 마세요.',19)
for q in(540,1090): L([(q,50),(q,820)],G,2)
R(50,850,1600,1155,8,K,3,'#FFF6DD'); d.polygon([(105*S,872*S),(68*S,936*S),(142*S,936*S)],outline=K,fill='#F6C945',width=4*S); T(105,914,'!',38,K,'mm')
T(170,882,'쌓기 전에 모두 맞는지 확인합니다. 하나라도 확인되지 않으면 쌓지 않습니다.',24,'#B3261E')
for n,(a,b) in enumerate((('세탁기','앞에서 빨래를 넣는 세탁기'),('제조사','다른 회사 건조기를 쌓아도 된다고 설명서에 적혀 있음'),('허용 무게',f'{LIM} kg 이상'),('크기','폭 595~600 mm, 깊이 550 mm 이상'),('윗판','평평하고 단단함'),('바닥','수평'))):
    x,y=170+(n%2)*560,928+(n//2)*40; R(x,y-11,x+22,y+11,3,K,3); T(x+36,y,a,21,'#5A5A5A'); T(x+130,y,b,21)
L([(170,1040),(1570,1040)],G,2)
T(170,1064,'설치, 이동, 내리기는 서비스 기사만 합니다. 고정 키트와 벽 끈을 풀지 마세요.',22)
T(170,1098,'E31이 나오면 두 기기 모두 만지지 말고 집 밖으로 나와 서비스에 연락하세요.',22)
R(172,1120,196,1146,2,K,3); L([(184,1122),(184,1144)],K,2); T(208,1133,'설치 전에 설명서를 읽으세요.',22)
T(1580,1133,'보류 중 초안: 지금은 쌓기 키트를 팔지 않음',22,'#B3261E','rm')
im.resize((W,H),Image.LANCZOS).save(D+'/img_d2/stack_guide.png')
