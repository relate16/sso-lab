# Backend 변경 기준

- JDK 21과 Gradle Wrapper를 사용한다. 기본 PATH의 Java가 다르면 `JAVA_HOME`부터 확인한다. JDK 다운로드 경로나 개인 PC의 도구 경로를 프로젝트 설정에 고정하지 않는다.
- 서비스는 Auth/Admin/HR/Approval/Gallery와 shared-infrastructure로 나뉜다. 공통화를 위해 서비스 구현 의존성을 추가하지 않는다. 정말 공유해야 하는 코드인지 사용처부터 확인한다.
- Service는 유스케이스와 트랜잭션, Repository는 영속성 조회를 맡는다. 단순 기능에 계층·인터페이스를 추가하지 말고 해당 서비스의 기존 패턴을 따른다.
- QueryDSL은 현재 Gallery에만 적용되어 있다. 다른 서비스로의 확장을 관련 없는 작업에 포함하지 않는다. Gallery 조회는 `gallery-server/QUERYDSL.md`를 따른다.
- API를 바꿀 때 Controller/DTO만 보지 말고 호출하는 Frontend adapter, Security 설정과 기존 테스트를 함께 확인한다. 자동 생성 OpenAPI나 Swagger UI는 현재 없다.
- Flyway는 서비스별 migration/history를 사용한다. 이미 적용된 migration은 수정하지 않고 다음 버전으로 추가한다. Entity 매핑과 실제 PostgreSQL 타입·제약을 함께 확인한다. H2 결과만으로 운영 호환성을 단정하지 않는다.

## 인증·세션 변경

- Auth: OTP/TOTP/Recovery의 만료·횟수 제한·일회성 소비·재전송과 일반화된 오류 응답을 유지한다. Enter/클릭 등 요청 진입점도 함께 본다.
- BFF: OIDC redirect allow-list, PKCE, CSRF, 세션 폐기와 back-channel logout 영향을 확인한다. HR/Approval/Admin/Gallery의 로그아웃 응답 방식이 모두 같다고 가정하지 않는다.
- Admin: UI 표시와 별개로 서버 권한 검사, 재인증, 마지막 활성 관리자 보호와 감사 기록을 유지한다.
- 인증·DB 변경에는 요구 동작을 검증하는 회귀 테스트를 추가한다. 구현 문자열이나 특정 클래스 배치를 그대로 복사한 검사는 동작 테스트를 대체하지 않는다.

## 로컬 검증

- 단위 테스트와 해당 H2 테스트를 실행한다. H2는 Gallery 조회 테스트에만 있으며 Auth는 PostgreSQL Testcontainers, Admin/HR/Approval BFF는 자체 DB 없는 모의 검증을 사용한다. PostgreSQL 자동 테스트는 CI에 맡긴다.
- Backend만 수정할 때 SSH로 운영 DB에 연결한 수동 검증을 필수 완료 조건으로 삼지 않는다. UI 변경이 함께 있으면 루트 지침의 실제 연결 확인 기준을 적용한다.
- 공유 DB 실행 도우미의 연결 승인은 자동 테스트를 운영 DB에서 돌리거나 임의의 운영 데이터를 변경하는 권한이 아니다. 자동 테스트의 datasource를 운영 DB로 바꾸지 않는다.
