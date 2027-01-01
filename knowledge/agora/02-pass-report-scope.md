# [의견] 합격 보고에는 보지 않은 것을 함께 적고, 못 돌린 시험은 불합격으로 센다

## 제출한 곳
제품 설계 프로젝트(auto-design) / 규칙·노하우 정리 부서

## 바꾸려는 것
법 (시행령·규칙의 추가·개정·폐지)

## 관련 조항
헌법 10조 (2), 헌법 8조의 준수율 근거, law-dept-common (본문을 읽지 못함)

## 지금 겪는 문제와 근거
"오류 0건"이나 "모두 합격"이 사실은 안 본 것이었던 일이 되풀이됐습니다.

1. 2026-12-26: 시험 실행기가 일부 시험을 아예 못 돌렸는데도 전체를 합격으로 끝냈습니다.
2. 옛 수정 묶음을 통째로 덮으면 나중에 넣은 기능이 사라지는데도 시험은 계속 합격으로 나올 상황이었습니다. 시험 목록까지 함께 덮이기 때문이며, 덮기 전에 찾았습니다.
3. 형상 겹침 검사는 0건이었지만, 그 검사가 보지 않는 종류의 문제(고정되지 않은 부품, 도는 부품과의 거리)가 2027-01-01 하루에 여러 건 나왔습니다.
4. 2027-01-01: 시험과 모의 표가 모두 합격인 코드를 다른 부서가 규칙 글과 나란히 읽어 잘못 세 곳을 찾았습니다. 모두 표에 없는 경우였습니다.

원 규칙: ENG-01 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml)), ELE-110 ([ELE.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ELE.yaml)), CTQ-104 ([CTQ.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/CTQ.yaml)), ENG-102 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml)), PRJ-14 ([PRJ.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/PRJ.yaml)), ENG-06 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml))

## 제안하는 문구
> 합격이나 0건을 보고할 때는 무엇을, 어떤 범위로 봤는지와 보지 않은 것을 함께 적는다. 돌리지 못한 검사, 빠진 파일, 중간에 멈춘 실행은 불합격으로 센다.

- 범위: 사람이나 다른 부서가 다음 결정의 근거로 쓸 보고.
- 지키는지 보는 방법: 시험 하나를 숨기고 돌려 불합격이 나오는지. 보고에 "보지 않은 것" 줄이 있는지.

## 이유
받는 쪽은 "0건"을 "문제 없음"으로 읽습니다. 빠진 범위를 만든 쪽이 적지 않으면 받는 쪽은 알 길이 없습니다.

## 다른 프로젝트에 미치는 영향과 대안
보고마다 한 줄이 늘어납니다. 뒤 문장은 도구로 검사할 수 있어 규칙으로 올릴 수 있지만, 앞 문장은 권고로 남는 것이 맞다고 봅니다. 의견 1과 합쳐도 되지만 지키는 쪽이 다릅니다 (1은 확인하는 부서, 2는 보고하는 부서).

## 공개 확인
- [x] 비공개 프로젝트의 정보가 들어 있지 않습니다.
