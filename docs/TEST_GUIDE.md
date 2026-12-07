# Test Guide

자동 테스트는 운영 DB/Secret, 실제 Gmail과 실제 Turnstile endpoint를 사용하지 않습니다.
수동 UI 확인은 기존 SSH tunnel로 운영 DB에 연결한 로컬 Backend·Frontend를 사용합니다.
두 경로를 구분하며 로컬 검증 완료와 CI 검증 완료를 별도로 보고합니다.
아래 명령은 저장소 루트 기준입니다.

## 실행 환경

- Backend: JDK 21과 Gradle Wrapper. Windows는 `gradlew.bat`, Linux는 `./gradlew`.
- Frontend/Playwright: Node.js 24와 npm. 의존성이 없을 때 해당 package에서 `npm ci`.
- 검증 스크립트: 실제 Python 3 실행 파일. 아래 `python`은 환경에 따라 `python3`로 바꿉니다.
- Backend·DB 변경은 로컬 단위 테스트와 해당 H2 테스트로 확인하고 실제 PostgreSQL 자동
  테스트·Compose는 CI에 맡깁니다. 자동 테스트의 datasource를 운영 DB나 공유 DB tunnel로
  바꾸지 않습니다. Backend만 수정할 때 운영 DB 수동 확인을 필수 조건으로 추가하지 않습니다.
- Windows 기본 Java가 21이 아니면 설치된 JDK의 `JAVA_HOME`을 지정합니다.
  개인 PC의 절대 경로나 자동 다운로드를 저장소 설정에 추가하지 않습니다.

## Backend Unit / Integration / Testcontainers

관련 서비스만 검증하는 예:

~~~powershell
.\gradlew.bat :backend:gallery-server:test
python scripts/test/report-junit-failures.py backend/gallery-server
~~~

Auth/Admin/HR/Approval은 해당 Gradle module로 바꿉니다. 공통 변경이나 전체 회귀는:

~~~powershell
.\gradlew.bat test
python scripts/test/report-junit-failures.py backend
~~~

Linux CI는 `./gradlew --no-daemon clean build` 후 다음 검사를 수행합니다.

~~~sh
python3 scripts/test/report-junit-failures.py backend --require-postgresql
~~~

보고기는 모듈별 tests/passed/failures/errors/skipped와 가장 안쪽 실패 원인을 보여줍니다.
CI에서는 GitHub Step Summary에도 집계하고, PostgreSQL suite가 없거나 하나라도
스킵·빈 실행이면 실패합니다. 실제 테스트 실패·깨진 XML·결과 파일 부재도 실패입니다.
로컬에서는 스킵이 있으면 partial로 표시하며 통과에 합산하지 않습니다.

보고기는 XML의 실행 시점을 보증하지 않습니다. 바로 수행한 task의 결과만 읽고,
일부 서비스만 실행했다면 그 모듈 경로를 지정합니다. UP-TO-DATE/캐시와 실제 재실행을
구분합니다. 새 실행이 필요할 때만 대상 task에 `--rerun-tasks`를 붙입니다.
Gradle 자체 실패와 보고기 결과를 함께 확인하며, 이전 XML로 컴파일 실패를 덮지 않습니다.
요청과 무관한 기존 테스트 실패를 발견하면 내용과 작업 영향을 설명하고 진행 방향을
질문합니다. 답변 전에는 영향 없는 작업까지 전체 중지하며, 기존 실패를 임의로 수정하거나
무시하지 않습니다.

서비스별 DB 검증 방식:

| 대상 | 로컬 자동 테스트 | 실제 DB 검증 |
|---|---|---|
| Gallery | 단위/mock + H2 조회 계약 | CI의 PostgreSQL Testcontainers |
| Auth | 단위/mock (H2 사용 안 함) | CI의 PostgreSQL Testcontainers |
| Admin/HR/Approval BFF | 자체 DB 없이 MockMvc·모의 API/인증 상태 검증 | Identity 저장 동작은 Auth의 PostgreSQL 테스트에서 검증 |

Gallery H2 테스트는 `GalleryQueryRepositoryIntegrationTest`가 메모리 DB를 만들며,
Flyway는 끄고 Hibernate `ddl-auto=create-drop`으로 Entity 기반 테이블을 생성·정리합니다.
이미지 storage-key CHECK는 테스트가 별도로 추가합니다. 운영 실행 방식을 바꾸는 설정이
아니며 migration SQL 검증도 아닙니다. PostgreSQL suite는 임시 DB에 실제 Flyway SQL을
적용합니다. 두 suite는 같은 조회·통계 계약을 공유하되 DB별 검증 범위는 다릅니다.

로컬 결과는 실행 범위와 스킵을 적고, CI를 확인하지 않았다면
'로컬 검증 완료 / PostgreSQL·CI 미확인'으로 구분합니다.

주요 검증 범위:

- Auth: Passwordless OTP/TOTP/Recovery, OIDC/PKCE, logout, profile/self-service,
  admin 권한·재인증·감사, rate limit·CSRF·로그 보호.
- BFF: 세션·claim 검증, 권한·CSRF, OIDC 진입과 로그아웃.
- Gallery: 공개/보관 작품, Studio 권한, 이미지·문의, QueryDSL 조회와 통계.
- Gallery H2 계약은 빠른 조회 검증용입니다. PostgreSQL migration, INET 매핑,
  native SQL·원자적 중복 판정과 DB별 GROUP BY 동작은 실제 PostgreSQL 확인이 필요합니다.
- Flyway의 현재 migration 목록은 각 서비스의 `src/main/resources/db/migration`이 기준입니다.
  적용 여부는 해당 환경의 Flyway history로 확인하며 파일 존재만으로 적용됐다고 하지 않습니다.

## Frontend

관련 앱을 검증하는 예:

~~~powershell
npm --prefix frontend/gallery-web test
npm --prefix frontend/gallery-web run lint
npm --prefix frontend/gallery-web run build
~~~

공통 Vite/실행 도구 변경 시 root의 `npm run test:all`, `lint:all`, `build:all`로
다섯 앱의 영향을 확인합니다. Node test에는 API adapter 동작 검사와 소스 문자열 검사가
함께 있습니다. lint/build나 소스 검사만으로 실제 화면·Backend·DB 동작을 보증하지 않습니다.

## Browser UI — 실제 데이터 수동 확인

UI 변경은 [Local Setup](LOCAL_SETUP.md)의 SSH tunnel과 로컬 Backend 실행 도우미 또는
IntelliJ 구성을 사용합니다. Frontend는 로컬 Vite로 열고 변경 화면과 연결된 흐름을
PC·모바일에서 확인합니다. 연결이 없다면 문서화된 방법으로 먼저 준비하며, 단순히
Backend가 꺼져 있다는 이유로 실제 확인을 생략하지 않습니다.

SSH tunnel의 연결 대상은 별도 개발 DB가 아닌 실제 운영 PostgreSQL입니다.
이 환경에서 JUnit/Playwright 데이터 초기화·seed·cleanup, Hibernate create-drop이나
Flyway migration을 실행하지 않습니다. 기존 공유 DB 실행 설정의 Flyway 비활성화와
Hibernate validate를 유지합니다. DB 검증 자동화는 위의 격리 테스트 경로를 사용합니다.

- 운영 데이터 등록·수정·삭제가 필요한 조작은 실행 전 대상과 영향을 설명하고 확인받습니다.
  연결 위험을 인지한다는 설정값만으로 개별 데이터 변경이 승인된 것은 아닙니다.
- 기동 시 local OIDC client upsert, 화면 확인 시 조회 통계·세션 등 부수 기록이 생길 수
  있음을 구분해 설명합니다. 이를 숨기려고 수집 정책을 바꾸거나 운영 기록을 임의 삭제하지
  않습니다. 공유 mode의 인증·세션 제한은 Local Setup을 함께 확인합니다.
- 캡처는 같은 데이터·viewport·확대율로 비교합니다. 1280px/390px 폭은 출발점이며
  문제 재현 viewport를 우선하고, 반응형 변경은 짧은 높이와 좁은 PC도 확인합니다.
- 인증·연결 문제는 원인과 필요한 조치를 설명합니다. OTP 입력 등 사용자 도움이 필요하면
  요청하고, 도움을 받은 뒤 실제 확인까지 이어갑니다. 대기 중에는 UI 검증 미완료 상태를
  유지하며 완료로 마무리하지 않습니다. 결과에는 주요 캡처 또는 재현 절차를 포함합니다.

## Browser UI — API mock 보조 검증

`e2e/tests/auth-login-keyboard.spec.ts`와 `gallery-analytics.spec.ts`는
브라우저에서 화면을 조작하지만 API 응답은 Playwright route로 대체합니다.
실제 메일·인증 서버·통계 DB 검증이 아니며 위의 실제 연결 확인을 대체하지 않습니다.

관련 Frontend를 Vite로 실행하고 URL을 지정한 뒤 파일을 선택합니다.
기본 개발 port와 테스트 기본값(5188/5189)이 다르므로 URL을 명시합니다.

~~~powershell
npm --prefix e2e ci
$env:AUTH_URL = 'http://127.0.0.1:5173'
$env:GALLERY_URL = 'http://127.0.0.1:5177'
npm --prefix e2e test -- tests/auth-login-keyboard.spec.ts
npm --prefix e2e test -- tests/gallery-analytics.spec.ts
~~~

테스트가 사용할 Chromium은 해당 환경에 설치되어 있어야 합니다. 로컬의 지원 브라우저가
이미 있다면 `E2E_BROWSER_EXECUTABLE`로 지정할 수 있습니다.
환경 설치나 로그인 등으로 실행하지 못하면 미실행 사유를 보고합니다.

## 격리 Browser E2E — 실제 SSO

Linux와 Docker에서 별도로 실행합니다. 현재 일반 CI workflow에는 이 Browser E2E
실행 step이 없습니다. Backend/Compose CI 통과와 Browser E2E 성공을 구분합니다.

~~~sh
sh scripts/test/run-phase9-e2e.sh
~~~

별도 Compose project·PostgreSQL volume·network·임시 Secret을 사용하고 종료 시 정리합니다.
E2E image의 기본 대상은 `tests/phase9.spec.ts`입니다. 위 UI mock 테스트를 기본 실행에
섞지 않습니다. 격리 환경의 test mail sink, Turnstile test 설정과 TOTP clock을 사용합니다.

- Email OTP signup → HR 로그인 → Approval SSO → central/back-channel logout
- 고정/이동 가능한 TOTP clock으로 로그인 → HR/Approval SSO
- Profile/username/email 변경 → 세션 폐기 → 재인증과 Hard Delete
- Admin/USER 권한 분리 → suspend/resume → email 재인증

이 스택은 기존 네 포털의 실제 흐름을 검증합니다. Gallery의 실제 Backend까지 연결한
Browser E2E는 포함하지 않습니다. Token/OTP/Secret 원문을 결과에 첨부하지 않습니다.

## Compose / Caddy와 CI

실제 .env 대신 저장소의 격리 fixture로 모델만 확인하는 예:

~~~sh
docker compose --env-file infra/test/phase8-prod-config.env config --quiet
docker compose --env-file infra/test/phase8-prod-config.env -f docker-compose.yml -f docker-compose.prod.yml config --quiet
~~~

현재 `.github/workflows/ci.yml`은 Backend 전체 build와 PostgreSQL 실행 확인,
다섯 Frontend test/lint/build, Secret·PII·서비스 경계 감사, Compose/image/Secret/health
검증을 수행합니다. Release와 운영 deploy는 별도 workflow입니다.

## API 문서와 과거 검증 자료

코드와 동기화되지 않는 수동 OpenAPI JSON 5개, 경로 이름 목록 검사와 문서 키워드 검사를
정리했습니다. API 동작은 Controller/Security·통합 테스트와 호출하는 Frontend 코드에서
확인합니다. 이는 API 전체 계약 일치 검증이 새로 생겼다는 뜻이 아닙니다.
springdoc 자동 명세와 Swagger UI는 도입하지 않았습니다.

Phase 검증표·구현 로그는 작성 당시 기록입니다. 현재 실행 결과로 재사용하지 않습니다.
문서의 실제 명령·링크·동작 설명을 변경 코드와 대조하고 필요한 부분만 갱신합니다.

## 검증 도구와 변경 확인

~~~sh
python -m unittest discover -s scripts/test -p 'test_report_junit_failures.py'
python scripts/test/test_audit_phase9_repository.py
python scripts/test/audit-phase9-repository.py
git diff --check
git status --short
~~~

감사 스크립트는 알려진 Secret 형태·개인정보 예시·저장소와 서비스 경계 회귀를 검사합니다.
정적 감사 통과를 완전한 보안 검증으로 표현하지 않습니다. 생성된 로그·브라우저 trace와
스크린샷은 Git에 넣지 않으며 공유 자료는 민감정보 포함 여부를 먼저 확인합니다.
