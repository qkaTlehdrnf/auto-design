import re,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams['font.family']='NanumBarunGothic';plt.rcParams['axes.unicode_minus']=False
D='/home/user/w5/vcad/'
def polys(f):
    t=open(D+f).read();r=[]
    for m in re.finditer(r'(\w+) = polygon\(\[(.*?)\]\)',t):r.append((m[1],np.array([[float(v) for v in re.findall(r'-?[\d.]+(?= mm)',q)] for q in re.findall(r'\[([^\[\]]*)\]',m[2]+']')])))
    return r
fig,ax=plt.subplots(figsize=(15,4.6),dpi=130)
C={'stage1.part.txt':'#52606d','stage2.part.txt':'#c8613c','fairing.part.txt':'#8a8371','mass1.part.txt':'#dfe3e8','mass2.part.txt':'#dfe3e8'}
for f in('mass1.part.txt','mass2.part.txt','stage1.part.txt','stage2.part.txt','fairing.part.txt'):
    for n,p in polys(f):
        for s in(1,-1):ax.add_patch(Polygon(np.c_[p[:,1],s*p[:,0]],fc=C[f],ec=C[f] if 'mass' not in f else 'none',lw=.9))
ax.add_patch(plt.Rectangle((2390,-220),700,440,fc='#c9a227'));
for s in(1,-1):ax.add_patch(plt.Rectangle((-7500,s*396-4),2500,8,fc='#5b8c85'))
T=[(-6250,'접힌 꼬리 치마 170 kg\n(대체 형상)',-760),(-1900,'1단 통 두께 6 mm\n추진제 대체 질량 3,634 kg',760),(-4150,'돔 14 mm,\n티타늄 고리 36 mm',-760),(900,'단 사이 통\n5 mm',-760),(1625,'2단 통 3.5 mm\n대체 질량 591 kg',760),(2290,'앞 고리와\n원뿔 받침',-760),(2950,'위성 155 kg',760),(4200,'위성 덮개 6 mm,\n밑동 8 mm (68 kg)',-760)]
Y={-6250:-396,-1900:396,-4150:-340,900:-396,1625:396,2290:-330,2950:210,4200:-170}
for x,t,y in T:ax.annotate(t,(x,Y[x]),(x,y),ha='center',va='center',fontsize=11,color='#22303c',arrowprops=dict(arrowstyle='-',color='#7b8794',lw=.8))
for x,l in((-1348,'무게중심'),(5000-6660,'압력중심')):ax.plot([x],[0],'o' if l=='무게중심' else 'x',color='#b42318',ms=8,mew=2);ax.annotate(l,(x,0),(x+(430 if l=='무게중심' else -430),0),color='#b42318',ha='center',va='center',fontsize=11)
ax.set_xlim(-7700,5200);ax.set_ylim(-1000,980);ax.set_aspect('equal');ax.set_yticks([-400,0,400]);ax.set_xlabel('진행 방향 위치 (mm)');[ax.spines[k].set_visible(False) for k in('top','right')]
plt.tight_layout();plt.savefig('/home/user/w5/fig_vehicle.png',bbox_inches='tight')
