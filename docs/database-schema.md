# Memori Database Schema Documentation

## Table of Contents
1. [Overview](#overview)
2. [Database Support](#database-support)
3. [Schema Design](#schema-design)
4. [Table Specifications](#table-specifications)
5. [Indexes and Performance](#indexes-and-performance)
6. [Data Types and JSON Structures](#data-types-and-json-structures)
7. [Multi-Tenancy](#multi-tenancy)
8. [Migrations](#migrations)
9. [Query Patterns](#query-patterns)
10. [Best Practices](#best-practices)

---

## Overview

Memori uses a SQL-based schema designed for:
- **Cross-database compatibility**: Works with SQLite, PostgreSQL, MySQL, MongoDB
- **High performance**: Optimized indexes for common queries
- **Multi-tenancy**: Built-in user/assistant/session isolation
- **Flexibility**: JSON columns for dynamic data
- **Scalability**: Designed for millions of memories

### Schema Philosophy

1. **Normalized design**: Separate tables for different memory types
2. **Flexible metadata**: JSON columns for extensibility
3. **Optimized for reads**: Heavy indexing for fast queries
4. **Time-series friendly**: Efficient time-based queries

---

## Database Support

### Supported Databases

| Database | Minimum Version | Features Used | Notes |
|----------|----------------|---------------|-------|
| **SQLite** | 3.24.0+ | FTS5, JSON1, WAL | Great for development |
| **PostgreSQL** | 9.6+ | GIN indexes, JSONB, Full-text search | Recommended for production |
| **MySQL** | 5.7+ | JSON type, Full-text search, InnoDB | Enterprise-ready |
| **MongoDB** | 4.0+ | Document storage, Text indexes | NoSQL option |

### Connection Strings

```python
# SQLite (file-based)
"sqlite:///memori.db"

# SQLite (in-memory, for testing)
"sqlite:///:memory:"

# PostgreSQL
"postgresql://user:password@localhost:5432/memori"

# MySQL
"mysql://user:password@localhost:3306/memori"

# MongoDB
"mongodb://localhost:27017/memori"
```

---

## Schema Design

### Entity-Relationship Diagram

```
┌──────────────────────┐
│   ChatHistory        │
│  (Conversations)     │
├──────────────────────┤
│ • chat_id (PK)       │
│ • user_input         │
│ • ai_output          │
│ • model              │
│ • session_id         │
│ • user_id            │◄────┐
│ • assistant_id       │     │
│ • created_at         │     │
└──────────┬───────────┘     │
           │                  │
           │ 1:N              │
           │                  │
           ▼                  │
┌──────────────────────┐     │
│ ShortTermMemory      │     │
│ (Working Memory)     │     │
├──────────────────────┤     │
│ • memory_id (PK)     │     │
│ • chat_id (FK)       │─────┘
│ • processed_data     │
│ • importance_score   │
│ • category_primary   │
│ • user_id            │
│ • assistant_id       │
│ • session_id         │
│ • expires_at         │
│ • is_permanent       │
└──────────────────────┘

┌──────────────────────┐
│ LongTermMemory       │
│ (Persistent Memory)  │
├──────────────────────┤
│ • memory_id (PK)     │
│ • processed_data     │
│ • classification     │
│ • importance         │
│ • entities_json      │
│ • keywords_json      │
│ • user_id            │
│ • assistant_id       │
│ • session_id         │
│ • is_user_context    │
│ • is_preference      │
│ • promotion_eligible │
└──────────────────────┘
```

---

## Table Specifications

### 1. ChatHistory

Stores raw conversation data.

```sql
CREATE TABLE chat_history (
    -- Primary key
    chat_id VARCHAR(255) PRIMARY KEY,

    -- Conversation content
    user_input TEXT NOT NULL,
    ai_output TEXT NOT NULL,

    -- Metadata
    model VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    tokens_used INTEGER DEFAULT 0,
    metadata_json JSON,

    -- Multi-tenant isolation
    user_id VARCHAR(255) NOT NULL DEFAULT 'default',
    assistant_id VARCHAR(255),

    -- Timestamps
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Purpose**:
- Complete conversation log
- Audit trail
- Regenerate memories from raw conversations

**Indexes**:
```sql
CREATE INDEX idx_chat_user_id ON chat_history(user_id);
CREATE INDEX idx_chat_user_assistant ON chat_history(user_id, assistant_id);
CREATE INDEX idx_chat_created ON chat_history(created_at);
CREATE INDEX idx_chat_model ON chat_history(model);
```

**Typical Row Size**: 1-5 KB per conversation

**Example Data**:
```json
{
  "chat_id": "chat_abc123",
  "user_input": "How do I add authentication to FastAPI?",
  "ai_output": "To add authentication to FastAPI, you can use...",
  "model": "gpt-4o-mini",
  "session_id": "session_xyz",
  "tokens_used": 450,
  "user_id": "user_123",
  "assistant_id": null,
  "created_at": "2025-01-15T10:30:00Z"
}
```

---

### 2. ShortTermMemory

Stores working memory with expiration.

```sql
CREATE TABLE short_term_memory (
    -- Primary key
    memory_id VARCHAR(255) PRIMARY KEY,

    -- Foreign key
    chat_id VARCHAR(255) REFERENCES chat_history(chat_id) ON DELETE SET NULL,

    -- Memory data
    processed_data JSON NOT NULL,
    searchable_content TEXT NOT NULL,
    summary TEXT NOT NULL,

    -- Classification
    category_primary VARCHAR(255) NOT NULL,
    importance_score FLOAT NOT NULL DEFAULT 0.5,
    retention_type VARCHAR(50) NOT NULL DEFAULT 'short_term',

    -- Multi-tenant isolation
    user_id VARCHAR(255) NOT NULL DEFAULT 'default',
    assistant_id VARCHAR(255),
    session_id VARCHAR(255) NOT NULL DEFAULT 'default',

    -- Lifecycle management
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    is_permanent_context BOOLEAN DEFAULT FALSE
);
```

**Purpose**:
- Fast access to recent/important memories
- Context injection for LLM calls
- Temporary working memory

**Lifecycle**:
- Created: When memory is first processed
- Accessed: Retrieved for context injection
- Promoted: `is_permanent_context = TRUE` for important memories
- Expired: Deleted when `expires_at` is reached (unless permanent)

**Indexes**:
```sql
CREATE INDEX idx_short_term_user_id ON short_term_memory(user_id);
CREATE INDEX idx_short_term_user_assistant ON short_term_memory(user_id, assistant_id);
CREATE INDEX idx_short_term_category ON short_term_memory(category_primary);
CREATE INDEX idx_short_term_importance ON short_term_memory(importance_score);
CREATE INDEX idx_short_term_expires ON short_term_memory(expires_at);
CREATE INDEX idx_short_term_permanent ON short_term_memory(is_permanent_context);
CREATE INDEX idx_short_term_user_category ON short_term_memory(user_id, category_primary, importance_score);
```

**Example Data**:
```json
{
  "memory_id": "mem_short_abc123",
  "chat_id": "chat_abc123",
  "processed_data": {
    "content": "User is working on FastAPI authentication",
    "entities": ["FastAPI", "authentication"],
    "keywords": ["FastAPI", "auth", "JWT"],
    "classification": "contextual"
  },
  "searchable_content": "User is working on FastAPI authentication using JWT tokens",
  "summary": "User working on FastAPI auth",
  "category_primary": "contextual",
  "importance_score": 0.7,
  "user_id": "user_123",
  "session_id": "session_xyz",
  "created_at": "2025-01-15T10:30:00Z",
  "expires_at": "2025-01-22T10:30:00Z",
  "is_permanent_context": false
}
```

---

### 3. LongTermMemory

Stores persistent memory with rich metadata.

```sql
CREATE TABLE long_term_memory (
    -- Primary key
    memory_id VARCHAR(255) PRIMARY KEY,

    -- Memory content
    processed_data JSON NOT NULL,
    searchable_content TEXT NOT NULL,
    summary TEXT NOT NULL,

    -- Classification
    classification VARCHAR(50) NOT NULL DEFAULT 'conversational',
    memory_importance VARCHAR(20) NOT NULL DEFAULT 'medium',
    category_primary VARCHAR(255) NOT NULL,

    -- Metadata
    topic VARCHAR(255),
    entities_json JSON,
    keywords_json JSON,

    -- Scoring
    importance_score FLOAT NOT NULL DEFAULT 0.5,
    novelty_score FLOAT DEFAULT 0.5,
    relevance_score FLOAT DEFAULT 0.5,
    actionability_score FLOAT DEFAULT 0.5,

    -- Conscious context flags
    is_user_context BOOLEAN DEFAULT FALSE,
    is_preference BOOLEAN DEFAULT FALSE,
    is_skill_knowledge BOOLEAN DEFAULT FALSE,
    is_current_project BOOLEAN DEFAULT FALSE,
    promotion_eligible BOOLEAN DEFAULT FALSE,

    -- Multi-tenant isolation
    user_id VARCHAR(255) NOT NULL DEFAULT 'default',
    assistant_id VARCHAR(255),
    session_id VARCHAR(255) NOT NULL DEFAULT 'default',

    -- Memory management
    duplicate_of VARCHAR(255),
    supersedes_json JSON,
    related_memories_json JSON,

    -- Lifecycle
    retention_type VARCHAR(50) NOT NULL DEFAULT 'long_term',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_accessed_at TIMESTAMP,
    access_count INTEGER DEFAULT 0
);
```

**Purpose**:
- Permanent memory storage
- Semantic search
- Memory consolidation
- Pattern recognition

**Indexes**:
```sql
CREATE INDEX idx_long_term_user_id ON long_term_memory(user_id);
CREATE INDEX idx_long_term_user_assistant ON long_term_memory(user_id, assistant_id);
CREATE INDEX idx_long_term_classification ON long_term_memory(classification);
CREATE INDEX idx_long_term_importance ON long_term_memory(memory_importance);
CREATE INDEX idx_long_term_user_context ON long_term_memory(is_user_context);
CREATE INDEX idx_long_term_promotion ON long_term_memory(promotion_eligible);
CREATE INDEX idx_long_term_created ON long_term_memory(created_at);
CREATE INDEX idx_long_term_accessed ON long_term_memory(last_accessed_at);

-- Full-text search (database-specific)
-- PostgreSQL:
CREATE INDEX idx_long_term_fts ON long_term_memory
USING GIN (to_tsvector('english', searchable_content || ' ' || summary));

-- MySQL:
CREATE FULLTEXT INDEX idx_long_term_fts ON long_term_memory(searchable_content, summary);

-- SQLite (requires FTS5):
CREATE VIRTUAL TABLE long_term_memory_fts USING fts5(
    memory_id UNINDEXED,
    searchable_content,
    summary,
    content=long_term_memory
);
```

**Example Data**:
```json
{
  "memory_id": "mem_long_abc123",
  "processed_data": {
    "full_content": "User prefers using async/await patterns in FastAPI...",
    "confidence_score": 0.85
  },
  "searchable_content": "User prefers async/await patterns FastAPI authentication JWT",
  "summary": "User prefers async patterns in FastAPI",
  "classification": "conscious-info",
  "memory_importance": "high",
  "category_primary": "preference",
  "topic": "FastAPI development",
  "entities_json": ["FastAPI", "JWT", "async"],
  "keywords_json": ["async", "await", "FastAPI", "authentication"],
  "importance_score": 0.8,
  "is_user_context": true,
  "is_preference": true,
  "promotion_eligible": true,
  "user_id": "user_123",
  "session_id": "session_xyz",
  "created_at": "2025-01-15T10:30:00Z",
  "access_count": 5
}
```

---

## Indexes and Performance

### Index Strategy

1. **Primary Keys**: Clustered indexes on ID columns
2. **Tenant Isolation**: Composite indexes on `user_id`, `assistant_id`
3. **Time-series**: Indexes on `created_at`, `expires_at`
4. **Classification**: Indexes on categorical columns
5. **Full-text Search**: Database-specific FTS indexes

### Index Usage Patterns

```sql
-- Common queries and their indexes

-- 1. Get user's short-term memories
SELECT * FROM short_term_memory
WHERE user_id = 'user_123'
AND is_permanent_context = TRUE
ORDER BY importance_score DESC;
-- Uses: idx_short_term_user_id, idx_short_term_permanent

-- 2. Search long-term memories
SELECT * FROM long_term_memory
WHERE user_id = 'user_123'
AND searchable_content MATCH 'FastAPI authentication'
ORDER BY importance_score DESC
LIMIT 5;
-- Uses: idx_long_term_fts, idx_long_term_user_id

-- 3. Get recent conversations
SELECT * FROM chat_history
WHERE user_id = 'user_123'
AND created_at >= NOW() - INTERVAL '7 days'
ORDER BY created_at DESC;
-- Uses: idx_chat_user_id, idx_chat_created

-- 4. Clean up expired memories
DELETE FROM short_term_memory
WHERE expires_at < NOW()
AND is_permanent_context = FALSE;
-- Uses: idx_short_term_expires, idx_short_term_permanent
```

### Performance Optimization

**Query Optimization**:
```sql
-- Good: Use indexed columns
SELECT * FROM long_term_memory
WHERE user_id = 'user_123'  -- indexed
AND classification = 'essential'  -- indexed
LIMIT 10;

-- Bad: Functions on indexed columns
SELECT * FROM long_term_memory
WHERE LOWER(user_id) = 'user_123'  -- prevents index use
```

**Batch Operations**:
```python
# Good: Bulk insert
memories = [...]
session.bulk_insert_mappings(LongTermMemory, memories)
session.commit()

# Bad: Individual inserts
for memory in memories:
    session.add(LongTermMemory(**memory))
    session.commit()  # Don't commit in loop!
```

---

## Data Types and JSON Structures

### JSON Column Schemas

#### processed_data

Complete memory data structure:

```json
{
  "content": "Full memory content...",
  "summary": "Concise summary",
  "classification": "conscious-info",
  "importance": "high",
  "topic": "FastAPI development",
  "entities": ["FastAPI", "JWT", "PostgreSQL"],
  "keywords": ["async", "authentication", "database"],
  "confidence_score": 0.85,
  "classification_reason": "User personal preference",
  "is_user_context": true,
  "is_preference": true,
  "is_skill_knowledge": false,
  "is_current_project": true,
  "session_id": "session_123",
  "extraction_timestamp": "2025-01-15T10:30:00Z"
}
```

#### metadata_json (ChatHistory)

Conversation metadata:

```json
{
  "provider": "openai",
  "response_time_ms": 450,
  "prompt_tokens": 150,
  "completion_tokens": 300,
  "total_tokens": 450,
  "finish_reason": "stop",
  "model_version": "gpt-4o-mini-2024-07-18",
  "temperature": 0.7,
  "max_tokens": 2000
}
```

#### entities_json

Extracted entities:

```json
{
  "people": ["John", "Sarah"],
  "organizations": ["OpenAI", "Anthropic"],
  "technologies": ["FastAPI", "PostgreSQL", "React"],
  "projects": ["auth-service", "user-dashboard"],
  "locations": ["San Francisco", "remote"]
}
```

#### keywords_json

Search keywords:

```json
[
  "FastAPI",
  "authentication",
  "JWT",
  "PostgreSQL",
  "async",
  "security"
]
```

---

## Multi-Tenancy

### Isolation Strategy

Three-level isolation hierarchy:

```python
user_id       # Primary tenant (required)
├── assistant_id  # Bot/assistant isolation (optional)
    └── session_id  # Conversation grouping (optional)
```

### Query Patterns

```sql
-- Level 1: User isolation
SELECT * FROM long_term_memory
WHERE user_id = 'user_123';

-- Level 2: User + Assistant isolation
SELECT * FROM long_term_memory
WHERE user_id = 'user_123'
AND assistant_id = 'bot_456';

-- Level 3: User + Assistant + Session isolation
SELECT * FROM long_term_memory
WHERE user_id = 'user_123'
AND assistant_id = 'bot_456'
AND session_id = 'session_789';

-- Shared memory across sessions (but not users)
SELECT * FROM long_term_memory
WHERE user_id = 'user_123'
AND session_id IS NULL;  -- Global to user
```

### Security Considerations

```python
# Always filter by user_id in application code
def get_memories(user_id: str, filters: dict):
    # SECURITY: Never trust user_id from request params
    # Get from authenticated session
    query = session.query(LongTermMemory)
    query = query.filter(LongTermMemory.user_id == user_id)

    # Apply additional filters
    if filters.get('assistant_id'):
        query = query.filter(
            LongTermMemory.assistant_id == filters['assistant_id']
        )

    return query.all()
```

---

## Migrations

### Migration Strategy

Memori uses SQLAlchemy Alembic for schema migrations:

```bash
# Create migration
alembic revision --autogenerate -m "Add user_context flags"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Example Migration

```python
# migrations/versions/001_add_conscious_flags.py
def upgrade():
    op.add_column('long_term_memory',
        sa.Column('is_user_context', sa.Boolean(), default=False)
    )
    op.add_column('long_term_memory',
        sa.Column('promotion_eligible', sa.Boolean(), default=False)
    )
    op.create_index('idx_long_term_user_context',
        'long_term_memory', ['is_user_context']
    )

def downgrade():
    op.drop_index('idx_long_term_user_context')
    op.drop_column('long_term_memory', 'promotion_eligible')
    op.drop_column('long_term_memory', 'is_user_context')
```

---

## Query Patterns

### Common Queries

#### 1. Get Short-term Context

```python
# Get active short-term memories for context injection
query = session.query(ShortTermMemory).filter(
    ShortTermMemory.user_id == user_id,
    or_(
        ShortTermMemory.is_permanent_context == True,
        ShortTermMemory.expires_at > datetime.utcnow()
    )
).order_by(
    ShortTermMemory.importance_score.desc()
).limit(10)
```

#### 2. Full-text Search

```python
# PostgreSQL
query = session.query(LongTermMemory).filter(
    LongTermMemory.user_id == user_id,
    func.to_tsvector('english', LongTermMemory.searchable_content)
        .op('@@')(func.to_tsquery('FastAPI & authentication'))
).order_by(
    func.ts_rank(
        func.to_tsvector('english', LongTermMemory.searchable_content),
        func.to_tsquery('FastAPI & authentication')
    ).desc()
)
```

#### 3. Memory Consolidation

```python
# Find similar memories for deduplication
similar = session.query(LongTermMemory).filter(
    LongTermMemory.user_id == user_id,
    LongTermMemory.topic == new_memory.topic,
    LongTermMemory.classification == new_memory.classification,
    LongTermMemory.created_at >= datetime.utcnow() - timedelta(days=30)
).all()
```

---

## Best Practices

### 1. Connection Pooling

```python
# Configure pool size based on load
engine = create_engine(
    connection_string,
    pool_size=5,          # Base connections
    max_overflow=10,      # Extra connections
    pool_recycle=3600,    # Recycle after 1 hour
    pool_pre_ping=True    # Test before use
)
```

### 2. Batch Operations

```python
# Insert multiple memories efficiently
memories = [...]
session.bulk_insert_mappings(LongTermMemory, memories)
session.commit()
```

### 3. Index Maintenance

```sql
-- PostgreSQL: Analyze tables regularly
ANALYZE long_term_memory;

-- MySQL: Optimize tables
OPTIMIZE TABLE long_term_memory;

-- SQLite: Vacuum regularly
VACUUM;
```

### 4. Cleanup Old Data

```python
# Archive old conversations
old_date = datetime.utcnow() - timedelta(days=90)
session.query(ChatHistory).filter(
    ChatHistory.created_at < old_date
).delete()

# Cleanup expired short-term memories
session.query(ShortTermMemory).filter(
    ShortTermMemory.expires_at < datetime.utcnow(),
    ShortTermMemory.is_permanent_context == False
).delete()
```

### 5. Monitor Performance

```python
# Log slow queries
import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

# Enable query timing
engine = create_engine(connection_string, echo=True)
```

---

## Conclusion

The Memori database schema is designed for:
- **Performance**: Optimized indexes for fast queries
- **Scalability**: Multi-tenant support with proper isolation
- **Flexibility**: JSON columns for dynamic data
- **Reliability**: ACID compliance and transaction support

For implementation details, see:
- [Developer Guide](./developer-guide.md)
- [API Reference](./api-reference.md)
- [Architecture Deep Dive](./architecture-deep-dive.md)

---

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
