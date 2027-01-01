import math
fix={'통 휨 (25 kg 의 2배)':.17,'롤러 받침 휨 (2배)':.5*math.cos(math.radians(11)),'롤러 닳음 0.5':.5/math.cos(math.radians(40))*math.cos(math.radians(29)),'드럼 열팽창 45 K':278*17e-6*45}
var={'드럼 둥글기·이음 ±1.0':1.,'관 자리 (손 땜, 모듈 자리) ±2.0':2.,'압축기 떨림·켤 때 관 ±1.0':1.}
F=sum(fix.values());R=math.sqrt(sum(v*v for v in var.values()));print({k:round(v,2) for k,v in fix.items()},'합',round(F,2),'제곱합',round(R,2),'빼는 값',round(F+R,2),'모두 나쁜 쪽',round(F+sum(var.values()),2))
for g in(5.26,7.9,9.):print(g,round(g-F-R,1),round(g-F-sum(var.values()),1))
