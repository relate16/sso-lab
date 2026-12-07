---
name: sso-lab-verify
description: sso-lab 코드 변경의 회귀 검증 범위를 고르거나 로컬·CI 테스트 결과를 판독할 때 사용한다. Backend·Frontend·DB·UI 변경에 맞는 기존 검증을 연결하고 스킵과 미실행을 구분한다.
---

# SSO Lab 변경 검증

명령과 실행 환경은 저장소 루트의 `docs/TEST_GUIDE.md`를 참고한다. 개발 판단·질문·의존성 결정은 루트 `AGENTS.md`를 따른다. 이 스킬 자체는 운영 데이터 변경이나 새 환경 설치 권한을 부여하지 않는다.

## 변경에 맞춰 선택

| 변경 | 우선 검증 | 추가 확인이 필요한 경우 |
|---|---|---|
| 서비스 Backend | 해당 Gradle test와 변경 동작의 회귀 사례 | 인증·공통 인프라는 관련 BFF/다른 서비스까지 |
| Gallery 조회·통계 | 단위/mock와 H2 조회 계약 | 실제 SQL·타입·migration은 CI의 PostgreSQL 결과 필요 |
| Auth | 단위/mock (H2 사용 안 함) | 실제 DB 검증은 CI의 PostgreSQL Testcontainers |
| Admin/HR/Approval BFF | 자체 DB 없는 MockMvc·모의 API/인증 상태 | Identity 저장 동작은 Auth의 DB 테스트에서 확인 |
| Frontend | 해당 앱 test/lint/build와 실제 데이터 PC·모바일 확인 | 공통 Vite면 다섯 앱, API mock은 보조 근거 |
| 로그인·세션·로그아웃 | 보안·상태 전이와 관련 UI 흐름 | 운영 세션에 미칠 영향을 먼저 확인, 실제 SSO E2E는 격리 환경 |
| Compose·배포 | 기존 CI의 격리 fixture 검사 | 운영 환경을 자동 테스트 대상으로 사용하지 않음 |
| 문서·지침만 | diff, 링크·실제 명령/코드와의 일치 | 앱 전체 테스트·운영 연결을 의례적으로 실행하지 않음 |

## Backend와 결과 해석

- Backend·DB 변경의 기본 로컬 검증은 단위 테스트와 해당 H2 테스트다. Backend만 수정할 때 운영 DB 수동 확인을 필수 완료 조건으로 추가하지 않는다. PostgreSQL 자동 테스트·Compose는 CI에 맡긴다.
- H2는 Gallery 조회 테스트에만 있다. Flyway 대신 Entity 기반 create-drop으로 만든 임시 DB이며 PostgreSQL migration·native SQL 검증을 대체하지 않는다. 자동 테스트의 datasource를 SSH tunnel의 운영 DB로 바꾸지 않는다.
- Gradle 실행이 끝난 뒤 해당 실행의 JUnit XML을 확인한다. 이전 build 디렉터리의 XML이나 UP-TO-DATE 결과를 새 실행으로 표현하지 않는다. 재실행이 필요하면 대상 test task에 `--rerun-tasks`를 사용한다.
- `python scripts/test/report-junit-failures.py backend`는 실제 report의 통과·실패·오류·스킵을 요약한다. 특정 모듈은 `backend/gallery-server`처럼 경로를 준다. 다른 서비스의 오래된 결과를 이번 검증에 합치지 않는다.
- CI의 `--require-postgresql`은 PostgreSQL suite가 없거나 스킵되면 실패한다. 로컬 스킵을 통과에 합산하지 않고, CI를 확인하지 않았다면 '로컬 검증 완료 / PostgreSQL·CI 미확인'으로 구분한다.
- 요청과 무관한 기존 테스트 실패는 내용과 작업 영향을 설명하고 진행 방향을 질문한다. 사용자 답변 전에는 영향 없는 작업까지 전체 중지한다. 임의 수정하거나 실패를 무시하지 않는다. 새 실패는 가장 안쪽 원인과 변경 코드부터 확인하고, 통과시키려고 기대값·보안 조건·검사 범위를 줄이지 않는다.

## 실제 데이터 UI 확인

UI는 `docs/LOCAL_SETUP.md`의 기존 SSH tunnel·로컬 Backend와 Frontend를 실행해 운영 DB의 실제 데이터로 확인한다. 연결이 없으면 문서화된 방법으로 먼저 준비하며 API mock으로 실제 연결 검증을 대체하지 않는다.

- 운영 데이터 등록·수정·삭제 조작은 실행 전 대상과 영향을 설명하고 확인받는다. 이미 승인된 범위는 반복 확인하지 않는다.
- 기동 시 local OIDC client upsert, 화면 확인 시 조회 통계·세션 등 부수 기록을 구분해 설명한다. 자동 seed·cleanup·테이블 초기화·migration을 운영 DB에서 실행하지 않는다. 부수 기록을 숨기려고 수집 정책을 변경하거나 운영 기록을 임의 삭제하지 않는다.
- 수정 화면과 연결 흐름을 같은 데이터·viewport·확대율로 PC·모바일에서 확인한다. 반응형 수정은 짧은 높이·좁은 PC도 확인하고 캡처 또는 재현 절차를 제공한다.
- 인증·연결 문제는 원인과 필요한 조치를 설명한다. OTP 입력 등 사용자 도움이 필요하면 요청하고 도움을 받은 뒤 실제 확인을 재개한다. 대기 중에는 UI 검증 미완료 상태를 유지하며 완료로 마무리하지 않는다. 실제 운영 인증·세션의 제약은 Local Setup을 따른다.
- API mocking, 실제 Backend, 실제 PostgreSQL 중 어디까지 연결했는지 명시한다. HTTP 204/200만으로 DB 저장이나 후속 동작 성공을 판단하지 않는다.

## 완료 근거와 조정

직접적인 회귀 경로를 점검한 뒤 `git diff --check`와 의도하지 않은 파일 변경을 확인한다. 변경 내용, 기존 기능 영향·검증 근거, 사용자 판단 사항과 미확인 사항을 짧게 보고한다. 구조가 바뀌면 주요 파일과 이유를 한두 문장 추가한다. 상세 코드 흐름은 요청받았을 때 설명한다.

다음 실제 기능 개발에서 재작업·불필요한 변경·검증 누락·소요 시간을 이 대화에서 검토한다. 효과를 확인하기 전 별도 평가 시스템이나 매 작업 보고서 파일을 만들지 않는다.
