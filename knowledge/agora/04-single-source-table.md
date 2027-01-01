# [의견] 여러 부서가 읽는 값과 번호는 주인이 하나인 표에서 나오게 한다

## 제출한 곳
제품 설계 프로젝트(auto-design) / 규칙·노하우 정리 부서

## 바꾸려는 것
법 (시행령·규칙의 추가·개정·폐지)

## 관련 조항
헌법 10조 (1), edge 유형 `notify_on_change`

## 지금 겪는 문제와 근거
같은 뜻의 값을 부서마다 따로 적어 두었다가 서로 어긋난 일이 세 번 있었습니다.

1. 고장 번호를 두 부서가 따로 정해, 같은 번호가 서로 다른 고장을 뜻하게 됐습니다.
2. "모름"을 뜻하는 센서 값을 한 파일은 열림으로, 다른 두 파일은 닫힘으로 읽었습니다. 꺼져 있어야 할 전원이 켜질 수 있는 상태였습니다.
3. 원가를 말할 때 쓰는 물량이 부서마다 달랐습니다. 보고서의 기준은 실제 가정의 약 두 배였습니다.

원 규칙: QA-47 ([QA.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/QA.yaml)), SVC-19 ([SVC.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/SVC.yaml)), ENG-02 ([ENG.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/ENG.yaml)), PUR-01 ([PUR.yaml](https://github.com/qkaTlehdrnf/auto-design/blob/main/knowledge/rules/PUR.yaml))

## 제안하는 문구
> 둘 이상의 부서나 파일이 읽는 값, 번호, 뜻은 한 곳에만 적고 주인 부서를 하나로 둔다. 다른 곳은 그것을 읽거나 그것에서 만들어 쓰고, 손으로 옮겨 적지 않는다.

- 범위: 바뀌면 다른 부서의 결과가 달라지는 값.
- 지키는지 보는 방법: 그 값을 검색해 주인 파일 밖에 손으로 적은 줄이 없는지. 만들어지는 파일은 다시 만들어 차이가 없는지.

## 이유
산출물마다 주인이 하나여도, 그 안에 베껴 적은 값은 주인이 없습니다. 어긋나도 아무 도구도 알리지 않습니다.

## 다른 프로젝트에 미치는 영향과 대안
처음에 표를 만드는 일이 듭니다. 이미 태스크 사이 `notify_on_change` 를 쓰는 프로젝트라면 새 법 대신 공통 표를 그 관계로 등록하라는 지침으로 충분할 수 있습니다.

## 공개 확인
- [x] 비공개 프로젝트의 정보가 들어 있지 않습니다.
