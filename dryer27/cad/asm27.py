import cadquery as cq,json
P=json.load(open("parts.json")); a=cq.Assembly(name="dryer27")
for n in P:
    v=cq.importers.importStep(f"parts/{n}.step").vals(); a.add(cq.Compound.makeCompound(v),name=P[n].get("name27",n))
a.export("dryer27_assembly.step")
