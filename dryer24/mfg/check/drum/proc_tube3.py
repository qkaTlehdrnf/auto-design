# 인증 154-7: 관 끝을 받침판 앞 끝 (y38) 안으로 들이기. y 시작 80, 끝 45
exec(open('proc_tube2.py').read().split("for x,z in(")[0])
for x,z,y0 in((565,210,73),(568,210,78),(570,210,80),(572,210,82),(570,215,80)):
    y1=y0-35
    t=zc(3.175,V(x,y0,z),V(x,y1,z));t2=zc(3.175,V(x,y0,z),V(x,y1-3,z))
    d=sorted((round(s.distance(t),1),n) for n,(s,c) in S.items())[:4]
    v=box(x-13,x+21,y0-38,y0-12,z-17,z+17);a=box(x+21,640,y0-47,y0-3,z-22,z+22);cr=box(x-15,x+15,y0-20,y0-6,z-20,z+45);cup=zc(22,V(x,y1+6,z),V(x,y1-34,z))
    mod=('compressor_R290','hp_pallet','cmp_terminal_cover','comp_ntc_band','hp_module_upper','pipe_discharge','pipe_suction')
    m=lambda q:[h for h in hit(q) if h in mod]
    print((x,y0,y1,z),'관',d,'옆판',round(sp.distance(t2),1),'끝(+3)~받침 앞',y1-3-38,'밸브',hit(v),'손',hit(a),'누름',m(cr),'컵',m(cup),flush=True)
