"""공통 상수와 그래프 양식."""
import numpy as np, json, os, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
G=9.80665; MU0=4e-7*np.pi
R=1000.; V=2100.; M=9000.; MV=5000.; MS=4000.; L=8.
W=.09; A=.38; ZT=.62; H=.24; OFF=.17; IS=1.7e6
C=['#257de0','#f47230','#00b894']; INK='#191919'; INK2='#666666'
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#ececec','grid.linewidth':.8,'lines.linewidth':2,'figure.dpi':140,'savefig.bbox':'tight','axes.titlesize':11,'axes.titlelocation':'left','legend.frameon':False})
def save(k,d):
    r=json.load(open('results.json')) if os.path.exists('results.json') else {}
    r[k]=d; json.dump(r,open('results.json','w'),indent=1,ensure_ascii=False,default=float)
