import math
# Ø20, 1283 rpm. A: 1.9 A, Kt 1.3, R 12 / B: 1.7 A, Kt 1.47, R 12*1.28
for nm,im,k0,R,L in(("A 1.9A Kt1.3",1.9,1.3,12,.06),("B 1.7A Kt1.47",1.7,1.47,12*1.28,.06*1.28)):
  ke=.0643*k0/1.3
  def lim(n,p=264): # 제한 식은 보통값으로
    a=1.5*R;b=1.5*ke*n;return min(im,(-b+math.sqrt(b*b+4*a*p))/2/a)
  f=1283*4/60
  out=[]
  for s in(.9,1,1.1):
    i=.79/(k0*s)*2**.5; out.append((round(i,2),round(1.5*R*i*i+1.5*ke*s*1283*i+3.5)))
  T0=[round(im/2**.5*k0*s,2)for s in(.9,1,1.1)]; T1=[round(lim(1283)/2**.5*k0*s,2)for s in(.9,1,1.1)]
  wc=max(1.5*R*1.4*lim(n)**2+1.5*ke*1.1*n*lim(n)+3.5 for n in range(0,1284,10))
  v=max(math.hypot(ke*1.1*n+lim(n)*R*1.4,2*math.pi*n*4/60*L*lim(n))*math.sqrt(3) for n in range(0,1284,10))
  print(nm,"기동",T0,"정속끝",T1,"정속(A,W)",out,"입력 최악",round(wc),"잠김",round(1.5*R*im*im),round(1.5*R*1.4*im*im),"선간 꼭지 V 최악",round(v),"무부하 역기전력 선간 1283/1540rpm",round(ke*1.1*1283*3**.5),round(ke*1.1*1540*3**.5),"줄힘차",round(T0[2]/.01))
