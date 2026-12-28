import glob
P='/mnt/project-files/dryer24/hp10/out/parts/'
import struct
def stlbb(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[80:84])[0]
    if len(d)!=84+50*n: return None
    m=[1e9]*3;M=[-1e9]*3
    for i in range(n):
        v=struct.unpack('<9f',d[84+50*i+12:84+50*i+48])
        for k in range(9): m[k%3]=min(m[k%3],v[k]); M[k%3]=max(M[k%3],v[k])
    return [round(q,1) for q in m+M]
for f in sorted(glob.glob(P+'*.stl')):
    b=stlbb(f)
    if b and (b[0]<-.3 or b[3]>600.3 or b[4]>647.5 or b[5]>850.5 or b[1]<-1): print(f.split('/')[-1],b)
