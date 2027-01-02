import hx2
S="C1 C3 B3 C2 B2 A2 A1 B1 C0 B0 A0 C4 B4 A4 A3 A6 B7 C6 B6 C5 B5 A5 C10 A10 B10 C9 C7 C8 B9 A8 B8 A7 A9".split()
P=[("ABC".index(x[0]),int(x[1:])) for x in S]; assert len(set(P))==33
o=hx2.Coil.__init__
def init(s,name,*a,**k):
    o(s,name,*a,**k)
    if name=="evap" and len(s.path)==33: assert set(s.path)==set(P); s.path=P; print("순서 바꿈",flush=True)
hx2.Coil.__init__=init
