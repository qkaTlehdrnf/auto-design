"""배수 호스 봉투·빠른 안내서 그림. python hose_guide.py → img_d2/hose_guide_ko.png, _en.png (첫 전원 고르기 전 펌웨어), hose_guide_dial_ko.png, _en.png (다이얼로 고르기 + 나중에 바꿀 때). 글 원본은 service/codes/manual_text.csv 의 "배수 호스 봉투 그림 글" """
import os,csv,re
D=os.path.dirname(os.path.abspath(__file__)); src=open(D+'/stack_guide.py').read(); exec(src[src.index('import os,math'):src.index('# 1. 배수 호스')])      # 그리기 도구만 가져옴
row=next(r for r in csv.reader(open(D+'/../service/codes/manual_text.csv',encoding='utf-8-sig')) if r and r[0]=='배수 호스 봉투 그림 글')
W,H=1650,700
def wrap(t,n,w):
    f=ImageFont.truetype(FONT,n*S); o=['']
    for q in t.split(): o=o[:-1]+[(o[-1]+' '+q).strip()] if f.getlength((o[-1]+' '+q).strip())<=w*S else o+[q]
    return o
def parts(t):      # 44행: 처음 켰을 때 // 나중에 달았을 때 {그 앞 펌웨어} 옛 그림
    a,b=re.split(r'\{[^}]*: hose_guide\}',t); u,v=re.sub(r'^\{[^}]*\}','',a).split(' // ')
    return [[re.sub(r'^\s*\[.*?\]\s*','',q).strip() for q in x.split(' / ')] for x in(u,v,b)]
SEC={'ko':'3초','en':'3 s'}
SEG={'P':'abefg','1':'bc','0':'abcdef',' ':''}
def digits(x,y,txt,h=68,w=34,t=7):      # 세 자리 숫자
    for j,ch in enumerate(txt):
        gx=x+j*48+(14 if j else 0); G_={'a':((4,0),(w-4,0)),'g':((4,h/2),(w-4,h/2)),'d':((4,h),(w-4,h)),'f':((0,4),(0,h/2-4)),'e':((0,h/2+4),(0,h-4)),'b':((w,4),(w,h/2-4)),'c':((w,h/2+4),(w,h-4))}
        for s_,(a,b) in G_.items(): d.line([((gx+a[0])*S,(y+a[1])*S),((gx+b[0])*S,(y+b[1])*S)],fill='#FFF4E2' if s_ in SEG[ch] else '#1d1f23',width=t*S)
def icon(x,y,hose,c='#FFF4E2'):      # 화면 그림과 같은 꼴 (lcd_first_power.py)
    if hose: L([(x-22,y+24),(x-22,y-6)]+[(x-6+16*math.cos(math.radians(a)),y-6+16*math.sin(math.radians(a))) for a in range(180,361,10)]+[(x+10,y+3)],c,5); L([(x+1,y+10),(x+1,y+24)],c,5); L([(x+19,y+10),(x+19,y+24)],c,5)
    else: L([(x-22,y-10),(x-22,y+22),(x+22,y+22),(x+22,y-10)],c,5); L([(x-22,y+2),(x-8,y-3),(x+8,y+5),(x+22,y)],c,4); L([(x,y-26),(x,y-12)],c,5); L([(x-7,y-16),(x,y-9),(x+7,y-16)],c,5)
def lcd(x,y,hose): R(x,y,x+270,y+105,8,None,0,'#0A0B0D'); icon(x+42,y+53,hose); digits(x+92,y+18,'P 1' if hose else 'P 0')
def first(lang):      # 처음 켰을 때: 다이얼로 고르기
    global im,d
    t,*st,foot=parts(row[1 if lang=='ko' else 2])[0]; sec=SEC[lang]; im=Image.new('RGB',(W*S,620*S),'#FFFFFF'); d=ImageDraw.Draw(im); T(50,60,t,38)
    for k,(x,w) in enumerate(((50,620),(725,520),(1300,300))):
        E(x+22,140,22,None,0,K); T(x+22,139,str(k+1),26,'#FFFFFF','mm')
        for j,q in enumerate(wrap(st[k],25,w-56)): T(x+56,140+j*33,q,25)
        if k: L([(x-25,115),(x-25,510)],G,2)
    lcd(50,275,0); lcd(375,275,1)
    L([(330,312),(366,312)],B,5); A([(330,312),(362,312)],B,5,14); A([(365,342),(333,342)],B,5,14)
    cx,cy=845,330; E(cx,cy,82,None,0,'#0A0B0D'); E(cx,cy,66,'#8E877C',3,'#B9B2A8'); E(cx,cy,52,'#9C958A',2)      # 다이얼
    A([(cx+108*math.cos(math.radians(a)),cy+108*math.sin(math.radians(a))) for a in range(-140,-29,5)],O,8,20); A([(cx+108*math.cos(math.radians(a)),cy+108*math.sin(math.radians(a))) for a in range(140,29,-5)],O,8,20)
    lcd(980,275,1); R(975,270,1255,385,11,O,5)
    E(1385,330,50,O,5,'#FFFFFF'); T(1385,328,sec,33,O,'mm'); A([(1450,330),(1480,330)],K,5,15); E(1530,330,34,None,0,'#3C8D5A'); L([(1514,331),(1526,343),(1547,317)],'#FFFFFF',8)
    R(50,530,1600,590,8,K,3,'#F4F2EE'); T(825,559,foot,26,K,'mm'); return im
for lang,txt,ver in [(l,t,v) for v in(1,2) for l,t in(('ko',row[1]),('en',row[2]))]:
    title,*st,foot=parts(txt)[{1:2,2:1}[ver]]; assert len(st)==4
    im=Image.new('RGB',(W*S,H*S),'#FFFFFF'); d=ImageDraw.Draw(im); T(50,60,title,38)
    XS=(50,400,700,1330)
    for k,(x,w) in enumerate(zip(XS,(300,250,580,270))):
        E(x+22,140,22,None,0,K); T(x+22,139,str(k+1),26,'#FFFFFF','mm')
        for j,q in enumerate(wrap(st[k],25,w-56)): T(x+56,140+j*33,q,25)
        if k: L([(x-25,115),(x-25,590)],G,2)
    # 2 문 닫기
    x=430; R(x,280,x+190,546,8,K,4,'#FFFFFF'); R(x+4,284,x+186,312,4,None,0,K); E(x+103,417,66,K,4,'#EDEBE7'); E(x+103,417,48,G,2)
    ell=lambda x,y,a,b,c=K,w=4,f=None: d.ellipse([(x-a)*S,(y-b)*S,(x+a)*S,(y+b)*S],outline=c,width=int(w*S),fill=f)
    ell(x+192,417,17,68,K,4,'#3A3D42'); A(bez((x+208,340),(x+200,318),(x+165,318),(x+140,338)),B,6,16)
    # 3 두 버튼 (실제 자리: 화면 350~457, 버튼 x 479·505·532, 시작 568)
    x0,y0=700,300; k_=2.25; px=lambda q:x0+(q-342)*k_; R(x0,y0,x0+590,y0+105,8,None,0,'#0A0B0D'); R(px(350),y0+16,px(457),y0+89,4,'#3a3c40',2)
    ic='#D8D3CA'; yb=y0+54
    for q in(479,505,532): R(px(q)-24,yb-24,px(q)+24,yb+24,7,'#55585d',2)
    for a in(0,1,2): L([(px(479)-11+a*11,yb+10),(px(479)-11+a*11,yb+3-a*8)],ic,5)
    E(px(505),yb,13,ic,3); L([(px(505),yb-8),(px(505),yb),(px(505)+6,yb+4)],ic,3)
    R(px(532)-10,yb-2,px(532)+10,yb+11,2,ic,3); d.arc([(px(532)-7)*S,(yb-14)*S,(px(532)+7)*S,(yb+4)*S],180,360,fill=ic,width=3*S)
    E(px(568),yb,28,None,0,'#B9B2A8'); d.polygon([((px(568)-7)*S,(yb-11)*S),((px(568)-7)*S,(yb+11)*S),((px(568)+12)*S,yb*S)],fill='#1b1c1e')
    for q in(479,505): R(px(q)-28,yb-28,px(q)+28,yb+28,9,O,6); A([(px(q),yb+118),(px(q),yb+44)],O,8,20)
    m=(px(479)+px(505))/2; L([(px(479),yb+118),(px(505),yb+118)],O,8); L([(m,yb+118),(m,yb+136)],O,8)
    E(m,yb+182,44,O,5,'#FFFFFF'); T(m,yb+180,'5 s' if lang=='en' else '5초',31,O,'mm')
    nm=('건조 정도','예약') if lang=='ko' else ('Dryness','Delay'); T(px(479)-36,yb+82,nm[0],23,K,'rm'); T(px(505)+36,yb+82,nm[1],23,K,'lm')
    # 4 P 1
    x=1335; R(x,300,x+260,405,8,None,0,'#0A0B0D')
    if ver==2: icon(x+38,353,1)
    for j,ch in enumerate('P 1'):
        gx,gy,h=x+(86 if ver==2 else 62)+j*48+(14 if j else 0),318,68; w=34; t=7
        G_={'a':((4,0),(w-4,0)),'g':((4,h/2),(w-4,h/2)),'d':((4,h),(w-4,h)),'f':((0,4),(0,h/2-4)),'e':((0,h/2+4),(0,h-4)),'b':((w,4),(w,h/2-4)),'c':((w,h/2+4),(w,h-4))}
        for s_,(a,b) in G_.items(): d.line([((gx+a[0])*S,(gy+a[1])*S),((gx+b[0])*S,(gy+b[1])*S)],fill='#FFF4E2' if s_ in SEG[ch] else '#1d1f23',width=t*S)
    E(x+130,470,30,None,0,'#3C8D5A'); L([(x+116,471),(x+127,482),(x+145,459)],'#FFFFFF',7)
    # 1 비운 물통을 끝까지
    x,y=120,275; R(x,y,x+215,y+300,8,K,4,'#FFFFFF'); R(x+4,y+4,x+211,y+40,4,None,0,K); E(x+120,y+165,78,K,4,'#3A3D42'); E(x+120,y+165,58,G,2)
    q=(-52,44); P0=[(x+6,y+6),(x+56,y+6),(x+56,y+52),(x+6,y+52)]; P1=[(a+q[0],b+q[1]) for a,b in P0]      # 비스듬히 빠져나온 물통
    d.polygon([(a*S,b*S) for a,b in(P1[0],P0[0],P0[1],P0[2],P1[2],P1[3])],fill='#F4F2EE'); L([P1[0],P0[0],P0[1],P0[2],P1[2]],K,4); L([P1[1],P0[1]],K,3)
    d.polygon([(a*S,b*S) for a,b in P1],fill=G); L(P1,K,4,True); R(P1[0][0]+9,P1[0][1]+11,P1[1][0]-9,P1[0][1]+22,4,None,0,'#FFFFFF')
    A([(P1[0][0]-2,P1[2][1]+62),(P1[0][0]+50,P1[2][1]+18)],B,8,20)
    R(50,615,1600,675,8,K,3,'#F4F2EE'); T(825,644,foot,26,K,'mm')
    low=im
    if ver==2: up=first(lang); im=Image.new('RGB',(W*S,(620+H)*S),'#FFFFFF'); im.paste(up,(0,0)); im.paste(low,(0,620*S)); ImageDraw.Draw(im).line([(50*S,620*S),(1600*S,620*S)],fill=K,width=3*S)
    im.resize((W,im.height//S),Image.LANCZOS).save(D+f"/img_d2/hose_guide_{'dial_' if ver==2 else ''}{lang}.png")
