# 인증 154-6절 (3): POM 25 mm 뒤 강철 몸이 흡입관·드럼에 닿는지. 끝이 관/드럼에 닿을 때까지 기운 경우도
exec(open('gauge.py').read().split("for dz in")[0])
h=V(597,147,383)
for name,t in(('가운데',V(436,143,291)),('관에 닿게 아래로',V(436,143,289.9)),('드럼에 닿게 위로',V(436,143,292.1)),('앞으로 3',V(436,140,291)),('뒤로 3',V(436,146,291))):
    u=(t-h).normalized();o=h-u*3.74
    st=cq.Solid.makeCylinder(3,L-25,o,u);pm=cq.Solid.makeCylinder(3,25,o+u*(L-25),u)
    print(name,'강철',{n:round(st.distance(S[n]),2) for n in('pipe_suction','drum_shell')},'POM',{n:round(pm.distance(S[n]),2) for n in('pipe_suction','drum_shell')},flush=True)
# 넣는 길: 끝 POM 이 지나는 자리마다 강철 앞끝 거리 (가운데 줄)
