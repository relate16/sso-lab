# SSO Lab

> 비밀번호 없는 한 번의 인증으로 관리자, HR, 전자결재 서비스를 이용하는 사내 통합인증 플랫폼

[![CI](https://github.com/relate16/sso-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/relate16/sso-lab/actions/workflows/ci.yml)

SSO Lab은 중앙 인증 서비스와 서비스별 BFF를 직접 구현해, 비밀번호 없이 로그인하고 여러 업무 서비스에 다시 인증하지 않고 접근하는 과정을 보여주는 프로젝트입니다. 단순 로그인 화면에 그치지 않고 사용자·권한 관리, 세션 폐기, 중앙 로그아웃, 보안 통제와 배포 자동화까지 하나의 흐름으로 구성했습니다. `Quiet Winter Gallery`는 이 인증 구조를 실제 공개 서비스와 관리자 Studio에 적용한 2D 가상 전시 모듈입니다.

**Live:** [Admin](https://today-sso-admin.duckdns.org) · [HR](https://today-sso-hr.duckdns.org) · [Auth](https://today-sso-auth.duckdns.org) · [Gallery](https://today-sso-gallery.duckdns.org)

> 별도의 공용 계정은 제공하지 않습니다. Auth에서 이메일 인증으로 직접 회원가입한 뒤 Passwordless 로그인과 HR SSO 기능을 체험할 수 있습니다. 일반 가입자는 `USER` 권한을 받으며, 관리자 기능은 아래 화면을 통해 확인할 수 있습니다. 개인 시연 서버이므로 점검 중에는 접속이 일시적으로 제한될 수 있습니다.

## SSO Lab - 한 눈으로 보는 SSO + Passwordless 인증

아래 예시는 **관리자 포털에서 로그인을 시작해 Email OTP 인증을 완료한 뒤, HR 포털에도 추가 인증 없이 접속하는 과정**입니다. Approval도 같은 중앙 인증과 SSO 구조를 사용합니다.

### 1. 관리자 포털에서 통합 로그인을 시작합니다

#### 관리자 포털 — 로그인 전

<p align="center">
  <img src="docs/images/demo/01-admin-login.png" width="900" alt="관리자 페이지 로그인 전 화면">
</p>

관리자 포털은 인증되지 않은 사용자에게 SSO 로그인만 안내합니다.

#### 인증 포털 — Passwordless 인증

<p align="center">
  <img src="docs/images/demo/02-passwordless-auth.png" width="900" alt="중앙 Auth의 Passwordless 로그인 화면">
</p>

관리자 포털에서 로그인 요청은 인증 포털로 이동하며 인증 수단으로는 Email OTP 또는 TOTP를 선택할 수 있습니다.

### 2. 이메일로 받은 일회용 인증 코드를 확인합니다

#### Email OTP 수신

<p align="center">
  <img src="docs/images/demo/03-email-otp-received.png" width="900" alt="이메일로 수신한 로그인 OTP">
</p>

사용자의 암호 대신 일회용 인증 코드를 발송합니다.

#### 6자리 인증 코드 입력

<p align="center">
  <img src="docs/images/demo/04-email-otp-verification.png" width="900" alt="Auth 화면에서 Email OTP를 입력하는 과정">
</p>

일회용 인증 코드를 입력 후, 로그인을 하면 서버에서 검증한 뒤 SSO 세션을 생성해 관리자 포털로 이동시킵니다.

### 3. 인증이 완료되면 관리자 기능을 사용할 수 있습니다

<p align="center">
  <img src="docs/images/demo/05-admin-sso-complete.png" width="900" alt="SSO 인증이 완료된 관리자 화면">
</p>

인증이 완료되었으므로 관리자 포털에서 관리자 기능을 사용할 수 있습니다.

### 4. 다른 서비스는 다시 인증하지 않고 이용합니다

#### HR 포털 — 로그인 전

<p align="center">
  <img src="docs/images/demo/06-hr-login.png" width="900" alt="HR 포털 로그인 전 화면">
</p>

HR 포털은 인증되지 않은 사용자에게 SSO 로그인만 안내합니다.

#### 기존 SSO Session으로 로그인 완료

<p align="center">
  <img src="docs/images/demo/07-hr-sso-complete.png" width="900" alt="추가 인증 없이 SSO가 완료된 HR 포털">
</p>

HR 포털에서 로그인 버튼 클릭 시, 이미 인증 포털에서 인증했으므로 OTP를 다시 입력하지 않고 HR 포털에 로그인이 됩니다.

## 핵심 기능

| 기능 | 사용자에게 제공하는 경험 |
|---|---|
| Passwordless 로그인 | 비밀번호 대신 Email OTP 또는 인증 앱의 TOTP로 로그인합니다. |
| 통합 로그인(SSO) | Admin에서 인증한 뒤 HR·Approval에 접속하면 추가 로그인 없이 연결됩니다. |
| 계정 보안 | Recovery Code, 이메일 변경 인증, 사용자 정지와 중요 작업 재인증을 제공합니다. |
| 관리자 기능 | 사용자, Role, 계층형 Group과 계정 상태를 중앙에서 관리합니다. |
| 내 세션 관리 | 로그인된 기기를 확인하고 본인이 선택한 세션을 종료할 수 있습니다. |
| 통합 로그아웃 | Auth Session뿐 아니라 연결된 BFF Session과 OAuth Token까지 함께 폐기합니다. |
| 감사 추적 | 관리자 작업, 사용자 정보 변경, TOTP 해제 등 중요 이벤트를 추적합니다. |

HR과 Approval은 SSO를 사용하는 업무 Client의 예시입니다. 이 프로젝트의 핵심은 업무 데이터 자체가 아니라 **서비스가 분리되어 있어도 중앙 인증과 보안 경계를 일관되게 유지하는 구조**에 있습니다.

## Quiet Winter Gallery

`Quiet Winter Gallery`는 **개인 작품을 온라인으로 전시하고 직접 관리할 공간이 필요해 SSO Lab에 추가 개발한 서비스**입니다. 방문자는 로그인 없이 작품을 감상하고 문의할 수 있으며, 관리자는 기존 중앙 Auth의 OIDC SSO를 통해 Studio에 접속합니다.

아래 화면은 **공개 작품 감상 → 전시 공간 탐색 → 중앙 인증을 통한 Studio 접속과 작품 관리** 흐름입니다.

### 1. 로그인 없이 공개 작품을 둘러봅니다

<p align="center">
  <img src="docs/images/gallery/gallery-home.png" width="850" alt="최근 공개 작품 캐러셀과 전시 벽면을 보여주는 갤러리 홈">
</p>

홈에서는 최근 공개 작품을 캐러셀로 탐색하고, 최대 4점을 전시 벽면에서 함께 감상할 수 있습니다.

### 2. 작품을 확대하고 설명과 정보를 확인합니다

<p align="center">
  <img src="docs/images/gallery/gallery-lightbox.png" width="850" alt="작품 이미지와 설명, 전시장에서 보기 및 문의 버튼이 있는 라이트박스">
</p>

작품 목록에서 검색·필터·정렬로 작품을 찾고, 라이트박스에서 이미지를 확대하거나 설명·재료·크기를 확인할 수 있습니다. 선택한 작품의 전시 공간으로 이동하거나 작품 문의를 남길 수 있습니다.

### 3. 전시 공간에서 작품의 크기와 액자를 살펴봅니다

<p align="center">
  <img src="docs/images/gallery/gallery-scene.png" width="850" alt="전시 벽면에 걸린 작품과 설명, 확대·축소 및 다른 작품 탐색 기능">
</p>

작품의 실측 크기를 벽면 기준의 상대 크기에 반영하고, 액자와 벽면 설명을 함께 배치했습니다. 확대·축소와 작품 전환을 제공하며, 서로 다른 세 개의 2D Scene에서 감상할 수 있습니다.

### 4. 작품 관리는 기존 중앙 인증을 거쳐 이용합니다

#### Artist Studio — 관리자 로그인 시작

<p align="center">
  <img src="docs/images/gallery/gallery-button-to-auth.png" width="850" alt="홈 하단의 Artist Studio 로그인 진입 링크">
</p>

하단의 **Artist Studio**를 선택하면 로그인 상태를 확인하고, 인증이 필요한 경우 기존 SSO Auth 포털로 이동합니다.

#### 인증 포털 — Passwordless 인증

<p align="center">
  <img src="docs/images/gallery/gallery-auth.png" width="850" alt="갤러리 Studio 접속을 위해 중앙 Auth에서 Email OTP로 인증하는 화면">
</p>

갤러리도 Admin·HR과 같은 중앙 인증을 사용합니다. 화면은 Email OTP 인증 예시이며 TOTP도 선택할 수 있습니다. 이미 유효한 중앙 SSO 세션이 있으면 추가 OTP 입력 없이 인증을 이어갑니다.

#### Artist Studio — 인증 후 작품 관리

<p align="center">
  <img src="docs/images/gallery/gallery-admin.png" width="850" alt="인증된 관리자가 작품 등록·수정·공개 순서를 관리하는 Artist Studio">
</p>

인증 후 서버에서 `ROLE_ADMIN` 권한을 확인한 사용자만 Studio에 접근할 수 있습니다. 작품과 이미지의 등록·수정, 공개 순서 조정, 작품 보관·복원, 문의 상태 관리와 조회 통계를 제공합니다.

판매 상태와 가격은 작품 안내와 문의를 위한 정보이며 결제·주문·배송 기능은 포함하지 않습니다.

공개 갤러리는 [Quiet Winter Gallery](https://today-sso-gallery.duckdns.org)에서, 로컬에서는 `http://127.0.0.1:5177`에서 확인할 수 있습니다. 자세한 설계는 [Gallery Architecture](docs/gallery/ARCHITECTURE.md)를 참고하세요.

## 사용자 관점의 SSO 흐름

```mermaid
sequenceDiagram
  autonumber
  actor User as 사용자
  participant Admin as Admin 서비스
  participant Auth as 중앙 Auth
  participant Mail as Email / 인증 앱
  participant HR as HR 서비스

  User->>Admin: Passwordless SSO 로그인
  Admin->>Auth: Authorization Code + PKCE 요청
  Auth->>Mail: Email OTP 발송 또는 TOTP 검증
  User->>Auth: 인증 코드 제출
  Auth-->>Admin: Authorization Code
  Admin->>Auth: 서버 간 Token 교환
  Admin-->>User: 관리자 Session 생성
  User->>HR: HR 포털 접속
  HR->>Auth: SSO 인증 요청
  Auth-->>HR: 기존 Auth Session으로 즉시 승인
  HR-->>User: 추가 인증 없이 HR Session 생성
```

Email OTP와 TOTP는 선택 가능한 Passwordless 인증 방식입니다. 둘을 동시에 요구하는 strict MFA는 아니며, Recovery Code는 일반 로그인 수단이 아니라 TOTP 복구에만 사용합니다.

## 기술 아키텍처

```mermaid
flowchart TB
  User[Browser] -->|HTTPS| Caddy[Caddy Reverse Proxy]

  subgraph Web[React Web]
    AuthWeb[Auth Web]
    AdminWeb[Admin Web]
    HRWeb[HR Web]
    ApprovalWeb[Approval Web]
    GalleryWeb[Gallery Web]
  end

  subgraph Backend[Spring Boot]
    Auth[Auth Server<br/>OIDC Provider · Identity]
    Admin[Admin BFF]
    HR[HR BFF]
    Approval[Approval BFF]
    Gallery[Gallery BFF · Public API · Studio]
  end

  Caddy --> AuthWeb
  Caddy --> AdminWeb
  Caddy --> HRWeb
  Caddy --> ApprovalWeb
  Caddy --> GalleryWeb
  Caddy --> Auth
  Caddy --> Admin
  Caddy --> HR
  Caddy --> Approval
  Caddy --> Gallery

  AuthWeb -->|same-origin API| Auth
  AdminWeb -->|same-origin API| Admin
  HRWeb -->|same-origin API| HR
  ApprovalWeb -->|same-origin API| Approval
  GalleryWeb -->|same-origin API| Gallery

  Admin -->|OIDC + Internal Admin API| Auth
  HR -->|OIDC| Auth
  Approval -->|OIDC| Auth
  Gallery -->|Studio OIDC| Auth
  Auth -.->|signed Back-Channel Logout| Admin
  Auth -.->|signed Back-Channel Logout| HR
  Auth -.->|signed Back-Channel Logout| Approval
  Auth -.->|signed Back-Channel Logout| Gallery
  Auth -->|JPA · Flyway| DB[(PostgreSQL<br/>auth schema)]
  Gallery -->|JPA · Flyway| GalleryDB[(PostgreSQL<br/>gallery schema)]
  Gallery -->|original · web · thumbnail| Storage[(Gallery image volume)]
```

- 외부 요청은 Caddy의 HTTPS endpoint로만 진입합니다.
- Admin/HR/Approval/Gallery Studio는 Authorization Code + PKCE S256를 사용하는 confidential BFF입니다.
- Access/Refresh Token은 Browser Storage가 아니라 각 BFF의 서버 Session에 보관합니다.
- Identity 데이터와 `auth` schema에는 Auth Server만 직접 접근합니다. 다른 서비스는 OIDC Claim, UserInfo 또는 Internal API 경계를 사용합니다.
- `/internal/**`, Backend `8080`, PostgreSQL `5432`, Caddy Admin API는 외부에 공개하지 않습니다.

상세한 서비스 경계와 향후 schema ownership 정책은 [Architecture](docs/ARCHITECTURE.md)를 참고하세요.

## 구현 범위

### Auth / 사용자

- Signup Email OTP와 Login Email OTP
- TOTP 등록·로그인·해제와 Recovery Code 재발급/사용
- Profile 조회, username 변경, 새 Email OTP 기반 email 변경
- 사용자 본인의 세션 목록 조회와 개별 종료
- fresh re-authentication 기반 Hard Delete
- SUSPENDED 사용자 인증 및 기존 Session 차단

### OIDC / SSO / Logout

- Spring Authorization Server 기반 OIDC Provider
- Authorization Code Flow + PKCE S256
- ID Token, Access Token, Refresh Token rotation, UserInfo와 Role/Group Claim
- exact redirect URI와 exact post-logout redirect URI
- RP-Initiated Logout, 서명된 Back-Channel Logout, Global Logout
- Global Logout 시 Auth/BFF Session과 OAuth authorization/token 동시 폐기

### Admin

- 서버에서 검증된 `ADMIN` Role 기반 접근 제어
- 사용자 조회, Suspend/Resume, Role과 계층형 Group 관리
- Email OTP/TOTP 기반 관리자 fresh re-authentication
- Bootstrap Admin one-shot claim과 마지막 ACTIVE ADMIN 보호
- actor/target/source/trace를 포함한 Admin·Security Audit

### Gallery

- 로그인 없이 공개 작품 Home/Works/About/Scene Viewer와 CSRF 보호 문의 제공
- Gallery 전용 OIDC client와 서버 측 `ROLE_ADMIN` 검증으로 Studio 보호
- 작품 CRUD, 공개/추천/판매 상태/가격/액자/순서 및 문의 상태 관리
- 다중 이미지 구조, 대표 이미지 선택, 원본·web·thumbnail 분리 저장
- MIME/decode/크기/pixel 검증, SVG 거부, UUID storage key와 경로 이탈 방지

## Security Highlights

| 영역 | 적용 내용 |
|---|---|
| 개인정보 | Email AES-256-GCM 암호화, 별도 HMAC-SHA256 lookup key |
| 인증정보 | OTP HMAC, TOTP AES-256-GCM, Recovery Code Argon2id hash |
| OAuth/OIDC | 비대칭 RSA 서명, PKCE S256, Refresh Token rotation, exact URI 검증 |
| Browser | Secure/HttpOnly/SameSite=Lax host-only cookie, CSRF 유지, Token Storage 금지 |
| Abuse 방어 | OTP 재발송·시도 제한, Rate Limit, Cloudflare Turnstile, Enumeration 완화 |
| 운영 Secret | SecretProvider와 Docker Secret, 목적별 key 분리, log redaction |
| Gallery | Public/Studio API 분리, 저장 XSS 방어, 업로드 재인코딩, 문의 개인정보 log 금지 |
| 네트워크 | Caddy trusted proxy, 외부 공개 port 최소화, Identity DB 직접 접근 제한 |

위협 모델과 상세 정책은 [Security](docs/SECURITY.md)를 참고하세요.

## 기술 스택

| 영역 | 기술 |
|---|---|
| Backend | Java 21, Spring Boot 4.1, Spring Security, Spring Authorization Server, Spring Session |
| Frontend | React 19, TypeScript, Vite 8 |
| Data | PostgreSQL 17, Flyway, JPA |
| Infra | Docker Compose, Caddy, DuckDNS, GHCR |
| Test | JUnit, PostgreSQL Testcontainers, Node Test Runner, Playwright Chromium |
| CI/CD | GitHub Actions, immutable image publish, protected Production deployment |

## 테스트와 배포 품질

GitHub Actions는 Pull Request와 `main` push에서 다음을 자동 검증합니다.

- 다섯 Backend 전체 Gradle build와 PostgreSQL Testcontainers
- 다섯 Frontend의 unit test, lint, production build
- JUnit 결과 집계와 PostgreSQL 테스트의 실제 실행 확인
- Secret·PII·Browser Storage·서비스 경계 Audit
- Production Compose rendering, Docker image build, Secret mount와 health

Release workflow는 기존 tag를 덮어쓰지 않는 immutable GHCR image 10개를 생성합니다. Production 배포는 별도의 수동 workflow와 GitHub `production` Environment 승인을 통과해야 하며, 기존 서버의 `.env`와 Docker Secret을 GitHub로 복사하지 않습니다.

- [Test Guide](docs/TEST_GUIDE.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Phase 9 Traceability](md/PHASE9_TEST_DOCS_TRACEABILITY.md)

## Codex와 함께 개발하기

공통 작업 기준은 [AGENTS.md](AGENTS.md), Backend·Frontend와 Gallery의 차이는 해당
하위 지침에서 관리합니다. 변경 검증에는 [sso-lab-verify](.agents/skills/sso-lab-verify/SKILL.md)를
사용합니다. 현재 도구의 기본 하네스와 기존 테스트·CI를 활용하며 별도 에이전트 실행기를
추가하지 않습니다. 로컬 검증과 CI 검증을 구분하고, Docker 없는 PC에서 스킵된 DB 테스트는
통과로 보고하지 않습니다. 실제 명령과 검증 범위는 [Test Guide](docs/TEST_GUIDE.md)를 참고합니다.
UI 수동 확인은 기존 SSH tunnel과 운영 DB에 연결한 로컬 Backend·Frontend를 사용합니다.
운영 데이터 변경은 사전에 확인받으며, 이 연결을 데이터 생성·삭제 자동 테스트에 사용하지 않습니다.

다음 실제 기능 개발에 적용한 뒤 재작업·불필요한 변경·검증 누락·시간을 보고 조정합니다.
과거 Phase 문서는 당시 기록이며 현재 구현이나 운영 상태의 증거가 아닙니다.

## 실행하기

### Frontend 일괄 실행

Repository root에서 전역 npm package 없이 다섯 Vite 개발 서버를 함께 실행할 수 있습니다.

```powershell
npm ci
npm run dev:all
```

| 서비스 | Local Frontend |
|---|---|
| Auth | `http://127.0.0.1:5173` |
| Admin | `http://127.0.0.1:5174` |
| HR | `http://127.0.0.1:5175` |
| Approval | `http://127.0.0.1:5176` |
| Gallery | `http://127.0.0.1:5177` |

```powershell
npm run test:all
npm run lint:all
npm run build:all
```

Backend와 Secret 준비, 격리된 local DB, SSH tunnel을 이용한 선택적 shared DB mode는 [Local Setup](docs/LOCAL_SETUP.md)을 따릅니다. 개발 proxy는 same-origin 요청과 CSRF를 유지하고 `/internal/**`를 차단하며, Vite와 Backend 모두 기본적으로 `127.0.0.1`에만 bind됩니다.

## Repository 구조

```text
backend/                 Auth/Admin/HR/Approval/Gallery 및 shared infrastructure
frontend/                다섯 React Web과 공통 Vite 개발 설정
docs/images/demo/        README용 SSO 화면 흐름
AGENTS.md                Codex 공통 작업 기준 (하위 디렉터리에 세부 지침)
.agents/skills/          프로젝트 전용 변경 검증 스킬
e2e/                     Playwright Browser E2E
infra/                   Docker/Caddy/test configuration
scripts/                 local 실행과 보안·인프라 검증 자동화
docs/                    아키텍처·운영·보안·개발 가이드
md/                      Master Specification 및 Phase 기록
docker-compose*.yml      local, production, isolated E2E 구성
```

## Future Work — 설계상 제한과 향후 과제

- v1은 Email OTP 또는 TOTP 중 하나를 사용하는 Passwordless multi-method 인증이며 strict MFA는 아닙니다.
- Rate Limit과 일부 Session 상태는 단일 Auth Server instance 전제입니다.
- Back-Channel Logout 전송은 bounded best-effort이며 durable outbox/retry는 후속 범위입니다.
- 향후 strict MFA/step-up authentication, 다중 instance, managed Secret/DB, key rotation 자동화와 observability를 확장할 수 있습니다.
