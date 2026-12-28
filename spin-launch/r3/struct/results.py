import json,math
W='/home/user/w/r3s/'; S='/mnt/project-files/spin-launch/r3/struct/'; L=lambda t:json.load(open(W+t+'.json'))
def pick(t,g=False):
    d=L(t); return dict(nodes=d['nodes'],**{k:dict(net=round(v['netmax']),peak=round(v['pkmax']),peak_at=v['at']) for k,v in d.items() if isinstance(v,dict) and 'pkmax' in v})
TI=('back','band','blk','dia','front','lug','web'); a,b=L('c5')['mass_kg_model'],L('c5f')['mass_kg_model']; s=lambda d:sum(d[k] for k in TI); pm=(s(a)-s(b))/.36; cold=2*(pm*8+2*(s(a)-pm*1.26))
cv=lambda r,l:math.pi*r*r*l; pins=52*2*(cv(22,84)-cv(10,84))*8.19e-6+252*2*cv(15,48)*4.43e-6
ears=52*4*(math.pi*45**2/2+90*33-cv(22,1))*16*4.43e-6+252*4*(math.pi*25**2/2+50*33-cv(15,1))*8*4.43e-6
loops=52*500*(240+2*math.pi*27)*2e-6+252*150*(240+2*math.pi*17.5)*2e-6
m=dict(warm_cradle_Ti=1582,cradle_end_ribs=33,cold_case_Ti=cold,conductor=2063,link_loops=loops,link_pins=pins,link_clevises=ears,y_struts_with_ends=90,bumpers=58,insulation=24,cryostat_vessel_est=223,drive_restraint_plates=110,wheels=63)
m={k:round(v) for k,v in m.items()}; T=sum(m.values()); mv=T+5170; F=mv*4410/1e6
r=dict(limits_MPa=dict(net=585,local=733,GFRP_working=500),warm_cradle=dict(coarse=pick('w5'),fine=pick('w5f')),cold_end_2p03MA=dict(coarse=pick('c5'),fine=pick('c5f')),cold_repeat_filleted=dict(coarse=pick('f3'),fine=pick('f4')),cold_end_2p15MA_fail=pick('c6f'),links=dict(centre_coarse=L('l2'),centre=L('l3'),side_coarse=L('l4'),side=L('l5')),thermal=json.load(open(S+'heat.json')),mass_kg=m,sled_kg=T,moving_kg=mv,needed_pull_MN=round(F,1),mean_MN_per_m=round(F/8,2),
 current_estimate_MA=dict(at_r2_gap=round(1.95*math.sqrt(F/8/5.91),2),at_65mm_gap_scaled_from_safety=round(2.03*math.sqrt(F/43.2),2),note='힘이 전류 제곱에 비례한다고 본 어림. 레일이 포화하면 더 필요. 구조 확인은 2.03 MA까지'),
 bow_y_ux_mm=L('w5f')['bow_y_ux'])
json.dump(r,open(S+'results.json','w'),indent=1,ensure_ascii=False); print(json.dumps(m),T,mv,F,F/8,r['current_estimate_MA'])
