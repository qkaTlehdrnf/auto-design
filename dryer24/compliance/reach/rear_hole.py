exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
P=cq.Vector(18.6,646,839)
R=[]
for n in S:
  try: 
    d=S[n].distance(cq.Vertex.makeVertex(18.6,646,839)); 
    if d<130: R.append((round(d),n))
  except Exception: pass
print('뒤 왼쪽 구멍',sorted(R))
R=[]
for n in S:
  try:
    d=S[n].distance(cq.Vertex.makeVertex(581.4,646,839))
    if d<130: R.append((round(d),n))
  except Exception: pass
print('뒤 오른쪽 구멍',sorted(R))
if 'top_slide_hook' in S:
  h=S['top_slide_hook']
  for n in S:
    if n!='top_slide_hook' and S[n].distance(h)<12: print('걸이 근처',n,round(S[n].distance(h),2))
  w=cq.Solid.makeBox(15,40,3,cq.Vector(584,13,845.4))
  print('덧판·넓힌 걸이 자리',[(n,round(S[n].intersect(w).Volume(),1)) for n in S if S[n].distance(w)<.01 and S[n].intersect(w).Volume()>.2])
