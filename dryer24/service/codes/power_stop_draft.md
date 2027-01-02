# 전원 2초로 끝내기: 바꿀 글 (보관, 2027-01-02, 인증 306절)
꼴은 design/LCD_REQ.md 맨 끝 절. 이 기능은 권함 (첫 판매 조건에서 낮춤, 인증 306-4절). 법률 99절 됨. 펌웨어에 들어가 시험에 합격하기 전에는 인쇄하지 않음. 그 뒤 한 번에 바꿈.
- 끝난 것: 식힘 숫자 (3분을 넘으면 0:01 뒤 한 칸씩 옮겨 다니는 가로줄) 가 사라지고 짧은 소리 뒤 화면이 꺼짐. 0:00 은 안 나옴. 숫자와 가로줄은 팬과 드럼이 완전히 선 뒤에만 사라짐 (인증 됨).
- **플러그는 화면이 꺼졌을 때만 뽑게 함. 번호가 보이면 만지지 말고 연락.**
- 식힘: 최소 3분, 출구 55 °C 이하까지, 최대 20분. "약 3분" 이라고만 쓰지 않음.
- 끝낸 운전은 이어지지 않음. 문을 여닫고 시작을 눌러도 새 시작.

## 설명서 (새 행)
KO: 타는 냄새나 연기가 나면 이 방법을 쓰지 말고 {화재 안내 쪽} 을 따르세요. 도중에 끝내려면 전원 버튼을 2초 누르세요. 건조기가 식은 뒤 꺼집니다. 보통 3분쯤, 뜨거우면 최대 20분 걸립니다. 가로줄이 움직이면 아직 식히는 중입니다. 화면이 꺼지면 끝난 것입니다. 번호가 보이면 그 번호의 안내를 따르세요. 끝낸 건조는 이어지지 않습니다. 시작을 누르면 처음부터 새로 건조합니다. 빨래를 바로 꺼내려면 문을 여세요. 빨래가 뜨거울 수 있으니 모두 꺼내 펼쳐 식히세요.
EN: If you smell burning or see smoke, do not use this method. Follow the instructions on page {X}. To end a cycle early, hold the power button for 2 seconds. The dryer cools down and then turns off. This usually takes about 3 minutes, and up to 20 if it is hot. A moving line on the display means it is still cooling. The cycle has ended when the display goes dark. If a code appears, follow the instructions for that code. An ended cycle cannot be resumed; pressing Start begins a new cycle. To take the laundry out right away, open the door. It may be hot, so take it all out and spread it out to cool.
(옆에 규격의 경고 "모두 바로 꺼내 펼치지 않을 거면 끝나기 전에 멈추지 마세요" 를 그대로 둠. 문을 열어 멈출 때의 경고. 이어 적을 문구는 인증)

## 26행 (문 유리 깨짐) — 전원 2초를 쓰지 않음 (인증 306-4·306-5절). 새 글은 manual_text 26행에 들어감

## 104행 (리콜) — 기본 글이 아님. 드럼·송풍기·전기 부품이 까닭이면 더 도는 것이 위험할 수 있어 리콜마다 인증이 고름. 이 기능이 없는 펌웨어가 팔렸으면 그 범위에는 따로
까닭마다 (인증 306-4절): 불·과열은 113행 / 냉매는 E31 글 / 감전·전원부·접지는 제품과 플러그를 만지지 않고 나와 연락, 차단기는 다른 방에 있을 때만 / 드럼·벨트·문·유리·송풍기는 플러그에 안전하게 닿으면 바로 뽑음 / 그 밖 (물, 표시, 소음) 만 아래 글.
KO: 돌고 있으면 전원 버튼을 2초 누르고, 화면이 꺼지면 뽑으세요. 보통 3분쯤, 길면 20분 걸립니다. 가로줄이 움직이면 아직 식히는 중입니다. 번호가 보이거나 20분이 지나도 멈추지 않으면 만지지 말고 방에서 나와 연락하세요. E31, E50, E53이면 위의 그 번호 안내를 따르세요.
EN: If it is running, hold the power button for 2 seconds and unplug it once the display goes dark. This usually takes about 3 minutes, and up to 20. A moving line on the display means it is still cooling. If a code appears, or it has not stopped after 20 minutes, do not touch it. Leave the room and call us. If the code is E31, E50 or E53, follow the instructions for that code above.

## 그 밖
- 148·149행 KO: 건조가 끝나 화면이 꺼진 뒤 플러그를 뽑으세요. / EN: Wait until the cycle has ended and the display is dark, then unplug the appliance. (세탁기 글은 그 제품의 끝 표시가 정해질 때까지 인쇄 안 함)
- 77행, E72 기사 글: "정지 버튼·정지" 를 "전원 버튼" 으로. 서비스 메뉴에서는 짧게 누르면 그 항목을 멈추고 나감.

## 이 기능을 안 넣으면 (법률 99-3절)
- 도중에 끝내는 글: 문을 열어 멈춘 뒤 플러그를 뽑고, 빨래를 꺼내 펼치세요.
- 148·149행은 위 글 그대로 (화면이 꺼진 뒤). 104행의 "그 밖" 도 문을 열어 멈추는 글로.

## 펌웨어 (41판 초안 33, 2027-01-02, PC 시험만)
기능이 코드에 들어감. 인쇄 조건은 그대로 (시제품 시험 합격 뒤). 초안 32 는 쓰지 않음.
- H68 의 펌프 횟수는 도중에 끝낸 운전에서도 셈. 서비스가 앞서 "안 셈" 이라 한 것은 거둠: 물통마다 쌓는 값이라 빼면 안내가 틀림.
- 시작한 지 2분 안이고 차가우면 식힘 없이 바로 끝. "보통 3분쯤" 은 그대로 맞음.
- 물통 멈춤 중에 다 식어 있었으면 안 움직이고 끝. 식는 중 문을 열면 거기서 끝.
