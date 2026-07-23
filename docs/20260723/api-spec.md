# Mini SNS API 명세

## 핵심 정책

| 구분 | GUEST | MEMBER |
| --- | --- | --- |
| 이용 범위 | 게시글 조회·좋아요 | 전체 기능 |
| 식별 기준 | Opaque `guestToken` | `userId` |
| 좋아요 저장 | 게스트 세션에 저장 | 회원 계정에 저장 |

- 앱 최초 실행: 게스트 토큰 발급
- 회원가입 성공: 게스트 좋아요를 회원 계정으로 이전
- 이전 완료 후: 회원 토큰 발급 및 게스트 세션 폐기
- 로그아웃: 회원 토큰 폐기 후 새 게스트 세션 발급

## 게스트 API

`/guest`는 게스트 전용 네임스페이스다.

| Method | Path | Body | 설명 |
| --- | --- | --- | --- |
| `POST` | `/guest/sessions` | 없음 | 게스트 세션·토큰 생성 |
| `GET` | `/guest/posts` | 없음 | 게시글 목록 조회 |
| `GET` | `/guest/posts/{postId}` | 없음 | 게시글 상세 조회 |
| `PUT` | `/guest/posts/{postId}/like` | 없음 | 좋아요 설정 |
| `DELETE` | `/guest/posts/{postId}/like` | 없음 | 좋아요 취소 |

### 게스트 세션 생성

```http
POST /guest/sessions
```

```json
{
  "guestToken": "gst_8f4a..."
}
```

- `guestToken`은 JWT가 아닌 예측 불가능한 Opaque Token이다.
- 서버에는 토큰 원문 대신 hash를 저장한다.
- 이후 `/guest/**` 요청은 `Authorization: Bearer {guestToken}`을 사용한다.

## 회원 인증·세션 API

| Method | Path | Body | 설명 |
| --- | --- | --- | --- |
| `POST` | `/sessions/refresh` | `refreshToken` | 토큰 갱신 |
| `POST` | `/sessions/logout` | `refreshToken` | 토큰 폐기, 반복 요청도 `204` |
| `POST` | `/auth/signup` | `email`, `nickname`, `password` | 가입·좋아요 이전 후 회원 토큰 발급 |
| `POST` | `/auth/login` | `email`, `password` | 로그인 후 회원 토큰 발급 |

### 회원가입

```http
POST /auth/signup
Authorization: Bearer {guestToken}
```

```json
{
  "email": "jiwoo@example.com",
  "nickname": "jiwoo",
  "password": "password123!"
}
```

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

## 회원 게시글·좋아요 API

| Method | Path | 권한 | 설명 |
| --- | --- | --- | --- |
| `GET` | `/posts` | MEMBER | 게시글 목록 조회 |
| `GET` | `/posts/{postId}` | MEMBER | 게시글 상세 조회 |
| `PUT` | `/posts/{postId}/like` | MEMBER | 좋아요 설정 |
| `DELETE` | `/posts/{postId}/like` | MEMBER | 좋아요 취소 |

## 좋아요 이전 규칙

1. 서버는 `guestToken`의 hash로 게스트 세션을 찾는다.
2. 비회원 좋아요는 `guestSessionId`와 `postId`로 저장한다.
3. 회원가입 성공 시 해당 좋아요의 소유자를 새 `userId`로 변경한다.
4. 이전이 끝난 뒤 게스트 세션과 토큰을 폐기한다.
5. 가입 또는 이전에 실패하면 전체 작업을 취소한다.

> 회원가입 전후에도 같은 게시글이 좋아요 상태로 보여야 한다.

## 기능 범위

- 사용자: 내 정보·내 게시글 조회
- 게시글: 조회, 작성·수정·삭제
- 댓글: 목록 조회, 작성·삭제
- 좋아요: 추가·취소, 회원가입 시 이전

## 토큰 저장 정책

- Guest Token: Android DataStore 저장, 서버에는 hash만 저장
- Member Access Token: 앱 메모리 저장, JWT의 `sub`에 `userId` 포함
- Member Refresh Token: Android DataStore 저장, 서버에는 hash·만료·폐기 시각 저장
