# Gallery Backend

- 동적·복합 조회와 통계 읽기는 Repository의 QueryDSL 구현에 둔다. 단순 저장·삭제·ID 조회는 JpaRepository를 유지한다. 자세한 규칙은 `QUERYDSL.md`를 읽는다.
- `ArtworkViewService`의 PostgreSQL 원자적 중복 판정·이벤트 저장 SQL은 의도된 예외다. 일반 조회를 추가 SQL로 늘리거나 동시성 보장 없이 JPA 조회 후 저장으로 바꾸지 않는다.
- 공개 조회는 published와 archivedAt을 함께 검사한다. 작품 삭제는 archive이며 문의·통계 보존과 복원을 고려한다.
- 통계의 쿠키 식별·화면별 30분 중복 제거와 원본 IP 기록은 별도 목적이다. 관리자 제외, Asia/Seoul 날짜 경계, 공개 응답에서 IP 비노출을 유지한다. 수집·보관 정책을 임의로 바꾸지 않는다.
- H2 조회 계약은 유지한다. Entity 기반 테이블에서 빠른 로컬 조회 검증을 하고, CI의 PostgreSQL Testcontainers는 실제 Flyway migration·INET/CHAR 매핑·native SQL·GROUP BY 호환성을 확인한다. 운영 DB를 이 테스트들의 실행 대상으로 사용하지 않는다.
