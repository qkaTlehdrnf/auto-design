# 덕트·송풍기 집에서 새는 열 UA (W/K) 손 어림. 밖 8, 안 25 W/m2K, 폼 0.038, PP 0.2 (3 mm)
U=lambda t:1/(1/8+1/25+.003/.2+t/1000/.038)
A=dict(duct_back=.238,duct_side=.118,fan_back=.046,fan_scroll=.08,fan_front=.085)   # m2: 뒤쪽 면은 CAD 표본, 나머지는 둘레 x 깊이
C={'지금 (덕트 옆 5, 뒤 3)':(3,5,0,0,0),'덕트 옆 10, 송풍기 집 둘레 10·앞 5·뒤 3':(3,10,3,10,5),'위에 뒤판을 밖으로 4 부풀려 뒤 폼 6':(6,10,6,10,5)}
for k,t in C.items(): print(k,round(sum(a*U(q) for a,q in zip(A.values(),t)),2),{n:round(a*U(q),2) for (n,a),q in zip(A.items(),t)})
