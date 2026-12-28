import sys,re,os
sys.path[:0]=['/tmp/hpb','/mnt/project-files/dryer24/hp2','/mnt/project-files/dryer24/hp10']
os.chdir('/tmp/hpb')
src=open('build2.py').read().split('\n')
# stop before export section
i=[k for k,l in enumerate(src) if 'exporters.export' in l][0]
while not src[i].startswith(('if ','def ','#')): i-=1
print('cut at',i+1,src[i][:100])
sys.argv=['build2.py']
__file__='/mnt/project-files/dryer24/hp10/build2.py'
exec(compile('\n'.join(src[:i]),'build2.py','exec'),globals())
def shp(n):
    p=PARTS[n]
    return p.get('shape') if isinstance(p,dict) else p.shape
def val(s): return s.val() if hasattr(s,'val') and not hasattr(s,'wrapped') else s
S={}
for n in PARTS:
    try: S[n]=val(shp(n)); S[n].BoundingBox()
    except Exception as e: print('skip',n,e); S.pop(n,None)
def near(a,k=9,skip=()):
    d=sorted((S[a].distance(S[n]),n) for n in S if n!=a and n not in skip)
    print(a,[(round(x,1),n) for x,n in d[:k]])
import pickle
pat=('harness','cover','hood','sump','overflow','probe','float','drain','hose','siphon','valve','cord','apron','drip')
for n in S:
    if any(p in n for p in pat):
        b=S[n].BoundingBox(); print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],'V',round(S[n].Volume()))
near('harness_drive',12)
for n in S:
    if any(p in n for p in('overflow','sump','siphon','hood','hv_','drip','hose')): near(n,6)
hv=[n for n in S if 'harness_drive' in n]
for h in hv:
  for n in S:
    if n!=h and S[n].distance(S[h])<0.01:
      v=S[n].intersect(S[h]).Volume()
      if v>1: print('OVER',h,n,round(v))
