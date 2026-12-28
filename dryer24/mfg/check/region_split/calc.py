# S1+S2 여섯 부품 (구매 16:45 UTC 값) 을 누구에게 넣나. 연 비용, 만 $. 어림, 견적 없음
V=dict(US=4450,CA=550,KR=1140,AU=940,EU=330,UK=1500); T=sum(V.values()); EU=V['EU']+V['UK']; AU=V['AU']
MOT=1.5+1.0+2.0; SM=.3+.5+1.0      # 송풍기·모터 둘 (a b c) / 기판 둘·단열 (d e f)
# 갈라질 때만 드는 돈: 생산기술 몫 (기준 제품 2대, 풍량 보정표, 시험 한계값, 자리 표시등 1.0만~1.5만 + 시간), 구매 몫 (재고 0.15만/년, 웃돈 0.25 $/대, 재시험 0.5만~1만), 임펠러 금형 둘째 벌 2만~4만
def split(n):
    lab=(6*T+10*n)/3600*28
    return [(f/5+lab, 1500+.25*n+t/5, m/5) for f,t,m in((10000,5000,20000),(15000,10000,40000))]
def show(nm,parts,sp=None):
    print(nm,'부품',round(parts/1e4,2),*(['+ 갈림 (생산기술, 구매, 금형)']+[[round(x/1e4,2) for x in s]+[round(sum(s)/1e4,2)] for s in sp]+['합',[round((parts+sum(s))/1e4,1) for s in sp]] if sp else []))
show('여섯 다 전 시장',T*(MOT+SM)); show('기판·단열만 전 시장',T*SM)
show('모터는 유럽·영국만, 나머지 전 시장',EU*MOT+T*SM,split(EU)); show('모터는 230V 50Hz (호주 포함), 나머지 전 시장',(EU+AU)*MOT+T*SM,split(EU+AU))
s=[sum(x) for x in split(EU)]; print('갈림값과 같아지는 대당 추가 원가',[round(x/(T-EU),2) for x in s]); print('라인 시간 평균',round(6+10*EU/T,1),'초, 4명 일감 3172초의',round((6+10*EU/T)/3172*100,2),'%')
