import json,os,sys
S='/mnt/project-files/spin-launch/r3/struct/'; W='/home/user/w/r3s/'
def pick(t):
    if not os.path.exists(W+t+'.json'): return '끝나지 않음'
    d=json.load(open(W+t+'.json')); b={}
    for k,v in d.items():
        if isinstance(v,dict) and 'pkmax' in v:
            q=k.split('/')[-1]; e=b.setdefault(q,dict(net=0,peak=0))
            if v['netmax']>e['net']: e.update(net=round(v['netmax']),net_at=v['netat'])
            if v['pkmax']>e['peak']: e.update(peak=round(v['pkmax']),peak_at=v['at'])
    return dict(nodes=d['nodes'],umax_mm=round(d['umax'],1),parts=b)
f=sys.argv[1:]
r=dict(limits_MPa=dict(net=585,local=733,GFRP_working=500),
 warm_uniform_coil=dict(r3_dims_no_balance_fail=pick('wu1'),r3_dims_balanced=pick('wub'),light_coarse=pick('wFu'),light_fine_no_knee=pick('wFuf'),final=pick('wGu')),
 contact_13MN=dict(nose_z75_225_fail=pick('wc1'),nose_pressure_follows_fail=pick('wcb'),nose_wide_fail=pick('wca'),shoulder_coarse=pick('wFc'),shoulder_fine_sharp_knee_fail=pick('wFcf'),shoulder_knee_radius=pick(f[0])),
 cold_end_1p90MA=dict(r3_dims=pick('cr1'),light=pick('cr2'),light_second_mesh=pick(f[1]),killed_out_of_memory='199,233절점 실행은 메모리 부족으로 중단'),
 bow_y_ux_mm=json.load(open(W+'wGu.json'))['bow_y_ux'],mass=json.load(open(W+'mass_r1200.json')))
json.dump(r,open(S+'results_r1200.json','w'),indent=1,ensure_ascii=False)
