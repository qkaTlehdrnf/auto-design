import pyvista as pv,json
pv.OFF_SCREEN=True
J=json.load(open('out/parts.json'))['parts']
p=pv.Plotter(off_screen=True,shape=(1,2),window_size=(2000,900))
for k in (0,1):
    p.subplot(0,k); p.set_background('white')
    for r in J:
        if r['grp']!='배터리': continue
        m=pv.read(f"out/parts/{r['name']}.stl")
        if k==0 and r['name'] in('batt_case','bms','mica_bms'): m=m.clip(normal=(0,-1,0),origin=(0,-36.4,0),invert=False) if 0 else m.clip(normal=(0,0,1),origin=(0,0,126.0),invert=True)
        if k==0 and r['name'] in('batt_case','bms','mica_bms','batt_front','batt_contact','vent_film'): continue
        if k==0 and r['name'] in('cell_4',): continue
        p.add_mesh(m,color=r['vis'])
    p.camera_position=[(60,-330,330) if k==0 else (-330,-240,330),(-118,0,130),(0,0,1)]; p.camera.zoom(1.5)
p.screenshot('bv.png')
