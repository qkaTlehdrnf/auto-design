import json,os,sys
for k in sys.argv[1:]:
    f=f"/tmp/sim/{k}.json"
    if os.path.exists(f):
        o=json.load(open(f));T=[(x["t"],x["Tin"]) for x in o["trace"]];print(k,o["name"],o["time_min"],o["final_moist"],o["trips"],"over45",sum(b>45 for a,b in T),"max",o["max_drum_in"],"last30",max(b for a,b in T if a>T[-1][0]-30),o["energy_kWh"])
