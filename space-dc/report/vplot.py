import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','axes.axisbelow':True})
M=json.load(open('../debris/mmod.json'))
f,ax=plt.subplots(figsize=(11,4.4)); L=['냉각 루프 하나 이상 상실','냉각 루프 둘 다 상실']; k=['P_하나이상','P_둘다']
for i,(n,c) in enumerate((('2차','#eb6834'),('3차','#2a78d6'))):
    v=[M['냉각 '+n][q]*100 for q in k]; y=np.arange(2)+(.19 if i==0 else -.19); ax.barh(y,v,.34,color=c,label=n+' 설계'); [ax.text(a+.7,b,f'{a:.1f}%',va='center') for a,b in zip(v,y)]
ax.set_yticks(range(2),L); ax.invert_yaxis(); ax.set_xlim(0,60); ax.grid(axis='y',visible=False); ax.set_xlabel('5년 안에 일어날 확률 (%)'); ax.legend(frameon=False,loc='lower right'); ax.set_title('펌프를 2중으로 하고 유연관을 감싸 냉각 상실 확률을 낮췄다',loc='left'); f.tight_layout(); f.savefig('cooling_reliability.png',dpi=130)
