# 안전 알림 조회 페이지 요구 사항 2판 (서비스, 2027-01-01)
근거: 법률 51절 (legal/reviews/2026-12-31_leak_transport_contractor.md), 인증 206-4, 일련번호 규칙 (mfg/serial/serial_number.md). 페이지는 아직 만들지 않음. 회사 이름, 주소, 무료 전화가 정해지기 전에는 라벨도 페이지도 내보내지 않음. 영어와 한국어만 있고, 다른 말은 원어민 검토 뒤.

## 1. 지킬 것 (법률 51-6 그대로)
이 페이지는 회사가 직접 운영하는 주소에서만 열린다. 다른 회사의 코드, 글꼴, 그림을 불러오지 않는다. 다른 회사 주소로 자동으로 넘기지 않는다. # 뒤의 번호는 입력 칸을 채우는 데만 쓰고 바로 주소창에서 지운다. 고객이 조회를 누르기 전에는 번호를 보내지 않는다. 조회는 번호를 요청 본문으로 보내고, 주소·접속 기록·오류 기록·쿠키에 남기지 않는다. # 뒤가 없거나 번호가 틀려도 손으로 넣어 조회할 수 있다. 공개 전과 바꿀 때마다 번호가 기록에 남지 않는지 시험한다.

## 2. 주소
- QR: `주소#DK272330147J` (줄표 없는 12 글자). # 앞은 29 글자 이하 (디자인). 줄임 주소와 QR 통계 회사를 거치지 않음.
- 마지막 대를 판 뒤 15년 유지. 나라와 말은 주소가 아니라 페이지에서 고름.
- # 없이 열어도 같은 페이지가 열림.

## 3. 화면 차례
1. 맨 위: 지금 위험한 사람을 위한 글. E31, E50 글은 codes.csv 를 그대로 쓰고 나라별 전화 순서도 같음. 새로 짓지 않음. 그 밖의 번호는 "화면에 나온 안내를 따르세요. 안내가 없으면 [무료 전화]" 한 줄.
2. 지금 공개된 안전 알림 목록. 번호를 안 넣어도 보임.
3. 번호 칸. 소문자, 줄표, 빈칸을 받고 헷갈리는 글자 (I, O, Q, B, S) 는 고쳐서 보여 줌. 검사 글자는 휴대폰 안에서 확인하고, 틀리면 보내지 않고 "번호를 다시 봐 주세요. 문 둘레나 아래 덮개 안쪽 라벨에 있습니다" 라고 함.
4. 단추 옆 안내 글 (4절) 과 조회 단추.
5. 답 (5절). 그 아래에 "리콜 알림 받기 (선택)" 단추와 전화번호.

## 4. 글
단추 옆 (KO): "조회를 누르면 제품 번호가 [회사] 서버로 전송됩니다. 이 번호가 리콜 대상인지 확인하는 데만 쓰고, 확인한 뒤 저장하지 않습니다. 광고에 쓰거나 팔지 않습니다. 연락처는 필요 없습니다. 개인정보 처리방침: [주소]. 문의: [무료 전화]"
단추 옆 (EN): "When you select Check, the serial number is sent to [Company]. We use it only to see whether this dryer is included in a recall, and we do not store it after the check. We do not use it for advertising or sell it. No contact details are needed. Privacy policy: [address]. Questions: [free phone number]."
개인정보 안내 (KO): "라벨의 QR 에는 이 제품의 번호가 들어 있습니다. QR 로 페이지를 열면 번호가 입력 칸에 채워지지만, 조회를 누르기 전에는 저희 서버로 전송되지 않습니다. 휴대폰의 방문 기록이나 QR 앱에는 번호가 남을 수 있습니다."
개인정보 안내 (EN): "The QR code on the label contains this dryer's serial number. Opening the page from the QR code fills in the number, but it is not sent to our server until you select Check. Your phone's browsing history or QR app may keep the number."
- "저장하지 않습니다" 는 6절의 2번 시험에 합격한 뒤에만 게시. 못 지키면 실제 기간을 적음. "아무 데도 안 남습니다" 는 쓰지 않음.
- 유럽연합과 영국의 처리방침에는 법 근거, 권리, 감독 기관 불만, 저장 나라를 더함.

## 5. 답 (법률 의견 반영, 2판)
| 경우 | KO | EN |
|---|---|---|
| 대상임 | "이 건조기는 리콜 대상입니다." 바로 뒤에 그 리콜의 확정된 안전 행동 (103행). 접거나 링크 뒤에 숨기지 않음. 끝에 "이미 조치를 받았다면 [무료 전화]로 확인해 주세요." | "This dryer is included in a recall." + the approved safety action, then "If this dryer has already been repaired under the recall, call [free phone number] to confirm." |
| 대상이 아님 | "[날짜] 현재 공개된 리콜에 이 번호는 들어 있지 않습니다. 이 답은 제품을 점검했거나 제품에 이상이 없다는 뜻이 아닙니다. 화면에 오류 번호가 보이거나 타는 냄새, 연기 같은 이상이 있으면 이 페이지 맨 위의 안내를 먼저 따르세요. 그 밖의 문의: [무료 전화]" | "As of [date], this serial number is not included in any published recall. This does not mean that the dryer has been inspected or has no fault. If the dryer shows an error code, or you notice smoke, a burning smell or anything else unusual, follow the instructions at the top of this page first. Other questions: [free phone number]." |
| 우리 목록에 없는 번호 (검사 글자는 맞음) | "이 번호를 찾지 못했습니다. 리콜 대상이 아니라는 뜻이 아닙니다. 번호를 확인하거나 [무료 전화]로 연락해 주세요." | "We could not find this serial number. This does not mean the dryer is not included in a recall. Please check the number or call [free phone number]." |
| 답을 못 줌 | "지금은 확인할 수 없습니다. 대상이 아니라는 뜻이 아닙니다. [무료 전화]로 확인해 주세요." | "We cannot check right now. This does not mean the dryer is not included in a recall. Please call [free phone number]." |
- [날짜] 는 오늘이 아니라 명단을 마지막으로 고친 날.
- "안전합니다", "문제없습니다" 금지. 산 사람, 등록 여부, 판매점, 산 날, 바꾼 부품은 보이지 않음.
- 서버에 두는 것은 둘뿐: 우리가 만든 번호 목록 (번호만), 리콜마다 대상 번호 목록 (번호와 리콜 이름만). 조치가 끝난 제품도 대상 목록에서 빼지 않음.
- 부품 로트 리콜도 답에 들어가야 함: 현장에서 바꾼 부품까지 더한 방문 기록으로 대상 번호 목록을 만듦. 새 방문 기록과 새로 만든 번호는 하루 안에 반영.
- 공개 안전 알림 목록과 맨 위 안내는 조회 서버와 따로 두어, 조회가 안 될 때도 보임.

## 6. 시험 (공개 전과 바꿀 때마다)
1. QR 로 열고 아무것도 안 누름: 나간 요청 어디에도 번호가 없음. 다른 회사 주소로 나간 요청 0. 주소창에 # 뒤가 없음.
2. 시험 번호로 조회한 뒤 접속 기록, 오류 기록, 중간 장비 기록, 쿠키, 저장소를 뒤짐: 번호 0. 일부러 서버 오류를 내고 한 번 더.
3. # 없이, 틀린 번호로, 손 입력으로, 글자만 크게 한 화면과 화면 읽기 프로그램으로 조회됨.
4. 대상 번호, 조치가 끝난 대상 번호, 대상이 아닌 번호, 검사 글자는 맞지만 목록에 없는 번호, 서버가 멈춘 경우에 5절의 답이 나옴. 목록에 없거나 서버가 멈췄을 때 "대상이 아님" 이 나오면 불합격. 서버가 멈춰도 알림 목록과 맨 위 안내는 보임.
5. 횟수 제한: 번호를 차례로 많이 넣으면 막힘. 접속 주소는 번호와 나눠 짧게 둠.

## 7. 조회와 등록은 따로
- 등록은 선택. 고객이 따로 누르고 연락처를 넣을 때만 번호와 함께 저장하고 안전 알림에만 씀. 등록해야 답이 보이게 하지 않음.
- 유럽연합, 영국, 호주, 캐나다의 등록 단추는 유통사 페이지로 감. 번호를 주소에 붙여 넘기지 않음.
- 조회 기록을 "고객에게 리콜을 알렸다" 는 증거로 쓰지 않음. 이 페이지는 직접 알림과 공개 리콜 글을 대신하지 않음.
- 전화로도 같은 답을 줌. 상담원도 네 경우의 같은 글을 읽음. 북미 설명서에는 주소와 무료 전화를 글로 인쇄 (manual_text 130행).

## 8. 남은 것
회사 이름, 주소, 무료 전화 (사용자·마케팅). 유럽연합 대리인 필요 여부와 한국, 영국, 캐나다, 호주 본문은 법률 미확인. 운영비는 아직 안 셈.

## 법률 의견 (법률 부서, 2027-01-01, 5절 답 글. 공개 자료 기준, 변호사 의견 아님)
[서비스: 아래 네 가지를 2판 5절과 6절에 모두 넣었음, 2027-01-01]
**물은 두 글은 됨.** "이상이 없다는 뜻이 아닙니다" 와 "대상이 아니라는 뜻이 아닙니다" 는 그대로 둠. 고칠 것 넷:
1. **빠진 경우 하나 (꼭 더함): 검사 글자는 맞으나 우리가 만든 번호 목록에 없음.** "대상이 아님" 으로 답하면 안 됨 (법률 31-6). 그래서 서버에 만든 번호 목록도 있어야 하고 (번호만, 다른 정보 없이), 6절 4번 시험에도 이 경우를 넣음.
   - KO: "이 번호를 찾지 못했습니다. 리콜 대상이 아니라는 뜻이 아닙니다. 번호를 확인하거나 [무료 전화]로 연락해 주세요."
   - EN: "We could not find this serial number. This does not mean the dryer is not included in a recall. Please check the number or call [free phone number]."
2. **대상이 아님:** 마지막 문장을 바꿈. 지금 글은 E50, E31 이 뜬 사람에게도 전화부터 하라고 읽힘.
   - KO: "[날짜] 현재 공개된 리콜에 이 번호는 들어 있지 않습니다. 이 답은 제품을 점검했거나 제품에 이상이 없다는 뜻이 아닙니다. 화면에 오류 번호가 보이거나 타는 냄새, 연기 같은 이상이 있으면 이 페이지 맨 위의 안내를 먼저 따르세요. 그 밖의 문의: [무료 전화]"
   - EN: "As of [date], this serial number is not included in any published recall. This does not mean that the dryer has been inspected or has no fault. If the dryer shows an error code, or you notice smoke, a burning smell or anything else unusual, follow the instructions at the top of this page first. Other questions: [free phone number]."
   - [날짜] 는 오늘이 아니라 명단을 마지막으로 고친 날.
3. **대상임:** 안전 리콜이면 첫 줄 바로 뒤에 그 리콜의 확정된 안전 행동을 둠 (접거나 링크 뒤에 숨기지 않음). 이미 조치를 받은 제품도 명단에서 조용히 빼지 않고 "이미 조치를 받았다면 [무료 전화]로 확인해 주세요 / If this dryer has already been repaired under the recall, call [free phone number] to confirm." 를 붙임.
4. **답을 못 줌:** 글은 그대로. 그때도 화면의 공개 안전 알림 목록과 맨 위 안내는 보여야 함 (조회 서버와 따로 둠). EN 은 "included in a recall" 로 끝냄: "We cannot check right now. This does not mean the dryer is not included in a recall. Please call [free phone number]."
- 전화 상담원도 네 경우의 같은 글을 씀.
