from build123d import *
O='/tmp/hp2/hp2/out/parts/'
u=import_step(O+'hp_module_upper.step'); l=import_step(O+'lint_housing.step'); f=import_step(O+'front_bulkhead.step'); s=import_step(O+'side_panel_L.step'); r=import_step(O+'roller_bracket_1.step'); rb=import_step(O+'rear_bulkhead.step'); bp=import_step(O+'base_pan.step')
def V(a,b):
    try:
        c=a&b
        if c is None: return 0
        if isinstance(c,(list,ShapeList)): return sum(x.volume for x in c), [ [round(q,1) for q in (*x.bounding_box().min,*x.bounding_box().max)] for x in c][:3]
        bb=c.bounding_box(); return round(c.volume,1),[round(q,1) for q in (*bb.min,*bb.max)] if c.volume>0 else None
    except Exception as e: return repr(e)[:80]
for dy in (0,-4,-8,-16,-24,-32): print('lint',dy,V(Pos(0,dy,0)*l,u),flush=True)
for n,a in(('front_bulkhead',f),('roller_bracket_1',r),('rear_bulkhead',rb),('base_pan',bp)):
    bb=a.bounding_box(); print(n,'x',round(bb.min.X,2),round(bb.max.X,2),'옆판과 거리',round(a.distance_to(s),3),'겹침',V(a,s),flush=True)
