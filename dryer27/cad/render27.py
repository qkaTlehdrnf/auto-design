import json,sys,os,vtk,cadquery as cq
H=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(H+"/parts.json"))
COL={"side":(.93,.93,.92),"front_panel":(.95,.95,.94),"top_panel":(.95,.95,.94),"kick":(.95,.95,.94),"band":(.05,.05,.06),"drawer_skin":(.93,.93,.92),"control_skin":(.93,.93,.92),"door_lens":(.10,.11,.13),"door_ring":(.16,.17,.18),"door_trim":(.72,.73,.75),"knob":(.75,.76,.78),"button":(.6,.6,.62),"drum":(.72,.74,.76),"compressor":(.12,.12,.13),"evaporator":(.72,.45,.25),"condenser":(.75,.40,.22),"aux_cond":(.75,.45,.25),"pipe":(.80,.47,.27),"hp_module":(.30,.45,.60),"fan":(.25,.40,.55),"rear_duct":(.45,.55,.62),"water_tank":(.45,.60,.72),"tank":(.55,.62,.66),"ebox":(.70,.72,.60),"main_pcb":(.1,.45,.25),"drum_motor":(.2,.2,.22),"lint":(.5,.65,.5),"plinth":(.5,.6,.5),"belt":(.08,.08,.08),"harness":(.8,.3,.2),"hose":(.5,.7,.85),"blank":(.1,.1,.11)}
def col(n):
    k=max([c for c in COL if n.startswith(c)],key=len,default=None); return COL.get(k,(.62,.64,.67))
def poly(n):
    c=cq.importers.importStep(f"{H}/parts/{n}.step").vals(); v,t=cq.Compound.makeCompound(c).tessellate(.6,.35)
    p=vtk.vtkPoints(); [p.InsertNextPoint(*q.toTuple()) for q in v]; a=vtk.vtkCellArray()
    for q in t: a.InsertNextCell(3,q)
    d=vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(a); nn=vtk.vtkPolyDataNormals(); nn.SetInputData(d); nn.SetFeatureAngle(35); nn.Update(); return nn.GetOutput()
C={}
def shot(f,hide,cam,clip=None,see=()):
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1); w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(1100,1250); w.AddRenderer(r)
    for n in P:
        if any(n.startswith(h) for h in hide): continue
        if n not in C: C[n]=poly(n)
        m=vtk.vtkPolyDataMapper(); m.SetInputData(C[n]); m.ScalarVisibilityOff()
        if clip: q=vtk.vtkPlane(); q.SetOrigin(*clip[0]); q.SetNormal(*clip[1]); m.AddClippingPlane(q)
        a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*col(n)); a.GetProperty().SetSpecular(.25); a.GetProperty().SetSpecularPower(30); a.GetProperty().SetAmbient(.45)
        if any(n.startswith(s) for s in see): a.GetProperty().SetOpacity(.25)
        r.AddActor(a)
    c=r.GetActiveCamera(); c.SetFocalPoint(343,380,490); c.SetPosition(*cam); c.SetViewUp(0,0,1); c.SetViewAngle(24); r.ResetCameraClippingRange()
    l=vtk.vtkLight(); l.SetPosition(-1500,-2500,3000); l.SetFocalPoint(343,380,490); l.SetIntensity(.8); r.AddLight(l)
    w.Render(); g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); o=vtk.vtkPNGWriter(); o.SetFileName(f"{H}/{f}.png"); o.SetInputData(g.GetOutput()); o.Write(); print(f)
shot("view_front",(),(-1150,-2500,1250))
shot("view_inside",("side_panel_R","top_","front_panel","kick_flap","door_","glass_","hinge_","finger","pin_plug","plug_lock","gap_","latch","sensor_plug","skin_tape"),(2700,-1700,1500))
if len(sys.argv)<2: shot("view_base",("side_","top_","front_","kick","door_","glass_","hinge_","finger","pin_plug","plug_lock","gap_","latch","drum_s","drum_f","drum_r","drum_l","drum_h","lint","tank","water","band","control","skin","ui_","key","knob","button","rear_","bearing","roller","rbr","e50","harness_ui","harness_sensor","hose","siphon","drain","blank","home","hp_module_upper","evap_top","cond_top","circlip","fire","controller","label","rb_","fill"),(1500,-1500,2100))
