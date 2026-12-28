import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patches as mp, matplotlib.font_manager as fm, koreanize_matplotlib
b=json.load(open('bal_30000_1.json')); G,A,I='#b8bfc8','#2f6fb0','#1f2937'
SHORT={1:'바닥·모터·전기함\n벨트 걸기',2:'모듈·송풍기\n펌프·전선',3:'옆판\n뒤 칸막이·덕트',4:'드럼 삽입\n앞 칸막이',5:'호스·앞판\n문',6:'뒤판\n윗판',7:'물통·필터\n안전·운전 시험',8:'외관\n포장'}
# 라인 배치
f,ax=plt.subplots(figsize=(12.5,5.6)); x=0; ax.set_xlim(-1.6,20.4); ax.set_ylim(-5.0,4.4); ax.set_aspect('equal'); ax.axis('off')
ax.add_patch(mp.Rectangle((0,-.6),17.6,1.2,fc='#eceff3',ec='#9aa3af'))
X=[1.1+2.2*i for i in range(8)]
for i,xx in enumerate(X,1):
    c=A if i==4 else G
    ax.add_patch(mp.Rectangle((xx-.42,-.42),.84,.84,fc='white',ec=c,lw=2)); ax.text(xx,0,str(i),ha='center',va='center',fontsize=13,color=I,weight='bold')
    if i!=4: ax.text(xx,.85,SHORT[i],ha='center',va='bottom',fontsize=9.5,color=I); ax.plot(xx,-.95,'o',color=I,ms=8)
ax.plot([X[3]-.75,X[3]+.75],[-.95,.95],'o',color=I,ms=8)
ax.add_patch(mp.Rectangle((X[3]-.4,-3.0),.8,2.3,fc='#dbe8f5',ec=A,lw=1.5)); ax.text(X[3]+.55,-1.9,'드럼 삽입 지그\n(+ 예비 1대)',fontsize=9.5,color=A,va='center')
ax.text(X[3],1.15,SHORT[4],ha='center',va='bottom',fontsize=9.5,color=A,weight='bold')
def bench(xx,y,t,w=1.9): ax.add_patch(mp.Rectangle((xx-w/2,y-.35),w,.7,fc='#f6f1e4',ec='#b9a97a')); ax.text(xx,y,t,ha='center',va='center',fontsize=8.8,color=I)
bench(X[0],-2.4,'바닥판·아이들러'); bench(X[0],3.0,'전기함',1.6); bench(X[1]+.1,3.0,'송풍기',1.6); bench(X[2]+.1,3.0,'뒤 칸막이 압입',2.0); bench(X[3]-.1,-3.75,'앞 칸막이·드럼',2.2); bench(X[4]+.2,3.0,'앞판 묶음',2.0)
for a,c in(((X[0],2.6),(X[0],1.75)),((X[0],-2.0),(X[0],-1.25)),((X[1]+.1,2.6),(X[1]+.1,1.75)),((X[2]+.1,2.6),(X[2]+.1,1.75)),((X[4]+.2,2.6),(X[4]+.2,1.75))): ax.annotate('',c,a,arrowprops=dict(arrowstyle='->',color='#8a6d1f'))
ax.add_patch(mp.Rectangle((X[1]-1.0,-3.6),2.0,1.5,fc='#fdecea',ec='#c0392b',ls='--')); ax.text(X[1],-2.85,'모듈 인수\n가스 탐지\n바닥 배기',ha='center',va='center',fontsize=8.8,color='#a02c20'); ax.annotate('',(X[1],-1.25),(X[1],-2.05),arrowprops=dict(arrowstyle='->',color='#a02c20'))
bench(X[6],-2.4,'수리대 (재시험)',2.1); ax.annotate('',(X[6],-1.95),(X[6],-1.2),arrowprops=dict(arrowstyle='<->',color='#555'))
ax.annotate('',(19.0,0),(17.7,0),arrowprops=dict(arrowstyle='->',color=I,lw=2)); ax.text(19.1,0,'출하',va='center',fontsize=10)
ax.plot(.2,-4.7,'o',color=I,ms=8); ax.text(.5,-4.7,'작업자 (본선 9명, 작업대 4명은 따로)',va='center',fontsize=9.5)
f.savefig('layout.png',dpi=140,bbox_inches='tight')
