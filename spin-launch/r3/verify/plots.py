import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
r=json.load(open('mc.json')); r.update(json.load(open('mc2.json')))
keys=['정상','지령 없음','구동 1벌 정지','센서 1개 고장(5 ms)','제어 지연 1 ms','지연 1 ms + 1벌 정지','회로 2/12 상실','회로 2/12 상실, 제어 ±12 MN','2벌 정지','구동 2벌 정지','2벌 정지 + 기울기 0.3도','2벌 정지 + 도체판 + 고정 2,300 m']
keys=[k for k in keys if k in r]; cs=[('A','#2a78d6','A에서 끝남'),('B','#1baf7a','B에서 끝남'),('B 흔들림','#eda100','B에서 흔들림(진폭 0.1 m 이상)'),('미결정','#8a8a85','미결정'),('충돌/이탈','#e34948','충돌 또는 이탈')]
fig,ax=plt.subplots(figsize=(11,5.6)); y=np.arange(len(keys))[::-1]; left=np.zeros(len(keys))
for c,col,lb in cs:
    v=np.array([100*r[k]['counts'].get(c,0)/r[k]['n'] for k in keys]); ax.barh(y,v,left=left,color=col,label=lb,height=.62,edgecolor='white',linewidth=1.5); left+=v
for i,k in zip(y,keys):
    b=100*r[k]['counts'].get('충돌/이탈',0)/r[k]['n']; u=100*r[k]['counts'].get('미결정',0)/r[k]['n']
    ax.text(101,i,'미결정 %.1f%%, 충돌 %.1f%%'%(u,b) if b+u>0 else '실패 0 / %s회'%format(r[k]['n'],','),va='center',fontsize=10,color='#333')
ax.set_yticks(y,keys); ax.set_xlim(0,132); ax.set_xticks(range(0,101,25)); ax.set_xlabel('결과 비율 (%)'); ax.legend(ncol=5,loc='upper center',bbox_to_anchor=(.42,-.12),frameon=False,fontsize=9.5)
ax.set_title('분기 독립 검증: 구동 1벌이 멈춰도 A나 B에서 끝나지만, 2벌이 함께 멈추면 그렇지 않다',loc='left',fontsize=13); plt.tight_layout(); plt.savefig('verify_switch.png',dpi=130)
