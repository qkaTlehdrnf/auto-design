"""세탁기(24·27인치)와 27인치 히트펌프 건조기 경쟁품 벤치마크 생성. 값은 W24 / W27 / D27 / GAPS 에만 적고 이 파일을 돌려 표를 만든다.
꼬리표: [딜] 유통사 화면, [형제] 같은 계열 다른 모델, [기록] 마케팅 부서 기록. 없으면 제조사·공식 라벨 자료. '못 찾음' 은 찾았지만 없었다는 뜻."""
import csv, statistics as st
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
D='2027-01-01'; NA='못 찾음'
ES=lambda i:'https://www.energystar.gov/productfinder/product/certified-clothes-washers/details/%d/export/pdf'%i
ED=lambda i:'https://www.energystar.gov/productfinder/product/certified-clothes-dryers/details/%d/export/pdf'%i
EP='https://eprel.ec.europa.eu/fiches/washingmachines2019/'
PC='https://static.pcrichard.com/docs/'; PL='https://www.pcrichard.com/apartment-size-front-load-washers/'; PV='https://www.pcrichard.com/ventless-dryers/'
F=['시장','모델','용량','드럼 부피','치수 WxHxD mm','문 열면 깊이 mm','무게 kg','최고 탈수 rpm','등급·지표','에너지','물','시간 가득/절반/4분의1 분','소음 dB(A)','탈수 등급·남는 물','문 구멍 mm','전압·전력','보증','가격','출처']
def w(**k):
    k={a.replace('_',' '):b for a,b in k.items()}
    al={'치수':'치수 WxHxD mm','드럼':'드럼 부피','열림':'문 열면 깊이 mm','무게':'무게 kg','rpm':'최고 탈수 rpm','등급':'등급·지표','시간':'시간 가득/절반/4분의1 분','소음':'소음 dB(A)','탈수':'탈수 등급·남는 물','문':'문 구멍 mm','전압':'전압·전력'}
    d={al.get(a,a):b for a,b in k.items()}; bad=set(d)-set(F); assert not bad,bad
    return {f:d.get(f,NA) for f in F}
W24=[
w(시장='UK',모델='Bosch WGG254Z0GB (Series 6)',용량='10 kg',드럼='70 L',치수='598x845x632 (문 포함)',무게=73.7,rpm=1400,등급='A',에너지='51 kWh/100회',물='50 L',시간='230/못 찾음/못 찾음',소음='탈수 74 (B), 세탁 52 [형제 WGG254FTSN]',탈수='B',보증='모터 10년, 제품 기간 못 찾음',출처='https://media3.bosch-home.com/Documents/specsheet/en-GB/WGG254Z0GB.pdf ; https://www.elkjop.no/document/dv_doc_D18000138454354/1089418/bosch-serie-6-vaskemaskin-wgg254ftsn-10kg.PDF'),
w(시장='UK',모델='LG F4Y510GBLN1',용량='10 kg',치수='600x850x565',열림=1100,무게=67.0,rpm='1400 (라벨 자료 1360)',등급='A',에너지='46 kWh/100회',물='52 L',시간='239/180/142',소음='탈수 71 (A), 세탁 54 [딜, 흰색 형제]',탈수='A (제품 화면 표기)',보증='5년 (등록), 유통사 화면은 2년',가격='399 GBP [딜, 흰색 형제 F4Y510WBLN1]',출처='https://www.lg.com/uk/laundry/washing-machines/f4y510gbln1/ ; https://ao.com/product/f4y510wbln1-lg-series-4-ai-direct-drive-washing-machine-white-105630-1.aspx'),
w(시장='UK',모델='Hisense WF1Q1041BW',용량='10 kg',치수='595x845x590',무게=63.0,rpm=1400,등급='A [딜]',에너지='46 kWh/100회 [딜]',탈수='B [딜]',보증='2년 [딜]',가격='379.99 GBP [딜]',출처='https://www.euronics.co.uk/catalogue/laundry/washing-machines/freestanding-washing-machines/front-loading-washing-machines/hisense-wf1q1041bw-10kg-1400-spin-steam-washing-machine-white/p/HISWF1Q1041BW'),
w(시장='EU',모델='Hisense 10 kg (제품 코드 20011191, 모델명 안 나옴)',용량='10 kg',드럼='66 L',무게=67.0,등급='A',에너지='51 kWh/100회',물='46 L',시간='239/못 찾음/못 찾음',소음='탈수 72 (A)',탈수='B',출처='https://qrcode.hisense.com/appliance/0000000000200111910000000000000000000?lang=en'),
w(시장='EU',모델='Hisense WFQR1014EVAJM',용량='10 kg',드럼='66 L',치수='595x845x610',무게=69.0,등급='B',에너지='59 kWh/100회',물='35 L',시간='217/못 찾음/못 찾음',소음='탈수 72',출처='https://qrcode.hisense.com/appliance/0000000000200035340000000000000000000?lang=en'),
w(시장='EU',모델='Haier HW100-B14979NU1',용량='10 kg',치수='600x850x500',rpm='1300~1330 (라벨 자료)',등급='A, EEI 46.8',에너지='46.2 kWh/100회',물='약 42 L (자료 배치가 흐려 확실하지 않음)',시간='238/178/168',소음='탈수 71 (A)',탈수='B, 53.9 %',출처=EP+'Fiche_2006190_SL.pdf'),
w(시장='UK',모델='Haier HW100-B14979UUK (위와 같은 계열)',용량='10 kg',치수='폭·높이 못 찾음, 깊이 497 (돌출 포함 583) [딜]',무게=77.0,등급='A [딜]',에너지='51 kWh/년 으로 적힘 [딜] (100회 값으로 보임, 추정)',소음='69 [딜]',보증='2년 [딜]',가격='429.99 GBP [딜, 품절]',출처='https://www.costco.co.uk/c/Haier-I-Pro-Series-7-Plus-HW100-B14979UUK-10kg-Washing-Machine-A-Rated-in-White/p/535777'),
w(시장='EU',모델='Miele WWG760 WPS',용량='9 kg',치수='596x850x643',열림=1077,무게=96.0,rpm=1400,등급='A',에너지='49 kWh/100회',물='48 L',시간='209/못 찾음/못 찾음',소음='탈수 68 (A)',탈수='B',출처='https://www.zajadacz.de/documents/AZ_DB_MI_Miele_WWG_760_WPS.pdf'),
w(시장='EU',모델='AEG LR7FS75490',용량='9 kg',치수='600x850x640',등급='A, EEI 51.8',에너지='49.3 kWh/100회',물='46 L',시간='220/155/150',소음='탈수 75 (B)',탈수='53.4 %',출처=EP+'Fiche_1827815_DE.pdf'),
w(시장='EU',모델='AEG LR7A70410 (11 kg, 앞선 기준)',용량='11 kg',치수='600x850x640',rpm='1351 (라벨 자료)',등급='A, EEI 36.2',에너지='36.9 kWh/100회',물='50 L',시간='239/179/179',소음='탈수 72 (A)',탈수='B, 53.9 %',출처=EP+'Fiche_2251847_DE.pdf'),
w(시장='UK',모델='Samsung WW11DB8B95GH (11 kg, 앞선 기준)',용량='11 kg',치수='600x850x600 (문 포함 630)',무게=75.0,rpm=1400,등급='A, EEI 31.2',에너지='31.8 kWh/100회',물='54 L',시간='240/180/160',소음='탈수 72 (A)',탈수='B, 53.9 %',보증='2년 + 등록 때 5년 [딜], 모터 10년',가격='899 GBP [딜, 2026-12-02 저장본]',출처=EP+'Fiche_1947620_DE.pdf ; https://www.johnlewis.com/-/p112077046 ; https://www.samsung.com/uk/business/washers-and-dryers/washing-machines/ww8400d-front-loading-smartthings-ai-energy-made-a-40-percent-extra-energy-efficiency-ai-ecobubble-11kg-white-ww11db8b95ghu1/'),
w(시장='KR',모델='LG F9WTB',용량='9 kg',치수='600x825x550',열림=1005,무게=53.0,등급='2등급',전압='2,000 W',보증='모터 10년, 제품 기간 못 찾음',가격='570,000원, 최대혜택가 530,100원',출처='https://www.lge.co.kr/washing-machines/f9wtb'),
w(시장='KR',모델='삼성 WW10TP34DSG',용량='10 kg',치수='600x850x690 [딜]',무게=76.0,등급='1등급 [딜] (2026-10 기준 변경 전 값일 수 있음)',전압='2,000 W [딜]',가격='931,000원 [딜]',출처='https://www.ganow.co.kr/appliance/353'),
w(시장='AU',모델='LG WV9-1610W',용량='10 kg',치수='600x850x565 (문 포함 620)',열림=1100,무게=70.0,rpm=1600,등급='에너지 별 5, 물 별 5',물='72 L (호주 표준 시험)',보증='2년 + 모터 부품 8년',출처='https://www.lg.com/au/partners/laundry/washing-machines/wv9-1610w/'),
w(시장='AU',모델='Fisher & Paykel WH1060P4',용량='10 kg',치수='600x850x655',무게=80.0,rpm=1400,등급='에너지 별 4.5, 물 별 4.5',에너지='297 kWh/년 (호주 표준 시험)',물='86 L (호주 표준 시험)',보증='2년 + 모터 부품 10년',가격='판매 끝남',출처='https://www.appliancesonline.com.au/product/fisher-paykel-10kg-front-load-washing-machine-with-steam-care-wh1060p4/'),
w(시장='AU',모델='Haier HWF10NW1',용량='10 kg',치수='595x850x555 [딜]',rpm=1400,등급='에너지 별 5, 물 별 4.5 [딜]',에너지='219 kWh/년 (호주 표준 시험) [딜]',물='86 L (호주 표준 시험) [딜]',보증='2년 + 모터 부품 10년 [딜]',가격='815 또는 911 AUD [딜, 한 화면에 두 값]',출처='https://www.appliancesonline.com.au/product/haier-500-series-10kg-front-load-washing-machine-hwf10nw1/'),
w(시장='AU',모델='Hisense HWFL1014V',용량='10 kg',치수='595x845x660 [딜]',무게=72.0,rpm=1400,등급='에너지 별 4, 물 별 4.5 [딜]',물='86 L (호주 표준 시험) [딜]',소음='세탁 56, 탈수 57 [딜] (탈수 값이 너무 낮아 재는 법이 다른 것으로 봄)',전압='1,750 W [딜]',보증='3년 [딜]',가격='988 AUD [딜, 판매 끝남]',출처='https://www.appliancesonline.com.au/product/hisense-hwfl1014v-10kg-front-load-washing-machine'),
w(시장='US',모델='LG WM1455HWA',용량='2.4 cu ft',드럼='2.4 cu ft',치수='610x851x565',열림=1099,무게=70.0,rpm=1400,등급='IMEF 2.07, IWF 4.2',에너지='120 kWh/년',물='2,949 gal/년',전압='120 V 10 A',보증='1년, 드럼 3년, 모터 10년',가격='1,199.97 USD [딜]',출처=ES(2354285)+' ; '+PC+'WM1455HWA_Specifications-Sheet_01.pdf ; '+PL),
w(시장='US',모델='Bosch WGB24600UC',용량='2.4 cu ft',드럼='2.4 cu ft',치수='597x845x648',무게=82.6,rpm=1600,등급='IMEF 2.62, IWF 3.5 [형제 WGB246AXUC]',에너지='100 kWh/년 [형제]',물='2,426 gal/년 [형제]',소음='세탁 51, 탈수 75',전압='208/240 V',가격='1,599.98 USD [딜]',출처=ES(4510568)+' ; '+PL),
w(시장='US',모델='Samsung WW25B6900AW',용량='2.5 cu ft',드럼='2.5 cu ft',치수='600x851x681',열림=1121,무게=74.0,rpm=1400,등급='IMEF 2.25, IWF 3.7',에너지='90 kWh/년',전압='120 V 15 A',보증='1년, 드럼 3년, 모터 10년',가격='후속 WW25FG6B34BE 1,098.97 USD [딜]',출처=ES(2394988)+' ; '+PL),
w(시장='US',모델='Electrolux ELFW4222AW',용량='2.4 cu ft',드럼='2.4 cu ft',치수='600x851x635',열림=1067,rpm=1400,등급='IMEF 2.13, IWF 3.8',에너지='90 kWh/년',물='2,690 gal/년',전압='120 V',보증='1년',가격='1,048.97 USD [딜]',출처=ES(2358143)+' ; '+PC+'ELFW4222AW_Specifications-Sheet_01.pdf ; '+PL),
w(시장='CA',모델='Hisense WF5S2845BW',용량='3.1 cu ft (캐나다 표기)',드럼='2.8 cu ft (미국 시험)',치수='595x845x660',무게=72.0,rpm=1400,등급='IMEF 2.92, IWF 3.2',에너지='39 kWh/년',물='2,615 gal/년',보증='1년 + 모터 10년',가격='895 CAD [기록]',출처=ES(4587256)+' ; https://www.hisense-canada.com/'),
w(시장='CA',모델='Midea MLH27N5AWWC',용량='3.1 cu ft (캐나다 표기)',치수='594x851x673 [딜]',무게=73.0,rpm=1300,보증='2년 [딜]',가격='849 CAD [딜, 품절]',출처='https://www.canadianappliance.ca/ (제품 화면)'),
]
W27=[
w(시장='US',모델='LG WM4000HWA',용량='4.5 cu ft',드럼='4.5 cu ft',치수='686x991x768',열림=1397,무게=85.0,rpm=1300,등급='IMEF 2.92, IWF 2.9',에너지='105 kWh/년',물='3,841 gal/년',문='430 (폭) [딜]',전압='120 V 10 A',보증='1년, 드럼 3년, 모터 10년',가격='949.97 USD (정가 1,249.97) [딜]',출처=ES(2358068)+' ; '+PC+'WM4000HWA_Specifications-Sheet_01.pdf ; https://www.pcrichard.com/lg-27-in-4.5-cu-ft-smart-stackable-front-load-washer-with-turbowash-360-sanitize-and-steam-wash-cycle-white/WM4000HWA.html'),
w(시장='US·CA',모델='LG WM6700HBA',용량='5.0 cu ft (캐나다 표기 5.8)',드럼='5.0 cu ft',치수='686x991x845',열림=1397,무게=95.0,rpm=1300,등급='IMEF 3.1, IWF 2.9 (ENERGY STAR 3.0)',에너지='105 kWh/년',물='4,425 gal/년',시간='보통 코스 약 30분 (사용기, EU 시험과 비교 불가)',보증='모터 10년, 제품 기간 못 찾음',가격='1,348.97 USD (정가 1,699.97) [딜, 2026-10-22 저장본]',출처=ES(2397418)+' ; '+PC+'WM6700HBA_Specifications-Sheet_01.pdf ; https://www.pcrichard.com/lg-27-in-5.0-cu-ft-front-loading-smart-washer-with-25-wash-programs-19-wash-options-sanitize-cycle-steam-wash-and-self-clean-black-steel/WM6700HBA.html ; https://www.reviewed.com/laundry/content/lg-wm6700hba-washing-machine-review ; https://lg.com/ca_en/laundry/washers/wm6700hba/'),
w(시장='US',모델='Samsung WF45B6300AW',용량='4.5 cu ft',드럼='4.5 cu ft',치수='686x984x797',무게=91.0,rpm=1200,등급='IMEF 3.1, IWF 2.9',에너지='92 kWh/년',문='541 (폭) [딜] (문틀 바깥까지 잰 값일 수 있음, 추정)',전압='120 V 15 A',보증='1년, 통 3년, 모터 20년',가격='848.97 USD (정가 1,049.97) [딜, 2026-10-24 저장본]',출처='삼성 미국 사양서 WF45B6300_V6.pdf ; https://www.pcrichard.com/samsung-27-in-4.5-cu-ft-smart-stackable-front-load-washer-with-super-speed-wash-sanitize-and-steam-wash-cycle-white/WF45B6300AW.html'),
w(시장='US',모델='Samsung WF50BG8300',용량='5.0 cu ft',드럼='5.0 cu ft',치수='686x984x851',열림=1392,무게=98.0,rpm=1200,등급='IMEF 3.1, IWF 2.9',에너지='99 kWh/년',보증='모터 20년, 제품 기간 못 찾음',가격='998.97 USD (정가 1,199.97) [딜]',출처='삼성 미국 사양서 2022_WF50BG8300_V8.pdf ; https://www.pcrichard.com/samsung-5.0-cu-ft-smart-stackable-front-load-washer-with-sanitize-cycle-steam-wash-and-multicontrol-brushed-black/WF50BG8300AV.html'),
w(시장='US',모델='Electrolux ELFW7637AW',용량='4.5 cu ft',드럼='4.5 cu ft',치수='686x965x813',무게=98.4,rpm='1300 [딜]',등급='IMEF 2.92, IWF 3.2',에너지='85 kWh/년',물='4,248 gal/년',보증='1년 [딜]',가격='993 USD (정가 1,449) [딜, 저장본 날짜 모름]',출처=ES(2378409)+' ; https://www.ajmadison.com/cgi-bin/ajmadison/ELFW7637AW.html'),
w(시장='US',모델='GE GFW850 (폭 28인치)',용량='5.0 cu ft',드럼='5.0 cu ft',치수='711x1010x864',등급='IMEF 2.76, IWF 3.0',에너지='158 kWh/년',물='4,460 gal/년',가격='단종, 마지막 846.30 USD (정가 1,299) [딜]',출처=ES(2346625)),
w(시장='KR',모델='LG FX25WSR',용량='25 kg',치수='700x990x830',열림=1410,무게=94.0,등급='1등급',전압='2,200 W',가격='단종 표시 (등급 제품은 화면에 있으나 값 없음)',출처='https://www.lge.co.kr/washing-machines/fx25wsr ; https://www.lge.co.kr/product/washing-machines/fx25wsr-r1'),
w(시장='KR',모델='LG F24WDLP',용량='24 kg',치수='700x990x830',열림=1410,등급='3등급',전압='2,200 W',가격='단종 표시',출처='https://www.lge.co.kr/washing-machines/f24wdlp'),
w(시장='KR',모델='삼성 WF80H24BDW',용량='24 kg',등급='1등급',에너지='25.1 Wh/kg (1등급 한도 35.0)',보증='1년 + 모터 10년',출처='https://www.samsung.com/sec/washing-machines/wf80h24bdw-d2c/WF80H24BDW'),
w(시장='KR',모델='삼성 WF25DG8650BV',용량='25 kg',등급='1등급',보증='1년 + 모터 10년',출처='https://www.samsung.com/sec/ (제품 화면)'),
]
FD=['시장','모델','용량','치수 WxHxD mm','문 열면 깊이 mm','무게 kg','냉매','전압·전력','등급·지표','에너지','시험 시간 분','문 구멍 mm','보증','가격','출처']
def d(**k):
    al={'치수':'치수 WxHxD mm','열림':'문 열면 깊이 mm','무게':'무게 kg','전압':'전압·전력','등급':'등급·지표','시간':'시험 시간 분','문':'문 구멍 mm'}
    x={al.get(a,a):b for a,b in k.items()}; bad=set(x)-set(FD); assert not bad,bad
    return {f:x.get(f,NA) for f in FD}
D27=[
d(시장='US·CA',모델='LG DLHC5502',용량='7.8 cu ft',치수='686x991x819',열림=1340,무게=75.1,냉매='R134a',전압='240 V 15 A, 830 W',등급='CEF 9.0',에너지='266 kWh/년',시간=68,보증='1년, 드럼 3년, 압축기·모터 10년',가격='1,349.97~1,399.97 USD [딜], 1,799.99 USD [딜, 다른 곳 2026-12-06], 1,494 CAD [기록]',출처=ED(2669197)+' ; https://www.lg.com/us/business/download/resources/CT00021979/DLHC5502_LG_Pro_Builder_Spec_Sheet[20250603_002827].pdf ; '+PV+' ; https://www.bestbuy.com/site/lg-7-8-cu-ft-stackable-smart-electric-dryer-with-ventless-heat-pump-technology-white/6573534.p?skuId=6573534'),
d(시장='US',모델='LG DLHC4002',용량='7.8 cu ft',치수='686x991x819',무게=74.8,냉매='R134a',전압='240 V 15 A',등급='CEF 9.3',에너지='257 kWh/년',시간=67,가격='1,249.97~1,299.97 USD (정가 1,699.97) [딜]',출처=ED(3798661)+' ; https://www.lg.com/us/business/download/resources/CT00021979/DLHC4002_LG_Pro_Builder_Spec_Sheet[20250327_224509].pdf ; '+PV),
d(시장='US',모델='LG DLHC8402',용량='7.3 cu ft',치수='686x1086x768',열림=1308,무게=70.3,냉매='R134a',전압='240 V, 750 W',등급='CEF 9.3',에너지='257 kWh/년',시간=75,가격='1,249.97~1,299.97 USD [딜]',출처=ED(4517800)+' ; '+PV),
d(시장='US',모델='Samsung DV45DG6000HW',용량='7.5 cu ft',치수='686x984x845',열림='1377 [딜]',무게=70.0,전압='240 V 14 A',등급='CEF 9.1',에너지='263 kWh/년',시간=71,보증='1년',가격='1,198.97 USD (정가 1,499.97) [딜, 2026-10-26 저장본]',출처=ED(3543504)+' ; https://www.pcrichard.com/samsung-27-in-7.5-cu-ft-smart-stackable-ventless-electric-dryer-with-heat-pump-sensor-dry-and-sanitize-cycle-white/DV45DG6000HW.html'),
d(시장='US',모델='Samsung DV53BB8900HD',용량='7.8 cu ft',치수='686x984x873',열림=1426,무게=78.0,전압='240 V',등급='CEF 8.5',에너지='281 kWh/년',시간=69,보증='1년',가격='2,199 USD [기록]',출처=ED(2399999)),
d(시장='US',모델='Whirlpool WHD560CHW (히터를 함께 쓰는 방식으로 보임)',용량='7.4 cu ft',치수='686x973x783',열림=1381,무게=61.2,전압='240 V 30 A',등급='CEF 5.2',에너지='460 kWh/년',시간=70,가격='1,484.97 USD (정가 1,649.97) [딜]',출처=ED(2331310)+' ; https://www.pcrichard.com/whirlpool-27-in-7.4-cu-ft-stackable-ventless-electric-dryer-with-heat-pump-and-sensor-dry-white/WHD560CHW.html'),
d(시장='KR',모델='LG RD21ESE',용량='21 kg',치수='700x990x820',열림='1340~1380',무게=78.0,전압='1,400 W',등급='1등급 (2026-10 전 기준으로 보임)',보증='압축기·모터 10년',가격='LG 20 kg 급 130만~170만 원 [기록], 116만 원대 [딜, LG 20 kg]',출처='https://www.lge.co.kr/product/object-collection/rd21ese?modelId=MD09843832&pdpType=PURCHASE ; https://sakamaka.kr/articles/large-clothes-dryer-lg-samsung-install-best-picks-2026'),
d(시장='KR',모델='삼성 DV21DG8600BV',용량='21 kg',치수='686x984x844 [딜, 삼성 21 kg]',등급='3등급 (2026-10-01 부터, 그 전 1등급)',보증='1년 + 압축기·모터 10년',가격='94만 원대 [딜, 삼성 21 kg]',출처='https://www.samsung.com/sec/ (제품 화면) ; https://sakamaka.kr/articles/large-clothes-dryer-lg-samsung-install-best-picks-2026'),
d(시장='AU',모델='Samsung DV90F17CDS',용량='17 kg',치수='686x984x840',무게=77.0,등급='별 10',보증='모터 부품 10년, 제품 기간 못 찾음',가격='2,579.96 AUD (같은 화면에 2,399 도 있음, 품절) [딜]',출처='https://www.samsung.com/au/ (제품 화면)'),
]
def W(rows,f=lambda x:True): v=[x['무게 kg'] for x in rows if isinstance(x['무게 kg'],float) and f(x)]; return '%g~%g kg, 가운데값 %.1f (%d종)'%(min(v),max(v),st.median(v),len(v)),st.median(v),min(v),max(v)
w24s,w24m,_,_=W(W24); w27s,w27m,_,_=W(W27); d27s,d27m,_,d27x=W(D27)
# EU 규정 2019/2014 표준 전력 (kWh/회), 10 kg. 등급 경계 A 52, B 60
SCE=-0.0025*100+0.0846*10+0.3920
E10={'LG F4Y510':46,'Hisense WF1Q1041':46,'Haier HW100-B14979NU1':46.2,'Bosch WGG254':51,'Hisense 20011191':51,'Hisense WFQR1014':59}
em=st.median(E10.values()); OUR_E=53.4
print('SCE',SCE,'our EEI',OUR_E/SCE,'median EEI',em/SCE,{k:round(v/SCE,1) for k,v in E10.items()}); print(w24s,w27s,d27s,sep='\n')
G=['제품','항목','우리 현재 값','우리 값의 상태','경쟁품','차이','맡을 부서','제안']
A,B,C='24인치 세탁기','27인치 세탁기','27인치 건조기'
GAPS=[
(A,'에너지 (EU, 낮을수록 좋음)','EEI 약 54 (B), 100회에 약 53 kWh','성능 부서 손 계산, 물 15 → 30 °C 가정','10 kg 6종: 46 / 46 / 46 / 51 / 51 / 59 kWh (100회), 여섯 가운데 다섯이 A. 11 kg: Samsung 31.8, AEG 36.9',f'가운데값 {em:g} 보다 약 {OUR_E-em:.0f} kWh 많음. 399 GBP 이하 제품도 A 라 B 로는 가장 싼 줄에도 못 섬','성능, 설계, 전장','A (EEI 52 이하) 를 필수, 46.8 이하를 목표로. 경쟁품 자료의 가장 높은 천 온도가 가득에서 약 32~35 °C, 4분의1 에서 약 23 °C 라 (AEG 두 제품) 온도를 낮추는 길은 시장에서 이미 쓰임'),
(A,'물 (EU 에코)','설계값 52.5 L, 목표 48 L 이하','설계값이 법 한도와 같음','10 kg: 35 / 약 42 / 46 / 50 / 52 L','설계값은 가장 많이 쓰는 LG 52 L 와 같은 수준이고 여유 0','설계, 성능','목표 46~48 L. 35 L (Hisense) 는 B 등급 제품이라 그대로 따라가지 않음'),
(A,'시간 (EU 에코, 가득)','239분 한도 안, 절반·4분의1 은 180분 한도 안','한도만 있고 계산 값 없음','10 kg: 217 / 230 / 238 / 239 / 239분','경쟁품도 한도 가까이 씀. 시간을 늘려 등급을 얻는 것은 불리하지 않음','성능','239분을 다 쓰는 안으로 계산해도 됨. 4분의1 은 LG 142분이 기준'),
(A,'소음 (탈수, EU 라벨)','목표 74 이하, 세탁 50 이하','측정 없음','10 kg: 71 / 71 / 72 / 72 / 74, Miele 9 kg 68. 세탁 52~54','목표 74 는 확인한 10 kg 가운데 가장 시끄러운 값과 같음','QA, 설계','탈수 목표를 72 로 낮출 것. 세탁 50 은 확인한 제품보다 조용한 목표'),
(A,'탈수·남는 물','1,400 rpm, 약 50~53 %','어림','대부분 1,400 rpm, B 등급, 53.4~53.9 %','같은 급','성능','1,600 rpm 은 북미 Bosch 와 호주 LG 뿐. 지금 1,400 유지가 타당'),
(A,'드럼 부피','약 68 L (2.40 cu ft)','CAD','10 kg: 66 / 66 / 70 L. 미국 2.4~2.5 cu ft','같은 급','설계','유지'),
(A,'무게','74~75 kg','CAD 부품 합 (나사 등 일부 빠짐)',w24s,f'가운데값보다 약 {74.6-w24m:.0f} kg 무거움','설계, 생산기술','문제는 아님. 한국 LG 9 kg 53 kg, 영국 Hisense 63 kg 이 가벼운 기준'),
(A,'깊이','600 mm (문 돌출 빼고)','CAD','500~690 mm','보통','설계','유지. Haier 는 500 mm 에 10 kg'),
(A,'미국 효율','빈칸 (목표 IMEF 2.07 이상, IWF 4.2 이하)','계산 없음','IMEF 2.07~2.62, IWF 3.5~4.2. 캐나다 Hisense 2.92 / 3.2','목표가 확인한 제품 가운데 가장 낮은 LG 와 같음','성능, 인증','목표를 IMEF 2.25, IWF 3.7 (Samsung) 로 올릴 것. 미국 24인치는 대부분 120 V'),
(A,'모터 보증','정한 값 못 찾음','-','모터 10년이 흔함 (Bosch, LG, Samsung, Haier 호주, Hisense 캐나다). 제품은 1~5년','-','서비스, 마케팅','모터 부품 10년을 기본 비교 기준으로. 약속은 수명 시험 뒤'),
(A,'가격','설계안 1,049 USD / 1,249 CAD / 69만 원 / 899 AUD / 499 EUR / 399 GBP, 마케팅안 949 / 949 / 55만 / 699 / 399 / 319','부서 제안','US 1,049~1,600 USD, CA 849~895 CAD (Hisense, Midea), KR LG 9 kg 53만~57만 원, AU Haier 815~911 AUD, UK 10 kg A 등급 380~430 GBP','캐나다·영국은 설계안이 경쟁품보다 비싸거나 같은데 등급은 낮음. 한국 LG 9 kg 은 마케팅안 55만 원보다 쌀 수 있음','마케팅, 구매','한국 비교값 65.1만 원은 건조 기능이 있는 FY9WTB 값. 순수 세탁기 F9WTB 53만~57만 원으로 바꿀 것'),
(B,'드럼 부피','139.7 L (4.94 cu ft)','CAD 원통 계산. 미국 시험 부피가 아님','4.5 (3종), 5.0 (3종) cu ft','5.0 급에 가까움','설계, 인증','시험 방식 부피를 따로 계산하기 전에는 5.0 으로 표기하지 않음'),
(B,'무게','약 100 kg','CAD 부품 합, 설계 진행 중',w27s,f'가운데값보다 약 {100-w27m:.0f} kg 무겁고 확인한 제품 가운데 가장 무거운 것 (98.4) 보다도 무거움','설계, 생산기술','95 kg (LG 5.0 cu ft) 을 첫 목표로'),
(B,'탈수','1,300 rpm','설계','LG 1,300, Samsung 1,200','같거나 높음','설계, QA','1,200 이어도 IMEF 3.1 이 나옴. 떨림·베어링이 빠듯하면 1,200 도 선택지'),
(B,'미국 효율','값 없음','계산 없음','IMEF 2.76~3.1, IWF 2.9~3.2','-','성능','목표 IMEF 2.92 이상, IWF 2.9 이하'),
(B,'한국 효율','값 없음','계산 없음','삼성 24 kg 25.1 Wh/kg (1등급 한도 35.0), LG 25 kg 1등급','-','성능, 인증','25 kg 은 1등급이 기본. 35 Wh/kg 이하를 필수로'),
(B,'문 구멍','드럼 앞 구멍 지름 390 mm','CAD (고무·유리 안쪽은 더 작음)','LG 4.5 cu ft 430 mm [딜]. Samsung 541 은 문틀 바깥 값일 수 있음','LG 보다 40 mm 이상 좁음','설계, 디자인','이불 넣기가 27인치를 사는 이유이므로 430 mm 를 검토. 경쟁품 값은 두 개뿐이고 재는 법이 적혀 있지 않음'),
(B,'깊이','795 mm (문 돌출 34 따로)','CAD','768~864 mm','보통','설계','유지'),
(B,'모터 보증','정한 값 없음','-','LG 10년, Samsung 20년 (한국 10년)','-','서비스, 마케팅','미국은 10년이 최소 기준'),
(B,'가격','정한 값 없음','-','미국 할인가 849~1,349 USD, 정가 1,050~1,700 USD','-','마케팅, 구매','4.5 cu ft 는 약 850~1,000 USD 에 실제로 팔림. 이 값에서 거꾸로 원가를 정할 것'),
(C,'무게','약 91 kg (마케팅 목표 78 이하)','보정한 어림',d27s,f'가운데값보다 약 {91-d27m:.0f} kg, 가장 무거운 것보다 {91-d27x:.0f} kg 무거움','설계, 생산기술','75 kg 을 다음 목표로'),
(C,'미국 시험 시간','80.2분 (50 Hz) 또는 69.8분 (70 Hz)','모의 계산','67 / 68 / 69 / 70 / 71 / 75분','50 Hz 면 가장 느린 것보다 5분 느리고 ENERGY STAR 한도 80분을 넘음. 70 Hz 면 같은 급','성능, 전장','70 Hz 를 기본 조건으로. 120 V 15 A 안에서 되는지 전장 확인'),
(C,'미국 효율 (CEF, 높을수록 좋음)','약 9.2 (70 Hz)','계산, 대기 전력 빼고','LG 9.0~9.3, Samsung 8.5~9.1, Whirlpool 5.2','같은 급','성능, 인증','인증 시험 전 광고 금지'),
(C,'전압','120 V 15 A','설계','확인한 미국 6종 모두 240 V','이 급에서 120 V 단독 건조기는 못 찾음 (없다는 뜻은 아님)','마케팅, 전장','가장 뚜렷한 차이. 세탁건조 일체형 (LG WM6998) 은 120 V 라 비교 대상에 넣을 것'),
(C,'냉매','R290 145 g','설계','LG 3종 R134a, 나머지 못 찾음','다름','인증, 법률','미국 큰 건조기에 R290 을 쓴 예를 이 표에서는 못 찾음'),
(C,'용량','약 7.4 cu ft, 17 kg','어림','미국 7.3~7.8 cu ft, 한국 21 kg, 호주 17 kg','미국은 조금 작고 한국은 4 kg 작음','마케팅, 설계','한국에서는 21 kg 대신 17 kg 급과 비교'),
(C,'문 구멍','404 mm (마케팅 목표 450 이상)','CAD','27인치 히트펌프 제품은 모두 못 찾음. 배기식 GE 28인치 572 mm','비교할 값 부족','설계, 마케팅','450 mm 는 경쟁품 근거가 아니라 마케팅 판단. 큰 값이 드는 변경이면 실물을 재고 정할 것'),
(C,'압축기 보증','정한 값 못 찾음','-','LG 10년 (미국·한국), Samsung 한국 10년','-','서비스, 마케팅','24인치와 같은 기준으로'),
(C,'가격','설계안 1,399 USD / 1,499 CAD / 119만 원 / 1,899 AUD, 마케팅안 1,299 / 1,399 / 99만 / 1,899','부서 제안','미국 할인가 1,199~1,485 USD, 캐나다 1,494~1,495 CAD, 한국 삼성 21 kg 94만 원대, 호주 2,399~2,580 AUD','미국은 Samsung 1,199 보다 비쌈. 한국은 17 kg 이 삼성 21 kg 보다 비쌈','마케팅, 구매','한국 99만 원도 21 kg 과 겹침. 한국 값은 다시 판단'),
]
CONF=['LG 영국 F4Y510: 탈수 최고가 제품 화면 1,400, 라벨 자료 1,360 rpm. 탈수 등급은 제품 화면의 A 를 옮겼으나 같은 회전수의 다른 제품은 B 라 다시 확인이 필요함. 전력은 검은색 46, 흰색 47 kWh.',
'Hisense WF1Q1041BW: 유통사 화면은 46 kWh 를 1회 값으로 적음. 100회 값으로 읽음.',
'LG 호주 WV9-1610W: LG 는 별 5·72 L·1,600 rpm, 유통사(Good Guys)는 별 4.5·86 L·1,400 rpm. LG 값을 씀.',
'한국 LG 9 kg: 마케팅 기록 65.1만 원은 건조 기능이 있는 FY9WTB (59 kg) 값과 같음. 세탁 전용 F9WTB 는 혜택가 53만 원.',
'캐나다 부피 표기는 미국 시험 부피보다 큼 (Hisense 3.1 대 2.8, LG 5.8 대 5.0 cu ft). 두 나라 값을 섞지 않음.',
'LG DLHC5502 사양서에는 효율 3.94 로 인쇄된 곳이 있으나 ENERGY STAR 등록값 9.0 을 씀.',
'호주 물·전력은 호주 표준 시험 값이라 EU 에코 값과 비교하지 않음. 미국 kWh/년은 온수 몫이 다르게 들어 EU 값과 비교하지 않음.',
'한국 등급은 2026-10-01 에 기준이 바뀜. 화면의 등급이 새 기준인지 적혀 있지 않은 제품이 있음.']
MISS=['한국 세탁기 전부: 시간, 물, 소음, 탈수 rpm. 삼성 24인치는 공식 화면에 사양이 나오지 않아 유통사 값만 적음',
'미국 27인치 세탁기의 소음과 공식 시험 시간 (표시 의무가 없음)','27인치 히트펌프 건조기의 문 구멍 크기 전부, 삼성·Whirlpool 냉매, 충전량 전부',
'호주 27인치 급 세탁기 (삼성 16 kg 화면이 비어 있었음), Westinghouse 10 kg 사양 (값 646 AUD 만 마케팅 기록)','유럽 본토 제품 대부분의 판매가. 마케팅 기록 (2027-01-02): Bomann 329, Sharp 358, Hisense 379, Siemens 620, Bosch 680 EUR',
'모터 출력, 베어링, 추 무게, 부품 원가는 공개 자료에 없음. 실물 분해로만 확인됨']
DEPT={'설계':['무게','깊이','드럼 부피','문 구멍','탈수','물 (EU 에코)','용량'],'성능':['에너지 (EU, 낮을수록 좋음)','물 (EU 에코)','시간 (EU 에코, 가득)','탈수·남는 물','미국 효율','한국 효율','미국 시험 시간','미국 효율 (CEF, 높을수록 좋음)'],'전장':['에너지 (EU, 낮을수록 좋음)','미국 시험 시간','전압'],'디자인':['문 구멍'],'생산기술':['무게'],'QA':['소음 (탈수, EU 라벨)','탈수'],'서비스':['모터 보증','압축기 보증'],'인증':['드럼 부피','미국 효율','한국 효율','미국 효율 (CEF, 높을수록 좋음)','냉매'],'법률':['냉매'],'구매':['가격'],'마케팅':['가격','전압','용량','문 구멍','모터 보증','압축기 보증']}
assert {i for l in DEPT.values() for i in l}=={g[1] for g in GAPS}
def out(n,h,rows):
    with open(n,'w',newline='',encoding='utf-8-sig') as f: c=csv.writer(f); c.writerow(h); c.writerows(rows)
T=[('washer24.csv','24인치 세탁기',F,W24),('washer27.csv','27인치 세탁기',F,W27),('dryer27.csv','27인치 건조기',FD,D27)]
wb=Workbook(); wb.remove(wb.active)
def sheet(t,h,rows,wid,fz):
    s=wb.create_sheet(t); s.append(h)
    for r in rows: s.append(list(r))
    for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='333333')
    for r in s.iter_rows():
        for c in r:
            c.alignment=Alignment(wrap_text=True,vertical='top')
            if c.value==NA: c.font=Font(color='999999')
    for i in range(1,len(h)+1): s.column_dimensions[get_column_letter(i)].width=wid[i-1] if i<=len(wid) else 18
    s.freeze_panes=fz; s.auto_filter.ref=s.dimensions
sheet('우리와 차이',G,GAPS,[14,22,34,24,46,38,18,48],'C2'); out('gaps.csv',G,GAPS)
for n,t,h,R in T:
    rows=[[x[k] for k in h]+[D] for x in R]; out(n,h+['확인 날짜'],rows)
    wid=[18]*len(h); wid[0]=7; wid[1]=28; wid[-1]=60; sheet(t,h+['확인 날짜'],rows,wid+[12],'C2')
    print(t,len(R),'종, 못 찾음',sum(v==NA for x in R for v in x.values()),'/',len(R)*len(h))
byd=lambda l:[g for g in GAPS if g[1] in l]
sheet('부서별',['부서']+G,[[a,*g] for a,l in DEPT.items() for g in byd(l)],[10,14,22,34,24,46,38,18,48],'D2')
sheet('안 맞는 곳과 못 찾은 것',['구분','내용'],[['안 맞음',x] for x in CONF]+[['못 찾음',x] for x in MISS],[12,120],'A2')
wb.save('washer_dryer27_benchmark.xlsx')
md=['# 세탁기 (24·27인치) 와 27인치 히트펌프 건조기 경쟁품 벤치마크','',f'확인 날짜 {D}. 24인치 세탁기 {len(W24)}종, 27인치 세탁기 {len(W27)}종, 27인치 건조기 {len(D27)}종. 다시 만들기: `python3 build_bm.py`. 24인치 건조기 표는 dryer24/benchmark/ 에 있다.','','- 모델별 값과 출처: washer24.csv, washer27.csv, dryer27.csv 또는 washer_dryer27_benchmark.xlsx','- 꼬리표: [딜] 유통사 화면, [형제] 같은 계열 다른 모델, [기록] 마케팅 기록. 없으면 제조사·공식 자료','- 우리 값은 모두 계산·CAD·목표이고 측정값이 아니다','- 고른 제품은 시장 전체가 아니라 공개 자료가 읽힌 대표 모델이다. 할인가는 읽은 날에 따라 달라진다','- EU 에너지는 eco 40-60 가중값 (100회). 11 kg 제품은 표준 전력이 달라 kWh 를 10 kg 과 바로 비교하지 않고 EEI 로 본다','']
for t in (A,B,C):
    md+=[f'## {t}','','| 항목 | 우리 (상태) | 경쟁품 | 차이 | 부서 | 제안 |','|---|---|---|---|---|---|']+[f'| {g[1]} | {g[2]} ({g[3]}) | {g[4]} | {g[5]} | {g[6]} | {g[7]} |' for g in GAPS if g[0]==t]+['']
md+=['## 자료끼리 안 맞는 곳','']+['- '+x for x in CONF]+['','## 못 찾은 것','']+['- '+x for x in MISS]+['',open('CHANGES.md',encoding='utf-8').read().rstrip()]
open('README.md','w',encoding='utf-8').write('\n'.join(md)+'\n')
