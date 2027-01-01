import math
R=12;ke=.0643
def lim(n,im,p=264,k=ke):
  a=1.5*R;b=1.5*k*n;return min(im,(-b+math.sqrt(b*b+4*a*p))/2/a)
def P(i,n,kt,R=12):return 1.5*R*i*i+1.5*ke*kt/1.3*n*i+3.5
for nm,im,N in(("17.7/1.7A",1.7,1450),("20/1.7A",1.7,1283),("20/1.9A",1.9,1283),("20/2.05A",2.05,1283)):
  print(nm,"낮은속도",[round(im/2**.5*k,2)for k in(1.17,1.3,1.43)],"정속",[round(lim(N,im)/2**.5*k,2)for k in(1.17,1.3,1.43)],"입력 최대",[round(max(P(lim(n,im),n,k,r)for n in range(0,N+1,10)))for k,r in((1.3,12),(1.43,16.8))],"1.7 유지 rpm",max([n for n in range(0,N+1,10) if lim(n,im)/2**.5*1.3>=1.7]or[0]),"잠김 W",round(1.5*R*im*im), "줄힘차",round(im/2**.5*1.43/(.01 if N<1400 else .00885)))
for N,T in((1450,.70),(1283,.79)):
  for k in(1.17,1.3,1.43): i=T/k*2**.5;print(N,k,"정속 입력",round(P(i,N,k)),"꼭지",round(i,2))
for lo,s in((.85,.1),(.85,.04)): print("거꾸로",lo,s,round(lo/(1.3*(1-s))*2**.5,2),"A 최대",round(lo*(1+s)/(1-s),2),"줄힘차",round(lo*(1+s)/(1-s)/.01))
print("자석 사이 모터 바퀴",1283/46/2)
