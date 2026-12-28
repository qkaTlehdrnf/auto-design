# 가열 잠금 기록: 보수 기판 풀기, 공장 임시 허가, 클래스 B (12-27)
## 1. EU 수리 조건
조문 (EU 2023/2533 부속서 II 5, 2025 개정 반영본을 제3자 사이트로 읽음. EUR-Lex 원문 대조는 남음):
- 5(1)(e): 예비 부품은 공구 없이 또는 "proprietary tool 이 아닌" 공구로 교체돼야 함. proprietary tool = 일반인이 살 수 없는 공구. 기판은 예비 부품 목록에 있음.
- 5(3)(e): 전문 수리자에게 줄 정보에 고장 코드, 진단, 필요한 장비 목록, **"reset software 를 포함한 소프트웨어·펌웨어 설치 안내"** 가 들어감. 5일 안 심사, 1일 안 제공, 요금은 합당하게.
- 2025/1353 부속서 IV 5.1: 온전한 기능에 원격 통보나 일련번호 허가가 필요하면 0점.
- 2024/1799 5(4) 부품과 공구는 수리를 막지 않는 값, 5(6) SW 로 수리를 막지 않기 (정당한 이유 예외).
판정 (해석):
- QA 조건 "독립 수리점도 얻을 수 있어야" 는 맞지만 최소한임. **별도 도구 없이 제품 안 서비스 모드로 푸는 서비스 안이 더 안전**하고 권고.
- 키·서버·계정·등록 없이. **지금 serial_port.md 는 쓰기에 공장 콘솔 키를 요구하므로 가열 잠금 "안 잠김" 쓰기는 이 규칙에서 빼고, 예열 금지 풀기와 같은 현장 길을 만들 것.** 공장 키는 공장 임시 허가에만.
- 도구 번호 (작업자 표시) 는 선택 입력. 비었거나 모르는 번호여도 막지 않고, 경고도 띄우지 않음.
- 절차와 이유를 수리 정보에 공개. 새 정품과 중고 기판을 똑같이 다룸.
- 현장 쓰기 조건: 문 열림 두 채널 + 덮개 안 서비스 단추 (RL78 전용 선) + 누설 확인 + E31 없음 + 온도 정상. 앱·Wi-Fi 로는 불가.
- 옛 기판이 E37·E50 등으로 잠겨 있었다면 기판을 바꿔도 원인은 남음. 절차에 "교체 전 코드 확인, 읽히지 않으면 그 잠금의 점검 (권선 절연·세 상 저항, 화재 흔적) 을 모두" 를 넣음.
## 2. 클래스 B 범위
60335-1 의 22.46·부속서 R 본문은 공개본을 못 읽어 아래는 해석. 시험소 확인 대상.
- **둘 다 범위 안으로 봄.** 임시 허가는 보호 잠금을 건너뛰고, 쓰기 명령은 보호 상태를 바꿈. 공장에서만 쓴다는 이유로 빠지지 않음 (코드는 출하품에 남음).
- 통신 단자의 질문-응답 인증은 보안 수단. 클래스 B 고장 대책을 대신하지 않음. 부속서 U 는 공공망 원격 통신 대상 (UL 안내) → 케이블만 꽂는 단자는 범위 밖으로 보이나, 같은 명령이 Wi-Fi 쪽 (ESP32) 에서 들어올 수 없음을 보여야 함.
요구:
1. 임시 허가: RAM 에 값과 뒤집은 값 두 벌, 매 주기 비교, 다르면 잠금. 전원 재투입·모드 이탈·시간 초과 (30분 제안) 로 소멸. "비었음" 일 때만, LOST·잠김에서는 거절. 다른 보호 (고압, 과전류, 온도, 문, 화재) 는 그대로임을 시험으로 보임.
2. NV_LOCK 이 한 번 쓰인 기판에서는 허가가 다시 안 됨. 출하 시험 끝에 거절되는지 확인. (공장에서 두 벌 지움 명령은 두지 않음)
3. 쓰기 명령: "안 잠김" 하나만, 두 단계 (준비→실행), CRC, 두 벌 되읽기 뒤 성공. 잠긴 제품을 여는 길은 이 명령이 아니라 서비스 모드 해제.
4. 고장 시험: 허가 비트 뒤집힘, 명령 한 글자 깨짐, 쓰는 도중 전원 끊김, 통신 중복 → 모두 잠금 쪽.
5. 소프트웨어 문서에 두 기능과 판 번호를 적음. 출하 뒤 바꾸면 재평가 대상.
## 3. 포장 문구 초안 (번역가 검수 전)
- EN: After installation, perform the leak check and the unlock procedure. Otherwise, the dryer will not heat.
- FR-CA: Après l'installation, effectuez la vérification d'étanchéité et la procédure de déverrouillage. Sinon, la sécheuse ne chauffera pas.
- 퀘벡용은 두 언어를 같은 크기·굵기. 설명서 쪽수나 QR 로 절차를 바로 찾게 함.
출처: https://lawplayer.com/eu/act/32023R2533 , https://www.parlament.gv.at/dokument/XXVIII/EU/22223/imfname_11481281.pdf (개정 초안) , https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401799 , https://www.ul.com/services/iec-60335-1-ed-6-annex-u-cybersecurity-requirements-connected-appliances
## 4. 포장 문구 통일안 (생산기술·서비스 문구 합침, 3장의 초안을 대신함)
- EN: Leak check and unlock required after installation. No heat until done.
  ("release" 는 가스를 내보내라는 뜻으로 읽힐 수 있어 "unlock" 으로)
- FR-CA: Vérification de fuite et déverrouillage requis après l'installation. La sécheuse ne chauffe pas tant que ce n'est pas fait.
  ("Test de fuite" 는 가압 시험으로 읽힐 수 있음, "Pas de chauffage avant" 는 무엇의 앞인지 빠짐)
