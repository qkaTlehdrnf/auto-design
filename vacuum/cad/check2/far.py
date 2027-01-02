import sw2 as S, check as C, numpy as np
from check import R
def go(nm,grp,d,L,st=1.,pre=(0,0,0),skip=()):
    for s in np.arange(st,L+.01,st):
        h={}
        for g in grp:
            for m0 in S.M(g):
                m=m0.translate(tuple(float(pre[i]+d[i]*s) for i in range(3))); b=S.bb(m)
                for q in R:
                    if q not in grp and q not in skip and C.bbo(b,R[q]['bb']):
                        v=sum((m^x).volume() for x in S.M(q))-sum((m0^x).volume() for x in S.M(q))
                        if v>.12: h[q]=round(h.get(q,0)+v,1)
        if h: print(nm,'| 막힘',s,'|',', '.join(h)); return
    print(nm,'안 막힘',L)
G=lambda g:[n for n in R if R[n]['grp']==g]
CUP=C.CUP+['cup_latch']

if __name__=='__main__':
    D6={'앞':(1,0,0),'뒤':(-1,0,0),'왼':(0,1,0),'오른':(0,-1,0),'위':(0,0,1),'아래':(0,0,-1)}; FH=G('바닥헤드')
    for nm,g in (('먼지통',CUP),('배터리',G('배터리')),('바닥 헤드',FH),('봉+바닥 헤드',G('봉')+FH),('바닥 헤드 몸 (목 뺌)',[n for n in FH if not any(k in n for k in('yoke','spigot','hose','pivot','wheel','contact','neck_seal'))]),('필터 서랍',['filter_drawer','filter_seal','filter_seal_b','pre_filter']),('모터 묶음',[n for n in G('모터') if n not in('motor_leads','motor_clamp')]),('모터 누름 테',['motor_clamp']),('방아쇠',['trigger']),('스위치 판',['trig_switch']),('단추',['mode_button']),('불빛 관',['led_pipe']),('윗 덮개 (단추·불빛과 함께)',['bridge','led_pipe','mode_button']),('보호 기판',['bms','mica_bms','charge_jack']),('셀 운모',['mica_cells']),('롤',['fh_core','fh_bristle','fh_endcap','fh_bearing'])):
        for k,d in D6.items(): go(nm+' '+k,g,d,12,.25)
