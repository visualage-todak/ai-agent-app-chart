# AI Agent App Chart

Claude·Codex·Cursor가 만든 앱, 누가 1위? 🔥

Threads와 X에서 자랑하던 AI 에이전트 제작 앱들을 한 차트에 모아 순위전을 여는
빌보드 스타일 랭킹 페이지입니다. 하트 하나로 순위가 뒤집히고, 60초마다 전원이
같은 순위를 봅니다. 누구나 자기 앱을 등록해 NEW로 데뷔시킬 수 있습니다.

- 라이브: https://ai-agent-app-chart.vercel.app
- 수집 항목 119개 + 공개 등록 항목 전부 표시 (100위에서 자르지 않음)

## 구성

| 파일 | 설명 |
|---|---|
| `index.html` | 차트 페이지 (빌드 산출물, `build.py`가 생성) |
| `build.py` | `data.json` + `covers_ok.json`으로 `index.html` 생성 |
| `fetch_covers.py` | 레포에 없는 `covers/*.jpg`를 원문 og:image에서 복원 |
| `data.json` | 수집 항목 스냅샷 (앱명·아이디·에이전트·원문 URL·기본 좋아요) |
| `covers/` | 원문 게시물 og:image 썸네일 (없는 항목은 이니셜 커버) |
| `api/likes.js` | 공유 좋아요 카운터 + 등록 항목 목록 반환 (CDN 캐시 30초) |
| `api/like.js` | POST {id} 좋아요 증가 |
| `api/register.js` | 공개 등록 POST / 관리자 삭제 DELETE |
| `api/postlikes.js` | 원문 게시물 좋아요 재수집 (Threads embed / X syndication, 1시간 캐시) |
| `api/_shared.js` | 수집 항목 id·원문 URL 목록, Blob 저장소 헬퍼 |
| `invites.html` | AI 에이전트 초대권 나눔 페이지 (정적) |
| `api/invites.js` | 초대권 목록 GET / 올리기 POST / 관리자 삭제 DELETE |
| `api/invite-action.js` | POST {id, action: used\|dead} 사용·안 됨 신고 카운터 |
| `api/_invites.js` | 초대권 서비스·공식 도메인 목록, Blob(`invites/<id>.json`) 헬퍼 |
| `deploy.py` | 메인테이너용 배포 스크립트 |

표시 좋아요 = max(수집 시점 좋아요, 원문에서 다시 가져온 좋아요) + 공유 카운터.
공유 좋아요는 무료 [Abacus](https://abacus.jasoncameron.dev) 카운터, 등록 항목은
Vercel Blob(`entries/<id>.json` 파일 하나씩)에 저장합니다. 중복 좋아요 방지는
기기(localStorage) 기준입니다.

## 환경변수

비밀값은 코드에 없습니다. 아래 값을 로컬 `.env.local`이나 Vercel 프로젝트
Settings > Environment Variables에 설정하세요 (`.env.example` 참고).

| 변수 | 용도 |
|---|---|
| `ABACUS_NAMESPACE` | 공유 좋아요 카운터 네임스페이스 (운영 값은 비공개 유지) |
| `ADMIN_KEY` | 등록 항목 관리자 삭제 키 (`x-admin-key` 헤더) |
| `BLOB_READ_WRITE_TOKEN` | Vercel Blob 스토어 연결 시 자동 주입 |
| `VERCEL_TEAM_ID` | `deploy.py` 사용 시에만 필요 |

> ⚠️ `ABACUS_NAMESPACE`가 설정되지 않은 상태로 재배포하면 공유 좋아요가
> 0으로 보이거나 좋아요가 실패합니다. 재배포 전에 Vercel 환경변수부터
> 설정하세요.

## 로컬 실행

```bash
python3 fetch_covers.py   # 커버 이미지 복원 (아래 참고, 최초 1회)
python3 build.py          # index.html 재생성
npx vercel dev            # serverless 함수 포함 로컬 실행 (.env.local 필요)
```

> 커버 이미지 104개(`covers/*.jpg`)는 업로드 방식 제한으로 레포에 들어
> 있지 않습니다. clone 직후에는 이니셜 커버만 보이므로,
> `python3 fetch_covers.py`를 한 번 실행해 원문 게시물 og:image에서
> 커버를 복원한 뒤 `python3 build.py`로 다시 빌드하세요. 이미 있는
> 파일은 건드리지 않고, 실패한 id는 끝에 목록으로 알려줍니다.

정적 화면만 보려면 `index.html`을 브라우저로 열어도 되지만, 좋아요·등록
API는 동작하지 않습니다.

## 자동 배포 (GitHub Actions)

`main`에 병합되면 `.github/workflows/deploy.yml`이 자동으로 썸네일 복원 → `build.py` → `deploy.py`를 실행해 Vercel에 배포합니다.
처음 한 번만 저장소 **Settings → Secrets and variables → Actions**에 아래 두 값을 넣으면 됩니다.

| 이름 | 값 |
|---|---|
| `VERCEL_TOKEN` | https://vercel.com/account/tokens 에서 만든 토큰 |
| `VERCEL_TEAM_ID` | Vercel 팀 ID (기존 `deploy.py`에 쓰던 값) |

썸네일(`covers/`)은 레포에 없어서, 배포 때마다 지금 운영 중인 사이트에서 받아 옵니다. 실패한 썸네일은 이니셜 커버로 보입니다.
Actions 탭의 'Deploy to Vercel'에서 'Run workflow'로 수동 배포도 할 수 있습니다.

**수동 배포 주의:** `main`에 병합하면 자동 배포되므로 손으로 `deploy.py`를 돌릴 필요가 없습니다. 꼭 돌려야 한다면 먼저 `git pull`로 최신 `main`을 받으세요. 예전 사본으로 배포하면 최근 변경이 사이트에서 사라집니다.

## 배포

Vercel 프로젝트 `ai-agent-app-chart`에 배포합니다. GitHub 레포를 Vercel에
연결하면 push 시 자동 배포되고, 메인테이너는 `python3 build.py && python3 deploy.py`로도
배포할 수 있습니다.

수집 항목을 갱신할 때는 `data.json`과 `api/_shared.js`의 `IDS`·`BASE_URLS`·`POSTS`를
함께 맞추고, 새 항목 커버는 원문 og:image로 채웁니다(없으면 이니셜 커버).

## 기여 방법

1. 이 레포를 fork하고 브랜치를 만듭니다.
2. 화면 문구·디자인은 `build.py` 템플릿을 고친 뒤 `python3 build.py`로
   `index.html`을 재생성해 함께 커밋합니다.
3. 새 앱 제보는 사이트의 "🚀 내 앱도 차트에 올리기" 등록 폼을 이용하거나,
   실제 Threads/X 원문 URL과 함께 이슈로 남겨주세요. 검증된 게시물만
   수집 목록에 넣습니다.
4. 비밀값(토큰·키·네임스페이스)은 절대 커밋하지 마세요. `.env*`는
   `.gitignore`에 들어 있습니다.

## 관리자 삭제

관리자 삭제는 파일을 지우지 않고 Blob의 `hidden/<id>.json`으로 옮깁니다. 되살리려면 그 파일을 `entries/<id>.json`으로 다시 옮기면 됩니다.
등록 목록을 읽다가 일부가 실패하면 `/api/likes`가 `registeredComplete: false`를 주고, 페이지는 이미 보이던 등록 앱을 지우지 않습니다.

등록 항목 id는 `/api/likes` 응답의 `registered` 배열에서 확인합니다.

```bash
curl -X DELETE "https://ai-agent-app-chart.vercel.app/api/register?id=<id>" \
  -H "x-admin-key: $ADMIN_KEY"
```

초대권 id는 `/api/invites` 응답의 `invites` 배열에서 확인합니다.

```bash
curl -X DELETE "https://ai-agent-app-chart.vercel.app/api/invites?id=<id>" \
  -H "x-admin-key: $ADMIN_KEY"
```

초대권은 남은 횟수를 다 쓸 때까지 목록에 남습니다(올린 사람이 만료일을 정한 경우엔 그날까지). '안 돼요' 신고는 숨기지 않고 티켓에 경고로 보여 주며, 잘못된 초대권은 관리자 삭제로 내립니다.
초대 링크는 `api/_invites.js`의 `SERVICES`에 적힌 공식 도메인만 받고('기타'는 https 도메인 주소면 받되 단축 주소·메신저·파일·결제 링크·IP 주소는 거절하고 화면에 "확인 안 된 주소"로 표시), 판매·거래로 보이는 문구는 거절합니다.
새 서비스는 `SERVICES`에 이름과 공식 도메인을 추가하면 됩니다.

### 남은 횟수 고치기

초대권을 올릴 때 수정 비밀번호(숫자 4~8자리)를 정하면, 티켓의 '남은 횟수 고치기'에서 실제 남은 횟수로 바꿀 수 있습니다(`PATCH /api/invites {id, left, pin}`, IP당 시간당 10회).
올린 기기에는 수정 열쇠(`ownerToken`)가 저장돼 비밀번호 없이도 고칠 수 있습니다. 비밀번호·열쇠는 해시로만 저장하고 목록 응답에는 내보내지 않습니다. 환경변수 `SEED_PIN`은 운영자 비밀번호로, `invites.html#manage`(페이지 맨 아래 '운영자 수정')에서 모든 초대권을 고칠 수 있습니다. `x-admin-key`로도 모든 초대권을 고칠 수 있습니다.
'코드 복사'와 '초대 링크 열기'는 기기당 한 번씩 '가져감'으로 세어 티켓에 표시합니다(남은 횟수는 줄이지 않음).

## 한계

- 공개 등록이라 스팸이 올라올 수 있습니다. 도메인 검증(threads.com/x.com),
  중복 원문 차단, IP당 시간당 5개 rate limit으로 완화하고 있습니다.
- Abacus/Blob 무료 한도를 넘거나 서비스가 중단되면 공유 좋아요·등록 조회가
  막힐 수 있습니다.
- 원문 좋아요 재수집은 최대 1시간 캐시라 즉시 반영되지 않습니다.
