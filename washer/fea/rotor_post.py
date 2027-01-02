import numpy as np,json,os,sys
HH=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HH,HH+'/..']
import solve as S; from spec import *
X={};B=[];cur=None
with open(HH+'/rotor.frd') as f:
    mode=None
    for l in f:
        if l.startswith('    2C'): mode='N'; continue
        if l.startswith(' -4'): cur=(l.split()[1],{}); B.append(cur); mode='R'; continue
        if l.startswith(' -3'): mode=None; continue
        if l.startswith(' -1') and mode:
            n=int(l[3:13]); v=[float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip('\n'))-13)//12)]
            if mode=='N': X[n]=v
            else: cur[1][n]=v
Z=np.load(HH+'/rotor_sets.npz'); M=json.load(open(HH+'/rotor_meta.json')); C=M['cases']; out={}
D=[b for b in B if b[0]=='DISP']; T=[b for b in B if b[0]=='STRESS']; print(len(D),len(T),[b[0] for b in B][:4])
sp_=set(Z['sp']); P={k:np.array(v) for k,v in X.items()}
keep={}
for c,nm in enumerate(C):
    d,t=D[c][1],T[c][1]; r={}
    for part,ns in (('스파이더',Z['sp']),('축',Z['sh']),('드럼 통',Z['cy']),('통 뒤 끝',Z['ta']),('앞 판',Z['fr']),('뒤 판',Z['bk'])):
        ns=[n for n in ns if n in t]; 
        if part=='축': ns=[n for n in ns if P[n][1]>Y_DB+12 and not any(abs(P[n][1]-(b['y0']+9.5))<9.6 and abs(np.hypot(P[n][0]-CX,P[n][2]-CZ)-15)<.1 for b in (BF,BR))]
        if part=='스파이더':  # 나사 자리 (발 끝) 은 TIE 라 따로
            foot=[n for n in ns if np.hypot(P[n][0]-CX,P[n][2]-CZ)>R_DR-26]; body=[n for n in ns if np.hypot(P[n][0]-CX,P[n][2]-CZ)<=R_DR-26]
            vf=S.vm(np.array([t[n] for n in foot])); r['발 끝 (나사 자리)']=[float(vf.max()),float(np.percentile(vf,99))]; ns=body
        v=S.vm(np.array([t[n] for n in ns])); i=v.argmax(); r[part]=[float(v.max()),float(np.percentile(v,99.5)),[round(float(q),1) for q in P[ns[i]]]]
    U=np.array([d[n][:3] for n in Z['fr'] if n in d]); r['드럼 앞 반지름 이동 mm']=float(np.hypot(U[:,0].mean(),U[:,2].mean())); r['드럼 최대 이동']=float(np.linalg.norm(U,axis=1).max()); out[nm]=r; keep[c]=(t,d)
    print(nm); [print('   ',k,v) for k,v in r.items()]
json.dump(dict(meta=M,res=out),open(HH+'/rotor.json','w'),ensure_ascii=False,indent=1)
t,d=keep[2]; E=Z['tri'][:,:4]; ok=Z['sp']; idx={n:i for i,n in enumerate(ok)}
np.savez_compressed(HH+'/rotor_plot.npz',X=np.array([P[n] for n in ok],'f4'),E=np.vectorize(idx.get)(E).astype('i4'),s=S.vm(np.array([t[n] for n in ok])).astype('f4'),cy=np.array([[*P[n],S.vm(np.array(t[n]))] for n in np.r_[Z['cy'],Z['bk'],Z['ta'],Z['fr']] if n in t],'f4'))
