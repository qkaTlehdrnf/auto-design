"""경쟁품 벤치마크 자료 생성. 값은 아래 MODELS / GAPS 에만 적고 이 파일을 돌려 표를 만든다.
값 뒤 꼬리표: [딜] 유통사 화면, [옛] 옛 라벨(392/2012) 조건, [형제] 같은 계열 다른 모델 값, [기록] 부서 기록에서 옮긴 값.
꼬리표가 없으면 제조사 자료·공식 라벨 자료에서 읽은 값. '못 찾음' 은 찾았지만 없었다는 뜻."""
import csv, statistics as st
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
D='2026-12-27'
E='https://www.energystar.gov/productfinder/product/certified-clothes-dryers/details/'
EP='https://eprel.ec.europa.eu/fiches/tumbledryers20232534/'
NA='못 찾음'
F=['시장','모델','정격 kg','치수 WxHxD mm','문 열면 깊이 mm','무게 kg','드럼 부피','냉매·충전량','압축기·전력','등급·지표','에너지','시간 가득/절반 분','소음 dB(A)','응축 효율','물통·배수','열교환기 청소','코스 수','설치·주위 온도','보증·수리성','가격','출처']
def m(*a):
    assert len(a)==len(F),(a[1],len(a)); return dict(zip(F,a))
MODELS=[
m('US','LG DLHC1455W',NA,'610x851x670',1149,58.0,'4.2 cu ft','R134a, 충전량 못 찾음','듀얼 인버터, 240 V 30 A','CEF 6.4, ENERGY STAR','133 kWh/년','3 lb 시험 40분',NA,NA,'물통(용량 못 찾음)+호스 동봉','자동 + 손으로 물 1 L 붓는 케어 약 1시간','14','설명서 5~35 °C 권장, 옆 25/뒤 127 mm, 쌓기 키트 동봉','1년, 드럼 3년, 압축기·모터 부품 10년','1,299~1,399 USD [기록 12-25]','https://www.lg.com/us/business/download/resources/CT00021979/DLHC1455W_LG_Pro_Builder_Spec_Sheet_021326[20260318_025815].pdf ; '+E+'2370638/export/pdf ; https://static.pcrichard.com/docs/DLHC1455W_Owners-Manual_01.pdf'),
m('US','Samsung DV25B6900HW',NA,'600x851x656',1102,50.0,'4.0 cu ft',NA,'240 V','CEF 6.8, ENERGY STAR','125 kWh/년','3 lb 시험 58분',NA,NA,'물통(용량 못 찾음), 호스 2 m 동봉','매달 솔로 손 청소','15','환기 구멍 합 465 cm² (72 sq in), 쌓기 키트 별매','1년','1,169.97 USD [딜, 저장본 날짜 모름]','https://static.pcrichard.com/docs/DV25B6900HW_Specifications-Sheet_01.pdf ; '+E+'2399120/export/pdf ; https://manuals.plus/m/14dabb70885cd7585a840ebbb77235d542a095478ab01a09b30e4ea74785f4d9 ; https://www.pcrichard.com/samsung-24-in-4.0-cu-ft-smart-stackable-ventless-electric-dryer-with-heat-pump-sensor-dry-and-sanitize-cycle-white/DV25B6900HW.html'),
m('US','Bosch WQB245B0UC',NA,'597x845x660',NA,57.2,'4.0 cu ft','R290 (충전량 못 찾음, ENERGY STAR 의 형제 모델 WQB245AXUC)','240 V, 900 W','CEF 6.97 [형제 WQB245AXUC]','125 kWh/년','3 lb 시험 42분 [형제]','62 (사양서) / 63 (제품 화면)',NA,'물통(용량 못 찾음)+호스 1.98 m','자동 헹굼 (매 회)','13','5~35 °C, 쌓으면 옆 13/뒤 76 mm, 자기 세탁기 위만','기간 못 찾음','1,699 USD, 품절 표시','https://media3.bosch-home.com/Documents/24375690_WQB245B0UC_Spec_Sheet.pdf ; '+E+'3354795/export/pdf/download ; https://static.pcrichard.com/docs/WQB245B0UC_Owners-Manual_01.pdf ; https://www.bosch-home.com/us/en/product/washers-and-dryers/tumble-dryers/compact-dryers/WQB245B0UC'),
m('US','Miele TXR960WP (120 V)',8,'596x850x643',1077,61.0,'4.1 cu ft','R134a 470 g','120 V 15 A, 1.0 kW','CEF 6.37, ENERGY STAR','133 kWh/년','3 lb 시험 37분',NA,NA,'물통(용량 못 찾음)+배수 연결','청소 필요 없는 구조라고 표기',NA,'쌓기·나란히 가능','기간 못 찾음','2,999 USD','https://www.mieleusa.com/product/12864160/t1-heat-pump-dryer-txr960wp-ecoandsteam ; '+E+'4687116/export/pdf'),
m('US','Whirlpool WFDH4124VW',NA,'598x850x686',NA,NA,'4.3 cu ft',NA,'240 V','CEF 4.95','172 kWh/년','3 lb 시험 68분',NA,NA,NA,NA,NA,NA,NA,NA,E+'4725954/export/pdf'),
m('CA','Hisense DH5S452BW',NA,'595x845x660',NA,57.0,'4.5 cu ft (표준형)',NA,'220~240 V','CEF 5.5 (표준형 8.45 lb, 소형과 비교 불가)','435 kWh/년','8.45 lb 시험 80분',NA,NA,'물통 있음(용량 못 찾음)',NA,'13~17 (자료마다 다름)','쌓기 키트 동봉','1년, 모터 부품 10년','895~899 CAD [딜]','https://www.hisense-canada.com/en/home-appliances/laundry/DH5S452BW_hisense-white-24-in-4-5-cu-ft-front-load-dryer-with-ventless-heat-pump-technology-and-wi-fi-enabled-connectlife-app ; '+E+'4587284/export/pdf ; https://www.canadianappliance.ca/product/Hisense_DH5S452BW_Electric_Dryer_Hisense_DH5S452BW.html ; https://www.thebrick.com/products/hisense-24-4-5-cu-ft-front-load-dryer-with-ventless-heat-pump-technology-white-dh5s452bw?channel=web'),
m('CA','Midea MLHE31S2BBW',NA,'595x850x650',NA,NA,'4.4 cu ft (표준형)',NA,NA,'CEF 3.93 (표준형) [형제 MLHE31S2BWW]','608 kWh/년 [형제]','8.45 lb 시험 71분 [형제]',NA,NA,NA,NA,'12','쌓기 가능','2년','794 CAD [딜]',E+'4510854/export/pdf ; https://www.canadianappliance.ca/product/Midea_MLHE31S2BBW_Electric_Dryer_Midea_MLHE31S2BBW.html?channel=web'),
m('KR','LG RH10WTW',10,'600x850x660',1115,56.0,NA,NA,'듀얼 인버터, 1,000 W','3등급 (설명 문구에는 1등급이라 서로 다름)',NA,NA,NA,NA,'일체형 배수통(용량 못 찾음)','자동 (매 회 + 30회마다 추가) + 콘덴서 케어','13 + 내려받기 5','쌓기 키트 있음 (일부 조합은 무료, 이 모델은 확인 안 됨)','기간 못 찾음','1,140,000원, 최대혜택가 1,060,200원','https://www.lge.co.kr/dryers/rh10wtw-akor'),
m('KR','삼성 DV90TA040 (TE/AE)',9,'600x850x650',NA,48.0,NA,NA,'850 W','3등급 (2026-10-01 부터, 그 전 2등급)',NA,NA,NA,NA,'수위 보이는 물통(용량 못 찾음), 호스 가능','손 청소 (직접 확인하는 구조)','14','전용 키트로만 쌓기','1년, 모터·압축기 10년','약 65만 원 [기록 12-25, 삼성 9 kg]','https://www.samsung.com/sec/support/model/DV90TA040AE/ ; https://www.samsung.com/sec/dryers/dryer-dv90ta040ae-d2c/DV90TA040TE/'),
m('KR','마이디어 MD200H100B',10,'595x845x680',NA,NA,NA,NA,'650 W',NA,NA,NA,NA,NA,NA,NA,'14',NA,NA,'58만 원 [기록 12-26]','https://www.midea.com/kr/laundry/dryer/clothing-dryer/midea-dryer-10kg-white.md200h100b-ww-kr'),
m('AU','LG DXH9-10W',10,'600x850x660',1140,55.0,NA,'R290 145 g [딜]','듀얼 인버터','별 9개','144 kWh/년 [딜]',NA,NA,NA,'물통(용량 못 찾음)+호스 동봉','자동 (약 30회마다) + 손 케어 [형제 9 kg 설명서]','16 [딜]','5~35 °C, 벽장 문 구멍 387 cm² 두 개 [형제 9 kg]','2년 + 압축기·모터 부품 8년','1,791~1,793 AUD [딜]','https://www.lg.com/au/washer-dryers/dryers/dxh9-10w/ ; https://www.appliancesonline.com.au/product/lg-10kg-series-9-ai-heat-pump-dryer-white-dxh9-10w/ ; https://www.appliancesonline.com.au/ak/6/7/a/e/67aed8c9809e8af9881b48e656e6ae72eb084664_DR_EAP_MFL71983254_02_250620_00_OM_WEB.pdf'),
m('AU','Haier HDHP10PXB1',10,'595x845x697',1188,58.0,NA,'냉매 못 찾음 (같은 회사 HDHP10DB1 은 R290)',NA,'별 10개',NA,NA,NA,NA,'물통(용량 못 찾음)',NA,'20','칸 폭 622·깊이 707 mm 이상, 쌓기 키트 별매',NA,'1,417 AUD [기록 12-26]','https://dam.fisherpaykel.com/KZ3PKN00/at/s6vvrmcnpr39hj23kjkfc6w9/Haier-SpecificationGuide-en-HWF12PXB2-HWF12PXW2-HDHP10PXW1-HDHP10PXB1-Laundry-0-90005655B-AU-NZ.pdf ; https://www.haier.com.au/on/demandware.static/-/Sites-haier-master-catalog/default/dw0e191bf5/QRG/AU/QRG-AU-61446.pdf'),
m('AU','Hisense HDFS10HPB',10,'595x845x640',NA,54.0,'125 L','R290 135 g','정속 압축기, 550 W','별 10개','121 kWh/년',NA,62,NA,'5.6 L','열교환기 청소 덮개 (손 청소로 봄)','20',NA,'3년',NA,'https://hisense.com.au/wp-content/uploads/2023/10/HDFS10HPB_Consumer-specs.pdf'),
m('EU','LG RHX5010TBB / UK RHX5010THB',10,'600x850x660',1140,53.0,NA,'R290, 충전량 못 찾음','듀얼 인버터','C, EEI 55.1','가중 1.08 kWh','308/180',62,'91 % B','물통(용량 못 찾음)+호스 동봉','자동','12 [영국]',NA,'EU 최소 2년, 영국 5년(등록), 수리성 10.00 A','799 GBP [기록 12-26]','https://www.elkjop.no/document/dv_doc_D180001494133/1131379/lg-torketrommel-rhx5010tbb-10kg.PDF ; https://www.lg.com/uk/laundry/tumble-dryers/rhx5010thb/'),
m('EU','Hisense DH5S102BW',10,'595x845x640',NA,54.0,NA,'R290, 충전량 못 찾음','550 W','C, EEI 59.7','가중 1.17 kWh','227/128',64,'88 % B','물통 용량 못 찾음 (크기·무게·550 W 가 같은 호주 HDFS10HPB 는 5.6 L)',NA,'17',NA,'최소 2년, 수리성 9.80 A',NA,EP+'Fiche_2216371_EN.pdf ; https://qrcode.hisense.com/appliance/0000000000200111830000000000000000000?lang=en'),
m('EU','Hisense DH5I104BWAB',10,'600x850x640',NA,NA,NA,'R290, 충전량 못 찾음',NA,'A, EEI 42.9','가중 0.84 kWh','299/175',60,'88 % B',NA,NA,NA,NA,'최소 2년, 수리성 9.80 A','749 GBP [기록 12-26, 영국 DH5I104BBAB]',EP+'Fiche_2268760_EN.pdf'),
m('EU','Haier HD100-A2959RE-FR',10,'600x850x650',NA,NA,NA,'R290, 충전량 못 찾음',NA,'E, EEI 76.5','가중 1.50 kWh','265/148',66,'91 % B',NA,NA,NA,NA,'최소 2년',NA,'https://media.castorama.fr/is/content/Castorama/Marketplace/8059019100487_fpd_FR_CF_MP'),
m('EU','PKM WPT10-14E',10,'600x850x670',NA,NA,NA,'R290, 충전량 못 찾음',NA,'E, EEI 79.1','가중 1.55 kWh','230/130',64,'85 % C',NA,NA,NA,NA,'최소 2년','500 EUR [기록 12-26]','https://cs1.fuman.de/file.php/1W0EF5-5GvsUk-kS0000-QLHuzn/Fiche_WPT10-14E_20_20EUDB_20de.pdf'),
m('EU','Bosch WQB245B40',9,'598x842x613 (문 포함 651)',1105,55.9,NA,'R290, 충전량 못 찾음',NA,'C, EEI 60.0 [형제 WQB245B90]','가중 1.10 kWh','195/125',61,'88 % B','배수 연결 가능(물통 용량 못 찾음)','자동','12 + 앱',NA,'최소 2년',NA,'https://media3.bosch-home.com/Documents/specsheet/de-DE/WQB245B40.pdf ; https://media3.bsh-group.com/Documents/eudatasheet/de-DE/WQB245B90.pdf'),
m('EU','AEG TR9W75790',9,'600x850x660',NA,49.7,NA,'R290, 충전량 못 찾음','인버터 모터, 550 W','B, EEI 못 찾음','가중 0.92 kWh','205/120',61,'94 % A','5.56 L + 호스 2.4 m','손 청소 (빗 동봉)','12 + 앱','쌓기 키트 별매','모터 10년(등록)','999.90 EUR [딜, 저장본 날짜 모름]','https://www.aeg.de/laundry/laundry/dryers/heat-pump-dryer/tr9w75790/ ; https://www.coolblue.de/en/product/972140/aeg-tr9w75790-absolutecare-plus.html'),
m('EU','Miele TWL780WP',9,'596x850x643',NA,57.0,NA,'R290 140 g','1.10 kW','C, EEI 54.9','가중 1.01 kWh','184/108',62,'94 % A','물통(용량 못 찾음)+배수 연결','청소 필요 없는 구조라고 표기','20','쌓기·조리대 아래 가능','최소 2년, 수리성 8.96 B',NA,'https://media.miele.com/downloads/a5/f4/02_70A8A51285B71FE1ACCEC79B594CA5F4.pdf ; https://www.zajadacz.de/documents/AZ_DB_TW_TWL_780_WP.pdf'),
m('EU','Samsung DV90HG56B5AE',9,'600x850x600',NA,NA,NA,'R290, 충전량 못 찾음',NA,'B, EEI 50.0','가중 0.92 kWh','225/135',61,'88 % B',NA,NA,NA,NA,'최소 2년, 수리성 8.85 (급 표기 B)',NA,'https://images.samsung.com/is/content/samsung/p6/common/energylabel/common-energylabel-dv90hg56b5aeeu-productfiche.pdf'),
m('EU','Samsung DV90DG52A0AE',9,'600x850x600',NA,NA,NA,'R134a',NA,'C, EEI 57.1','가중 1.05 kWh','220/140',64,'87 % C',NA,NA,NA,NA,'최소 2년, 수리성 8.35 (급 표기 A)',NA,'https://www.elkjop.no/document/dv_doc_D1800014852695/986513/samsung-serie-5000-torketrommel-dv90dg52a0aeee-9kg.PDF'),
m('UK','Haier HD100-D357AU1',10,'595x845x685',NA,58.0,NA,NA,NA,'A++ [옛]','가득 1.28 kWh [옛·딜]','193/110 [옛·딜]','64 [딜]','B급 [옛]','호스 동봉(물통 못 찾음)',NA,'15',NA,'공임 5년, 부품 10년 [딜]','499 GBP [기록 12-26]','https://www.currys.co.uk/products/haier-x5-plus-hd100-d357au1uk-wifienabled-10-kg-heat-pump-tumble-dryer-white-10306476.html'),
m('UK','Beko BM3T31023N',10,'598x846x607',NA,44.0,NA,NA,'900 W','제조사 A++, 유통사 D (라벨이 섞임)','가득 2.15 / 절반 1.13 kWh','239/130',64,'88 % B','위쪽 물통(용량 못 찾음)+호스 동봉',NA,'15','5 °C 이상 (기능 설명은 0 °C)','1년, 부품 10년(등록)',NA,'https://www.beko.co.uk/appliances/laundry/tumble-dryers/product/10kg-tumble-dryer-bm3t31023n-anthracite-black-white ; https://www.currys.co.uk/products/beko-b100-bm3t31023nw-10-kg-heat-pump-tumble-dryer-white-10306245.html'),
]
# --- 계산 (새 EU 라벨 자료가 있는 10 kg 5종만) ---
NEW10={'LG RHX5010TBB':(55.1,1.08,308,180,62,91),'Hisense DH5S102BW':(59.7,1.17,227,128,64,88),'Hisense DH5I104BWAB':(42.9,.84,299,175,60,88),'Haier HD100-A2959RE':(76.5,1.50,265,148,66,91),'PKM WPT10-14E':(79.1,1.55,230,130,64,85)}
med=[st.median(v[i] for v in NEW10.values()) for i in range(6)]
SEC=.46*10**.63*1.0
OUR_W=78.6/100*SEC
WT=[x['무게 kg'] for x in MODELS if isinstance(x['무게 kg'],float)]
print('median EEI,kWh,full,half,dB,cond',med,'SEC',round(SEC,3),'our kWh',round(OUR_W,2),'weights n',len(WT),min(WT),st.median(WT),max(WT))
G=['항목','우리 현재 값','우리 값의 상태','경쟁품','차이','맡을 부서','제안']
GAPS=[
('에너지 (EU EEI, 낮을수록 좋음)','75.1~78.6, 가중 약 1.47~1.54 kWh','계산, 손실 넷을 줄이는 조건. 마케팅 목표: 첫 출시 D (70 이하), 다음 C (60 이하)','새 라벨 10 kg 5종: 42.9 / 55.1 / 59.7 / 76.5 / 79.1',f'가운데값 {med[0]} 보다 나쁜 쪽 기준 +{78.6-med[0]:.1f}점. E등급 두 제품과 같은 줄. 첫 출시 목표 D 까지 {75.1-70:.1f}~{78.6-70:.1f}점 더 줄여야 함','성능 (전장·설계)','Hisense DH5S102BW (550 W, 54 kg, 227분, C) 를 목표 기준으로 열 수지를 다시 비교'),
('10 kg 시간 (EU 에코)','240~260분','계산','227 / 230 / 265 / 299 / 308분',f'가운데값 {med[2]}분보다 5~25분 빠름. 가장 빠른 것보다 13~33분 느림','성능, 마케팅','시간은 새 라벨 제품끼리만 비교. 기존 가운데값 227분은 옛 라벨이 섞인 값'),
('5 kg 시간 (EU 에코)','127~145분','계산','128 / 130 / 148 / 175 / 180분',f'가운데값 {med[3]}분보다 3~21분 빠름','성능, 마케팅','지금 목표 유지'),
('미국 CEF (높을수록 좋음)','6.75 (판단 값)','계산','소형: Bosch 6.97, Samsung 6.8, LG 6.4, Miele 6.37, Whirlpool 4.95','1위보다 0.22 낮고 LG·Miele 보다 높음','성능, 인증','인증 시험 전 광고 금지 유지. Hisense 5.5·Midea 3.93 은 표준형 시험이라 비교하지 않음'),
('한국 등급','3등급 예상 (R 345~351)','계산','LG RH10WTW 3등급, 삼성 9 kg 은 2026-10-01 부터 3등급','같음','성능, 인증','삼성·LG 의 Wh 값은 못 찾음. 등급이 같다는 것까지만 말할 것'),
('소음 (EU 라벨 dB(A))','목표 64, 희망 62','측정 없음','10 kg: 60 / 62 / 64 / 64 / 66, 9 kg: 61~64','목표 64는 가운데 수준','QA, 설계, 성능','시제품 소음을 먼저 잴 것. 62 이하가 되어야 장점으로 말할 수 있음'),
('응축 효율','C 로 계획. 누설 2 % 이하면 약 92 %','계산','10 kg: 88 / 88 / 91 / 91 (B), 85 (C). 9 kg: 87~94','계획 등급은 한 단계 아래','설계, 생산기술, QA','공기 누설 2 % 를 지키면 B 가능'),
('무게','약 72 kg (±2, 순무게). 목표: 필수 70, 첫 출시 67, 다음 세대 60','생산기술 재계산 mfg/check/weight/README.md (앞의 75.8 은 버리는 강판 약 17 % 가 든 살 때 무게라 폐기)','44~61 kg, 가운데값 %.0f kg (%d종)'%(st.median(WT),len(WT)),f'가운데값보다 약 {72-st.median(WT):.0f} kg 무거움. 가장 무거운 경쟁품보다 약 {72-max(WT):.0f} kg','설계, 구매, 생산기술','48 kg (삼성 한국 9 kg), 44 kg (Beko 10 kg) 이 어떻게 가능한지 구조부터 비교. 원가와 직결'),
('깊이 (문 포함)','698 mm','CAD','600~697 mm, 대부분 640~670','대부분보다 28~58 mm 깊음. Haier 호주 697 과 비슷','설계, 디자인, 마케팅','더 늘리지 않음. 판매 화면에 698 표기'),
('드럼 부피','113 L (미국식 121.8 L = 4.3 cu ft)','CAD','미국 4.0~4.5 cu ft, Hisense 호주 10 kg 125 L','미국 안에서는 가운데. Hisense 125 L 보다 작을 수 있음 (재는 법 다름)','설계, 성능','부피 재는 법을 맞추기 전에는 L 로 비교하지 않음'),
('냉매·충전량','R290 140 g (114 g 후보)','설계 값','R290: Hisense 호주 135, Miele 140, LG 호주 145 g. R134a: 미국 LG, Miele 470 g, 유럽 Samsung 일부','같은 급','성능, 인증','140 g 은 시판품 범위 안. 미국에도 R290 제품 (Bosch) 이 이미 있음'),
('물통','6.42 L (나쁜 쪽 6.23)','CAD','Hisense 10 kg 5.6 L, AEG 9 kg 5.56 L. 나머지는 못 찾음','약 +0.8 L (15 %)','디자인, 마케팅','장점. 다만 가득 7 kg 이라 배수 호스 안내를 함께'),
('열교환기 청소','자동 세척은 검토 후보, 확정 아님','결정 전','자동: LG 전 시장, Bosch. 손 청소: Samsung, AEG, Hisense. Miele 는 필요 없다고 표기','LG·Bosch 에 뒤짐','설계, 법률, 마케팅','LG 처럼 자동 + 손 청소 통로를 함께. 한국 LG 논란 때문에 손 청소 통로는 필수'),
('압축기·모터 보증','미국·캐나다 압축기 부품 5년, 다른 시장은 제품 보증만','부서 목표','LG 미국 부품 10년, LG 호주 2+8년, 삼성 한국 10년, Haier·Beko 영국 부품 10년','5년 이상 짧음','서비스, 구매, 마케팅','마케팅 목표: 압축기·드럼 모터 부품만 10년, 수명 시험 뒤에만 약속. 비용을 다시 계산'),
('수리성 (EU)','9.33~9.76 (A)','계산','LG 10.00 A, Hisense 9.80 A, Miele 8.96 B, Samsung 8.35~8.85','LG·Hisense 보다 조금 낮음','서비스, 설계','목표 나쁜 쪽 9.1 이상 (마케팅 12-28). 주 기판 분해 8단계 (한도 9) 로 줄여 채움. Samsung 자료는 점수와 급이 서로 안 맞아 인증 확인 필요'),
('코스 수','7','부서 결정','10~20','적음','디자인, 마케팅','개수로 겨루지 않음. 이불·수건·셔츠는 경쟁품에도 거의 다 있음'),
('쌓기 키트','별매, QA 합격 뒤 판매','결정 전','동봉: LG 미국, Hisense 캐나다. 별매: Bosch, Samsung, Haier 호주','LG·Hisense 에 뒤짐','마케팅, 구매','북미 동봉 여부를 손익과 함께 다시 볼 것'),
('벽장 환기 구멍','뚫린 넓이 800 cm²','계산, QA 전','LG·Samsung 미국 약 465 cm², Bosch 약 390 cm² [기록], LG 호주 9 kg 774 cm²','약 1.7~2.1배 필요','QA, 인증, 마케팅','미국 벽장 설치의 약점. 다만 LG 호주는 우리와 비슷함. 누설 계산 뒤 줄일 수 있는지 확인'),
('실내 온도','5~35 °C','부서 결정','Bosch·LG 5~35 °C, Beko 5 °C 이상, Hisense 호주 10~25 °C','같거나 넓음','인증','유지'),
('미국 전압','120 V','부서 결정','120 V: Miele 만 (TXR960WP 2,999 USD). 나머지 240 V','같은 전압 경쟁품이 거의 없음','마케팅','기준 제품을 TXD160WP (단종 표시) 에서 TXR960WP 로 바꿀 것'),
('가격','미국 1,399 USD, 캐나다 1,299 CAD, 한국 94.9만 원, 호주 1,249 AUD, 유럽 779 EUR, 영국 749 GBP','마케팅 제안','미국 1,170~2,999, 캐나다 794~899, 한국 58만~106만, 호주 10 kg 556~1,791, 유럽 10 kg 380~850, 영국 10 kg 499~799 (부서 기록 12-25~26 포함)','캐나다는 가장 싼 두 제품보다 약 400~500 CAD 비쌈. 유럽은 같은 E등급 PKM (500 EUR) 보다 279 EUR 비쌈','마케팅, 구매','판매 화면 값은 읽은 날이 달라 결정 직전에 다시 확인'),
]
SK='보안 지원 기간 (연결 기능)'
GAPS.append((SK,'첫 판매 해 + 5년의 12월 31일, 해마다 늘림','잠정. 서비스 제안, 인증 확인 대기','영국 공개 값: Miele 건조기 6종 2036-12-31, BSH (Bosch 계열) 한 형식 2036-02-28, Samsung 출시부터 7년, LG 출시부터 5년, AEG 마지막 유통부터 5년, Midea 한 모델 3년, Candy·Haier·Hoover 구입부터 2년','LG·AEG 와 비슷, Miele·BSH·Samsung 보다 짧고 Midea·Haier 보다 긺. 세는 시작점이 회사마다 달라 햇수만 바로 비교하지 않음','서비스, 인증, 전장, 마케팅','장점으로 광고하지 않음 (마케팅 판정). 미국·캐나다·한국·호주 값은 찾지 않음'))
# 보안 지원 기간: marketing/security_support_bm.md (마케팅이 2026-12-31 읽음) 에서 옮김. 여기서 원문을 다시 읽지는 않음
SW='Which? 2026-11-19 https://www.which.co.uk/news/article/the-costly-mistake-to-avoid-when-buying-a-home-appliance-aYIQI5B7mMMj'
SH=['회사','공개한 기간','세는 시작점','적용 범위','자료 종류','출처']
SEC_ROWS=[
('Miele','2036-12-31 까지','정해진 날짜','건조기 6종 (TWH780WP 등)','제조사 적합 선언서','https://media.miele.com/downloads/45/37/00_C7F1282877861FE1958ABE05B87D4537.pdf'),
('Miele','10년','단종 뒤','회사 전체 설명','Which? 기사',SW),
('Bosch·Siemens·Neff (BSH)','2036-02-28 까지','정해진 날짜 (선언서 2026-08-17)','건조기 형식 WDT64H 하나','제조사 적합 선언서','https://media3.bsh-group.com/Documents/29332808_UK_SoC_LC_2601_WDT64H.pdf'),
('Bosch·Siemens·Neff (BSH)','10년','판매일부터','회사 전체 설명','Which? 기사',SW),
('Samsung','최소 7년','출시부터','2024년부터 나온 모델','Which? 기사',SW),
('LG','최소 5년','출시부터','회사 전체 설명','Which? 기사',SW),
('AEG·Electrolux','최소 5년 (옛 구조는 2년)','마지막 유통부터 (Which? 는 "출시부터" 라 서로 다름)','회사 전체 설명','회사 글, Which? 기사','https://cybersecurity.electroluxgroup.com/Home/Support ; '+SW),
('Midea','3년, 2027-10-30 까지','정해진 날짜','MD200H80WB/W-UK 한 모델','제조사 자료','https://midea.com/content/dam/midea-aem/uk/laundry/dryer/md200h80wb-w/MD200H80WB-W-UK.pdf'),
('Candy·Haier·Hoover','2년','구입부터','회사 전체 설명','Which? 기사',SW),
('Hisense, Beko, Whirlpool, PKM','확인 못 함','','위 자료에 값이 없음','',''),
('우리 (잠정)','첫 판매 해 + 5년의 12월 31일','해마다 늘려 늘 5년 넘게 남김','서비스 제안, 인증 확인 대기','부서 제안','marketing/security_support_bm.md'),
]
DEPT={
'설계':['무게','깊이 (문 포함)','드럼 부피','응축 효율','열교환기 청소'],
'성능':['에너지 (EU EEI, 낮을수록 좋음)','10 kg 시간 (EU 에코)','5 kg 시간 (EU 에코)','미국 CEF (높을수록 좋음)','한국 등급','냉매·충전량'],
'전장':['에너지 (EU EEI, 낮을수록 좋음)','미국 전압','코스 수',SK],
'디자인':['깊이 (문 포함)','코스 수','물통'],
'생산기술':['무게','응축 효율'],
'QA':['소음 (EU 라벨 dB(A))','벽장 환기 구멍','응축 효율'],
'서비스':[SK,'압축기·모터 보증','수리성 (EU)','열교환기 청소'],
'인증':['냉매·충전량','미국 CEF (높을수록 좋음)','한국 등급','벽장 환기 구멍','실내 온도','수리성 (EU)',SK],
'구매':['무게','압축기·모터 보증','쌓기 키트','가격'],
'법률':['열교환기 청소','냉매·충전량'],
'마케팅':['가격','10 kg 시간 (EU 에코)','물통','미국 전압','쌓기 키트','압축기·모터 보증','코스 수',SK],
}
def w(name,head,rows):
    with open(name,'w',newline='',encoding='utf-8-sig') as f:
        c=csv.writer(f); c.writerow(head); c.writerows(rows)
w('models.csv',F+['확인 날짜'],[[x[k] for k in F]+[D] for x in MODELS])
w('gaps.csv',G,GAPS)
w('security_support.csv',SH+['읽은 날짜'],[list(x)+['2026-12-31'] for x in SEC_ROWS])
gd={g[0]:g for g in GAPS}
wb=Workbook(); wb.remove(wb.active)
def sheet(t,head,rows,wid):
    s=wb.create_sheet(t); s.append(head)
    for r in rows: s.append(list(r))
    for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='333333')
    for r in s.iter_rows():
        for c in r:
            c.alignment=Alignment(wrap_text=True,vertical='top')
            if c.value==NA: c.font=Font(color='999999')
    for i in range(1,len(head)+1): s.column_dimensions[get_column_letter(i)].width=wid[i-1] if i<=len(wid) else 18
    s.freeze_panes='C2' if t=='경쟁품' else 'B2'; s.auto_filter.ref=s.dimensions
sheet('우리와 차이',G,GAPS,[22,34,20,44,36,18,48])
sheet('경쟁품',F+['확인 날짜'],[[x[k] for k in F]+[D] for x in MODELS],[7,26,9,20,12,9,16,24,20,26,18,18,14,12,26,26,16,28,28,24,60,12])
sheet('부서별',['부서']+G,[[d]+list(gd[i]) for d,l in DEPT.items() for i in l],[10,22,34,20,44,36,18,48])
sheet('EU 새 라벨 10 kg',['제품','EEI','가중 kWh','가득 분','절반 분','소음 dB(A)','응축 %'],[[k,*v] for k,v in NEW10.items()]+[['가운데값',*med],['우리 (계산, 나쁜 쪽)',78.6,round(OUR_W,2),260,145,'측정 없음','C 계획']],[30,10,12,10,10,14,12])
sheet('보안 지원 기간',SH+['읽은 날짜'],[list(x)+['2026-12-31'] for x in SEC_ROWS],[26,30,36,32,22,70,12])
wb.save('dryer24_benchmark.xlsx')
md=['# 24인치 히트펌프 건조기 경쟁품 벤치마크 (BM)','',f'확인 날짜 {D}. 여섯 시장 {len(MODELS)}종. 다시 만들기: `python3 build_bm.py`.','','- 전체 값과 출처 링크: models.csv 또는 dryer24_benchmark.xlsx 의 "경쟁품"','- 꼬리표: [딜] 유통사 화면, [옛] 옛 라벨 조건, [형제] 같은 계열 다른 모델, [기록] 부서 기록. 없으면 제조사·공식 자료','- 우리 값은 대부분 계산이고 측정값이 아니다. "우리 값의 상태" 칸을 같이 볼 것','- EU 시간·전력은 새 라벨 (2023/2534) 제품끼리만 비교한다. 옛 라벨과 섞지 않는다','- 미국 CEF 는 소형 (3 lb) 과 표준형 (8.45 lb) 을 섞지 않는다','- 고른 제품은 시장 전체가 아니라 공개 자료가 읽힌 대표 모델이다','']
for d,l in DEPT.items():
    md+=[f'## {d}','','| 항목 | 우리 | 경쟁품 | 차이 | 제안 |','|---|---|---|---|---|']+[f'| {gd[i][0]} | {gd[i][1]} ({gd[i][2]}) | {gd[i][3]} | {gd[i][4]} | {gd[i][6]} |' for i in l]+['']
md+=['## 보안 지원 기간 (영국 공개 값)','','마케팅이 2026-12-31 에 읽은 값을 marketing/security_support_bm.md 에서 옮겼다. 벤치마크에서 원문을 다시 대조하지는 않았다. 대부분 회사 단위 값이라 위 25종 각각의 지원 기간을 뜻하지 않는다.','','| '+' | '.join(SH)+' |','|'+'---|'*len(SH)]+['| '+' | '.join(x)+' |' for x in SEC_ROWS]+['']
md+=['## 자료끼리 안 맞는 곳','','- Hisense DH5I104: 마케팅 기록은 영국 DH5I104BBAB 227/133분, 공식 EU 자료의 DH5I104BWAB 는 299/175분. 227분은 DH5S102BW 의 공식 값과 같아 모델이 섞였을 수 있음 (추정).','- LG RH10WTW: 본문 3등급, 설명 문구 1등급. 3등급으로 적음.','- Samsung 수리성: 8.35 가 A, 8.85 가 B 로 적혀 있음.','- Beko BM3T31023N: 제조사 A++, 유통사 D. 새 라벨 비교에서 뺌.','- AEG TR9W75790: 제조사는 물통 5.56 L, 유통사(coolblue)는 물통 없음. 제조사 값을 씀.','- Bosch 미국 소음: 62 와 63.','- PKM 자료는 냉매를 R290 으로 적으면서 응축식 표기가 섞여 있음. EEI 79 로 보아 히트펌프로 봄 (추정).','- ENERGY STAR 의 LG 깊이 27.25 인치, LG 사양서 26 3/8 인치. 사양서 값을 씀.','','## 못 찾은 것','','- 한국 제품의 전력량 (Wh)·시간·소음·냉매, 삼성·미국 LG 의 충전량','- 물통 용량 (Hisense, AEG 외), 드럼 부피 L (Hisense 외), 압축기 배기량 (전 제품)','- 다나와와 일부 유통사 화면은 열리지 않아 한국 최저가를 새로 확인하지 못함','- 열교환기 크기, 풍량, 부품 원가는 공개 자료에 없음. 실물 분해로만 확인됨']
# README 는 돌릴 때마다 새로 쓴다. 고친 기록은 CHANGES.md 에 적으면 README 끝에 붙는다
md+=['',open('CHANGES.md',encoding='utf-8').read().rstrip()]
open('README.md','w').write('\n'.join(md)+'\n')
for g in GAPS: print(g[0],'|',g[4])
miss=sum(v==NA for x in MODELS for v in x.values()); print(len(MODELS),'models; missing',miss,'of',len(MODELS)*(len(F)-1))
