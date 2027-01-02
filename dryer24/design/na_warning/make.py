"""북미판 문 구멍 둘레 경고 라벨 자리와 꼴 (디자인 안, 인쇄 금지: 규격 원문·자리·글자 크기는 인증 확인 전). python make.py → place.png, label_*.pdf (1:1)
자리: 앞판 문 구멍 위 가운데. 문을 닫으면 문 고리 뒤에 완전히 숨고 고무에 안 닿음."""
import os,math,functools,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.textpath import TextPath;from matplotlib.font_manager import FontProperties as FP;from matplotlib.transforms import Affine2D as A;from matplotlib.patches import PathPatch,Wedge,Circle
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# 이름: (안 r, 바깥 r, 고무가 닿는 바깥 r, 문 고리 바깥 r, 구멍 r, 반각)
P={'dryer24':(211,235,205.0,237.9,190,42),'dryer27':(237,264.5,230.6,267.6,214,52),'washer27':(239.5,264.5,236,267.6,236,52)}
# 법률 109절 초안 (인증 328-3절을 고침). 규격 원문 확인 전, 프랑스어 번역 확인 전
EN=('WARNING: Risk of fire','Do not dry items that have ever had gasoline, solvents, other flammable liquids or any oil (including cooking oil) on them, even after washing. They can catch fire or explode.')
FR=('AVERTISSEMENT : Risque d’incendie','Ne séchez pas d’articles ayant déjà été en contact avec de l’essence, des solvants, d’autres liquides inflammables ou de l’huile (même de cuisson), même après lavage. Ils peuvent prendre feu ou exploser.')
PH=('WARNING','[washer wording required by the standard goes here]'),('AVERTISSEMENT','[texte exigé par la norme pour la laveuse]')
_F={b:FP(fname=os.path.expanduser('~/work/font/package/dist/public/static/')+('Pretendard-Bold.otf' if b else 'Pretendard-Medium.otf')) for b in(0,1)}      # 다른 라벨과 같은 글꼴
F=lambda b:_F[b]
@functools.lru_cache(None)
def wid(c,b): return TextPath((0,0),c+'||',size=100,prop=F(b)).get_extents().x1-TextPath((0,0),'||',size=100,prop=F(b)).get_extents().x1
@functools.lru_cache(None)
def hh(b): return TextPath((0,0),'H',size=100,prop=F(b)).get_extents().y1
SX=1.0      # 글자 폭을 누르지 않음
def glyphs(s,cap,b):
    k=cap/hh(b)*1.0; o=[];x=0
    for c in s: o.append((c,x));x+=wid(c,b)*k*SX
    return o,x,k
def arc(ax,s,cap,r,s0,b=0,dn=0):      # dn: 아래 호 (글자는 바로 섬)
    g,W,k=glyphs(s,cap,b)
    for c,x in g:
        t=A().scale(k*SX,k).translate(0,-r).rotate((s0+x)/r) if dn else A().scale(k*SX,k).translate(0,r).rotate(-(s0+x)/r)
        if c!=' ': ax.add_patch(PathPatch(TextPath((0,0),c,size=100,prop=F(b)),transform=t+ax.transData,fc='k',lw=0))
def wrap(s,cap,W):
    o=[''];
    for w in s.split():
        t=(o[-1]+' '+w).strip()
        if glyphs(t,cap,0)[1]<=W: o[-1]=t
        else: o.append(w)
    return o
def label(ax,r0,r1,half,q,dn=0):
    m=270 if dn else 90;ax.add_patch(Wedge((0,0),r1,m-half,m+half,width=r1-r0,fc='white',ec='.6',lw=.4));L=math.radians(half)*r0;N=int((r1-r0-11.7)//4.2)+1
    for s0,W,(h,t) in q(L):
        l=wrap(t,3.0,W);print('  ',h,len(l),'/',N,'줄');assert len(l)<=N,l
        R=(lambda d:r0+d) if dn else (lambda d:r1-d)
        arc(ax,h,3.8,R(6 if not dn else 2.6+3.8),s0,1,dn)
        for i,x in enumerate(l): arc(ax,x,3.0,R(10.9+4.2*i),s0,0,dn)
TWO=lambda e,f:(lambda L:[(-L+3.5,L-5.5,e),(2,L-5.5,f)])
def parts(n): return [(TWO(*PH),0)] if 'washer' in n else [(TWO(EN,FR),0)]
def draw(ax,n,r0,r1,h):
    for q,dn in parts(n): label(ax,r0,r1,h,q,dn)
if __name__=='__main__':
    for n,(r0,r1,g,d,o,h) in P.items():
        print(n);X=r1*math.sin(math.radians(h))+5;y0=r0*math.cos(math.radians(h))-5;H=r1+5-y0;k=len(parts(n))
        for j,(q,dn) in enumerate(parts(n)):
            fig=plt.figure(figsize=(2*X/25.4,H/25.4));ax=fig.add_axes([0,0,1,1]);ax.set_xlim(-X,X);ax.set_ylim(*((-r1-5,-y0) if dn else (y0,r1+5)));ax.axis('off');label(ax,r0,r1,h,q,dn)
            ax.text(0,(-y0-10) if dn else y0+8,'DRAFT - DO NOT PRINT / wording not checked against the standard',ha='center',fontsize=8,color='r');nm=f'label_{n}'+('' if k==1 else '_fr' if dn else '_en');fig.savefig(nm+'.pdf');plt.close(fig)
    fig,ax=plt.subplots(1,3,figsize=(24,8.5))
    for a,(n,(r0,r1,g,d,o,h)) in zip(ax,P.items()):
        a.add_patch(Circle((0,0),d+12,fc='#f1f1ef'));a.add_patch(Circle((0,0),o,fc='#3a3a3d'));a.add_patch(Wedge((0,0),g,0,360,width=max(g-o,1.5),fc='#8a8a8d'));draw(a,n,r0,r1,h);a.add_patch(Wedge((0,0),r0+22,270-42,270+42,width=22,fill=0,ec='g',ls=':')) if 'dryer' in n else None;a.add_patch(Circle((0,0),d,fill=0,ec='b',ls='--',lw=1));a.set_xlim(-285,285);a.set_ylim(-285,285);a.set_aspect('equal');a.axis('off');a.set_title(f'{n}: label r {r0}-{r1}, +/-{h} deg; blue = closed door edge r {d}',fontsize=11)
    fig.tight_layout();fig.savefig('place.png',dpi=100)
