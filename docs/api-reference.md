# Memori API Reference

## Table of Contents
1. [Core Classes](#core-classes)
2. [Configuration](#configuration)
3. [Agents](#agents)
4. [Database](#database)
5. [Integrations](#integrations)
6. [Tools](#tools)
7. [Utilities](#utilities)
8. [Data Models](#data-models)
9. [Exceptions](#exceptions)

---

## Core Classes

### Memori

The main class for interacting with the Memori memory system.

```python
from memori import Memori
```

#### Constructor

```python
Memori(
    database_connect: str = "sqlite:///memori.db",
    namespace: str = "default",
    conscious_ingest: bool = True,
    auto_ingest: bool = False,
    openai_api_key: str | None = None,
    model: str = "gpt-4o",
    debug: bool = False,
    verbose: bool = False,
    **kwargs
)
```

**Parameters:**

- `database_connect` (str): Database connection string
  - SQLite: `"sqlite:///memori.db"`
  - PostgreSQL: `"postgresql://user:pass@localhost/memori"`
  - MySQL: `"mysql://user:pass@localhost/memori"`
  - MongoDB: `"mongodb://localhost:27017/memori"`

- `namespace` (str): Namespace for memory isolation (default: "default")

- `conscious_ingest` (bool): Enable intelligent working memory (default: True)
  - Provides one-shot context injection
  - Automatically promotes important memories

- `auto_ingest` (bool): Enable dynamic memory search per query (default: False)
  - Searches for relevant context per conversation
  - Higher accuracy but more API calls

- `openai_api_key` (str | None): OpenAI API key for memory processing

- `model` (str): Model to use for memory processing (default: "gpt-4o")

- `debug` (bool): Enable debug mode (default: False)

- `verbose` (bool): Enable verbose logging (default: False)

**Example:**

```python
from memori import Memori

# Basic usage with SQLite
memori = Memori()

# PostgreSQL with conscious mode
memori = Memori(
    database_connect="postgresql://user:pass@localhost/memori",
    conscious_ingest=True,
    namespace="user_123"
)

# Combined mode for best results
memori = Memori(
    conscious_ingest=True,
    auto_ingest=True,
    model="gpt-4o-mini"
)
```

#### Methods

##### enable()

Enable Memori to intercept LLM calls.

```python
memori.enable() -> None
```

**Example:**

```python
from memori import Memori
from openai import OpenAI

memori = Memori()
memori.enable()

client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello!"}]
)
# Memori automatically injects context and stores conversation
```

##### disable()

Disable Memori interception.

```python
memori.disable() -> None
```

**Example:**

```python
memori.disable()  # Stop intercepting LLM calls
```

##### process_memory()

Manually process a conversation and store it as memory.

```python
memori.process_memory(
    user_input: str,
    ai_output: str,
    chat_id: str | None = None,
    namespace: str | None = None
) -> ProcessedMemory
```

**Parameters:**

- `user_input` (str): User's input message
- `ai_output` (str): AI's response
- `chat_id` (str | None): Optional conversation ID
- `namespace` (str | None): Optional namespace override

**Returns:**

- `ProcessedMemory`: Processed memory object

**Example:**

```python
memory = memori.process_memory(
    user_input="I'm building a FastAPI project",
    ai_output="Great! FastAPI is excellent for building APIs."
)
print(memory.summary)  # "User is working on a FastAPI project"
```

##### search_memories()

Search for relevant memories.

```python
memori.search_memories(
    query: str,
    namespace: str | None = None,
    limit: int = 5,
    filters: dict | None = None
) -> list[Memory]
```

**Parameters:**

- `query` (str): Search query
- `namespace` (str | None): Optional namespace filter
- `limit` (int): Maximum number of results (default: 5)
- `filters` (dict | None): Optional filters

**Returns:**

- `list[Memory]`: List of relevant memories

**Example:**

```python
memories = memori.search_memories(
    query="FastAPI authentication",
    limit=3
)

for memory in memories:
    print(f"{memory.summary}: {memory.content}")
```

##### get_conversation_history()

Retrieve conversation history.

```python
memori.get_conversation_history(
    chat_id: str,
    limit: int = 50,
    namespace: str | None = None
) -> list[Conversation]
```

**Parameters:**

- `chat_id` (str): Conversation ID
- `limit` (int): Maximum number of messages (default: 50)
- `namespace` (str | None): Optional namespace filter

**Returns:**

- `list[Conversation]`: List of conversation messages

**Example:**

```python
history = memori.get_conversation_history(
    chat_id="session_123",
    limit=10
)

for msg in history:
    print(f"{msg.role}: {msg.content}")
```

##### get_memory_stats()

Get memory statistics.

```python
memori.get_memory_stats(
    namespace: str | None = None
) -> dict[str, Any]
```

**Returns:**

- `dict`: Statistics including total memories, classifications, etc.

**Example:**

```python
stats = memori.get_memory_stats()
print(f"Total memories: {stats['total']}")
print(f"Short-term: {stats['short_term']}")
print(f"Long-term: {stats['long_term']}")
```

##### clear_memories()

Clear all memories in a namespace.

```python
memori.clear_memories(
    namespace: str | None = None,
    confirm: bool = False
) -> bool
```

**Parameters:**

- `namespace` (str | None): Namespace to clear (default: current namespace)
- `confirm` (bool): Must be True to confirm deletion

**Returns:**

- `bool`: True if successful

**Example:**

```python
# Clear test namespace
memori.clear_memories(namespace="test_user", confirm=True)
```

---

## Configuration

### ConfigManager

Manages application configuration from multiple sources.

```python
from memori import ConfigManager
```

#### Constructor

```python
ConfigManager(
    config_path: str | Path | None = None,
    auto_load: bool = False
)
```

**Example:**

```python
from memori import ConfigManager

# Auto-load from environment
config = ConfigManager()
config.auto_load()

# Load from file
config = ConfigManager(config_path="config.json")

# Access settings
print(config.settings.database.connection_string)
```

#### Methods

##### auto_load()

Automatically load configuration from environment or default files.

```python
config.auto_load() -> None
```

##### load_from_env()

Load configuration from environment variables.

```python
config.load_from_env() -> None
```

**Environment Variables:**

```bash
export MEMORI_DATABASE__CONNECTION_STRING="postgresql://..."
export MEMORI_AGENTS__OPENAI_API_KEY="sk-..."
export MEMORI_MEMORY__NAMESPACE="production"
export MEMORI_LOGGING__LEVEL="INFO"
```

##### load_from_file()

Load configuration from a JSON or YAML file.

```python
config.load_from_file(config_path: str | Path) -> None
```

##### save_to_file()

Save current configuration to a file.

```python
config.save_to_file(
    config_path: str | Path,
    format: str = "json"
) -> None
```

**Example:**

```python
config.save_to_file("config.json", format="json")
config.save_to_file("config.yaml", format="yaml")
```

---

### Settings Classes

#### MemoriSettings

Main configuration class.

```python
from memori import MemoriSettings

settings = MemoriSettings(
    debug=False,
    verbose=False
)
```

**Attributes:**

- `version` (str): Configuration version
- `debug` (bool): Debug mode flag
- `verbose` (bool): Verbose logging flag
- `database` (DatabaseSettings): Database configuration
- `agents` (AgentSettings): Agent configuration
- `logging` (LoggingSettings): Logging configuration
- `memory` (MemorySettings): Memory processing configuration
- `integrations` (IntegrationSettings): Integration settings
- `custom_settings` (dict): Custom user-defined settings

#### DatabaseSettings

Database configuration.

```python
from memori import DatabaseSettings

db_settings = DatabaseSettings(
    connection_string="postgresql://user:pass@localhost/memori",
    pool_size=10,
    echo_sql=False
)
```

**Attributes:**

- `connection_string` (str): Database connection URL
- `database_type` (DatabaseType): Type of database (SQLite, PostgreSQL, MySQL, MongoDB)
- `template` (str): Database template name (default: "basic")
- `pool_size` (int): Connection pool size (1-100, default: 10)
- `echo_sql` (bool): Echo SQL statements to logs (default: False)
- `migration_auto` (bool): Auto-run migrations (default: True)
- `backup_enabled` (bool): Enable automatic backups (default: False)
- `backup_interval_hours` (int): Backup interval in hours (default: 24)

#### AgentSettings

AI agent configuration.

```python
from memori import AgentSettings

agent_settings = AgentSettings(
    openai_api_key="sk-...",
    default_model="gpt-4o",
    temperature=0.1,
    max_tokens=2000
)
```

**Attributes:**

- `openai_api_key` (str | None): OpenAI API key
- `default_model` (str): Default model (default: "gpt-4o")
- `fallback_model` (str): Fallback model (default: "gpt-3.5-turbo")
- `max_tokens` (int): Max tokens per call (100-8000, default: 2000)
- `temperature` (float): Model temperature (0.0-2.0, default: 0.1)
- `timeout_seconds` (int): API timeout (5-300s, default: 30)
- `retry_attempts` (int): Retry attempts (1-10, default: 3)
- `conscious_ingest` (bool): Enable intelligent filtering (default: True)

#### MemorySettings

Memory processing configuration.

```python
from memori import MemorySettings

memory_settings = MemorySettings(
    namespace="default",
    retention_policy=RetentionPolicy.DAYS_30,
    importance_threshold=0.3
)
```

**Attributes:**

- `namespace` (str): Default namespace (default: "default")
- `shared_memory` (bool): Enable shared memory (default: False)
- `retention_policy` (RetentionPolicy): Retention policy (7/30/90 days or permanent)
- `auto_cleanup` (bool): Enable auto cleanup (default: True)
- `cleanup_interval_hours` (int): Cleanup interval (default: 24)
- `importance_threshold` (float): Min importance score (0.0-1.0, default: 0.3)
- `max_short_term_memories` (int): Max short-term memories (default: 1000)
- `max_long_term_memories` (int): Max long-term memories (default: 10000)
- `context_injection` (bool): Enable context injection (default: True)
- `context_limit` (int): Max context memories (1-10, default: 3)

---

## Agents

### MemoryAgent

Processes conversations and extracts structured memory information.

```python
from memori.agents import MemoryAgent
```

#### Constructor

```python
MemoryAgent(
    api_key: str | None = None,
    model: str | None = None,
    provider_config: ProviderConfig | None = None
)
```

#### Methods

##### process_conversation_async()

Process a conversation asynchronously.

```python
await memory_agent.process_conversation_async(
    chat_id: str,
    user_input: str,
    ai_output: str,
    context: ConversationContext | None = None,
    existing_memories: list[str] | None = None
) -> ProcessedLongTermMemory
```

**Parameters:**

- `chat_id` (str): Conversation identifier
- `user_input` (str): User's message
- `ai_output` (str): AI's response
- `context` (ConversationContext | None): Additional context
- `existing_memories` (list[str] | None): Existing memories for deduplication

**Returns:**

- `ProcessedLongTermMemory`: Processed memory with classification

**Example:**

```python
from memori.agents import MemoryAgent
from memori.utils import ConversationContext

agent = MemoryAgent(api_key="sk-...")

context = ConversationContext(
    session_id="session_123",
    model_used="gpt-4o",
    current_projects=["FastAPI project"],
    topic_thread="API development"
)

memory = await agent.process_conversation_async(
    chat_id="chat_456",
    user_input="How do I add authentication?",
    ai_output="You can use OAuth2 with FastAPI...",
    context=context
)

print(f"Classification: {memory.classification}")
print(f"Importance: {memory.importance}")
print(f"User context: {memory.is_user_context}")
```

---

### MemorySearchEngine

Searches and retrieves relevant memories.

```python
from memori.agents import MemorySearchEngine
```

#### Constructor

```python
MemorySearchEngine(
    api_key: str | None = None,
    model: str = "gpt-4o-mini",
    provider_config: ProviderConfig | None = None
)
```

#### Methods

##### search_memories_async()

Search for relevant memories asynchronously.

```python
await search_engine.search_memories_async(
    query: str,
    namespace: str = "default",
    limit: int = 5,
    filters: dict | None = None
) -> list[Memory]
```

**Example:**

```python
from memori.agents import MemorySearchEngine

engine = MemorySearchEngine(api_key="sk-...")

memories = await engine.search_memories_async(
    query="FastAPI authentication",
    namespace="user_123",
    limit=3
)

for memory in memories:
    print(memory.summary)
```

---

## Database

### DatabaseManager

Manages database connections and operations.

```python
from memori import DatabaseManager
```

#### Constructor

```python
DatabaseManager(
    connection_string: str,
    template: str = "basic",
    echo: bool = False
)
```

#### Methods

##### initialize()

Initialize database schema.

```python
db_manager.initialize() -> None
```

##### get_session()

Get a database session (context manager).

```python
with db_manager.get_session() as session:
    # Use session
    pass
```

##### execute_query()

Execute a raw SQL query.

```python
result = db_manager.execute_query(
    query: str,
    params: dict | None = None
) -> list[dict]
```

---

### Query Classes

#### MemoryQueries

Database queries for memory operations.

```python
from memori.database.queries import MemoryQueries

queries = MemoryQueries(db_manager)
```

**Methods:**

- `insert_memory(memory_data: dict) -> str`: Insert new memory
- `get_memory(memory_id: str) -> dict | None`: Get memory by ID
- `search_memories(query: str, limit: int) -> list[dict]`: Search memories
- `update_memory(memory_id: str, updates: dict) -> bool`: Update memory
- `delete_memory(memory_id: str) -> bool`: Delete memory
- `get_memories_by_namespace(namespace: str) -> list[dict]`: Get all memories in namespace

#### ChatQueries

Database queries for conversation operations.

```python
from memori.database.queries import ChatQueries

queries = ChatQueries(db_manager)
```

**Methods:**

- `insert_message(message_data: dict) -> str`: Insert chat message
- `get_conversation(chat_id: str, limit: int) -> list[dict]`: Get conversation history
- `delete_conversation(chat_id: str) -> bool`: Delete conversation

---

## Integrations

### MemoriOpenAI

OpenAI wrapper with automatic memory integration.

```python
from memori.integrations import MemoriOpenAI
```

#### Constructor

```python
client = MemoriOpenAI(
    api_key: str = None,
    memori: Memori | None = None,
    namespace: str = "default"
)
```

**Example:**

```python
from memori.integrations import MemoriOpenAI

client = MemoriOpenAI(namespace="user_123")

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello!"}]
)
# Memory automatically stored
```

---

### MemoriAnthropic

Anthropic wrapper with automatic memory integration.

```python
from memori.integrations import MemoriAnthropic
```

#### Constructor

```python
client = MemoriAnthropic(
    api_key: str = None,
    memori: Memori | None = None,
    namespace: str = "default"
)
```

**Example:**

```python
from memori.integrations import MemoriAnthropic

client = MemoriAnthropic(namespace="user_123")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

---

## Tools

### MemoryTool

Function calling tool for LLM memory access.

```python
from memori.tools import MemoryTool, create_memory_tool
```

#### create_memory_tool()

Create a memory search tool for function calling.

```python
tool = create_memory_tool(
    memori: Memori,
    namespace: str = "default"
) -> dict
```

**Returns:**

- `dict`: OpenAI function calling tool definition

**Example:**

```python
from memori import Memori
from memori.tools import create_memory_tool
from openai import OpenAI

memori = Memori()
memory_tool = create_memory_tool(memori)

client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "What do you remember about my projects?"}],
    tools=[memory_tool],
    tool_choice="auto"
)
```

---

## Data Models

### ProcessedMemory

Represents a processed memory entry.

```python
from memori.utils import ProcessedMemory
```

**Attributes:**

- `content` (str): Full memory content
- `summary` (str): Concise summary for search
- `classification` (MemoryClassification): Memory category
- `importance` (MemoryImportanceLevel): Importance level
- `topic` (str | None): Main topic/subject
- `entities` (list[str]): Extracted entities
- `keywords` (list[str]): Search keywords
- `is_user_context` (bool): Contains user personal info
- `is_preference` (bool): User preference/opinion
- `is_skill_knowledge` (bool): User abilities/expertise
- `is_current_project` (bool): Current work context
- `confidence_score` (float): AI confidence (0.0-1.0)
- `promotion_eligible` (bool): Should be promoted to short-term
- `session_id` (str): Session identifier
- `extraction_timestamp` (datetime): When memory was created

---

### MemoryClassification

Memory category enumeration.

```python
from memori.utils import MemoryClassification

class MemoryClassification(str, Enum):
    CONSCIOUS_INFO = "conscious-info"  # Auto-promote to short-term
    ESSENTIAL = "essential"             # Core facts
    CONTEXTUAL = "contextual"           # Current work context
    CONVERSATIONAL = "conversational"   # Regular discussions
    REFERENCE = "reference"             # Code/documentation
    PERSONAL = "personal"               # Life events
```

---

### MemoryImportanceLevel

Importance level enumeration.

```python
from memori.utils import MemoryImportanceLevel

class MemoryImportanceLevel(str, Enum):
    CRITICAL = "critical"  # Must never be lost
    HIGH = "high"          # Very important
    MEDIUM = "medium"      # Useful to remember
    LOW = "low"            # Nice to have
```

---

## Exceptions

### Base Exception

```python
from memori.utils import MemoriError

class MemoriError(Exception):
    """Base exception for all Memori errors"""
```

### Specific Exceptions

```python
from memori.utils import (
    DatabaseError,           # Database operation errors
    AgentError,              # Agent processing errors
    ConfigurationError,      # Configuration errors
    ValidationError,         # Input validation errors
    IntegrationError,        # Integration errors
    AuthenticationError,     # Authentication errors
    RateLimitError,          # Rate limiting errors
    MemoryNotFoundError,     # Memory not found
    ProcessingError,         # Memory processing errors
    TimeoutError,            # Operation timeout
    ResourceExhaustedError,  # Resource limits reached
    SecurityError,           # Security-related errors
    ConcurrentUpdateError    # Concurrent modification errors
)
```

**Example:**

```python
from memori import Memori
from memori.utils import DatabaseError, MemoryNotFoundError

try:
    memori = Memori(database_connect="invalid://connection")
    memori.enable()
except DatabaseError as e:
    print(f"Database error: {e}")
except MemoriError as e:
    print(f"General Memori error: {e}")
```

---

## Complete Example

```python
from memori import Memori, ConfigManager
from memori.utils import MemoryClassification
from openai import OpenAI

# Setup configuration
config = ConfigManager()
config.auto_load()

# Initialize Memori
memori = Memori(
    database_connect="postgresql://user:pass@localhost/memori",
    namespace="user_123",
    conscious_ingest=True,
    auto_ingest=True,
    model="gpt-4o-mini"
)

# Enable memory interception
memori.enable()

# Use OpenAI normally - Memori handles the rest
client = OpenAI()

# First conversation
response1 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "I'm building a FastAPI project"}]
)

# Later conversation - context automatically injected
response2 = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "How do I add authentication?"}]
)
# Memori knows about your FastAPI project!

# Search memories
memories = memori.search_memories("FastAPI authentication", limit=3)
for memory in memories:
    print(f"{memory.summary}")

# Get statistics
stats = memori.get_memory_stats()
print(f"Total memories: {stats['total']}")

# Disable when done
memori.disable()
```

---

## See Also

- [Developer Guide](./developer-guide.md) - Development setup and workflow
- [Architecture Deep Dive](./architecture-deep-dive.md) - System design details
- [Configuration Reference](./configuration-reference.md) - Complete config options
- [Examples](../examples/) - Usage examples

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
