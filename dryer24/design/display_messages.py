from PIL import Image, ImageDraw, ImageFont
import math
S=3; W,H=1500,3900; im=Image.new('RGB',(W*S,H*S),'#F4F2EE'); d=ImageDraw.Draw(im); F=lambda n:ImageFont.truetype('KR.otf',n*S)
on,dim,bl='#FFF4E2','#24252A','#F3B65B'
P=lambda q,ox,oy,k:[((ox+x*k)*S,(oy+y*k)*S) for x,y in q]
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgcde','7':'abc','8':'abcdefg','E':'afged','H':'fbgec','C':'afed','d':'bcdeg','P':'abefg','9':'abcdfg',' ':'','-':'g'}
def dig(ch,x,y,h,c):
    w=h*.5;t=h*.11;G={'a':((t*.6,0),(w-t*.6,0)),'g':((t*.6,h/2),(w-t*.6,h/2)),'d':((t*.6,h),(w-t*.6,h)),'f':((0,t*.6),(0,h/2-t*.6)),'e':((0,h/2+t*.6),(0,h-t*.6)),'b':((w,t*.6),(w,h/2-t*.6)),'c':((w,h/2+t*.6),(w,h-t*.6))}
    for s,(a,b) in G.items(): d.line([((x+a[0])*S,(y+a[1])*S),((x+b[0])*S,(y+b[1])*S)],fill=c if s in SEG[ch] else dim,width=int(t*S))
def line(q,c,w=3,cl=False): d.line(q+([q[0]] if cl else []),fill=c,width=int(w*S),joint='curve')
def circ(x,y,r,c,w=3,f=None): d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],outline=c,width=int(w*S),fill=f)
def shirt(x,y,c): line(P([(-14,-12),(-5,-13),(0,-9),(5,-13),(14,-12),(17,-2),(9,-1),(9,13),(-9,13),(-9,-1),(-17,-2)],x,y,1),c,3,True)
def filt(x,y,c): line(P([(-14,-10),(14,-10),(8,12),(-8,12)],x,y,1),c,3,True);line(P([(-11,-3),(11,-3)],x,y,1),c,2);line(P([(-9,4),(9,4)],x,y,1),c,2)
def therm(x,y,c): d.rounded_rectangle([(x-5)*S,(y-16)*S,(x+5)*S,(y+6)*S],5*S,outline=c,width=3*S);circ(x,y+10,8,c,3,c);line(P([(0,-6),(0,8)],x,y,1),c,3);[line(P([(9,q),(14,q)],x,y,1),c,2) for q in(-12,-5,2)]
def door(x,y,c): circ(x-2,y,14,c);line(P([(12,-14),(18,-17),(18,17),(12,14)],x,y,1),c,3)
def tank(x,y,c): line(P([(-14,-10),(-14,12),(14,12),(14,-10)],x,y,1),c,3);line(P([(-14,0),(-7,-3),(0,0),(7,3),(14,0)],x,y,1),c,3);line(P([(0,-19),(0,-9)],x,y,1),c,3);line(P([(-4,-13),(0,-8),(4,-13)],x,y,1),c,3)
def snow(x,y,c):
    for a in (0,60,120):
        u,v=math.cos(math.radians(a+90)),math.sin(math.radians(a+90)); line(P([(-15*u,-15*v),(15*u,15*v)],x,y,1),c,3)
        for s in(1,-1):
            for e in(35,-35):
                p,q=math.cos(math.radians(a+90+e)),math.sin(math.radians(a+90+e)); line(P([(s*8*u,s*8*v),(s*(8*u+6*p),s*(8*v+6*q))],x,y,1),c,2)
def moon(x,y,c): line([((x+r*math.cos(math.radians(a))+o)*S,(y+r*math.sin(math.radians(a)))*S) for r,o,A in((12,0,range(50,311,10)),(10,6,range(300,59,-10))) for a in A],c,3,True)
def hang(x,y,c): line(P([(-15,9),(0,-3),(15,9)],x,y,1),c,3,True);line(P([(0,-3),(0,-7),(4,-10),(1,-14),(-3,-12)],x,y,1),c,3)
def load(x,y,c,h):
    circ(x,y,15,c); a=math.degrees(math.asin(h/15)); d.chord([(x-11)*S,(y-11)*S,(x+11)*S,(y+11)*S],a,180-a,fill=c)
def basic(x,y,c): load(x,y,c,-5)      # 드럼이 거의 참
def quick(x,y,c): load(x,y,c,6)       # 드럼 바닥에만 조금 = 소량
def towel(x,y,c): line(P([(-17,-13),(17,-13)],x,y,1),c,3);line(P([(-11,-13),(-11,14),(11,14),(11,-13)],x,y,1),c,3);line(P([(-11,5),(11,5)],x,y,1),c,2);line(P([(-11,9),(11,9)],x,y,1),c,2)      # 걸이에 건 수건
def quilt(x,y,c): [d.rounded_rectangle([(x-17)*S,(y+q)*S,(x+17)*S,(y+q+11)*S],5.5*S,outline=c,width=3*S) for q in(-16,-6,4)]      # 접어 쌓은 두꺼운 이불
def bed(x,y,c):      # 이불 둘째 안: 옆에서 본 침대 (머리판, 베개, 두꺼운 덮개)
    line(P([(-17,-14),(-17,14)],x,y,1),c,3);line(P([(17,6),(17,14)],x,y,1),c,3);line(P([(-17,9),(17,9)],x,y,1),c,3)
    d.rounded_rectangle([(x-14)*S,(y-3)*S,(x-5)*S,(y+4)*S],3*S,fill=c);d.pieslice([(x-4)*S,(y-9)*S,(x+18)*S,(y+17)*S],180,360,fill=c);d.rectangle([(x-4)*S,(y+4)*S,(x+18)*S,(y+6)*S],fill=c)
def feather(x,y,c): line(P([(-13,14),(11,-11)],x,y,1),c,3);line(P([(-8,8),(-9,-2),(-1,-11),(13,-14),(11,-1),(2,7)],x,y,1),c,3,True)
def timed(x,y,c): circ(x,y+2,13,c);line(P([(0,2),(0,-6)],x,y,1),c,3);line(P([(0,2),(6,2)],x,y,1),c,3);line(P([(-4,-15),(4,-15)],x,y,1),c,3)
def wool(x,y,c): circ(x,y,14,c);[d.arc([(x-14+q)*S,(y-14)*S,(x+14+q)*S,(y+14)*S],100,260,fill=c,width=3*S) for q in(8,16)]
COURSE=(basic,shirt,towel,quilt,quick,feather,timed,wool)
def ico(f,x,y,c):
    global d
    n=44*S; q=Image.new('RGB',(n,n),'#0A0B0D'); o=d; d=ImageDraw.Draw(q); f(22,22,c); d=o; m=int(n*.68); im.paste(q.resize((m,m),Image.LANCZOS),(int(x*S-m/2),int(y*S-m/2)))
def panel(x,y,t,ic,start,col=None,u=0):
    col=col or on
    d.rounded_rectangle([x*S,y*S,(x+560)*S,(y+130)*S],10*S,fill='#0A0B0D')
    for k,n in enumerate(COURSE): ico(n,x+40+k%4*46,y+20+k//4*30,ic['s'] if ic.get('s') and k==ic.get('k',0) else dim)
    for k,(f,n) in enumerate(((therm,'h'),(door,'d'),(tank,'t'),(filt,'f'),(snow,'c'),(hang,'w'),(moon,'m'))): ico(f,x+40+k%4*46,y+80+k//4*30,ic.get(n,dim))
    d.text(((x+458)*S,(y+106)*S),'eco',font=F(20),fill=on if ic.get('e') else dim,anchor='mm')
    X=x+245
    for i,ch in enumerate(t): dig(ch,X+i*50+(20 if i else 0),y+30,70,col)
    if t[0] not in 'CEHPd -' and t.strip(): [circ(X+51,y+q,3.5,on,1,on) for q in(52,80)]
    elif 1: [circ(X+51,y+q,3.5,dim,1,dim) for q in(52,80)]
    d.text(((x+409)*S,(y+24)*S),'°',font=F(19),fill=on if u else dim)
    if u: d.rectangle([(X+44)*S,(y+44)*S,(X+58)*S,(y+88)*S],fill='#0A0B0D');[circ(X+51,y+q,3.5,dim,1,dim) for q in(52,80)]
    line(P([(-8,-12),(-8,12),(13,0)],x+445,y+65,1),bl if start else dim,3,True);circ(x+500,y+65,30,'#8d8881',2,'#B9B2A8');line(P([(-7,-11),(-7,11),(12,0)],x+500,y+65,1),'#1b1c1e',3,True)
R=[('코스 7개 (다이얼로 고름, 하나만 켜짐)',('300',{'s':on,'k':2},0),'기본, 셔츠·합성, 수건, 이불 / 소량, 섬세, 시간. 보기는 수건. 울 자리는 꺼 둠.'),
('평소',('145',{'s':on},0),'남은 시간과 코스만 켜집니다.'),
('저소음 켬 (예약 버튼 2초)',('550',{'s':on,'m':on},0),'달이 켜지고, 늘어난 시간이 바로 보입니다. 끝나면 꺼집니다.'),
('유럽·영국의 기본 코스',('420',{'s':on,'e':on},0),'eco 는 코스를 고를 때부터 끝까지 켜집니다 (유럽·영국만).'),
('더운 방에서 시작 (H05)',('235',{'s':on,'h':on},0),'온도계가 켜지고, 늘어난 시간을 처음부터 보여 줍니다.'),
('운전 중 더워짐 (H06)',('110',{'s':on,'h':bl},0),'온도계가 깜박입니다. 방을 환기하라는 뜻입니다.'),
('추운 방 (H61)',('H61',{'c':bl},0),'눈송이가 깜박이고 번호가 항상 보입니다.'),
('압축기 예열, 준비 중',('120',{'s':on,'c':on},0),'눈송이가 깜박이지 않고 켜집니다. 숫자는 시작까지 남은 시간입니다.'),
('물통이 가득 참 (H02)',('H02',{'s':on,'t':bl},0),'물통이 깜박이고, 숫자 자리는 번호와 남은 시간이 번갈아 나옵니다.'),
('필터 청소 (H01, H04, H08, H09)',('H01',{'s':on,'f':bl},0),'필터가 깜박이고 번호와 시간이 번갈아 나옵니다.'),
('문을 닫으세요 (H03)',('H03',{'s':on,'d':bl},0),'문이 깜박이고 번호와 시간이 번갈아 나옵니다.'),
('건조 정도 바꿈 (더 마름 = 3)',('d 3',{'s':on},0),'버튼을 누르면 단계가 2초 보이고, 바뀐 시간(4:55)이 나옵니다.'),
('가득 넣고 더 마름: 물통 미리 알림',('455',{'s':on,'t':on},0),'물통이 깜박이지 않고 켜집니다. 도중에 비워야 할 수 있습니다.'),
('이불 뒤집기 (이불 코스 중간, 한 번)',('210',{'s':bl,'k':3,'d':bl},0),'소리와 함께 이불과 문이 같이 깜박입니다. 안 열어도 계속 말립니다.'),
('덜 말랐음 (H07)',('H07',{},0),'운전이 끝난 뒤 그림 없이 번호가 항상 보입니다.'),
('방이 38 °C 를 넘어 못 시작함 (H66)',('H66',{'s':bl,'k':5,'h':bl},0),'고른 코스 (섬세·저온 시간) 와 온도계가 깜박이고 거절음.'),
('방이 더워 덜 마르고 끝남 (H05·H06)',('H06',{'h':on},0),'15분 뒤 꺼지고, 다시 켜거나 문을 열 때 한 번 더 보입니다.'),
('가열이 자꾸 꺼져 끝냄 (H67)',('H67',{},0),'번호만 보입니다. 그림을 켜지 않습니다. 짧은 소리 한 번.'),
('물통을 확인해 주세요 (H68)',('H68',{'s':on,'t':on},0),'물통이 깜박임 없이 켜짐. 건조는 계속, 남은 시간과 번갈아.'),
('물통이 빠져 있음 (H69)',('H69',{'t':bl},0),'물통이 깜박입니다. 끼우면 사라집니다.'),
('배수 호스로 맞춤 (P 1)',('P 1',{},0),'멈춰 있을 때 건조 정도 + 예약 5초. 물통은 P 0.'),
('정전 뒤',('052',{'s':on,'d':bl},0),'문이 깜박입니다. 문을 열었다 닫으면 시작 그림이 깜박입니다.'),
('문을 닫은 뒤 (정전 복귀)',('052',{'s':on},1),'시작 버튼 옆 삼각형이 깜박입니다. 누르면 이어집니다.'),
('문 센서 불일치 (H60)',('H60',{'d':bl},0),'문이 깜박이고 번호가 항상 보입니다. 시작되지 않습니다.'),
('운전 끝',('000',{'f':on},0),'필터가 깜박이지 않고 켜집니다. 매번 켜지는 알림입니다.'),
('구김 방지 중 (건조는 끝남)',('000',{'f':on,'w':on},0),'옷걸이가 켜져 있으면 가끔 돌고 있습니다. 문을 열면 끝납니다.'),
('과열로 멈췄습니다 (E50)',('E50',{},0),'깜박임 없이 켜지고 소리가 이어집니다. 10분 뒤 소리만 작아집니다.'),
('E49 뒤 아직 뜨거울 때 시작을 누름',('104',{'h':on},0,None,1),'거절음과 함께 3초 동안 압축기 온도를 보이고 E49로 돌아갑니다.'),
('정전 뒤 뜨거운 빨래 (H63)',('H63',{'d':bl},0),'문이 깜박이고 번호가 항상 보입니다. 문을 열면 사라집니다.'),
('점검 뒤 송풍 (H64)',('H64',{},0),'그림 없이 번호만 보입니다. 송풍 뒤 저절로 가열로 이어집니다.'),
('문 열지 말고 집 밖에서 연락하세요 (E31)',('E31',{},0),'짧은 소리 셋이 되풀이됩니다. 다른 E 번호도 저절로 안 꺼집니다.'),
('빨래가 마르지 않았습니다 (H57)',('H57',{},0),'번호만 보입니다. 쓰지 말고 서비스에 연락하세요.'),
('안전 장치를 확인할 수 없음 (E58)',('E58',{},0),'번호만 가만히 켜짐. 다시 켜지 말고 서비스에 연락하세요.')]
d.text((40*S,22*S),'화면 안내 제안: 코스 그림 8칸(울은 꺼 둠), eco 글자, 알림 그림 7개',font=F(32),fill='#1b1c1e'); d.text((40*S,68*S),'주황색은 깜박임을 나타냅니다. 실제 표시는 모두 흰색입니다. 어두운 칸은 꺼진 세그먼트이며 실제로는 거의 안 보입니다.',font=F(19),fill='#555')
for i,(h,a,b) in enumerate(R):
    x=40+(i%2)*730;y=112+(i//2)*222; d.text((x*S,y*S),h,font=F(24),fill='#1b1c1e'); panel(x,y+36,*a); d.text((x*S,(y+172)*S),b,font=F(20),fill='#333')
im.resize((W,H),Image.LANCZOS).save('/mnt/project-files/dryer24/design/img_d2/display_messages.png')
