# Mini Instagram Clone API

스터디 및 토이 프로젝트용 Mini SNS 백엔드 개인과제입니다.  
인스타그램의 핵심 흐름을 단순화해, 사진 피드 기반 SNS API를 구현하는 것을 목표로 합니다.

## 프로젝트 목표

- 회원 인증, 게시글, 댓글, 좋아요, 페이지네이션 등 기본적인 SNS 백엔드 기능 구현
- Android 클라이언트에서 사용하기 쉬운 REST API 설계
- 작은 규모의 FastAPI 프로젝트에서 계층 구조와 테스트 경험 쌓기

## 주요 기능

- 회원가입
- 로그인
- 내 정보 조회
- 게시글 CRUD
  - 게시글 작성
  - 게시글 목록 조회
  - 게시글 상세 조회
  - 게시글 수정
  - 게시글 삭제
- 댓글 작성 및 삭제
- 좋아요 추가 및 취소
- 내 게시글 조회
- 게시글 목록 페이지네이션

## 기술 스택

- Python
- FastAPI
- Uvicorn

## 실행 방법

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

서버 실행 후 API 문서는 아래 주소에서 확인할 수 있습니다.

- Swagger UI: `http://127.0.0.1:8000/docs`

## 헬스체크

```http
GET /health
```

응답 예시:

```json
{
  "status": "ok"
}
```

## API 범위

| 분류 | 기능 |
| --- | --- |
| Auth | 회원가입, 로그인 |
| User | 내 정보 조회 |
| Post | 작성, 목록, 상세, 수정, 삭제, 내 게시글 조회 |
| Comment | 작성, 삭제 |
| Like | 좋아요 추가, 좋아요 취소 |
