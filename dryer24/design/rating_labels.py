"""정격 라벨 (원본 5장), 문 둘레 사본, 보수 기판 라벨 (labels_board), 상자 번호 라벨 (labels_box/serial_*). python rating_labels.py → labels_rating/*.pdf (1:1), img_d2/rating_labels.png
글 근거: compliance/answers/2026-12-27_options_courses.md 57절. 정해지지 않은 값은 밑줄 빈칸, 인증 마크는 자리만 (점선 칸)."""
import os,math,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, qrcode
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch,Polygon,Rectangle,FancyBboxPatch,Circle,Wedge
from matplotlib.transforms import Affine2D
from matplotlib.path import Path
D=os.path.dirname(os.path.abspath(__file__)); FD=os.path.expanduser('~/work/font/package/dist/public/static/'); INK='#000'; D3,D2=25.4/300,25.4/203      # 01-01 생산기술: 흑백 인쇄기라 순검정·순백만, 코드 한 칸은 인쇄 점의 정수 배 (D3 300 dpi, D2 203 dpi)
FM=FontProperties(fname=FD+'Pretendard-Medium.otf'); FB=FontProperties(fname=FD+'Pretendard-Bold.otf'); CAP={}
def tp(t,cap,b=0):
    f=FB if b else FM
    if b not in CAP: e=TextPath((0,0),'H',100,prop=f).get_extents(); CAP[b]=e.height/100
    return TextPath((0,0),t,cap/CAP[b],prop=f)
def text(ax,x,y,t,cap,b=0,tr=None,anchor='l',color=INK):
    p=tp(t,cap,b); e=p.get_extents(); dx=x if anchor=='l' else x-e.width/2 if anchor=='c' else x-e.width
    ax.add_patch(PathPatch(p,fc=color,lw=0,transform=(Affine2D().translate(dx,y)+(tr or Affine2D())+ax.transData))); return e.width
def width(t,cap,b=0): return tp(t,cap,b).get_extents().width
def w021(ax,x,y,h):      # 가연성: 삼각형 높이 h
    s=h*2/math.sqrt(3); P=lambda k:[(x+s/2+(px-s/2)*k,y+h/3+(py-h/3)*k) for px,py in((0,0),(s,0),(s/2,h))]
    ax.add_patch(Polygon(P(1),fc=INK,ec=INK,lw=0,joinstyle='round')); ax.add_patch(Polygon(P(.80),fc='#F6C400',lw=0))
    c=x+s/2; u=h/16
    v=[(0,3.3),(-2.6,3.3),(-3.0,5.4),(-1.9,6.8),(-1.6,7.4),(-1.4,6.6),(-1.5,6.2),(-.9,7.4),(-.5,9.2),(.7,8.2),(1.5,7.0),(1.4,6.2),(1.8,6.5),(2.2,6.1),(3.0,4.9),(2.5,3.3),(0,3.3)]
    ax.add_patch(PathPatch(Path([(c+a*u,y+b*u) for a,b in v],[1]+[2]*(len(v)-1)),fc=INK,lw=0)); ax.add_patch(PathPatch(Path([(c+a*u,y+b*u) for a,b in((0,3.6),(-1.2,3.9),(-.8,5.3),(0,6.3),(.8,5.2),(1.1,3.9),(0,3.6))],[1]+[2]*6),fc='#F6C400',lw=0))
    ax.add_patch(Rectangle((c-3*u,y+2.45*u),6*u,.55*u,fc=INK,lw=0)); return s
def weee(ax,x,y,h):      # 분리수거: 통 + X + 아래 막대
    u=h/12; L=lambda a,b,c,d,w=.75:ax.add_patch(Polygon([(x+a*u-(d-b)*u*w/2/math.hypot(c-a,d-b),y+b*u+(c-a)*u*w/2/math.hypot(c-a,d-b)),(x+c*u-(d-b)*u*w/2/math.hypot(c-a,d-b),y+d*u+(c-a)*u*w/2/math.hypot(c-a,d-b)),(x+c*u+(d-b)*u*w/2/math.hypot(c-a,d-b),y+d*u-(c-a)*u*w/2/math.hypot(c-a,d-b)),(x+a*u+(d-b)*u*w/2/math.hypot(c-a,d-b),y+b*u-(c-a)*u*w/2/math.hypot(c-a,d-b))],fc=INK,lw=0))
    L(2.2,9.6,2.8,3.2);L(6.8,9.6,6.2,3.2);L(2.6,3.2,6.4,3.2);L(1.7,9.7,7.3,9.7);L(3.4,10.8,5.6,10.8);L(0,2.6,9,11.6,.6);L(0,11.6,9,2.6,.6); ax.add_patch(Circle((x+3.3*u,y+2.7*u),.65*u,fc=INK,lw=0)); ax.add_patch(Rectangle((x+1.2*u,y),6.6*u,1.2*u,fc=INK,lw=0)); return 9*u
def place(ax,x,y,w,h,t):
    ax.add_patch(Rectangle((x,y),w,h,fc='none',ec='#8a8a8a',lw=.5,ls=(0,(2,2)))); n=t.split('\n')
    for i,q in enumerate(n): text(ax,x+w/2,y+h/2-.75+(len(n)-1)*1.15-i*2.3,q,1.4,0,None,'c','#8a8a8a')
LW,LH,M=44,92,1.8      # 12-29 생산기술: 창 50 x 110 뒤, z 64~156 (앞판을 10 올릴 때 안 긁히게)
_='______'
COM=lambda v,a,g,o:[('b','[상표 / Brand]'),v,a,g,o]
MK={
 'KR':(2.0,['열펌프식 의류건조기','모델명 '+_,'제조번호','@','정격전압 220 V~ 60 Hz','정격소비전력 ____ W','표준건조용량 10 kg','방수등급 IPX4','냉매 R290 140 g','제조연월 2027-06','제조자 '+_,'제조국 대한민국','A/S '+_],[('KC 마크\n자리',16,12),('인증번호\n자리',22,12)],0),
 'EU_UK':(2.0,['Heat pump tumble dryer','Model '+_,'Serial No.','@','220-240 V~  50 Hz   ____ W','Max. dry load 10 kg   IPX4','Refrigerant R290  140 g','Date 2027-06   Made in Korea','Manufacturer','_'*20,'_'*20,'_'*20,'EU importer','_'*20,'_'*20,'_'*20,'UK importer','_'*20,'_'*20,'_'*20],[('CE 자리\n(5 이상)',9.5,8)],1),
 'US_CA':(2.4,['Heat pump clothes dryer','Sécheuse à thermopompe','Model / Modèle '+_,'Serial / N° de série','@','120 V~  60 Hz  ____ A','Max. dry load /','Linge sec max.','10 kg (22 lb)   IPX4','Refrigerant / Frigorigène','R290  114 g (4.0 oz)','Design pressure /','Pression de calcul __ / __','Household use only /','Usage domestique','seulement','Date 2027-06','Made in Korea /','Fabriqué en Corée'],[('인증기관 마크\n자리',19,10)],0),
 'AU':(2.0,['Heat pump tumble dryer','Model '+_,'Serial No.','@','230-240 V~  50 Hz','____ W','Max. dry load 10 kg','IPX4','Refrigerant R290  140 g','Date 2027-06','Manufacturer '+_,'Importer '+_,'Made in Korea'],[('RCM 자리',18,9)],0)}
NM=dict(KR='한국',EU_UK='유럽·영국',US_CA='미국·캐나다',AU='호주'); REP=[]; RG=dict(EU_UK='EU',US_CA='NA')
import sys; sys.path.insert(0,D+'/../mfg/serial'); import serial_no
RN=dict(KR=0,EU=1,UK=2,NA=3,AU=4); CH=lambda rg:114 if rg=='NA' else 140
SN=lambda rg:serial_no.make('D','K',27,23,RN[rg],147).replace('-','')      # 보기 번호 (규칙: mfg/serial/serial_number.md)
def dash(s): return f'{s[:4]}-{s[4:8]}-{s[8:]}'
def qr(ax,x,y,n,data,d=D3):      # 한 칸 n 점. 왼 아래 자리를 점에 맞춤. 돌려주는 값 = 한 변 mm
    q=qrcode.QRCode(border=0,box_size=1,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(data); q.make(fit=True); m=q.get_matrix(); u=n*d; x,y=round(x/d)*d,round(y/d)*d; S=u*len(m)
    for i,row in enumerate(m):
        for j,v in enumerate(row):
            if v: ax.add_patch(Rectangle((x+j*u,y+S-(i+1)*u),u,u,fc=INK,lw=0,antialiased=False))
    return S
QAT=dict(KR=['방수등급 IPX4'],EU_UK=['EU importer'],US_CA=['seulement'],AU=['Date 2027-06']); QB=[]
def badge(ax,x1,y1,rg,w=9.5,h=4.4,c=2.8):
    ax.add_patch(Rectangle((x1-w,y1-h),w,h,fc=INK,lw=0)); text(ax,x1-w/2,y1-h/2-c/2,rg,c,1,None,'c','#fff')
def original(ax,k,rg=None):
    cap,L,mk,bin_=MK[k]; ax.add_patch(FancyBboxPatch((0,0),LW,LH,boxstyle='round,pad=0,rounding_size=2',fc='#fff',ec='#9a9a9a',lw=.4))
    y=LH-M-2.8; w=[text(ax,M,y,'[상표 / Brand]',2.8,1,color='#8a8a8a')]
    rg=rg or RG.get(k,k); badge(ax,LW-M,LH-M+.3,rg); sn=SN(rg)      # 지역 글자 (인증 191·194절): 기사가 보수 기판의 지역과 견줌
    bot=M+16+2+max(m[2] for m in mk)+2 if k not in('US_CA','EU_UK') else M+16+1.5; n=len(L); st=min(cap*1.95,(y-1.2-bot-.7)/n); y-=1.0
    for i,t in enumerate(L):
        if t[0]=='@': y-=st+.7; a=text(ax,M,y,t[1:],cap)+1.2 if t[1:] else 0; w.append(a+text(ax,M+a,y,dash(sn),3.0,1)); continue      # 번호 높이 3.0
        y-=st; w.append(text(ax,M,y,t,cap,1 if (i==0 and k!='US_CA') or 'V~' in t or 'R290' in t else 0))
        if t in QAT[k]: Q=21*6*D3; qx=LW-M-Q; qy=y+cap-Q-.3 if k!='US_CA' else y-Q+cap+1; QB.append((qx,qy,Q,k)); qr(ax,qx,qy,6,sn)
    s=w021(ax,M,M,16); x=M+s+2.2
    if bin_: weee(ax,x-.6,M,13)
    if k=='US_CA': place(ax,x,M+1,19,12,mk[0][0])
    elif k=='EU_UK': place(ax,LW-M-9.5,M+2,9.5,8,mk[0][0])
    else:
        x=M
        for t,a,b in mk: place(ax,x,M+16+2,a,b,t); x+=a+2
    REP.append((NM[k],'대문자',cap,'줄 간격',round(st,2),'가장 긴 줄',round(max(w),1),'한도',LW-2*M,'마지막 줄 밑',round(y,1),'그림 위',round(bot,1))); assert max(w)<=LW-2*M and y>=bot-.01,(k,max(w),y,bot)
URL='https://www.example.com/s#'      # 주소 미정. 번호는 # 뒤 = 서버로 안 보내짐 (서비스 01-01). # 앞이 29 글자를 넘으면 칸이 작아짐
assert len(URL)<=30; PAPER='#fff'; R0,R1,AN=211,233,42      # 인쇄 파일은 순백 (크림색은 종이 색, 그림에서만)
def copy_(ax,na=0,up=0):      # 문 중심이 원점. up: 27인치는 반지름 +27
    R0,R1,KA=211+up,233+up,222/(222+up)
    import numpy as np
    a=np.radians(np.linspace(270-AN,270+AN,361))      # 01-02: 문 안쪽 위에서 앞판 문 구멍 아래로 옮김 (문을 180도 돌려 달아도 그대로, 나사를 피할 잘록한 꼴이 필요 없음)
    pts=[(R1*math.cos(t),R1*math.sin(t)) for t in a]+[(R0*math.cos(t),R0*math.sin(t)) for t in a[::-1]]
    ax.add_patch(Polygon(pts,fc=PAPER,ec='#9a9a9a',lw=.4))
    def arc(t,cap,r,deg,b=0,anchor='c',col=INK):      # 글을 아래 활을 따라, 바로 섬. deg: 가운데에서 오른쪽 +. r 은 옛 위쪽 활 값 (209~232) 을 거꾸로 씀
        r=442+up-r; deg*=KA
        f=lambda q:tp(q,cap,b).get_extents(); adv=lambda q:TextPath((0,0),q+'.',cap/CAP[b],prop=FB if b else FM).get_extents().x1-TextPath((0,0),'.',cap/CAP[b],prop=FB if b else FM).get_extents().x1
        tp('H',cap,b); W=adv(t); s0=math.radians(deg)*r-(W/2 if anchor=='c' else 0); 
        for i,c in enumerate(t):
            if c==' ': continue
            s=s0+adv(t[:i]) if i else s0; wc=adv(c); th=(s+wc/2)/r
            ax.add_patch(PathPatch(tp(c,cap,b),fc=col,lw=0,transform=Affine2D().translate(-wc/2,-r).rotate(th)+ax.transData))
        return W
    q=qrcode.QRCode(border=0,box_size=1,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(URL+SN('NA' if na else 'EU')); q.make(fit=True); m=q.get_matrix(); n=len(m); u=6*D3; S=u*n; y0=-(R0+R1)/2-S/2
    for i,row in enumerate(m):
        for j,v in enumerate(row):
            if v: ax.add_patch(Rectangle((-S/2+j*u,y0+S-(i+1)*u),u*1.02,u*1.02,fc=INK,lw=0))
    w=[arc('[상표 / Brand]',4.2,218.4,-33,1,'c','#8a8a8a')]
    if na:
        w.append(arc('Model / Modèle  _______',3.0,218.8,-14)); w.append(arc('Serial No. / N° de série  '+dash(SN('NA')),3.0,221.8,16.2)); w.append(arc('Made in Korea',3.0,221.8,36.5)); arc('Fabriqué en Corée',3.0,214.6,36.5)
        arc('Safety notices / Avis de sécurité',2.8,214.6,10.2)      # QR 이 무엇인지 (인증 206-4)
    else: w.append(arc('Model  ____________',3.2,218.8,-15.5)); w.append(arc('Serial No.  '+dash(SN('EU')),3.2,218.8,17.5)); w.append(arc('Made in Korea',3.2,218.8,36.5)); w.append(arc('Safety notices, serial look-up  ______________________',2.3,214.3,21))      # 01-01: 번호 조회·안전 알림 주소 자리 (법률 27절)
    if 'example' in URL: arc('주소 미정, 인쇄 금지 / NO ADDRESS YET, DO NOT PRINT',1.8,214.3,-15.5,1,'c','#c00000')
    REP.append(('사본','활 길이',round(2*math.radians(AN)*(R0+R1)/2),'글 길이 합',round(sum(w)),'QR',S,'칸',round(u,2)))
def fig(w,h,s=1): f=plt.figure(figsize=(w/25.4*s,h/25.4*s)); ax=f.add_axes([0,0,1,1]); ax.set_aspect('equal'); ax.axis('off'); return f,ax
O=D+'/labels_rating'; os.makedirs(O,exist_ok=True)
for k,rg,nm in [('KR','KR','KR'),('EU_UK','EU','EU'),('EU_UK','UK','UK'),('US_CA','NA','US_CA'),('AU','AU','AU')]: f,ax=fig(LW+2,LH+2); ax.set_xlim(-1,LW+1); ax.set_ylim(-1,LH+1); original(ax,k,rg); f.savefig(f'{O}/original_{nm}.pdf'); plt.close(f)
f,ax=fig(336,90); ax.set_xlim(-168,168); ax.set_ylim(-236,-146); copy_(ax); f.savefig(O+'/copy_arc.pdf'); plt.close(f)
f,ax=fig(336,90); ax.set_xlim(-168,168); ax.set_ylim(-236,-146); copy_(ax,1); f.savefig(O+'/copy_arc_US_CA.pdf'); plt.close(f)
for na,nm in((0,''),(1,'_US_CA')): f,ax=fig(360,100); ax.set_xlim(-180,180); ax.set_ylim(-263,-163); copy_(ax,na,27); f.savefig(O+f'/copy_arc27{nm}.pdf'); plt.close(f)
f,ax=fig(340,335,1.2); f.patch.set_facecolor('#E4DFD6'); ax.set_xlim(-170,170); ax.set_ylim(0,335)
def off(ax,dx,dy,fn,*a):      # 옮겨 그리기
    n=len(ax.patches); fn(ax,*a)
    for p in ax.patches[n:]:
        g=p.get_data_transform()-ax.transData; p.set_transform(g+Affine2D().translate(dx,dy)+ax.transData)
PAPER='#F3EFE6'; off(ax,0,487,copy_); off(ax,0,412,copy_,1)
REP.clear()
for i,k in enumerate(MK): off(ax,-143+i*80,16,original,k); text(ax,-143+i*80+LW/2,8,NM[k],3.4,1,None,'c')
text(ax,0,297,'문을 열면 보이는 사본 (문 구멍 아래, 앞판)',4.4,1,None,'c'); text(ax,0,222,'미국·캐나다용 사본 (두 언어)',4.4,1,None,'c'); text(ax,0,130,'아래 덮개를 열면 보이는 원본 (44 x 92 mm)',4.4,1,None,'c'); f.savefig(D+'/img_d2/rating_labels.png',dpi=150,facecolor=f.get_facecolor()); plt.close(f)
for r in REP: print(*r)

# 보수 기판 라벨 (기판과 봉투에 한 장씩, 40 x 20): 기판 번호와 지역만, 제품 번호는 안 찍음
O2=D+'/labels_board'; os.makedirs(O2,exist_ok=True)
SET=dict(KR='지역 설정',EU='Set for:')      # 글: 인증 206-3 (지역이 달라도 서비스 모드에서 다시 써서 쓸 수 있음)
CMP=dict(KR=['쓰기 전에 정격 라벨과 견주세요.','다르면 서비스 모드에서','지역을 바꾸세요.'],EU=['Before use, compare with the','rating label. If different, set','the region in service mode.'])
FR=['Avant usage, comparer à la plaque signalétique.','Si différent, régler la région en mode service.']      # 원어민 검수 전
def board(ax,rg):
    ax.add_patch(FancyBboxPatch((0,0),40,20,boxstyle='round,pad=0,rounding_size=1',fc='#fff',lw=0)); K='KR' if rg=='KR' else 'EU'
    text(ax,1.5,17.7,SET[K],1.4); badge(ax,12.5,17.0,rg,11,4.6,3.2)
    w=[14+text(ax,14,13.4,f'R290  {CH(rg)} g',2.8,1)]; qr(ax,1.3,1.2,5,'U0000147'); w.append(12+text(ax,12,8.1,'U0000147',2.2,1))
    for i,q in enumerate(CMP[K]): w.append(12+text(ax,12,5.5-i*2.05,q,1.35))
    assert max(w)<39,(rg,w)
def relabel(ax):      # 40 x 8: 지역을 다시 쓴 기판의 윗부분 (옛 지역·냉매량) 을 덮음, 기판 번호는 보임. 볼펜으로 써지는 무광 종이
    text(ax,1.5,5.9,'Now set for / 바꾼 지역',1.4,1); text(ax,23,5.9,'Date ____________',1.35); x=1.5
    for q in('KR','EU','UK','AU'): ax.add_patch(Rectangle((x,2.9),2.1,2.1,fc='none',ec=INK,lw=.6)); text(ax,x+2.8,3.2,q,1.6,1); x+=6.6
    ax.add_patch(Rectangle((29.5,2.9),2.1,2.1,fc='none',ec=INK,lw=.6)); text(ax,32.3,3.2,'NA',1.6,1); ax.add_patch(Rectangle((27.9,.7),.17,4.4,fc=INK,lw=0)); text(ax,1.5,.9,'R290  140 g',1.4,1); text(ax,29.5,.9,'114 g',1.4,1)
def bagfr(ax):      # 북미 봉투에 덧붙임, 60 x 12
    text(ax,2,8.6,'Réglé pour : NA, 114 g',2,1); [text(ax,2,5.2-i*2.9,q,1.6) for i,q in enumerate(FR)]; text(ax,44,8.9,'DRAFT 검수 전',1.4,1,color='#c00000')
# 상자 번호 라벨 (100 x 50): Code 128 + QR, 둘 다 줄표 없는 12 글자
import barcode
def carton(ax,rg):
    s=SN(rg); badge(ax,96,46,rg,17,10,6)
    text(ax,4,41.5,'[상표 / Brand]   Model ______',3); text(ax,4,35.2,'R290  %d g'%CH(rg),3,1)
    text(ax,4,27.5,dash(s),4.6,1); b=barcode.get('code128',s).build()[0]; u=3*D2; x0=round(5/D2)*D2
    for i,c in enumerate(b):
        if c=='1': ax.add_patch(Rectangle((x0+i*u,6),u,17,fc=INK,lw=0,antialiased=False))
    qr(ax,77,5,7,s,D2); return u*len(b)
def page(w,h,fn,path,*a):      # 쪽 크기 = 라벨 크기, 테두리 없음
    f,ax=fig(w,h); ax.set_xlim(0,w); ax.set_ylim(0,h); v=fn(ax,*a); f.savefig(path); plt.close(f); return v
for rg in RN: page(40,20,board,f'{O2}/spare_board_{rg}.pdf',rg); print('막대 길이',rg,round(page(100,50,carton,f'{D}/labels_box/serial_{rg}.pdf',rg),1))
page(40,8,relabel,O2+'/region_changed.pdf'); page(60,12,bagfr,O2+'/bag_NA_fr_DRAFT.pdf')
