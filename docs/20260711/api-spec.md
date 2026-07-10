# Mini SNS API 명세

## 1. 모바일 인증 상태

앱은 최초 실행 시 `게스트 세션`을 발급한다. 비회원은 게스트 access token으로 게시글 미리보기만 볼 수 있다. 그리고 하루 3번만 블러된 미리보기를 실제로 열어볼 수 있다.

| 인증 상태 | 서버 상태 | 기능 |
| --- | --- | --- |
| `GUEST` | `guestSessionId`로 식별하는 게스트 세션 | 회원가입, 로그인, 게시글 미리보기 |
| `MEMBER` | 사용자 계정과 회원 refresh token 레코드. 별도 회원 세션 없음 | 전체 피드·상세, 게시글, 댓글, 좋아요, 마이페이지 |

### 세션 흐름

1. 토큰이 없으면 `POST /sessions/guest`를 호출한다.
2. 게스트 access token으로 `GET /posts/previews`를 호출한다. 서버는 성공한 조회 횟수와 반환한 게시글을 해당 게스트 세션에 기록한다.
3. 앱 재실행 시 저장한 refresh token을 사용한다. 게스트 refresh token이면 같은 게스트 세션을 복원하고, 회원 refresh token이면 서버가 token hash로 사용자를 식별해 회원 토큰을 갱신한다.
4. 가입·로그인 성공 시 회원 refresh token 레코드를 생성하고 회원 access/refresh token을 발급한 뒤 기존 `GUEST` 세션을 폐기한다.
5. 로그아웃 시 회원은 해당 refresh token 레코드를 폐기한다. 앱은 저장된 토큰을 삭제하고 새 게스트 세션을 만든다.

## 2. 저장 원칙

- access token은 앱 메모리에, refresh token은 Android DataStore에 저장한다.
- 엑세스 토큰은 만료시간을 아주 짧게 잡아서 탈취되어도 비교적(?) 괜찮지만 refresh token은 아주아주 잘 관리되어야한다. 이부분은 따로 이번 스터디말고 개인 블로그 포스팅으로 정리해보겠습니다!
- 게스트 access JWT는 `guestSessionId`와 `role=GUEST`를, 회원 access JWT는 `sub=userId`와 `role=MEMBER`를 포함한다.
- 회원 refresh token 원문은 서버에 저장하지 않고 다음 내부 레코드로 관리한다? 

질문 : 어 어차피 이 테이블에 만료시각이 있을거면 뭐하러 payload는 왜 필요하지? 그냥 안 겹치는 랜덤 문자열이어도 될 것 같다.


| 필드 | 설명 |
| --- | --- |
| `id` | 서버 내부 PK. 클라이언트 응답이나 access JWT에 포함하지 않음 |
| `userId` | access token을 발급할 회원 ID |
| `tokenHash` | refresh token의 단방향 hash |
| `expiresAt` | refresh token 만료 시각 |
| `revokedAt` | 로그아웃 등으로 폐기한 시각. 활성 상태에서는 `null` |


## 3. API 목록

### 세션과 인증

| Method | Path | 설명                    |
| --- | --- |---------------------------------------------------|
| `POST` | `/sessions/guest` | 게스트 세션과 토큰 발급                                     |
| `POST` | `/sessions/refresh` | 게스트 세션 복원 또는 회원 refresh token 회전과 access token 갱신 |
| `POST` | `/sessions/logout` | 게스트 세션 또는 회원 refresh token 레코드 폐기                 |
| `POST` | `/auth/signup` | 계정 생성과 회원 토큰 발급 후 게스트 세션 폐기                       |
| `POST` | `/auth/login` | 로그인과 회원 토큰 발급 후 게스트 세션 폐기                         |

- 회원가입 본문: `email`, `nickname`, `password`
- 로그인 본문: `email`, `password`
- 갱신·로그아웃 본문: `refreshToken` (`logout`은 반복 요청도 `204`)
- 
### 게스트 세션 발급

**요청**

```http
POST /sessions/guest
```

요청 본문은 없다.

**응답**

```json
{
  "guestSessionId": "2e16c458-32d0-4e68-95e1-75ec4023a3a2",
  "sessionType": "GUEST",
  "accessToken": "eyJhbGciOi...",
  "refreshToken": "rt_guest_8f4a..."
}
```

토큰 발급·갱신 응답에는 `expiresIn`과 `tokenType`을 포함하지 않는다. 게스트 refresh token으로 `POST /sessions/refresh`를 호출하면 활성 상태인 같은 `GUEST` 세션의 `guestSessionId`, `sessionType`과 갱신된 토큰을 반환한다.

### 로그인

**요청**

```http
POST /auth/login
```

```json
{
  "email": "jiwoo@example.com",
  "password": "password123!"
}
```

**응답**

```json
{
  "accessToken": "eyJhbGciOi...",
  "refreshToken": "rt_member_91bc...",
  "user": {
    "id": 7,
    "email": "jiwoo@example.com",
    "nickname": "jiwoo"
  }
}
```

로그인 요청에는 게스트 access token을 사용한다. 로그인 또는 회원가입에 성공하면 서버는 내부 `refresh_tokens` 레코드를 생성하고 `sub=userId`, `role=MEMBER`인 access JWT와 refresh token을 반환한다. 내부 레코드의 `id`는 응답하지 않는다. 이후 기존 게스트 세션과 그 access/refresh token을 모두 폐기한다. 인증에 실패한 경우 게스트 세션은 유지한다.
### 사용자와 게시글
- 최신 게시글 일부만 미리보기 API
- 내 정보 조회 API
- 내 게시글 조회 API
- 전체 피드 조회 API
- 게시글 작성, 수정, 삭제 API
- 게시글 상세 조회 API

### 댓글과 좋아요
- 댓글 목록 조회 API 
- 댓글 작성, 삭제 API
- 좋아요 추가
- 좋아요 삭제 API
-

## 4. 게시글 조회 범위

### 비회원 미리보기

**요청**

```http
GET /posts/previews
Authorization: Bearer {guestAccessToken}
```

- `GUEST` access token이 필요하며, 토큰의 `guestSessionId`를 조회 이력과 일일 횟수의 기준으로 사용한다.
- 한 번에 게시글을 최대 6개 제공한다.
- 
- `contentPreview`는 최대 80자다.

**응답**

```json
{
  "items": [
    {
      "id": 101,
      "thumbnailUrl": "https://cdn.example.com/posts/101-thumbnail.jpg",
      "contentPreview": "오늘 한강 산책",
      "author": {
        "nickname": "jiwoo"
      },
      "createdAt": "2026-07-11T04:30:00Z"
    }
  ],
  "hasMore": true,
  "requiresLogin": true,
  "quota": {
    "limit": 3,
    "remaining": 2,
    "resetAt": "2026-07-12T00:00:00+09:00"
  }
}
```

