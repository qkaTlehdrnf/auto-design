import cadquery as cq,glob,os,sys
P={}
for n in 'pump pump_hatch pump_grommet_x2 kick_flap kick_shield base_pan hose_emergency hose_drain hose_sump damper_1 damper_2 damper_3 damper_4 scr_hatch_1 scr_hatch_2 scr_pump_1 pcb_shelf pcb_box heater heater_cover band_clip_x4 band_ribs_x4 ui_pcb scr_ui_1 scr_ui_2 scr_ui_3 scr_ui_4 front_panel earth_tab'.split():
  f='cad/parts/'+n+'.step'
  if not os.path.exists(f): print('없음',n); continue
  P[n]=cq.Compound.makeCompound(cq.importers.importStep(f).vals()); b=P[n].BoundingBox(); print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for a,bb in(('pump','pump_hatch'),('hose_emergency','pump_hatch'),('pump_hatch','kick_shield'),('pcb_shelf','pcb_box'),('scr_ui_1','ui_pcb'),('scr_ui_2','ui_pcb'),('scr_ui_3','ui_pcb'),('scr_ui_4','ui_pcb'),('pump','base_pan'),('band_clip_x4','ui_pcb'),('pump_hatch','kick_flap')):
  print(a,bb,round(P[a].distance(P[bb]),2))
