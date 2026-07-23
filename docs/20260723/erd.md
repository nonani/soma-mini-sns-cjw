# Mini SNS ERD

```mermaid
erDiagram
    USERS {
        bigint id PK
        string email UK
        string nickname
        string password_hash
        timestamp created_at ""
    }

    GUEST_SESSIONS {
        bigint id PK
        string token_hash UK "해싱 후 저장"
        timestamp expires_at ""
        timestamp revoked_at "nullable, "
        timestamp created_at ""
    }

    MEMBER_SESSIONS {
        bigint id PK
        bigint user_id FK
        string refresh_token_hash UK "해싱 후 저장"
        timestamp expires_at ""
        timestamp revoked_at "nullable, "
        timestamp created_at ""
    }

    POSTS {
        bigint id PK
        bigint author_id FK
        text content
        string image_url
        timestamp created_at ""
        timestamp updated_at ""
    }

    COMMENTS {
        bigint id PK
        bigint post_id FK
        bigint author_id FK
        text content
        timestamp created_at ""
    }

    POST_LIKES {
        bigint id PK
        bigint post_id FK
        bigint guest_session_id FK "nullable, XOR owner"
        bigint user_id FK "nullable, XOR owner"
        timestamp created_at ""
    }

    USERS ||--o{ MEMBER_SESSIONS : owns
    USERS ||--o{ POSTS : writes
    USERS ||--o{ COMMENTS : writes
    POSTS ||--o{ COMMENTS : has
    POSTS ||--o{ POST_LIKES : receives
    USERS o|--o{ POST_LIKES : member_owner
    GUEST_SESSIONS o|--o{ POST_LIKES : guest_owner
```
