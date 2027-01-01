"""E47·E22 글 (디자인 01-01, 인증 229절·법률 62절 반영). python make.py → service/codes 를 사본에 옮겨 글을 넣고 gen_codes.py 검사, rows/ 에 바뀐 줄만, README.md 에 읽는 글.
--apply 는 원본에 넣음 (그때의 원본에 얹고, 이미 있는 줄은 이 글로 바꿈)."""
import csv,os,shutil,subprocess,sys,tempfile
H=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(H,'../../service/codes')
SMOKE_KO='타는 냄새나 연기가 있으면 문을 열지 말고 밖으로 나가 {신고번호}에 신고하세요.'
SMOKE_EN='If you smell burning or see smoke, keep the door closed, leave and call {EMERGENCY}.'
SMOKE_FR="Si vous sentez une odeur de brûlé ou voyez de la fumée, laissez la porte fermée, sortez et appelez le {EMERGENCY}."
PLUG_KO='건조 중에 타는 냄새가 났지만 지금은 냄새도 연기도 없으면, 빨래를 꺼낸 뒤 플러그를 뽑아 두세요. 다시 냄새나 연기가 나면 밖으로 나가 {신고번호}에 신고하세요.'
PLUG_EN='If you noticed a burning smell during the cycle but there is no smell or smoke now, take the laundry out, then unplug the dryer. If the smell or any smoke comes back, leave and call {EMERGENCY}.'
PLUG_FR="Si vous avez remarqué une odeur de brûlé pendant le programme, mais qu'il n'y a plus ni odeur ni fumée, sortez le linge, puis débranchez la sécheuse. Si l'odeur ou de la fumée revient, sortez et appelez le {EMERGENCY}."
APLUG_KO='건조 중에 타는 냄새가 났지만 지금은 냄새도 연기도 없으면, 집에 있는 사람이 빨래를 꺼낸 뒤 플러그를 뽑아 두어야 합니다. 다시 냄새나 연기가 나면 밖으로 나가 {신고번호}에 신고해야 합니다.'
APLUG_EN='If anyone noticed a burning smell during the cycle but there is no smell or smoke now, they should take the laundry out, then unplug the dryer. If the smell or any smoke comes back, they must leave and call {EMERGENCY}.'
APLUG_FR="Si quelqu'un a remarqué une odeur de brûlé pendant le programme, mais qu'il n'y a plus ni odeur ni fumée, cette personne doit sortir le linge, puis débrancher la sécheuse. Si l'odeur ou de la fumée revient, elle doit sortir et appeler le {EMERGENCY}."
STAY_KO='E47 이 보이지 않게 되어도 점검을 받을 때까지 쓰지 마세요.'
STAY_EN='Even if E47 no longer appears, do not use the dryer until it has been checked.'
STAY_FR="Même si E47 ne s'affiche plus, n'utilisez pas la sécheuse avant la vérification."
E47=dict(
 부르는곳='펌웨어 (41판부터, 끝난 뒤 알림)·자가점검',
 원인='드럼 회전 신호가 절반 안팎 (지령의 44~53 %, 41판) 으로 읽힘: 드럼 자석 하나가 떨어졌거나, 드물게 벨트가 절반쯤 미끄러짐. 기판은 둘을 못 가름. 멈추지 않고 운전을 끝까지 한 뒤 알림 (인증 227·228절). 지움: 신호가 정상인 채 합쳐 30분 이상 돌고 끝난 운전 한 번, 또는 기사 (횟수 기록은 남음. 인증 229절). 저절로 지워져도 앱은 "해결됨" 이나 "정상" 이라고 하지 않음 (법률 63절). 덜 마른 끝 (H05·H06·H07·H67) 이면 이 번호만 보이고 H07 은 H57 의 세 번 세기에만 넣음. 자가 점검에서는 모터와 벨트가 정상인데 홀 신호가 없을 때도 이 번호',
 화면_한국어='운전이 끝났습니다. 점검 전에는 쓰지 말고 서비스에 연락하세요',
 화면_영어='Cycle finished. Do not use until checked. Call service',
 안내_한국어=SMOKE_KO+' 없으면 빨래를 꺼내고, 덜 말랐으면 널어 말리세요. 드럼이 도는 것을 읽는 부품이나 드럼 벨트를 점검해야 합니다. 서비스에 연락하고, 점검을 받을 때까지 쓰지 마세요. '+PLUG_KO+' E47 이 남아 있는 동안에는 예약과 앱 시작이 되지 않습니다. '+STAY_KO,
 안내_영어=SMOKE_EN+' If not, take the laundry out. If it is damp, hang it to dry. The part that senses drum rotation or the drum belt needs to be checked. Call service, and do not use the dryer until it has been checked. '+PLUG_EN+' Delayed start and starting from the app are not available while E47 remains. '+STAY_EN,
 고객_조치='빨래를 꺼냄. 점검 때까지 쓰지 않고 서비스 연락',
 기사_조치='manual_text "기사 절차 드럼 회전과 벨트 (E22·E47)". 자석만 보고 끝내지 않고 벨트·스프링·풀리를 함께 봄. 감지를 우회하지 않음',
 운전='이어 돎 (끝난 뒤 알림. 남아 있는 동안 예약·원격 시작은 거절, 본체 시작은 됨. 인증 229절)',
 앱_한국어='운전이 끝났습니다. 드럼이 도는 것을 읽는 부품이나 드럼 벨트를 점검해야 합니다. 빨래를 꺼내고, 점검을 받을 때까지 건조기를 쓰지 마세요. '+STAY_KO+' 서비스에 연락하세요. 타는 냄새나 연기가 있으면 문을 열지 말고 밖으로 나가 {신고번호}에 신고해야 합니다. '+APLUG_KO+' 건조기 주소: {설치주소}.',
 앱_영어='The cycle has finished. The part that senses drum rotation or the drum belt needs to be checked. Take the laundry out, and do not use the dryer until it has been checked. '+STAY_EN+' Call service. If anyone at home smells burning or sees smoke, they must keep the door closed, leave and call {EMERGENCY}. '+APLUG_EN+' Dryer address: {ADDRESS}.')
E22=dict(
 원인='드럼 벨트가 끊어졌거나 미끄러짐. 모터 축은 도는데 3초 동안 드럼 신호가 없거나, 41판부터 20초 평균 회전이 지령의 85 % 아래로 같은 방향에서 두 번 이어짐 (44~53 % 는 E47, 인증 227·228절. 85 % 는 시제품에서 확정). 드럼이 서고 송풍으로 식힘',
 안내_한국어=SMOKE_KO+' 없으면 빨래를 바로 꺼내 펼쳐 식히세요. 드럼 벨트를 점검해야 합니다. 점검을 받을 때까지 다시 켜지 말고 서비스에 연락하세요. '+PLUG_KO,
 안내_영어=SMOKE_EN+' If not, take the laundry out now and spread it to cool. The drum belt needs to be checked. Call service, and do not start the dryer again until it has been checked. '+PLUG_EN,
 앱_한국어='건조기가 운전 중에 멈췄습니다. 집에 있는 사람이나 이웃에게 확인을 부탁하세요. 타는 냄새나 연기가 있으면 문을 열지 말고 밖으로 나가 {신고번호}에 신고해야 합니다. 없으면 빨래를 꺼내 펼쳐 식히세요. '+APLUG_KO+' 점검을 받을 때까지 쓰지 말고 서비스에 연락하세요. 건조기 주소: {설치주소}. 앱으로는 다시 시작할 수 없습니다.',
 앱_영어='The dryer stopped during a cycle. Ask someone at home or a neighbor to check. If they smell burning or see smoke, they must keep the door closed, leave and call {EMERGENCY}. If not, take the laundry out and spread it to cool. '+APLUG_EN+' Do not use the dryer until it has been checked. Call service. Dryer address: {ADDRESS}. You cannot restart from the app.',
 고객_조치='사용을 멈추고 서비스 연락. 다시 켜지 않음',
 기사_조치=('먼저 드럼 자석 2개가 다 붙어 있는지 확인','먼저 "기사 절차 드럼 회전과 벨트 (E22·E47)" 차례를 따름: 벨트가 안 끊어졌어도 미끄러졌을 수 있으니 벨트·스프링·풀리를 함께 봄. 드럼 자석 2개가 다 붙어 있는지 확인'))
FR={E47['화면_영어']:'Programme terminé. N\'utilisez pas avant vérification. Appelez le service',
 E47['안내_영어']:SMOKE_FR+" Sinon, sortez le linge. S'il est humide, étendez-le pour le faire sécher. La pièce qui détecte la rotation du tambour ou la courroie du tambour doit être vérifiée. Appelez le service et n'utilisez pas la sécheuse avant la vérification. "+PLUG_FR+" Le départ différé et le démarrage à partir de l'application ne sont pas possibles tant que E47 reste actif. "+STAY_FR,
 E22['안내_영어']:SMOKE_FR+" Sinon, sortez le linge maintenant et étalez-le pour le laisser refroidir. La courroie du tambour doit être vérifiée. Appelez le service et ne redémarrez pas la sécheuse avant la vérification. "+PLUG_FR}
EV=['E47 이 남은 채 예약·원격 시작을 거절함 (41판 다음 초안부터, 인증 229절)','E47 (드럼 점검 필요) 이 남아 있어 예약하거나 앱에서 시작할 수 없습니다. 점검을 받을 때까지 건조기를 쓰지 말고 서비스에 연락하세요.','Delayed start and starting from the app are not available while E47 (drum needs a check) remains. Do not use the dryer until it has been checked. Call service.']
AFR={E47['앱_영어']:"Le programme est terminé. La pièce qui détecte la rotation du tambour ou la courroie du tambour doit être vérifiée. Sortez le linge et n'utilisez pas la sécheuse avant la vérification. "+STAY_FR+" Appelez le service. Si une personne à la maison sent une odeur de brûlé ou voit de la fumée, elle doit laisser la porte fermée, sortir et appeler le {EMERGENCY}. "+APLUG_FR+" Adresse de la sécheuse : {ADDRESS}.",
 E22['앱_영어']:"La sécheuse s'est arrêtée pendant un programme. Demandez à une personne à la maison ou à un voisin de vérifier. Si cette personne sent une odeur de brûlé ou voit de la fumée, elle doit laisser la porte fermée, sortir et appeler le {EMERGENCY}. Sinon, il faut sortir le linge et l'étaler pour le laisser refroidir. "+APLUG_FR+" N'utilisez pas la sécheuse avant la vérification. Appelez le service. Adresse de la sécheuse : {ADDRESS}. Vous ne pouvez pas la redémarrer à partir de l'application."}
AFR[EV[2]]="Le départ différé et le démarrage à partir de l'application ne sont pas possibles tant que E47 (tambour à vérifier) reste actif. N'utilisez pas la sécheuse avant la vérification. Appelez le service."
DISP=['E47','없음','끝난 뒤 한 번','지워질 때까지 꺼져 있던 화면이 켜질 때마다 (전원 버튼, 문 열기) 5초 보이고, 조작하면 바로 사라짐 (인증 229절). 운전 중에는 안 보임. 다 마르면 끝나고 5초 뒤부터 0:00 과 3초씩 번갈아, 문 열기·시작 버튼·15분에 사라짐. 덜 마르면 까닭 (H05·H06·H07·H67) 과 상관없이 E47 만 이어서 보이고 0:00, 온도계, 필터 그림, 원래 번호는 안 보임. 문 열기·시작·전원 꺼짐에 사라지고 원래 번호도 다시 안 나옴 (초안 14, 인증 230절). 깜박임 없음. 끝난 뒤 난 E31·E50 이 먼저. H57 이 있으면 H57 이 먼저, E27 보다는 먼저. 앱의 점검 안내는 기사가 메뉴 19 로 지울 때까지 남음. 본체에서 저절로 지워져도 앱에 "해결됨"·"정상" 을 띄우지 않음 (법률 63절). 식힘 송풍 중에도 앱에 47 이 가므로, "운전이 끝났습니다" 로 시작하는 앱 글과 알림은 상태가 "끝남" 이 된 뒤에만 보임. 드럼 때문에 가열이 꺼졌다거나 덜 말랐다고 적지 않음. 앱이 "방이 더웠음" 을 함께 보이면 기록으로만 적고 환기하고 다시 돌리라는 말을 붙이지 않음 (법률 66절)']
MAN=[['상담 문구 드럼 점검 (E47, E22)',
 '1. 먼저 묻기: "지금 타는 냄새나 연기가 있나요?" 있으면 문을 열지 말고 밖으로 나가 {신고번호}에 신고하게 하고, 플러그를 뽑으러 다가가게 하지 않음. 이어서: "화면에 다른 번호도 보이나요?" E31·E50·E53 이면 플러그 말을 하지 않고 그 번호의 안내를 먼저 함. 2. E47: "운전은 끝났으니 빨래는 꺼내셔도 됩니다. 덜 말랐으면 널어 말려 주세요. 드럼이 도는 것을 읽는 부품이나 드럼 벨트를 점검해야 합니다. 예약과 앱 시작은 막혀 있습니다. 건조기에서는 시작이 되지만 점검을 받을 때까지 쓰지 말아 주세요." "E47 이 보이지 않게 되어도 점검을 받을 때까지 쓰지 마세요." 번호가 왜 사라졌는지, 저절로 사라지는지 물으면 숨기지 않음: "정상 신호가 한동안 이어지면 번호가 사라질 수 있지만, 고쳐졌다는 뜻은 아닙니다. 점검을 받을 때까지 쓰지 마세요." 번호가 사라졌다는 까닭으로 방문을 취소하거나 보증을 거절하지 않음. 3. E22: "드럼이 멈췄습니다. 빨래를 바로 꺼내 펼쳐 식혀 주세요. 점검을 받을 때까지 다시 켜지 말아 주세요." 4. 묻기: "건조 중에 타는 냄새가 난 적이 있나요?" 있었고 지금은 냄새도 연기도 없고 E31·E50·E53 도 없으면: "빨래를 꺼낸 뒤 플러그를 뽑아 두세요. 냄새나 연기가 없어도 불이 없다는 뜻은 아닙니다. 다시 나면 바로 나가서 신고하세요." 방문을 앞당김. 5. 방문을 그 자리에서 잡음: "언제가 좋으세요?" 그 전에 돈을 말함. 보증이나 법정 보장 안: "점검과 방문은 무료입니다." 보증 뒤: "방문 전에 비용을 먼저 알려 드리겠습니다." 하고 금액을 말한 뒤 잡음 (호주·퀘벡·EU 는 보증서 기간이 끝났어도 법정 보장을 먼저 봄). 고객이 계속 썼다는 까닭만으로 보증을 거절하지 않음. 6. 냄새·연기·그을음이 하나라도 있었으면 보통 고장이 아니라 안전 사건으로 따로 적고 그날 인증·법률에 넘김. 냄새가 없어도 두 번호의 건수를 적음. 고객이 까닭을 물으면: "전화로는 알 수 없습니다. 기사가 부품과 벨트를 함께 보겠습니다."',
 'First, do you smell burning or see smoke now? If yes, keep the door closed, leave and call {EMERGENCY}. Do not go back to unplug the dryer. Do you see any other code on the display? (E31, E50 or E53: follow the script for that code first and do not mention the plug.) (E47) The cycle has finished, so you can take the laundry out. If it is damp, hang it to dry. The part that senses drum rotation or the drum belt needs to be checked. Delayed start and the app are blocked. The dryer itself will still start, but please do not use it until it has been checked. Even if E47 no longer appears, do not use the dryer until it has been checked. (If asked whether the code can clear: If the signal stays normal for a while, the code may disappear, but that does not mean that the problem is fixed. Do not use the dryer until it has been checked.) (E22) The drum has stopped. Take the laundry out now and spread it to cool. Please do not start the dryer again until it has been checked. (Both) Did you notice a burning smell during the cycle? If you did, and there is no smell or smoke now, take the laundry out, then unplug the dryer. No smell or smoke does not mean that there is no fire. If it comes back, leave and call {EMERGENCY}. (Under warranty or legal guarantee) The visit and the check are free. (Out of warranty) We will tell you the cost before we book the visit. Let us book the visit now. When would suit you? (If asked for the cause: We cannot tell over the phone. The technician will check the sensing parts and the belt together.)',
 '디자인 01-01. 41판부터. 인증 227~229절, 법률 62·63절. "계속 쓸 수 있습니다", "안전합니다", "자석이 떨어진 것뿐입니다" 라고 말하지 않음 (기판은 자석과 벨트를 못 가름). 점검 전 쓰지 않는 글은 벨트 45~46 % 미끄럼 다섯 운전 시험 (인증 228-2) 이 합격해도 저절로 빼지 않고 그때 다시 판정. 지워지는 조건의 숫자 (30분 운전) 는 고객 글에 적지 않되, 물으면 위의 문장으로 답함 (법률 63절)'],
 ['기사 절차 드럼 회전과 벨트 (E22·E47)',
 '번호가 어느 쪽이든 벨트와 회전 감지를 모두 봄. E47 은 자석 하나가 떨어진 것과 벨트가 절반쯤 미끄러진 것을 가르지 못하고, E22 는 끊어진 것과 미끄러진 것을 모두 뜻함. 1. 고객에게 타는 냄새가 난 적이 있는지 묻고 적음. 냄새·연기·그을음이 있었으면 안전 사건으로 따로 적고 사진과 함께 그날 본사 (인증·법률) 에 넘김. E31·E50·E53 이 있으면 그 절차가 먼저. 검지기가 0 인지 봄. 2. 플러그를 뽑고 1분 뒤 잔류 전압 60 V 미만을 잰 뒤 엶. 3. 드럼 자석 2개와 홀더, 홀 센서, 커넥터를 봄. 떨어진 자석은 드럼과 바닥에서 찾아 치움. 4. 자석이 떨어져 있어도 거기서 끝내지 않고 벨트, 모터 판 스프링, 모터 풀리를 함께 봄: 벨트의 끊김·갈라짐·반들거림·그을음, 풀리의 눌은 자국·보풀·기름, 스프링이 제자리에 걸렸는지, 모터 판이 걸림 없이 움직이는지. 둘레에 눌은 보풀이 있으면 사진을 남기고 치움. 5. 벨트가 상했으면 codes.csv E22 기사 조치대로 같은 품번의 대전 방지 벨트로만 바꾸고 접지 저항을 잼. 바꾼 뒤 모세관과 덮개도 봄 ("벨트나 모터 판을 바꾼 뒤 모세관" 절차). 6. 빈 드럼으로 돌려 회전이 46 rpm ±3 % (44.6~47.4) 인지 서비스 메뉴 3 "드럼 시험" 을 돌리며 r51 에서 읽음 (화면 "446"~"474", 소수점 없음. 23 안팎 ("230") 이면 자석 하나가 빠졌거나 벨트가 미끄러짐. "---" 는 모름이라 합격이 아님). 7. 벨트를 바꾼 뒤에는 번호가 어느 쪽이었든 둘 다 지움: E47 은 서비스 메뉴 19 로, E22 는 새로 시작하면 사라짐. 껐다 켜서 안 보이는지 봄 (E47 을 안 지우면 예약·원격 시작이 계속 거절됨, 인증 230절). 지우기 전에 r52 (E47 기록) 를 적음. H57 기록도 있으면 냉매 점검까지 함. 진짜 까닭 (자석인지 벨트인지) 을 적어 보냄. 감지를 우회하거나 자석 하나로 두지 않음.',
 '','기사용. 디자인 01-01, 서비스 확인 전. 법률 62·63절. 지우는 조건 (정상 신호로 합쳐 30분 이상 돌고 끝난 운전 한 번) 과 7번의 지우는 방법, 메뉴 19 의 번호 뜻은 독립 수리업자용 수리 정보에도 넣음 (EU 2023/2533). 회전 값은 인증 227-3, 벨트 규격은 codes.csv E22. 41판부터']]
def rd(p): return list(csv.reader(open(p,encoding='utf-8-sig',newline='')))
BELT='기사 절차 벨트나 모터 판을 바꾼 뒤 모세관'
def belt(T):
    """아이들러는 지금 설계에 없음 (모터 흔들 판 + 고정 풀리)"""
    for r in T:
        if r[0]=='기사 절차 벨트나 아이들러를 바꾼 뒤 모세관':
            a='아이들러를 뗐으면 축의 E링은 묶음에 든 새것으로 끼우고, 뺀 것은 다시 쓰지 않음.'; assert a in r[1]
            r[0]=BELT; r[1]=r[1].replace(a,'고정 풀리 받침을 내렸으면 나사 둘은 고정제가 묻은 새것으로 3.0 N·m 로 조이고, 둘 다 잠겼는지 보고 사진을 남김. 하나라도 빠졌으면 모터 판의 핀을 빼거나 전원을 켜지 않음.'); r[3]+='. 01-01: 아이들러가 없는 지금 벨트 구조로 고침 (법률 62절, 나사 값은 생산기술 벨트 README; 서비스 확인 전)'
        assert '아이들러' not in ''.join(r[:3]),r[0]
    return T
def put(d):
    log={}
    R=rd(d+'/codes.csv'); h=R[0]
    for r in R[1:]:
        for n,E in(('22',E22),('47',E47)):
            if r[0]!=n: continue
            for k,v in E.items():
                i=h.index(k)
                if isinstance(v,tuple): assert v[0] in r[i] or v[1] in r[i],k; v=r[i] if v[1] in r[i] else r[i].replace(*v)
                r[i]=v
            log.setdefault('codes.csv',[h]).append(r)
    W={'codes.csv':R}
    for f,add in(('fr_ca.csv',FR),('app_fr_ca.csv',AFR)):
        T=rd(f'{d}/{f}'); have={r[0] for r in T}; new=[[a,b] for a,b in add.items() if a not in have]; W[f]=T+new; log[f]=[T[0]]+[[a,b] for a,b in add.items()]
    T=rd(d+'/app_events.csv'); W['app_events.csv']=[r for r in T if r[0]!=EV[0]]+[EV]; log['app_events.csv']=[T[0],EV]
    T=rd(d+'/display.csv'); i=next(i for i,r in enumerate(T) if r[0]=='E27'); T=[r for r in T if r[0]!='E47']; T.insert(i+1,DISP); W['display.csv']=T; log['display.csv']=[T[0],DISP]
    T=rd(d+'/manual_text.csv'); T=belt(T); k={r[0]:r for r in MAN}; W['manual_text.csv']=[k.get(r[0],r) for r in T]+[r for r in MAN if r[0] not in {x[0] for x in T}]; log['manual_text.csv']=[T[0]]+[r for r in T if r[0]==BELT]+MAN
    for f,T in W.items():
        raw=open(f'{d}/{f}','rb').read(); enc='utf-8-sig' if raw[:3]==b'\xef\xbb\xbf' else 'utf-8'; nl='\r\n' if b'\r\n' in raw else '\n'
        with open(f'{d}/{f}','w',encoding=enc,newline='') as o: csv.writer(o,lineterminator=nl).writerows(T)
    return log
if __name__=='__main__':
    t=tempfile.mkdtemp(); d=t+'/codes'; shutil.copytree(S,d); log=put(d)
    r=subprocess.run([sys.executable,'gen_codes.py'],cwd=d,capture_output=True,text=True); print('검사',r.returncode,(r.stdout+r.stderr)[-800:])
    for f in log: print(f, subprocess.run(['diff',f'{S}/{f}',f'{d}/{f}'],capture_output=True,text=True).stdout.count('\n>'))
    if r.returncode: sys.exit(1)
    os.makedirs(H+'/rows',exist_ok=True)
    for f,T in log.items():
        with open(f'{H}/rows/{f}','w',encoding='utf-8',newline='') as o: csv.writer(o,lineterminator='\n').writerows(T)
    if '--apply' in sys.argv:
        put(S); print('원본에 넣음'); subprocess.run([sys.executable,'gen_codes.py'],cwd=S,check=True)
    o=open(H+'/README_head.txt',encoding='utf-8').read(); F={**FR,**AFR}
    for n,E in (('E47',E47),('E22',E22)):
        o+=f'## {n}\n'
        for k in ('화면_한국어','화면_영어','안내_한국어','안내_영어','앱_한국어','앱_영어'):
            if k in E: o+=f'- **{k.replace("화면","한 줄").replace("_"," ")}:** {E[k]}\n'+(f'- **프랑스어 초안:** {F[E[k]]}\n' if E[k] in F else '')
        if n=='E47': o+=f'- **앱, 예약·원격을 거절할 때:** {EV[1]} / {EV[2]}\n- **프랑스어 초안:** {AFR[EV[2]]}\n'
    for r in MAN: o+=f'## {r[0]} (manual_text.csv)\n{r[1]}\n\n{r[2]}\n\n비고: {r[3]}\n'
    open(H+'/README.md','w',encoding='utf-8').write(o)
