import math
g=9.81
def case(Mb,align,tilt,drum,tank,edgeN,door_open=True,W=55.,Wd=550.,Wh=850.,Wcz=350.,Wcy=None,inset=40.,wdoor=0,kit=5.,kh=30.):
    # y: 세탁기 앞 0, 뒤로 +. 건조기 앞면이 align 만큼 뒤에. 앞 발 줄 y=inset
    zb=Wh+kh; k=Mb/73.0
    L=[(W,Wcy or Wd*.5,Wcz),(kit,Wd/2,Wh+15),((73.0-2.24)*k,332.7+align,345.6+zb)]
    dy=-285 if door_open else -16; L.append((2.24,dy+align,530+zb))
    if wdoor: L.append((4.0,-230,500))           # 세탁기 문 열림 (4 kg 가정)
    if drum: L.append((drum,300+align,430+zb))
    if tank: L.append((tank,-80+align,760+zb))    # 3 L 통 서랍을 끝까지 당김: 무게 중심 앞면 앞 80
    a=math.radians(tilt); M=sum(m for m,_,_ in L)
    r=sum(m*g*((y-inset)*math.cos(a)-z*math.sin(a)) for m,y,z in L)/1000
    t=edgeN*((540-align+inset)*math.cos(a)+(530+zb)*math.sin(a))/1000 if edgeN else 0
    cy=sum(m*y for m,y,_ in L)/M;cz=sum(m*z for m,_,z in L)/M
    crit=math.degrees(math.atan((cy-inset)/cz))
    return round(M),round(cy),round(cz),round(crit,1),round(r),round(t),round(r-t)
print('총kg 중심y z 넘어지는각 버팀 N·m 문끝힘 남음')
for nm,al in(('앞면 맞춤',0),('건조기가 97 뒤로 나감 = 앞면 맞춤',0)):
    break
for al,n in((0,'앞면 맞춤'),(-48,'가운데 맞춤 (앞으로 48 나옴)'),(-97,'뒤 맞춤 (앞으로 97)')):
    for M in(73.,):
        for t,e in((0,0),(10,0),(0,150),(10,150)):
            for d in(0,16):
                print(n,M,'기울임',t,'문끝N',e,'빨래',d,case(M,al,t,d,3.8,e,wdoor=1))
# 옆: 문이 옆으로 180 까지 안 열림, 폭 600, 발 간격 500
M=55+5+73;cz=(55*350+5*865+73*(351+880))/M;print('옆 넘어짐 각',round(math.degrees(math.atan(250/cz)),1),'빨래 16 kg',round(math.degrees(math.atan(250/((M*cz+16*1310)/(M+16)))),1),'뒤',[round(case(73.,0,0,0,0,0,False)[1]),])
