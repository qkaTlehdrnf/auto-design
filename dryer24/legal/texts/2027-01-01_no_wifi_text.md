# 와이파이 빼기: 남는 것, 없어지는 것, 고칠 글 (법률, 2027-01-01)
바탕: 사용자 결정 카드 "와이파이 빼기" (2027-01-01 16:00 UTC, 코디네이터가 전함). 판정 까닭은 legal/reviews/2026-12-31_leak_transport_contractor.md 72절. 공개 자료로 본 것이며 변호사 의견이 아님. 설계 연습이라 밖으로 내보내지 않음.

## 1. 마케팅이 물은 글
| 글 | 판정 | 쓸 글 |
|---|---|---|
| eu_data_notice.md 짧은 글 | 한 문장 고침. "제품 안에만 저장" 은 고객 청으로 서비스가 파일을 만들면 틀림 | KO "이 건조기는 인터넷에 연결되지 않습니다. 운전 결과와 점검 기록은 제품 안에 저장되며, 제품이 스스로 밖으로 보내지 않습니다. 본체의 내 제품 메뉴에서 값을 읽을 수 있고, 서비스에 요청하면 그 값을 파일로 무료로 만들어 드리며 원하는 수리업자에게도 보낼 수 있습니다." / EN "This dryer does not connect to the internet. Cycle results and service records are stored in the dryer, and the dryer does not send them anywhere on its own. You can read the values in the My Dryer menu on the control panel. On request, our service team will put those values into a file free of charge, and can also send it to a repairer you choose." |
| EU 보안 지원 끝 날짜 | 고침. "그대로 됩니다" 는 그 뒤의 고장까지 약속하는 말로 읽힘 | KO "이 제품 프로그램의 보안 지원 끝: {달, 해}. 이 날까지 보안 고침은 무료이며 서비스 기사가 넣습니다. 이 날이 지났다는 까닭으로 건조 기능이 꺼지지는 않습니다." / EN "Security support for this product's software ends: {MONTH YEAR}. Until then, security fixes are free and are installed by a service technician. The dryer will not stop working because this date has passed." |
| 사양표 "Wi-Fi·앱: 없음" | KO 그대로 씀. EN 은 말만 다듬음 | EN "Wi-Fi / app: None. All programs and delayed start are set on the control panel." |
| eu_data_notice.md (c) "파일은 서비스가 1년 보관" | 빼기 권고. 89행은 이메일을 이 일에만 쓰고 지운다고 함 | "보낸 뒤 파일과 이메일 주소를 지움. 준 날짜와 항목만 남김" |

짧은 글은 EU·영국 판만의 글. "메뉴에서 값을 읽을 수 있다" 는 저장 값이 모두 메뉴에 들어간 판 (41판) 을 확인한 뒤 게시.

## 2. 서비스가 고칠 행 (service/codes/manual_text.csv)
| 행 | 고칠 것 |
|---|---|
| 99 | (가) "건조기에 저장된 값은 메뉴에서 읽을 수 있습니다" 는 EU·영국 판만. 다른 시장은 메뉴에 상담용 값만 있으므로 KO "상담과 점검에 쓰는 값은 내 제품 메뉴에서 읽을 수 있습니다" / EN "You can read the values used for support and service in the My Dryer menu" (나) "제품을 등록한 분께는 이메일로도 알립니다" 는 안전에 관한 고침일 때만: KO "안전에 관한 업데이트는 제품을 등록한 분께 직접도 알립니다" / EN "If an update concerns safety, we also contact customers who have registered the dryer" |
| 100 5번 | 같은 까닭. 안전과 상관없는 보안 고침은 안내 주소에만 올리고 등록 연락처로 보내지 않음. EU·영국은 명단을 가진 유통사가 보냄 |
| 89 | 제목의 "앱 없는 고객" 은 "고객" 으로 |
| 90, 98, 123 | 쓰지 않음 (이미 표시됨). 맞음 |
| 88, 133 | 그대로 됨 |
| 131 E47 | 바뀐 답을 씀: "번호는 켤 때 5초만 보입니다. 보이지 않아도 고쳐졌다는 뜻은 아닙니다. 점검을 받을 때까지 쓰지 마세요." 영어도 됨. 저절로 지워지지 않게 고친 펌웨어가 나온 판부터 |

까닭 (등록 연락처): 등록할 때 "리콜과 안전 알림에만 씁니다" 라고 약속함 (27-1). 보통 업데이트 알림에 쓰면 그 약속이 깨지고, EU 는 그 약속이 의무임.

## 3. 없어지는 것
앱 가입 때의 아홉 가지 안내 (EU 데이터법 3조 3항), 상담 묶음 보내기 동의와 글, 서버·계정·접속 기록의 개인정보 글, 나라별 앱 동의 (퀘벡 목적별, 한국 네 가지 알림), 원격 끄기와 12개월·3개월·30일 전 알림, 통신 기판 무료 교체 약속, 직접 연결 10분·WPA3 글, 영국·호주의 보안 지원 날짜와 적합 선언서, 앱의 E31·E47 알림 글.

## 4. 남는 것
1. EU 데이터법: 사기 전 네 가지 안내, 무료로 값 주기, 고른 수리업자에게 주기. 유통사 계약 조항도 그대로.
2. EU 사이버복원력법: 시리얼 단자 때문에 대상으로 봄. 신고는 첫 판매부터 (72절).
3. 연락처 등록, 번호 조회, 리콜 알림: 모두 남고 더 중요해짐. 이것과 유통사 판매 기록 말고는 고객에게 닿을 길이 없음.
4. 연락처와 상담 기록의 개인정보 글 (27, 31절). 프랑스어는 원어민 검수 전 게시 금지.
5. 라벨 QR 조회 (51절).
6. 기사가 단자로 읽은 값: 고객에게 말하고 수리에만 씀.

## 5. EU 등록 글에 더할 칸 (73-2절, EU 만, 미리 표시하지 않음)
- 공통 글의 "이 제품의 리콜과 안전 알림에만 씁니다" 바로 뒤: KO "아래 칸에 표시하시면 그 칸에 적힌 보안 알림에도 씁니다." / EN "If you tick the box below, we will also use them for the security notices described there."
- 칸: KO "[ ] 법에 따라 알려야 하는 이 제품의 보안 문제도 이 연락처로 받겠습니다 (선택). 리콜과 안전 알림은 이 칸과 상관없이 보내 드립니다." / EN "[ ] Also use this contact to tell me about security problems with this product that the law requires you to report to users (optional). You will receive recall and safety notices whether or not you tick this box."
- 다른 다섯 시장은 글을 바꾸지 않음.

## 6. 읽기 메뉴에서 안 보이는 값 (검토서 77-2). 서비스 자료와 EU·영국 판매 전 글에 한 줄
- KO: "이 제품에는 메뉴에 보이지 않는 값 네 가지가 있습니다. 공장에서 넣은 보정값, 두 기판이 짝인지 보는 표식, 보안 열쇠, 그리고 다른 제품에서 옮겨 온 기판이면 앞 제품의 번호입니다. 제품을 쓰면서 생긴 자료가 아니거나, 보안이나 다른 사람을 지키려고 보이지 않습니다. 값이 0인 칸은 건너뜁니다."
- EN: "Four stored values are not shown in the menu: the factory calibration, the mark that matches the two boards, the security keys and, if a board came from another dryer, that dryer's serial number. They are not created by your use of the dryer, or they are hidden to protect security or other people. Items with a value of zero are skipped."
- (18:19 UTC 고침) 보정값을 옮긴다는 문장은 **지금 참이 아니라 뺌** (전장: 함수와 시험만 있고 제품 코드에서 부르지 않음, 조작 기판 프로그램 없음). 두 기판의 프로그램이 모두 되고 시험에 합격한 뒤에만 "값이 0인 칸은" 앞에 아래를 넣음:
  - KO: "두 기판 가운데 하나만 새것으로 바꾸면 제품이 남은 기판에서 공장 보정값을 스스로 옮겨 옵니다. 중고 기판을 쓰면 서비스 메뉴에서 쓸 값을 고릅니다. 둘을 함께 바꾸거나 송풍기를 바꾸면 서비스 메뉴에서 풍량 기준을 다시 잽니다. 어느 수리업자든 할 수 있습니다."
  - EN: "If only one of the two boards is replaced with a new one, the dryer copies the factory calibration from the remaining board by itself. If a used board is fitted, the repairer chooses in the service menu which values to use. If both boards or the blower are replaced, the repairer measures the airflow baseline again in the service menu. Any repairer can do this."

## 7. 읽기 값의 뜻 표와 91행 (검토서 78절)
| 번호 | 뜻 KO / EN | 읽는 법 KO / EN |
|---|---|---|
| L01 | 지금 남은 E31 이 나온 때 / When the active E31 appeared | 2 기사 점검, 3 켜기 전, 4 운전 중. 냉매 점검에 합격하면 지워집니다 / 2 technician check, 3 before start, 4 during a cycle. Cleared after the refrigerant check is passed |
| L02, L03, L04 | 지금 뜻 그대로 / as now | 횟수. 냉매 압력이 낮았다는 기록이며 누설일 수 있습니다. 0 은 누설이 없었다는 뜻이 아닙니다 / Count. Records low refrigerant pressure, which can mean a leak. 0 does not mean that there was no leak |
| L05 | 저압 스위치가 열린 기록이 있거나, 기록을 읽지 못함 / The low-pressure switch has been recorded open, or the record could not be read | 1 = 그렇다. 누설일 수 있으므로 기사 점검이 필요합니다. 점검에 합격하면 지워집니다. 0 은 누설이 없었다는 뜻이 아닙니다 / 1 = yes. This can mean a leak, so a technician must check the dryer. Cleared after the check is passed. 0 does not mean that there was no leak |
| L06 | 지금 뜻 그대로 | 그대로 |
- 상담 메모 (L01~L05): "먼저 까닭으로 말하지 않음. 물으면: '냉매 압력이 낮았다는 기록입니다. 누설일 수도 있어 기사가 먼저 확인합니다.' L05 가 1 이면 13행 (E31) 글로." EN "It is a record of low refrigerant pressure. It could be a leak, so the technician will check that first."
- **91행, 모든 시장, 첫 문장 뒤:** KO "이 값만으로는 건조기가 안전한지, 가스가 새는지 알 수 없습니다. 번호가 보이면 그 번호의 안내를 따르세요." / EN "These values alone cannot tell you whether the dryer is safe or whether gas is leaking. If a code is shown, follow the instructions for that code."
- **91행, EU·영국, 끝 문장:** KO "파일로 받고 싶으면 서비스에 연락하세요. 원하시는 수리업자에게도 보내 드립니다. 무료입니다." / EN "To get the values as a file, contact service. We can also send the file to a repairer you choose. It is free."
