# [의견] 넘겨줄 때는 어느 원본에서 만든 것인지 적고, 옛 사본으로 통째로 덮지 않는다

## 제출한 곳
제품 설계 프로젝트(auto-design) / 규칙·노하우 정리 부서

## 바꾸려는 것
법 (시행령·규칙의 추가·개정·폐지)

## 관련 조항
헌법 10조 (1), 헌법 7조, edge 유형 `overlaps_with`

## 지금 겪는 문제와 근거
가장 자주 되풀이된 문제입니다. 아래 다섯 건은 모두 다른 날이나 다른 부서에서 나왔습니다.

1. 원본은 바뀌었는데 거기서 만든 표가 옛것이라 "검사 0건"이 옛 모양 기준이었습니다.
2. 분석 모델이 옛 형상을 쓰고 있었습니다.
3. 제품 용량을 바꾼 뒤에도 원가 계산이 옛 부품표를 읽어 금액이 빠졌고, 다른 부서가 찾았습니다.
4. 옛 본판에서 만든 수정 파일을 통째로 덮으면 그 사이 들어온 코드가 지워질 상황이 두 번 있었습니다. 두 번 다 덮기 전에 찾았습니다.
5. 2027-01-01: 내보내는 폴더에 옛 파일이 남아 다른 부서가 옛 부품을 쟀습니다.

원 규칙: ENG-101 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml)), QA-34 ([QA.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/QA.yaml)), QA-12 ([QA.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/QA.yaml)), MFG-15 ([MFG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/MFG.yaml)), PUR-12 ([PUR.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/PUR.yaml)), ENG-03 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml)), ELE-110 ([ELE.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ELE.yaml)), ENG-11 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml))

## 제안하는 문구
> 산출물을 넘길 때는 만든 시각과 원본의 판(커밋이나 시각)을 함께 적는다. 받는 쪽은 쓰기 전에 그 판이 최신인지 본다. 다른 부서가 그 사이 고쳤을 수 있는 파일은 통째로 덮지 않고 차이만 얹는다.

- 범위: 다른 부서의 입력이 되는 산출물.
- 지키는지 보는 방법: 산출물에 원본의 판이 적혀 있는지, 덮기 전 차이를 본 기록이 있는지, 시험 수가 줄지 않았는지.

## 이유
한 부서만 고친다는 원칙을 지켜도, 받은 쪽이 옛것을 쓰면 결과는 틀립니다. 옛 산출물은 겉으로는 정상으로 보입니다.

## 다른 프로젝트에 미치는 영향과 대안
모두 한 git 저장소에서 가지로 일하는 프로젝트는 병합 도구가 셋째 문장을 대신하므로 부담이 거의 없습니다. 공유 폴더처럼 마지막에 쓴 것이 남는 곳에서 일하는 프로젝트에 가장 필요합니다.

## 공개 확인
- [x] 비공개 프로젝트의 정보가 들어 있지 않습니다.
