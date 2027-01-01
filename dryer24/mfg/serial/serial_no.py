"""제품 일련번호: 만들기, 정리, 검사. 규칙은 serial_number.md. 단독으로 돌리면 시험"""
ABC="0123456789ACDEFGHJKLMNPRTUVWXYZ"          # 31 글자 (B I O Q S 없음)
FIX=str.maketrans({'I':'1','O':'0','Q':'0','B':'8','S':'5','-':None,' ':None})
PROD,FACT="DX","K"                             # D 양산 (파는 것), X 시제품 (팔지 않는 것) / K 우리 공장 첫 라인
def check(s11): return ABC[-sum((12-i)*ABC.index(c) for i,c in enumerate(s11))%31]
def make(prod,fact,yy,ww,region,n):
    assert prod in PROD and fact in FACT and 1<=ww<=53 and 0<=region<=4 and 1<=n<=9999
    s=f"{prod}{fact}{yy:02d}{ww:02d}{region}{n:04d}"; return s+check(s)
def clean(t): return t.strip().upper().translate(FIX)
def parse(t):
    """맞으면 dict, 아니면 까닭 글자"""
    s=clean(t)
    if len(s)!=12 or any(c not in ABC for c in s): return "LEN"
    if check(s[:11])!=s[11]: return "CHECK"
    if s[0] not in PROD or s[1] not in FACT or not s[2:11].isdigit() or not 1<=int(s[4:6])<=53 or s[6]>'4' or s[7:11]=="0000": return "FORM"
    return dict(sn=s,prod=s[0],fact=s[1],year=2000+int(s[2:4]),week=int(s[4:6]),region=int(s[6]),n=int(s[7:11]))
def scan(t,base=None):
    """기계로 읽은 것 (QR, Code 128, 데이터매트릭스) 에서 번호. 글자 바꿔 고치기 없음. base = 안전 알림 주소 앞부분 (번호 바로 앞까지)
    번호만 12 글자이거나, base + 번호 12 글자일 때만 받음"""
    t=t.strip()
    if len(t)!=12:
        if not base or not t.startswith(base): return "ADDR"
        t=t[len(base):]
    return parse(t) if len(t)==12 and t==clean(t) else "LEN"
show=lambda s:f"{s[:4]}-{s[4:8]}-{s[8:]}"
if __name__=='__main__':
    import random,itertools
    random.seed(1);ex=[make('D','K',27,10,1,1),make('D','K',27,23,3,147),make('X','K',27,5,0,12)]
    for s in ex: print(s,show(s),parse(s))
    one=sw=jump=twin=0;miss=[0]*4;L=ex+[make(random.choice(PROD),'K',random.randint(27,40),random.randint(1,53),random.randint(0,4),random.randint(1,9999)) for _ in range(3000)]
    ok=lambda t:check(t[:11])==t[11]
    for s in L:
        for i in range(12):
            for c in ABC:
                if c!=s[i]: one+=1;miss[0]+=ok(s[:i]+c+s[i+1:])
            for j in range(i+1,12):
                if s[i]!=s[j]:
                    t=list(s);t[i],t[j]=t[j],t[i];k=j==i+1;sw+=k;jump+=not k;miss[1 if k else 2]+=ok(''.join(t))
        for _ in range(40):
            i,j=random.sample(range(12),2);t=list(s);t[i]=random.choice(ABC.replace(s[i],''));t[j]=random.choice(ABC.replace(s[j],''));twin+=1;miss[3]+=ok(''.join(t))
    print(f"한 글자 틀림 {one} 가운데 놓침 {miss[0]} / 이웃 바뀜 {sw} 놓침 {miss[1]} / 떨어진 두 글자 바뀜 {jump} 놓침 {miss[2]} / 아무 두 글자 틀림 {twin} 놓침 {miss[3]} ({100*miss[3]/twin:.1f} %)")
    B="https://example.com/s#";g=ex[1]
    T=[(g,1),(B+g,1),(B+g+"\n",1),("https://other.example/s#"+g,0),(B+g+"?utm=1",0),(B+"DK272330174J",0),(B+g.lower(),0),(B,0),(B+"X"+g,0)]
    for t,w in T: assert (not isinstance(scan(t,B),str))==bool(w),t
    assert scan(g)["sn"]==scan(B+g,B)["sn"]==g; print("읽기 시험",len(T),"가지 맞음")
    for t in("dk27-1010-001"+ex[0][-1],"DK27 1O1O 0O1"+ex[0][-1],"DK2710200018","HD10-26A012345"): print(t,parse(t))
