import json; P=json.load(open("parts.json")); import csv
RHO=[("SECC",7.85),("SPCC",7.85),("SAPH",7.85),("STS",7.75),("SUS",7.9),("S45C",7.85),("강화유리",2.5),("유리",2.5),("강",7.85),("ADC12",2.74),("AL",2.7),("Al",2.7),("Cu",8.9),("PP",1.0),("PC",1.18),("ABS",1.05),("PA66",1.2),("PBT",1.4),("FR4",1.9),("EPDM",.4),("펠트",.2),("폼",.05),("스펀지",.05),("실리콘",1.15),("고무",1.2)]
K={"compressor_R290":9.5,"drum_motor":4.0,"fan_motor_inner":1.6,"condenser":1.15,"evaporator":.8,"aux_condenser":.5,"aux_fan_120":.25,"condensate_pump":.4,"main_pcb":.35,"pcb_components":.9,"controller_pcb":.15,"harness_drive":.6,"harness_ui":.25,"harness_sensor":.25,"power_cord":.35,"ipm_fan":.05,"water_tank":.75,"plinth_sponge":.03}
t=0;L=[]
for n,v in P.items():
    m=K.get(n)
    if m is None:
        mt=(v["material"] or ""); r=next((d for k,d in RHO if k in mt),1.1); m=v["vol_cm3"]*r/1000
    t+=m; L.append((round(m,2),n))
print("합",round(t,1),"kg (나사·용접 너트 포함 약 +1.5)",sorted(L,reverse=True)[:14])
Q=json.load(open("/mnt/project-files/dryer24/hp10/out/parts.json")); T=0
def w(n,v,vol): 
    r=next((d for k,d in RHO if k in (v["material"] or "")),1.1); return vol*r/1000
big=[]
for n,v in Q.items():
    m=K.get(n) or w(n,v,v["volume_cm3"] or 0)
    if n in("compressor_R290",): m-=1.
    if n=="drum_motor": m-=1.
    T+=m; big.append((round(m,2),n,v["material"][:24]))
big24=sum(x[0] for x in big); print("같은 식 24인치",round(T,1),"실제 표 73.2 -> 27인치 보정",round(t-T+73.2,1)); print(sorted(L,reverse=True)[14:45])
