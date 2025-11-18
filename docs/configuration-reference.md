# Memori Configuration Reference

## Table of Contents
1. [Overview](#overview)
2. [Configuration Methods](#configuration-methods)
3. [Environment Variables](#environment-variables)
4. [Configuration File](#configuration-file)
5. [Programmatic Configuration](#programmatic-configuration)
6. [Configuration Settings](#configuration-settings)
7. [Provider Configuration](#provider-configuration)
8. [Advanced Configuration](#advanced-configuration)
9. [Configuration Examples](#configuration-examples)

---

## Overview

Memori supports multiple configuration methods to fit different deployment scenarios:

1. **Environment Variables**: Recommended for production
2. **Configuration Files**: JSON or YAML files for complex setups
3. **Programmatic**: Direct Python API calls
4. **Auto-detection**: Automatic loading from environment

### Configuration Priority

Configuration is loaded in the following order (later overrides earlier):

1. Default values (hardcoded)
2. Configuration file (if specified)
3. Environment variables
4. Programmatic parameters (constructor args)

---

## Configuration Methods

### 1. Environment Variables

Recommended for production deployments.

```bash
# Set environment variables
export MEMORI_DATABASE__CONNECTION_STRING="postgresql://user:pass@localhost/memori"
export MEMORI_AGENTS__OPENAI_API_KEY="sk-..."
export MEMORI_MEMORY__NAMESPACE="production"
export MEMORI_LOGGING__LEVEL="INFO"
```

```python
from memori import Memori, ConfigManager

# Auto-load from environment
config = ConfigManager()
config.auto_load()

memori = Memori()
```

### 2. Configuration File

Best for complex configurations with multiple environments.

**config.json**:
```json
{
  "version": "1.0.0",
  "debug": false,
  "verbose": false,
  "database": {
    "connection_string": "postgresql://user:pass@localhost/memori",
    "pool_size": 10,
    "echo_sql": false
  },
  "agents": {
    "openai_api_key": "sk-...",
    "default_model": "gpt-4o",
    "temperature": 0.1,
    "max_tokens": 2000
  },
  "memory": {
    "namespace": "production",
    "retention_policy": "30_days",
    "importance_threshold": 0.3
  },
  "logging": {
    "level": "INFO",
    "log_to_file": true,
    "log_file_path": "logs/memori.log"
  }
}
```

```python
from memori import Memori, ConfigManager

# Load from file
config = ConfigManager(config_path="config.json")
memori = Memori()
```

### 3. Programmatic Configuration

Direct Python API for dynamic configuration.

```python
from memori import Memori

memori = Memori(
    database_connect="postgresql://user:pass@localhost/memori",
    namespace="user_123",
    conscious_ingest=True,
    auto_ingest=True,
    openai_api_key="sk-...",
    model="gpt-4o-mini",
    verbose=True
)
```

---

## Environment Variables

### Naming Convention

Environment variables use the format: `MEMORI_<SECTION>__<SETTING>`

- Prefix: `MEMORI_`
- Section delimiter: `__` (double underscore)
- Case: UPPERCASE

### All Environment Variables

#### Database Settings

```bash
# Database connection
export MEMORI_DATABASE__CONNECTION_STRING="sqlite:///memori.db"
export MEMORI_DATABASE__DATABASE_TYPE="sqlite"  # sqlite|postgresql|mysql|mongodb
export MEMORI_DATABASE__TEMPLATE="basic"

# Connection pooling
export MEMORI_DATABASE__POOL_SIZE="10"
export MEMORI_DATABASE__ECHO_SQL="false"

# Migrations
export MEMORI_DATABASE__MIGRATION_AUTO="true"

# Backups
export MEMORI_DATABASE__BACKUP_ENABLED="false"
export MEMORI_DATABASE__BACKUP_INTERVAL_HOURS="24"
```

#### Agent Settings

```bash
# API keys
export MEMORI_AGENTS__OPENAI_API_KEY="sk-..."

# Model configuration
export MEMORI_AGENTS__DEFAULT_MODEL="gpt-4o"
export MEMORI_AGENTS__FALLBACK_MODEL="gpt-3.5-turbo"
export MEMORI_AGENTS__MAX_TOKENS="2000"
export MEMORI_AGENTS__TEMPERATURE="0.1"

# Performance
export MEMORI_AGENTS__TIMEOUT_SECONDS="30"
export MEMORI_AGENTS__RETRY_ATTEMPTS="3"

# Features
export MEMORI_AGENTS__CONSCIOUS_INGEST="true"
```

#### Memory Settings

```bash
# Namespace configuration
export MEMORI_MEMORY__NAMESPACE="default"
export MEMORI_MEMORY__SHARED_MEMORY="false"

# Retention policies
export MEMORI_MEMORY__RETENTION_POLICY="30_days"  # 7_days|30_days|90_days|permanent
export MEMORI_MEMORY__AUTO_CLEANUP="true"
export MEMORI_MEMORY__CLEANUP_INTERVAL_HOURS="24"

# Memory limits
export MEMORI_MEMORY__IMPORTANCE_THRESHOLD="0.3"
export MEMORI_MEMORY__MAX_SHORT_TERM_MEMORIES="1000"
export MEMORI_MEMORY__MAX_LONG_TERM_MEMORIES="10000"

# Context injection
export MEMORI_MEMORY__CONTEXT_INJECTION="true"
export MEMORI_MEMORY__CONTEXT_LIMIT="3"
```

#### Logging Settings

```bash
# Logging level
export MEMORI_LOGGING__LEVEL="INFO"  # DEBUG|INFO|WARNING|ERROR|CRITICAL

# Log format
export MEMORI_LOGGING__FORMAT="<green>{time}</green> | <level>{level}</level> | {message}"

# File logging
export MEMORI_LOGGING__LOG_TO_FILE="false"
export MEMORI_LOGGING__LOG_FILE_PATH="logs/memori.log"
export MEMORI_LOGGING__LOG_ROTATION="10 MB"
export MEMORI_LOGGING__LOG_RETENTION="30 days"
export MEMORI_LOGGING__LOG_COMPRESSION="gz"

# Structured logging
export MEMORI_LOGGING__STRUCTURED_LOGGING="false"
```

#### Integration Settings

```bash
# Integration features
export MEMORI_INTEGRATIONS__LITELLM_ENABLED="true"
export MEMORI_INTEGRATIONS__OPENAI_WRAPPER_ENABLED="false"
export MEMORI_INTEGRATIONS__ANTHROPIC_WRAPPER_ENABLED="false"
export MEMORI_INTEGRATIONS__AUTO_ENABLE_ON_IMPORT="false"
export MEMORI_INTEGRATIONS__CALLBACK_TIMEOUT="5"
```

#### Debug Settings

```bash
# Debug mode
export MEMORI_DEBUG="false"
export MEMORI_VERBOSE="false"
```

---

## Configuration File

### JSON Format

**config.json**:
```json
{
  "version": "1.0.0",
  "debug": false,
  "verbose": false,
  "database": {
    "connection_string": "postgresql://user:pass@localhost/memori",
    "database_type": "postgresql",
    "template": "basic",
    "pool_size": 10,
    "echo_sql": false,
    "migration_auto": true,
    "backup_enabled": false,
    "backup_interval_hours": 24
  },
  "agents": {
    "openai_api_key": "sk-...",
    "default_model": "gpt-4o",
    "fallback_model": "gpt-3.5-turbo",
    "max_tokens": 2000,
    "temperature": 0.1,
    "timeout_seconds": 30,
    "retry_attempts": 3,
    "conscious_ingest": true
  },
  "logging": {
    "level": "INFO",
    "format": "<green>{time}</green> | <level>{level}</level> | {message}",
    "log_to_file": true,
    "log_file_path": "logs/memori.log",
    "log_rotation": "10 MB",
    "log_retention": "30 days",
    "log_compression": "gz",
    "structured_logging": false
  },
  "memory": {
    "namespace": "default",
    "shared_memory": false,
    "retention_policy": "30_days",
    "auto_cleanup": true,
    "cleanup_interval_hours": 24,
    "importance_threshold": 0.3,
    "max_short_term_memories": 1000,
    "max_long_term_memories": 10000,
    "context_injection": true,
    "context_limit": 3
  },
  "integrations": {
    "litellm_enabled": true,
    "openai_wrapper_enabled": false,
    "anthropic_wrapper_enabled": false,
    "auto_enable_on_import": false,
    "callback_timeout": 5
  },
  "custom_settings": {
    "app_name": "MyApp",
    "environment": "production"
  }
}
```

### YAML Format

**config.yaml**:
```yaml
version: "1.0.0"
debug: false
verbose: false

database:
  connection_string: "postgresql://user:pass@localhost/memori"
  database_type: "postgresql"
  pool_size: 10
  echo_sql: false

agents:
  openai_api_key: "sk-..."
  default_model: "gpt-4o"
  temperature: 0.1
  max_tokens: 2000

memory:
  namespace: "default"
  retention_policy: "30_days"
  importance_threshold: 0.3

logging:
  level: "INFO"
  log_to_file: true
  log_file_path: "logs/memori.log"
```

### Loading Configuration Files

```python
from memori import MemoriSettings

# Load JSON
settings = MemoriSettings.from_file("config.json")

# Load YAML
settings = MemoriSettings.from_file("config.yaml")

# Save configuration
settings.to_file("config.json", format="json")
settings.to_file("config.yaml", format="yaml")
```

---

## Programmatic Configuration

### Basic Configuration

```python
from memori import Memori

memori = Memori(
    # Database
    database_connect="sqlite:///memori.db",

    # Namespace
    namespace="user_123",

    # Features
    conscious_ingest=True,
    auto_ingest=False,

    # API configuration
    openai_api_key="sk-...",
    model="gpt-4o-mini",

    # Debugging
    verbose=True
)
```

### Advanced Configuration

```python
from memori import (
    Memori,
    MemoriSettings,
    DatabaseSettings,
    AgentSettings,
    MemorySettings,
    LoggingSettings
)

# Build complete settings object
settings = MemoriSettings(
    debug=False,
    verbose=False,
    database=DatabaseSettings(
        connection_string="postgresql://user:pass@localhost/memori",
        pool_size=10,
        echo_sql=False
    ),
    agents=AgentSettings(
        openai_api_key="sk-...",
        default_model="gpt-4o",
        temperature=0.1,
        max_tokens=2000
    ),
    memory=MemorySettings(
        namespace="production",
        retention_policy="30_days",
        importance_threshold=0.3
    ),
    logging=LoggingSettings(
        level="INFO",
        log_to_file=True
    )
)

# Use settings
memori = Memori(**settings.dict())
```

---

## Configuration Settings

### Database Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `connection_string` | str | `"sqlite:///memori.db"` | Database connection URL |
| `database_type` | DatabaseType | `SQLITE` | Database type (sqlite, postgresql, mysql, mongodb) |
| `template` | str | `"basic"` | Database template |
| `pool_size` | int | `10` | Connection pool size (1-100) |
| `echo_sql` | bool | `False` | Log SQL statements |
| `migration_auto` | bool | `True` | Auto-run migrations |
| `backup_enabled` | bool | `False` | Enable backups |
| `backup_interval_hours` | int | `24` | Backup interval |

### Agent Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `openai_api_key` | str | `None` | OpenAI API key |
| `default_model` | str | `"gpt-4o"` | Default LLM model |
| `fallback_model` | str | `"gpt-3.5-turbo"` | Fallback model |
| `max_tokens` | int | `2000` | Max tokens per call (100-8000) |
| `temperature` | float | `0.1` | Model temperature (0.0-2.0) |
| `timeout_seconds` | int | `30` | API timeout (5-300s) |
| `retry_attempts` | int | `3` | Retry attempts (1-10) |
| `conscious_ingest` | bool | `True` | Enable intelligent filtering |

### Memory Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `namespace` | str | `"default"` | Memory namespace |
| `shared_memory` | bool | `False` | Enable shared memory |
| `retention_policy` | RetentionPolicy | `DAYS_30` | Retention policy |
| `auto_cleanup` | bool | `True` | Auto cleanup expired memories |
| `cleanup_interval_hours` | int | `24` | Cleanup interval |
| `importance_threshold` | float | `0.3` | Min importance (0.0-1.0) |
| `max_short_term_memories` | int | `1000` | Max short-term memories |
| `max_long_term_memories` | int | `10000` | Max long-term memories |
| `context_injection` | bool | `True` | Enable context injection |
| `context_limit` | int | `3` | Max context memories (1-10) |

### Logging Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `level` | LogLevel | `INFO` | Logging level |
| `format` | str | Custom | Log message format |
| `log_to_file` | bool | `False` | Enable file logging |
| `log_file_path` | str | `"logs/memori.log"` | Log file path |
| `log_rotation` | str | `"10 MB"` | Log rotation size |
| `log_retention` | str | `"30 days"` | Log retention period |
| `log_compression` | str | `"gz"` | Log compression format |
| `structured_logging` | bool | `False` | Enable JSON logging |

---

## Provider Configuration

### OpenAI Configuration

```python
from memori import Memori

# Simple OpenAI configuration
memori = Memori(
    openai_api_key="sk-...",
    model="gpt-4o"
)
```

### Azure OpenAI Configuration

```python
from memori import Memori
from memori.core.providers import ProviderConfig

# Azure configuration
provider_config = ProviderConfig.from_azure(
    api_key="your-azure-key",
    azure_endpoint="https://your-resource.openai.azure.com/",
    azure_deployment="gpt-4",
    api_version="2024-02-01"
)

memori = Memori(provider_config=provider_config)
```

### Custom OpenAI-Compatible Endpoint

```python
from memori import Memori
from memori.core.providers import ProviderConfig

# Custom endpoint (e.g., Ollama, LocalAI)
provider_config = ProviderConfig.from_custom(
    base_url="http://localhost:11434/v1",
    api_key="not-needed",
    model="llama2"
)

memori = Memori(provider_config=provider_config)
```

### LiteLLM Multi-Provider

```python
from memori import Memori

# Works with any LiteLLM-supported provider
memori = Memori(
    openai_api_key="sk-...",  # OpenAI
    model="gpt-4o"
)

# Or Anthropic
memori = Memori(
    openai_api_key="sk-ant-...",  # Actually Anthropic key
    model="claude-3-5-sonnet-20241022"
)

# Or other providers
memori = Memori(
    openai_api_key="...",
    model="gemini/gemini-pro"  # Google Gemini
)
```

---

## Advanced Configuration

### Multi-Tenant Configuration

```python
from memori import Memori

# Per-user isolation
memori_user1 = Memori(
    namespace="user_123",
    database_connect="postgresql://user:pass@localhost/memori"
)

memori_user2 = Memori(
    namespace="user_456",
    database_connect="postgresql://user:pass@localhost/memori"
)

# Per-assistant isolation
memori_bot1 = Memori(
    namespace="user_123",
    assistant_id="bot_abc"
)

memori_bot2 = Memori(
    namespace="user_123",
    assistant_id="bot_xyz"
)
```

### Production Configuration

```python
from memori import Memori

memori = Memori(
    # Production database
    database_connect="postgresql://user:pass@prod-db.example.com/memori",

    # Namespace
    namespace="production",

    # Performance
    pool_size=20,
    max_overflow=10,

    # Features
    conscious_ingest=True,
    auto_ingest=True,

    # Logging
    verbose=False,
    debug=False,

    # API configuration
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    model="gpt-4o",
    timeout_seconds=60
)
```

### Development Configuration

```python
from memori import Memori

memori = Memori(
    # SQLite for development
    database_connect="sqlite:///dev_memori.db",

    # Namespace
    namespace="development",

    # Debug mode
    verbose=True,
    debug=True,
    echo_sql=True,

    # Features
    conscious_ingest=True,
    auto_ingest=False,

    # Faster model for development
    model="gpt-4o-mini"
)
```

---

## Configuration Examples

### Example 1: Basic Setup

```python
from memori import Memori
from openai import OpenAI

# Simple configuration
memori = Memori()
memori.enable()

client = OpenAI()
```

### Example 2: PostgreSQL Production

```python
import os
from memori import Memori

memori = Memori(
    database_connect=os.getenv("DATABASE_URL"),
    namespace=os.getenv("USER_ID"),
    conscious_ingest=True,
    auto_ingest=True,
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    model="gpt-4o",
    pool_size=20
)
memori.enable()
```

### Example 3: Multi-User FastAPI

```python
from fastapi import FastAPI, Depends
from memori import Memori

app = FastAPI()

def get_memori(user_id: str) -> Memori:
    """Get or create Memori instance for user"""
    return Memori(
        database_connect="postgresql://user:pass@localhost/memori",
        namespace=f"user_{user_id}",
        conscious_ingest=True
    )

@app.post("/chat")
async def chat(
    message: str,
    user_id: str,
    memori: Memori = Depends(get_memori)
):
    memori.enable()
    # Process chat...
```

### Example 4: ConfigManager Auto-load

```python
from memori import Memori, ConfigManager

# Load from environment + config file
config = ConfigManager()
config.auto_load()

# Use auto-loaded config
memori = Memori()
memori.enable()
```

### Example 5: Custom Configuration Class

```python
from memori import MemoriSettings
from pydantic import Field

class MyAppSettings(MemoriSettings):
    """Extended settings with custom fields"""

    # Add custom settings
    app_name: str = Field(default="MyApp")
    environment: str = Field(default="development")
    feature_flags: dict = Field(default_factory=dict)

    class Config:
        env_prefix = "MYAPP_"

# Use custom settings
settings = MyAppSettings.from_env()
memori = Memori(**settings.dict())
```

---

## Best Practices

### 1. Use Environment Variables in Production

```bash
# .env file (don't commit!)
MEMORI_DATABASE__CONNECTION_STRING="postgresql://..."
MEMORI_AGENTS__OPENAI_API_KEY="sk-..."
MEMORI_MEMORY__NAMESPACE="production"
```

```python
from memori import Memori
import os
from dotenv import load_dotenv

load_dotenv()
memori = Memori()
```

### 2. Separate Configs per Environment

```
config/
  ├── development.json
  ├── staging.json
  └── production.json
```

```python
import os
from memori import ConfigManager

env = os.getenv("ENVIRONMENT", "development")
config = ConfigManager(config_path=f"config/{env}.json")
```

### 3. Validate Configuration

```python
from memori import MemoriSettings

try:
    settings = MemoriSettings.from_file("config.json")
    print("Configuration valid!")
except Exception as e:
    print(f"Configuration error: {e}")
```

### 4. Use Type-Safe Settings

```python
from memori import MemoriSettings

# Type-safe access
settings = MemoriSettings.from_env()
print(settings.database.pool_size)  # Type: int
print(settings.agents.temperature)  # Type: float
```

---

## Troubleshooting

### Configuration Not Loading

```python
# Debug configuration loading
from memori import ConfigManager
import logging

logging.basicConfig(level=logging.DEBUG)

config = ConfigManager()
config.auto_load()
print(config.settings.dict())  # Print all settings
```

### Environment Variables Not Working

```bash
# Check environment variable format
export MEMORI_DATABASE__CONNECTION_STRING="..."  # Correct (double underscore)
export MEMORI_DATABASE_CONNECTION_STRING="..."   # Wrong (single underscore)
```

### API Key Issues

```python
# Validate API key
from memori import AgentSettings

try:
    settings = AgentSettings(openai_api_key="invalid-key")
except ValueError as e:
    print(f"Invalid API key: {e}")
```

---

## See Also

- [Developer Guide](./developer-guide.md) - Development setup
- [API Reference](./api-reference.md) - Complete API documentation
- [Examples](../examples/) - Usage examples

---

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
