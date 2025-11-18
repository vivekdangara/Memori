# Memori Architecture Deep Dive

## Table of Contents
1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Core Components](#core-components)
4. [Memory Processing Pipeline](#memory-processing-pipeline)
5. [Database Layer](#database-layer)
6. [Agent System](#agent-system)
7. [Integration Layer](#integration-layer)
8. [Async Architecture](#async-architecture)
9. [Multi-Tenancy and Isolation](#multi-tenancy-and-isolation)
10. [Performance and Scalability](#performance-and-scalability)
11. [Security Considerations](#security-considerations)

---

## Overview

Memori is designed as a SQL-native memory layer that seamlessly integrates with AI applications to provide persistent, queryable memory. The architecture prioritizes:

- **Transparency**: Minimal code changes required
- **Portability**: Standard SQL databases you already use
- **Performance**: Efficient async operations and connection pooling
- **Scalability**: Multi-tenant isolation and horizontal scaling support
- **Flexibility**: Pluggable components and extensible design

### Key Architectural Principles

1. **Interceptor Pattern**: Non-invasive integration via LiteLLM callbacks
2. **Layered Architecture**: Clear separation of concerns
3. **Async-First**: Full async/await support for scalability
4. **Database-Agnostic**: Adapter pattern for multiple database backends
5. **Agent-Based Processing**: Specialized agents for different tasks

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Application                        │
└─────────────────────┬───────────────────────────────────────┘
                      │ LLM API Calls
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   LiteLLM Callback Layer                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            Memori Interceptor (enable())              │   │
│  │  • Pre-call: Context Injection                       │   │
│  │  • Post-call: Memory Extraction                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────┬──────────────────────────────────────────┬────────────┘
      │                                          │
      │ Context Retrieval                        │ Memory Storage
      ▼                                          ▼
┌──────────────────────┐              ┌──────────────────────┐
│  Retrieval Agent     │              │   Memory Agent       │
│  • Search memories   │              │   • Extract entities │
│  • Rank relevance    │              │   • Classify memory  │
│  • Format context    │              │   • Rate importance  │
└──────┬───────────────┘              └──────┬───────────────┘
       │                                     │
       │                                     │
       └──────────┬──────────────────────────┘
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                     Database Layer                           │
│  ┌─────────────────────────────────────────────────────┐    │
│  │          SQLAlchemy Manager + Adapters              │    │
│  │  • Connection pooling                               │    │
│  │  • Query translation                                │    │
│  │  • Full-text search                                 │    │
│  └─────────────────────────────────────────────────────┘    │
└─────┬────────────────┬────────────────┬────────────────┬────┘
      │                │                │                │
      ▼                ▼                ▼                ▼
  ┌────────┐      ┌────────┐      ┌────────┐      ┌────────┐
  │ SQLite │      │ PG SQL │      │ MySQL  │      │ MongoDB│
  └────────┘      └────────┘      └────────┘      └────────┘

            Background Process (Optional)
┌─────────────────────────────────────────────────────────────┐
│              Conscious Agent (every 6 hours)                 │
│  • Analyze memory patterns                                   │
│  • Promote important long-term memories to short-term        │
│  • Consolidate similar memories                              │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
┌─────────────┐
│ User App    │
└──────┬──────┘
       │ 1. client.chat.completions.create(messages)
       ▼
┌─────────────────────────────┐
│ Memori.enable()             │
│ (LiteLLM Callback)          │
└──────┬──────────────────────┘
       │ 2. Pre-call Hook
       ▼
┌─────────────────────────────┐
│ RetrievalAgent              │
│ - Search for context        │
│ - Get short-term memories   │
└──────┬──────────────────────┘
       │ 3. Inject context into messages
       ▼
┌─────────────────────────────┐
│ LLM Provider (OpenAI, etc)  │
└──────┬──────────────────────┘
       │ 4. Response
       ▼
┌─────────────────────────────┐
│ Memori Post-call Hook       │
└──────┬──────────────────────┘
       │ 5. Extract memory
       ▼
┌─────────────────────────────┐
│ MemoryAgent                 │
│ - Process conversation      │
│ - Extract entities          │
│ - Classify + rate           │
└──────┬──────────────────────┘
       │ 6. Store in database
       ▼
┌─────────────────────────────┐
│ DatabaseManager             │
│ - Insert memory             │
│ - Update short-term         │
└─────────────────────────────┘
```

---

## Core Components

### 1. Memori Class (Entry Point)

**File**: `memori/core/memory.py`

The main interface for the Memori system.

**Responsibilities**:
- Initialize database connection
- Manage LiteLLM callbacks
- Coordinate agent operations
- Handle multi-tenant isolation
- Manage memory lifecycle

**Key Methods**:
- `enable()`: Register LiteLLM callbacks
- `disable()`: Unregister callbacks
- `process_memory()`: Manual memory processing
- `search_memories()`: Search existing memories
- `get_conversation_history()`: Retrieve conversation logs

**State Management**:
```python
{
    "_enabled": bool,              # Callback registration state
    "user_id": str,                # Current user/namespace
    "session_id": str,             # Conversation session
    "conscious_ingest": bool,      # One-shot context mode
    "auto_ingest": bool,           # Per-query search mode
    "_db_manager": DatabaseManager,
    "_memory_agent": MemoryAgent,
    "_retrieval_agent": RetrievalAgent,
    "_conscious_agent": ConsciousAgent,
    "_conversation_manager": ConversationManager
}
```

### 2. DatabaseManager

**File**: `memori/database/sqlalchemy_manager.py`

Manages database connections and operations using SQLAlchemy.

**Responsibilities**:
- Connection pooling
- Schema initialization
- Transaction management
- Query execution
- Database migrations

**Connection Pool Configuration**:
```python
pool_size=2,           # Base pool size
max_overflow=3,        # Additional connections
pool_timeout=30,       # Connection wait timeout
pool_recycle=3600,     # Recycle after 1 hour
pool_pre_ping=True     # Health check before use
```

**Supported Databases**:
- SQLite (file-based, in-memory)
- PostgreSQL (9.6+)
- MySQL (5.7+)
- MongoDB (4.0+)

### 3. ConversationManager

**File**: `memori/core/conversation.py`

Tracks and manages conversation state across LLM calls.

**Responsibilities**:
- Track active conversations
- Generate conversation IDs
- Associate messages with sessions
- Maintain conversation context

**Conversation Context**:
```python
ConversationContext(
    session_id: str,
    model_used: str,
    current_projects: list[str],
    relevant_skills: list[str],
    topic_thread: str,
    user_preferences: dict
)
```

### 4. MemoryManager

**File**: `memori/config/memory_manager.py`

Manages memory lifecycle, caching, and promotion.

**Responsibilities**:
- Short-term memory caching
- Memory promotion logic
- Memory deduplication
- Memory cleanup

**Memory Tiers**:
1. **Short-term**: In-memory cache + database (fast access)
2. **Long-term**: Database only (persistent storage)
3. **Conscious Context**: Promoted memories (always available)

---

## Memory Processing Pipeline

### Complete Flow Diagram

```
┌────────────────────────────────────────────────────────────┐
│                    PRE-CALL PHASE                           │
└────────────────────────────────────────────────────────────┘

User Message
    │
    ▼
┌─────────────────────┐
│ LiteLLM pre-call    │
│ callback triggered  │
└──────────┬──────────┘
           │
           ▼
    ┌──────────────┐
    │ Conscious    │  YES  ┌────────────────────────┐
    │ Ingest?      ├──────►│ Get short-term context │
    └──┬───────────┘       │ (from conscious agent) │
       │ NO                └───────────┬────────────┘
       │                               │
       ▼                               │
    ┌──────────────┐                  │
    │ Auto         │  YES              │
    │ Ingest?      ├──────────────────►│
    └──┬───────────┘                  │
       │ NO                            │
       │                               │
       └───────────────┬───────────────┘
                       │
                       ▼
           ┌────────────────────────┐
           │ Inject context into    │
           │ system message         │
           └──────────┬─────────────┘
                      │
                      ▼
           ┌────────────────────────┐
           │ Forward to LLM         │
           │ Provider (OpenAI, etc) │
           └──────────┬─────────────┘
                      │
                      ▼
┌────────────────────────────────────────────────────────────┐
│                    POST-CALL PHASE                          │
└────────────────────────────────────────────────────────────┘
                      │
                      ▼
           ┌────────────────────────┐
           │ Receive LLM response   │
           └──────────┬─────────────┘
                      │
                      ▼
           ┌────────────────────────┐
           │ MemoryAgent.process    │
           │ conversation           │
           └──────────┬─────────────┘
                      │
                      ▼
        ┌────────────────────────────┐
        │ Extract structured info:   │
        │ • Entities (people, tech)  │
        │ • Keywords                 │
        │ • Classification           │
        │ • Importance               │
        │ • User context flags       │
        └──────────┬─────────────────┘
                   │
                   ▼
        ┌────────────────────────────┐
        │ Check for duplicates       │
        └──────────┬─────────────────┘
                   │
                   ▼
        ┌────────────────────────────┐
        │ Store in database:         │
        │ • Long-term memory         │
        │ • Conversation log         │
        └──────────┬─────────────────┘
                   │
                   ▼
        ┌────────────────────────────┐
        │ If conscious_info:         │
        │ Promote to short-term      │
        └──────────┬─────────────────┘
                   │
                   ▼
        ┌────────────────────────────┐
        │ Return response to user    │
        └────────────────────────────┘
```

### Memory Classification Logic

```python
# Enhanced Classification System

CONSCIOUS_INFO (Auto-promote):
  - User's name, location, job
  - Current projects, technologies
  - Preferences, work style
  - Skills, expertise, goals
  → Immediately promoted to short-term context

ESSENTIAL:
  - Core facts
  - Important preferences
  - Key skills and knowledge
  → High priority for retrieval

CONTEXTUAL:
  - Current work context
  - Ongoing projects
  - Environment setup
  → Session-specific relevance

CONVERSATIONAL:
  - Regular discussions
  - Questions and answers
  - Explanations
  → General conversation history

REFERENCE:
  - Code examples
  - Technical docs
  - Learning materials
  → Lower priority, searchable

PERSONAL:
  - Life events
  - Personal interests
  - Relationships
  → User-specific context
```

### Importance Scoring

```python
Importance Levels:

CRITICAL (1.0):
  - Must never be lost
  - Core user identity info
  - Critical project context

HIGH (0.7-0.9):
  - Very important for context
  - Key preferences
  - Active project details

MEDIUM (0.4-0.6):
  - Useful to remember
  - General preferences
  - Recent context

LOW (0.0-0.3):
  - Nice to have
  - Trivial conversations
  - Common acknowledgments
```

---

## Database Layer

### Schema Design

#### Memory Table

```sql
CREATE TABLE memories (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,           -- Multi-tenant isolation
    assistant_id VARCHAR,                -- Optional bot isolation
    session_id VARCHAR,                  -- Session grouping
    content TEXT NOT NULL,               -- Full memory content
    summary TEXT,                        -- Concise summary
    classification VARCHAR,              -- Memory category
    importance VARCHAR,                  -- Importance level
    topic VARCHAR,                       -- Main topic
    entities JSON,                       -- Extracted entities
    keywords JSON,                       -- Search keywords
    is_user_context BOOLEAN,            -- User personal info flag
    is_preference BOOLEAN,               -- User preference flag
    is_skill_knowledge BOOLEAN,          -- User skill flag
    is_current_project BOOLEAN,          -- Project context flag
    confidence_score FLOAT,              -- AI confidence
    promotion_eligible BOOLEAN,          -- Short-term promotion flag
    storage_tier VARCHAR,                -- short-term/long-term
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    last_accessed_at TIMESTAMP,
    access_count INTEGER DEFAULT 0,

    -- Indexes for performance
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    INDEX idx_classification (classification),
    INDEX idx_importance (importance),
    INDEX idx_storage_tier (storage_tier),
    INDEX idx_created_at (created_at),

    -- Full-text search index
    FULLTEXT INDEX ft_content (content, summary, keywords)
);
```

#### Conversation Table

```sql
CREATE TABLE conversations (
    id VARCHAR PRIMARY KEY,
    chat_id VARCHAR NOT NULL,
    user_id VARCHAR NOT NULL,
    assistant_id VARCHAR,
    session_id VARCHAR,
    role VARCHAR NOT NULL,              -- user/assistant/system
    content TEXT NOT NULL,
    model_used VARCHAR,
    tokens_used INTEGER,
    created_at TIMESTAMP,

    INDEX idx_chat_id (chat_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    INDEX idx_created_at (created_at)
);
```

### Database Adapters

Each database has a specialized adapter implementing the same interface:

**SQLiteAdapter** (`memori/database/adapters/sqlite_adapter.py`):
- File-based or in-memory storage
- FTS5 full-text search
- JSON1 extension for entity storage
- WAL mode for concurrency

**PostgreSQLAdapter** (`memori/database/adapters/postgresql_adapter.py`):
- Full ACID compliance
- Advanced indexing (GiST, GIN)
- Parallel query execution
- Built-in full-text search

**MySQLAdapter** (`memori/database/adapters/mysql_adapter.py`):
- InnoDB engine
- Full-text search support
- JSON column type
- Row-level locking

**MongoDBAdapter** (`memori/database/adapters/mongodb_adapter.py`):
- Document-based storage
- Flexible schema
- Text search indexes
- Aggregation pipeline

### Query Translation

The `QueryTranslator` converts abstract queries into database-specific SQL:

```python
# Abstract query
query = MemoryQueries.search_memories(
    query="FastAPI authentication",
    filters={"importance": "high"}
)

# SQLite output
SELECT * FROM memories
WHERE (content MATCH 'FastAPI authentication' OR summary MATCH 'FastAPI authentication')
AND importance = 'high'
ORDER BY rank

# PostgreSQL output
SELECT * FROM memories
WHERE to_tsvector('english', content || ' ' || summary) @@ to_tsquery('FastAPI & authentication')
AND importance = 'high'
ORDER BY ts_rank(to_tsvector('english', content), to_tsquery('FastAPI & authentication')) DESC
```

---

## Agent System

### 1. MemoryAgent

**Purpose**: Process conversations and extract structured information

**Algorithm**:

```python
async def process_conversation(user_input, ai_output):
    # 1. Prepare conversation text
    conversation = f"User: {user_input}\nAssistant: {ai_output}"

    # 2. Call LLM with structured output schema
    if supports_structured_outputs:
        parsed = await llm.beta.chat.completions.parse(
            model="gpt-4o",
            messages=[system_prompt, user_prompt],
            response_format=ProcessedLongTermMemory
        )
    else:
        # Fallback for non-OpenAI providers
        parsed = await llm.chat.completions.create(...)
        parsed = manual_json_parse(response)

    # 3. Extract classification and metadata
    memory = ProcessedMemory(
        content=...,
        classification=...,
        importance=...,
        entities=[...],
        keywords=[...]
    )

    # 4. Check for duplicates
    is_duplicate = await detect_duplicates(memory, existing)

    # 5. Return processed memory
    return memory
```

**Classification Prompt** (excerpt):

```
You are a Memory Processing Agent. Analyze conversations and classify them:

CONSCIOUS_INFO - User context (auto-promote):
- Personal details (name, location, job)
- Current projects and technologies
- Skills and expertise

ESSENTIAL - Core facts:
- Important preferences
- Key knowledge areas
- Critical project info

[... additional classifications ...]

Extract entities, keywords, and rate importance (critical/high/medium/low).
```

### 2. RetrievalAgent

**Purpose**: Search and retrieve relevant memories for context injection

**Retrieval Algorithm**:

```python
async def retrieve_context(query, namespace, limit=5):
    # 1. Get short-term conscious memories (if enabled)
    if conscious_ingest:
        conscious_memories = get_short_term_memories(namespace, limit)
        return conscious_memories

    # 2. Perform semantic search (if auto_ingest enabled)
    if auto_ingest:
        # Full-text search
        results = db.search_memories(
            query=query,
            namespace=namespace,
            filters={"importance": ["high", "critical"]}
        )

        # Re-rank by relevance
        ranked = rank_by_relevance(results, query)

        return ranked[:limit]

    return []
```

**Context Injection Format**:

```python
# Injected into system message
context = f"""
RELEVANT CONTEXT FROM PREVIOUS CONVERSATIONS:

1. User is working on a FastAPI project with PostgreSQL
2. Prefers using async/await patterns
3. Currently implementing JWT authentication

Use this context to provide more relevant responses.
"""
```

### 3. ConsciousAgent

**Purpose**: Background memory promotion and consolidation

**Promotion Algorithm**:

```python
async def promote_memories():
    # Run every 6 hours (configurable)
    while True:
        await asyncio.sleep(6 * 3600)

        # 1. Get long-term memories
        candidates = get_long_term_memories(
            filters={
                "promotion_eligible": True,
                "classification": "conscious-info"
            }
        )

        # 2. Analyze patterns
        for memory in candidates:
            # Check access frequency
            if memory.access_count > 5:
                promote_to_short_term(memory)

            # Check importance
            if memory.importance == "critical":
                promote_to_short_term(memory)

        # 3. Consolidate duplicates
        consolidate_similar_memories()

        # 4. Cleanup expired memories
        cleanup_old_memories()
```

---

## Integration Layer

### LiteLLM Callback System

Memori uses LiteLLM's native callback system for transparent integration:

```python
# Registration
litellm.success_callback = ["memori"]
litellm.failure_callback = ["memori"]
litellm._async_success_callback = ["memori"]

# Callback handler
def memori_callback(kwargs, completion_response, start_time, end_time):
    # Pre-call: kwargs contains messages before LLM call
    # Post-call: completion_response contains LLM output

    # Extract conversation
    user_input = extract_user_message(kwargs["messages"])
    ai_output = extract_assistant_message(completion_response)

    # Process asynchronously
    asyncio.create_task(
        memori_instance.process_memory(user_input, ai_output)
    )
```

### Provider-Specific Wrappers

**OpenAI Wrapper**:
```python
class MemoriOpenAI(OpenAI):
    def __init__(self, memori=None, namespace="default", **kwargs):
        super().__init__(**kwargs)
        self.memori = memori or Memori(namespace=namespace)
        self.memori.enable()
```

**Anthropic Wrapper**:
```python
class MemoriAnthropic(Anthropic):
    def __init__(self, memori=None, namespace="default", **kwargs):
        super().__init__(**kwargs)
        self.memori = memori or Memori(namespace=namespace)
        self.memori.enable()
```

---

## Async Architecture

### Async Flow

```python
# Async call chain
await Memori.process_memory_async()
    └─> await MemoryAgent.process_conversation_async()
        └─> await LLM.beta.chat.completions.parse()
        └─> await DatabaseManager.insert_memory_async()
            └─> async with session_maker() as session:
                await session.execute(...)
```

### Connection Pooling

SQLAlchemy async connection pool:

```python
AsyncEngine(
    pool_size=2,          # Base connections
    max_overflow=3,       # Extra on demand
    pool_timeout=30,      # Wait timeout
    pool_recycle=3600,    # Recycle after 1hr
    pool_pre_ping=True    # Health check
)
```

### Concurrency Control

```python
# Thread-safe initialization
self._conscious_init_lock = threading.RLock()

with self._conscious_init_lock:
    if not self._conscious_agent_initialized:
        self._initialize_conscious_agent()
```

---

## Multi-Tenancy and Isolation

### Tenant Isolation Strategy

```python
# Three-level isolation
user_id       # Primary tenant (user/organization)
assistant_id  # Optional bot/assistant isolation
session_id    # Conversation grouping

# All queries filtered by tenant
SELECT * FROM memories
WHERE user_id = 'user_123'
AND assistant_id = 'bot_456'
AND session_id = 'session_789'
```

### Namespace Migration

```python
# Old API (deprecated)
memori = Memori(namespace="user_123")

# New API (recommended)
memori = Memori(
    user_id="user_123",
    assistant_id="bot_456",
    session_id="session_789"
)
```

---

## Performance and Scalability

### Optimization Techniques

1. **Connection Pooling**: Reuse database connections
2. **Async Operations**: Non-blocking I/O
3. **Full-text Indexes**: Fast search queries
4. **Caching**: Short-term memory in-memory cache
5. **Batch Processing**: Bulk inserts and updates

### Benchmarks

```
Operation                    | Time      | Notes
-----------------------------|-----------|------------------------
Memory insertion             | ~50ms     | Including LLM processing
Memory search (FTS)          | ~10ms     | With indexes
Context injection            | ~20ms     | From short-term cache
Conscious agent promotion    | ~500ms    | Background process
```

### Horizontal Scaling

```
Load Balancer
    ├─> App Instance 1 ──┐
    ├─> App Instance 2 ──┼─> Shared Database
    └─> App Instance 3 ──┘    (PostgreSQL with read replicas)
```

---

## Security Considerations

### Input Validation

```python
# All inputs validated
DataValidator.validate_string(user_input, max_length=10000)
DataValidator.validate_namespace(namespace)
```

### SQL Injection Prevention

- Parameterized queries only
- SQLAlchemy ORM protection
- No raw SQL from user input

### Authentication

```python
# API key validation
if api_key and not api_key.startswith("sk-"):
    raise AuthenticationError("Invalid API key format")
```

### Data Privacy

- User data isolated by namespace
- No cross-tenant data leakage
- Optional data encryption at rest

---

## Conclusion

Memori's architecture is designed for:
- **Ease of integration**: One-line enablement
- **Performance**: Async operations and efficient caching
- **Scalability**: Multi-tenant support and horizontal scaling
- **Reliability**: Comprehensive error handling and retries
- **Flexibility**: Pluggable components and multiple database backends

For implementation details, see the [Developer Guide](./developer-guide.md) and [API Reference](./api-reference.md).

---

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
