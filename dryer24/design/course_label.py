"""필름: PET 0.125 (찢기지 않고 한 장으로 떼어지게), 무광, 뒷면 인쇄, 아크릴 풀. 문 방향을 바꾸면 떼고 새 것을 새 아래쪽에 붙임 (전환 묶음). 시험: 70 °C 7일 + 습열 뒤 떼어 남은 풀 없음.
문 안쪽 코스 이름표 (문을 열면 보이는 고리 뒷면 아래쪽 활). python course_label.py → labels_course/*.pdf (1:1, 원뿔을 펼친 모양), img_d2/course_labels.png
자리: 24인치 문 고리 뒷면 비탈, 반지름 217.7~226.5 (24인치 0102c 판: 경첩판 나사 머리가 r216.7 까지, 사발 나사 머리 r213.5 까지 들어옴; 사발 나사 r209.5 와 테 나사 r230.2 머리 사이), 아래 가운데에서 ±52도. 비탈 길이 / 반지름 차 = 1.272 (생산기술 실측).
이름: 마케팅 12-27, 인증 292-1절 (북미 기본 코스만 Normal). 그림은 화면 (display_messages.py) 과 같은 꼴."""
import os,math
D=os.path.dirname(os.path.abspath(__file__)); S0=open(D+'/rating_labels.py',encoding='utf-8').read(); exec(S0[S0.index('import os'):S0.index('def w021')])
INK='#F2EFE9'; BG='#1C1D20'      # 먹색 고리에 묻히는 먹색 바탕, 밝은 글자 (뒷면 인쇄 PET 필름 0.125, 무광)
CN=1.272; R0,R1=217.7*CN,226.5*CN; AN=52/CN; RM=(R0+R1)/2
def T(s):      # 활 길이 s (가운데 0, 오른쪽 +) 자리의 좌표: x 오른쪽, y 위 (문 가운데 쪽)
    th=s/RM; return Affine2D().translate(0,-RM).rotate(th)
def put(ax,path,tr,**k): ax.add_patch(PathPatch(path,transform=tr+ax.transData,**k))
def ico(ax,i,s,size):
    k=size/34; t=Affine2D().scale(k,-k)+T(s); K=dict(ec=INK,fc='none',lw=3*k*72/25.4*1.0,joinstyle='round',capstyle='round')
    L=lambda q,c=0: put(ax,Path(q+([q[0]] if c else [])),t,**K)
    C=lambda x,y,r: put(ax,Path.circle((x,y),r),t,**K)
    def load(h):
        C(0,0,15); a=math.degrees(math.asin(h/15)); A=[math.radians(q) for q in range(int(a),int(181-a),3)]; put(ax,Path([(11*math.cos(q),11*math.sin(q)) for q in A]),t,fc=INK,lw=0)
    def rr(x,y,w,h,r): put(ax,FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f'round,pad={r}').get_path(),t,**K)
    if i==0: load(-5)
    if i==1: L([(-14,-12),(-5,-13),(0,-9),(5,-13),(14,-12),(17,-2),(9,-1),(9,13),(-9,13),(-9,-1),(-17,-2)],1)
    if i==2: L([(-17,-13),(17,-13)]);L([(-11,-13),(-11,14),(11,14),(11,-13)]);L([(-11,5),(11,5)]);L([(-11,9),(11,9)])
    if i==3: [rr(-17,q,34,11,5.4) for q in(-16,-5,6)]
    if i==4: load(6)
    if i==5: L([(-13,14),(11,-11)]);L([(-8,8),(-9,-2),(-1,-11),(13,-14),(11,-1),(2,7)],1)
    if i==6: C(0,2,13);L([(0,2),(0,-6)]);L([(0,2),(6,2)]);L([(-4,-15),(4,-15)])
def tx(ax,t,cap,s,y,b=0,h=0,col='#F2EFE9'):
    p=tp(t,cap,b); put(ax,p,Affine2D().translate(-h,y)+T(s+h),fc=col,lw=0); return p.get_extents().x1
N={'KR':[['표준'],['셔츠·합성'],['수건'],['이불'],['소량'],['섬세'],['시간 건조']],
'US':[['Normal'],['Shirts /','Synthetics'],['Towels'],['Bedding'],['Small Load'],['Delicates'],['Timed Dry']],
'CA':[['Normal','Normal'],['Shirts / Synthetics','Chemises / Synthétiques'],['Towels','Serviettes'],['Bedding','Literie'],['Small Load','Petite charge'],['Delicates','Délicats'],['Timed Dry','Séchage minuté']],
'UK':[['Cotton','eco = d 2'],['Shirts /','Synthetics'],['Towels'],['Bedding'],['Small Load'],['Delicates'],['Timed Dry']],
'AU':[['Cotton'],['Shirts /','Synthetics'],['Towels'],['Bedding'],['Small Load'],['Delicates'],['Timed Dry']],
'DE':[['Baumwolle','eco = d 2'],['Hemden /','Synthetik'],['Handtücher'],['Bettwaren'],['Kleine Menge'],['Feinwäsche'],['Zeitprogramm']]}
DR={'KR':['다림질','기본','더 마름'],'US':['Iron Dry','Dry','Extra Dry'],'CA':['Iron Dry / Prêt à repasser','Dry / Sec','Extra Dry / Très sec'],'UK':['Iron dry','Dry','Extra dry'],'AU':['Iron Dry','Dry','Extra Dry'],'DE':['Bügeltrocken','Schranktrocken','Extratrocken']}
REP=[]
def label(ax,k):
    a=[math.radians(-90+q) for q in [(-AN)+i*AN/60 for i in range(121)]]; pts=[(R1*math.cos(t),R1*math.sin(t)) for t in a]+[(R0*math.cos(t),R0*math.sin(t)) for t in a[::-1]]
    ax.add_patch(Polygon(pts,fc=BG,ec='#555',lw=.4)); two=max(len(q) for q in N[k])>1; cap=2.8 if k=='CA' else 3.0 if two else 3.8; IC=8.6; G=1.8
    W=[IC+G+max(width(t,cap*(.8 if t.startswith('eco =') else 1),1) for t in q) for i,q in enumerate(N[k])]; cd=2.2; wd=max(width('d 2  '+t,cd) for t in DR[k]); tot=sum(W)+wd; L=2*math.radians(AN)*RM-10; gap=(L-tot)/7; assert gap>3.5,(k,gap)
    s=-L/2
    for i,q in enumerate(N[k]):
        ico(ax,i,s+IC/2,IC); xs=s+IC+G; h=(W[i]-IC-G)/2
        if len(q)==1: tx(ax,q[0],cap,xs,-cap/2,1,h)
        else: tx(ax,q[0],cap,xs,.8,1,h); c2=cap*(.8 if q[1].startswith('eco =') else 1); tx(ax,q[1],c2,xs,-c2-1.0,1,h)      # 캐나다: 두 말 같은 크기·굵기 (퀘벡 헌장 51조). eco 는 d 2 하나 (인증 304-4)
        s+=W[i]+gap
    put(ax,Path([(0,-3.8),(0,3.8)]),T(s-gap/2),ec=INK,lw=.5,fc='none')
    for j,t in enumerate(DR[k]): tx(ax,f'd {j+1}',cd,s,2.15-j*3.3,1,wd/2); tx(ax,t,cd,s+5.8,2.15-j*3.3,0,wd/2-5.8)
    REP.append((k,'글자 높이',cap,'빈 사이',round(gap,1),'활 길이',round(L+10)))
def fig(w,h,s=1): f=plt.figure(figsize=(w/25.4*s,h/25.4*s)); ax=f.add_axes([0,0,1,1]); ax.set_aspect('equal'); ax.axis('off'); return f,ax
O=D+'/labels_course'; os.makedirs(O,exist_ok=True); HW=R1*math.sin(math.radians(AN))+2; Y1=-R0*math.cos(math.radians(AN))+2
for k in N:
    f,ax=fig(2*HW,Y1+R1+2); ax.set_xlim(-HW,HW); ax.set_ylim(-R1-2,Y1); label(ax,k); f.savefig(f'{O}/{k}.pdf'); plt.close(f)
f,ax=fig(2*HW,6*44+50,1); f.patch.set_facecolor('#E4DFD6'); ax.set_xlim(-HW,HW); ax.set_ylim(-R1-2-5*44,Y1)
for j,k in enumerate(N):
    o=ax.transData; 
    class A:      # 아래로 밀어 그림
        transData=Affine2D().translate(0,-44*j)+o
        def add_patch(s,p):
            if isinstance(p,Polygon): p.set_transform(s.transData)
            ax.add_patch(p)
    label(A(),k)
f.savefig(D+'/img_d2/course_labels.png',dpi=130,facecolor=f.get_facecolor()); print(*REP[:6],sep='\n')
