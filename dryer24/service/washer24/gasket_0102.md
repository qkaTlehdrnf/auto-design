# 24인치 세탁기 문 고무: 수리성 판정 (2027-01-02, CAD 와 손 어림, 실물 없음)
대상: washer 의 새 문 고무 (조임 테 둘), washer/mfg/door_gasket_0102.md. 도구 check_gasket.py, gasket_time.py.
**판정: 앞판을 붙인 채 바꾸는 길을 정식 길로 함. 조건부 (아래 시험). 앞판을 떼는 길은 예비.**

## 잰 것
- 뒤 조임 테 (바깥 r180.55) 는 앞판 구멍 (r184.2) 안에 있음. 굵기 5 의 곧은 막대를 15도마다 넣으면 한 바퀴 모두 걸림 없이 닿음 (고무는 드럼 안으로 접어 넣은 것으로 봄).
- 스프링은 수조를 안 들어도 중심이 구멍 안쪽이라 반 넘게 보임. 바깥 1.3 만 가림. 굵기 5 집게는 **3 만 들면** 들어감. 10 을 들 까닭이 없음.
- 10 을 들려면 스프링만 약 160 N (8,000 N/m 둘) 이고 댐퍼 마찰이 더해져 한 손으로 못 버팀. 3 이면 약 50 N.
- 앞판을 떼도 테와 앞추 사이 틈 (약 5.1) 은 그대로임. 깊이만 약 67 에서 44 로 줄어듦. 그래서 앞판 떼기는 큰 도움이 안 되고, 어려운 곳은 앞추 밑에 테를 밀어 넣는 것임.

## 설계에 권하는 것 (급한 차례)
1. **앞추 안쪽 앞 모서리를 비스듬히 깎음** (r186 → 앞에서 r192, y30~60). 테와 막대가 저절로 안내됨. 두 추 합 약 0.2 kg 줄어듦 (탈수 떨림은 설계가 다시 봄). 접힘과 앞추의 좁은 틈 (1.3, y56) 도 조금 넓어짐.
2. **스프링 양 끝을 앞으로 보는 고리로.** 가는 갈고리 하나로 걸 수 있어 수조를 안 들어도 됨.
3. 고무 바깥에 "아래" 표시와 수조 표시. 두 테는 지름이 달라 바꿔 끼울 일은 적으나 묶음 봉투에 앞·뒤를 적음.
4. 생산기술의 무는 줄 (눌림), 뒤 턱 1.5, 앞 홈 끝 줄이기에 찬성. 뒤 턱 1.5 는 수리 때 테가 덜 벗겨짐.

## 시간 (분, 샘 확인 10분 포함, 진단 빼고. 계산값)
| 길 | 시간 |
|---|---|
| 앞판 둔 채, 뒤 테 5분 | **29** |
| 앞판 둔 채, 뒤 테 20분 (생산기술 한도) | 44 |
| 앞판을 뗌 | 38 |
| 앞판을 뗌 (내려서 빼는 앞판으로 바꾼 뒤) | 31 |
- **앞판을 둔 채 뒤 테에 13분 넘게 걸리면 앞판을 떼는 쪽이 빠름.** 그래서 한도는 20분이 아니라 13분을 권함. 내려서 빼는 앞판 (review_0101b.md 2번) 이 되면 한도는 약 6분.
- 앞의 표 (고무 5.5분) 는 뒤 테와 샘 확인이 없던 꼴의 값이라 거둠.
- 보증비: 문 묶음 고장의 절반이 고무라고 보면 대당 +0.1~0.4 $ (한도면 0.6 까지). 손익을 바꿀 크기 아님. 몫은 가정.
- 견줄 것: 공개된 수리 안내는 앞판을 떼고 60분 안 ([Sears](https://www.searspartsdirect.com/diy/repair-guide/how-to-replace-the-door-boot-on-a-front-load-washer)), 30분~1시간 ([iFixit](https://www.ifixit.com/Guide/How+to+Install+a+Front+Load+Washer+Door+Boot+Seal+Using+a+Homemade+Tool/207572)).

## 꼭 지킬 것: 소비자 부품
EU·영국은 문 고무를 **수리 기사뿐 아니라 일반 사용자에게도** 10년 팔아야 하고, 흔한 공구로 망가뜨리지 않고 바꿀 수 있어야 함 (2019/2023 부속서 II 8절, https://legislation.gov.uk/eur/2019/2023/2019-12-05/data.html). 그래서
- 전용 벌림 집게가 꼭 있어야 하는 꼴은 안 됨. 갈고리와 납작한 플라스틱 막대로 되어야 함.
- 문·경첩·문 잠금·세제함도 같은 의무: consumer_parts_plan.md.
- 묶음: 고무 1, 조임 테 2 (새것), 플라스틱 막대 1, 그림 안내. 헌 테는 다시 쓰지 않음.

## 시험 (실물 모형)
1. 기사 셋이 안내만 보고 앞판을 둔 채 바꿈. 뒤 테 13분 안, 수조를 들어도 3~5, 앞판 입술과 수조 목에 흠 0.
2. **첫 EU·영국 판매 전에:** 일반 사용자 꼴 (갈고리와 막대만) 로 10명. 8명이 마치고 샘 0 이 아니면 안내와 꼴을 고침. 더하여 묶음의 막대 없이 집에 있는 공구로 3명 (인증 21절).
2-1. 뒤 조임 테를 덜 끼운 채와 안 끼운 채 물을 가득 받음: 물이 기판과 문 잠금에 안 감 (인증 21절 3).
3. 바꾼 뒤 구멍 아래 끝보다 높은 물로 5분, 배수·탈수 한 번, 바닥 물 0.
4. 문 잠금, 히터, 앞 댐퍼를 고칠 때도 앞 홈을 벗기므로 같은 3번을 함 (그 일들의 시간에 물 확인 5~10분이 더 듦).

## 기사 절차 초안 {실물 모형 합격 뒤}
1. 플러그를 뽑고 물을 잠금. 아래 덮개의 작은 호스로 남은 물을 뺌. 문은 떼지 않고 끝까지 엶. 드럼에 천을 깔아 부품이 안으로 안 떨어지게 함.
2. 앞 조임 테를 아래 스프링에서 갈고리로 걸어 벗기고, 고무 앞 홈을 한 바퀴 벗겨 고무를 드럼 안으로 접어 넣음.
3. 수조 쪽 조임 테를 스프링 옆에서 갈고리로 앞으로 당겨 벗김. 고무를 빼고 수조 목의 때를 젖은 천으로 닦음. 날카로운 것으로 긁지 않음.
4. 새 고무의 "아래" 표시를 수조 표시에 맞추고 뒤 홈을 끝까지 끼움. 미끄럽게 할 때는 비눗물만. 기름과 실리콘 금지.
5. 새 테의 스프링을 아래에 먼저 앉히고 양옆에서 위로 막대로 밀어 넣음. 안 보이면 수조 앞을 3~5 만 듦. 앞판 입술을 지렛대 받침으로 쓰지 않음.
6. 거울과 손전등으로 한 바퀴 봄: 테가 골 안에 있고 고무가 접히지 않음. 사진을 남김.
7. 앞 홈을 앞판 입술에 씌우고 앞 테를 끼움. 손으로 한 바퀴 훑음.
8. 구멍 아래 끝보다 높게 물을 받아 5분, 배수와 탈수 한 번. 바닥과 아래 덮개 안이 마른 것을 봄.

## 고객 글 초안 (법률 4-2절 글 그대로, 24·27인치 공통, 인증 21-1절 됨. 경고 문단은 설명서 안전 쪽 앞부분에도 같은 글로)
설명서 (경고 글자 WARNING, 캐나다는 WARNING / AVERTISSEMENT 와 불어 함께)
- KO: **"경고: 아이나 반려동물이 드럼에 들어가 갇히면 숨이 막혀 죽을 수 있습니다. 아이나 반려동물이 있으면 쓰지 않을 때 문을 닫아 두세요. 문을 닫거나 세탁을 시작하기 전에 드럼 안을 확인하세요."**
  "빨래를 꺼낸 뒤 문 고무 아래쪽 접힌 곳을 손으로 벌려 안을 살펴보세요. 동전이나 머리핀이 있으면 조심해서 빼내고, 물과 보풀을 마른 천으로 닦으세요. 이곳에는 물이 조금 남으며, 닦지 않으면 냄새나 곰팡이가 생길 수 있습니다. 고무를 세게 당기거나 날카로운 것으로 긁지 마세요. 닦은 뒤 문을 조금 열어 말리세요. 아이나 반려동물이 있으면 곁에 있는 동안만 열어 두고, 자리를 뜰 때는 문을 닫으세요."
- EN: **"WARNING: A child or pet can climb into the drum, become trapped and suffocate. If you have children or pets, keep the door closed when the washer is not in use. Look inside the drum before you close the door or start a cycle."**
  "After you take the laundry out, open the fold at the bottom of the door seal by hand and look inside. Carefully remove any coins or hairpins, then wipe out the water and lint with a dry cloth. A little water stays there, and odor or mold may develop if you do not wipe it. Do not pull hard on the seal or scrape it with anything sharp. Then leave the door slightly open to dry. If you have children or pets, leave it open only while you are there, and close it before you walk away."
상담
- KO: "문 고무 아래쪽 접힌 곳에는 세탁 뒤에 물이 조금 (많으면 {15 mL, 큰 숟가락 하나쯤}) 남습니다. 마른 천으로 닦아 주세요. 바닥이 젖었거나, 세탁이 끝났는데 드럼 안에 물이 보이거나, 닦은 뒤 돌리지 않았는데 다시 고이면 사용을 멈추고 수도꼭지를 잠근 뒤 연락해 주세요. 손이나 바닥이 젖어 있으면 플러그를 만지지 마시고, 잠긴 문을 억지로 열지 마세요."
- EN: "After a wash, a little water (up to about {15 mL, 1 tablespoon}) stays in the fold at the bottom of the door seal. Please wipe it out with a dry cloth. If the floor is wet, if you can see water in the drum after the cycle ends, or if water comes back without running a cycle, stop using the washer, turn off the water taps and contact us. Do not touch the plug if your hands or the floor are wet, and do not force a locked door open."
영국·호주판은 odour, mould.
- 고객이 안 닦았다는 까닭만으로 고무 보증 수리를 거절하지 않음.
- { } 의 mL 는 시제품에서 잰 뒤 정함 (계산 6.5~7 mL). 호주 큰술은 20 mL 이므로 숟가락만 적지 않고 mL 를 늘 함께 적음.

## 누리집에 공개할 바꾸는 안내 (영국 S.I. 2021/745, 첫 제품을 팔 때부터)
기사 절차와 따로, 일반 사용자용 글과 그림을 만듦. 실물 모형에서 차례가 굳은 뒤 씀. **일반 사용자 10명 시험은 첫 EU·영국 판매 전에 끝내야 함.** 그때 법률·인증 확인.
