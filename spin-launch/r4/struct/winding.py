"""코일 팩에 실제로 감기는지. 테이프 면적은 I/Ic 정의(팩 185 A/mm2, 테이프 0.4)에서 고정, 구리는 같은 면적.
테이프 0.4는 기판과 얇은 도금을 포함한 테이프 전체 단면(근거 Je가 테이프 전체 단면 기준). 구리 0.4는 따로 더하는 구리.
회로 24개 = 12층 x 2열. 층 사이 1 mm, 열 사이 1 mm, 턴 절연과 감김 틈은 나머지 단면의 비율(가정)."""
import json
o=[]
for nm,I,(w,h) in(('중간, 기존 자리 87x89',1.04,(87,89)),('무거운 쪽, 기존 자리',1.59,(87,89)),('무거운 쪽, 넓힌 자리 100x100',1.59,(100,100))):
    need=2*.4*I*1e6/185;A=w*h-104.
    for lay in(1.,2.):
        ins=11*lay*w+lay*h
        for turn,pack in((.90,.95),(.85,.92)):
            av=(A-ins)*turn*pack;Lm=34.;m=(need*8.93e3+(A-need)*1.9e3)*Lm*1e-6
            o.append(dict(case=nm,layer_mm=lay,turn_fill=turn,pack=pack,need_mm2=need,avail_mm2=av,ok=av>=need,fill=need/A,J_pack=I*1e6/A,insul_frac=1-need/A,mass_kg=m));print(nm,'층 절연 %.0f mm 턴 %.2f 틈 %.2f: 필요 %.0f 들어감 %.0f %s, 금속 비율 %.2f, 팩 %.0f A/mm2, 권선 %.0f kg'%(lay,turn,pack,need,av,'가능' if av>=need else '안 됨',need/A,I*1e6/A,m))
json.dump(o,open('winding.json','w'),ensure_ascii=False,indent=1)
