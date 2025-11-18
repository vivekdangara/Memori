# Memori Developer Guide

## Table of Contents
1. [Introduction](#introduction)
2. [Development Environment Setup](#development-environment-setup)
3. [Project Structure](#project-structure)
4. [Core Concepts](#core-concepts)
5. [Development Workflow](#development-workflow)
6. [Testing](#testing)
7. [Code Style and Standards](#code-style-and-standards)
8. [Contributing](#contributing)
9. [Troubleshooting](#troubleshooting)

## Introduction

Memori is an open-source SQL-Native memory engine for AI agents and LLM applications. This guide will help you understand the codebase, set up your development environment, and contribute effectively to the project.

### Key Features
- **SQL-Native Storage**: Uses standard SQL databases (SQLite, PostgreSQL, MySQL, MongoDB)
- **LiteLLM Integration**: Works with 100+ LLM providers through LiteLLM
- **Intelligent Memory Processing**: Automatic entity extraction and context prioritization
- **Multi-User Support**: Namespace isolation for different users
- **Async Architecture**: Full async/await support for performance

## Development Environment Setup

### Prerequisites
- Python 3.10 or higher
- Git
- pip and virtualenv
- (Optional) PostgreSQL or MySQL for testing database integrations

### Installation Steps

1. **Clone the Repository**
   ```bash
   git clone https://github.com/GibsonAI/memori.git
   cd memori
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Development Dependencies**
   ```bash
   pip install -e ".[dev,all]"
   ```

4. **Install Pre-commit Hooks**
   ```bash
   pre-commit install
   ```

5. **Set Up Environment Variables**
   ```bash
   cp .env.example .env  # If available
   # Edit .env with your API keys
   export MEMORI_AGENTS__OPENAI_API_KEY="sk-..."
   ```

### Verify Installation

```bash
# Run tests
pytest tests/

# Check code formatting
black --check memori/
ruff check memori/

# Type checking
mypy memori/
```

## Project Structure

```
memori/
├── memori/                    # Main package directory
│   ├── __init__.py           # Package initialization and exports
│   ├── agents/               # Memory processing agents
│   │   ├── memory_agent.py   # Conversation processing agent
│   │   ├── retrieval_agent.py # Memory search and retrieval
│   │   └── conscious_agent.py # Background memory promotion
│   ├── config/               # Configuration management
│   │   ├── settings.py       # Pydantic settings models
│   │   ├── manager.py        # ConfigManager for loading config
│   │   └── memory_manager.py # Memory-specific configuration
│   ├── core/                 # Core functionality
│   │   ├── memory.py         # Main Memori class
│   │   ├── database.py       # DatabaseManager
│   │   ├── providers.py      # LLM provider configurations
│   │   └── conversation.py   # Conversation tracking
│   ├── database/             # Database layer
│   │   ├── adapters/         # Database-specific adapters
│   │   ├── connectors/       # Database connection managers
│   │   ├── queries/          # Query builders
│   │   ├── search/           # Full-text search implementations
│   │   ├── models.py         # SQLAlchemy models
│   │   └── sqlalchemy_manager.py # SQLAlchemy session management
│   ├── integrations/         # LLM framework integrations
│   │   ├── openai_integration.py
│   │   ├── anthropic_integration.py
│   │   └── litellm_integration.py
│   ├── security/             # Security features
│   │   └── auth.py           # Authentication helpers
│   ├── tools/                # Tool integrations
│   │   └── memory_tool.py    # Function calling tools
│   └── utils/                # Utility functions
│       ├── pydantic_models.py # Data models
│       ├── exceptions.py     # Custom exceptions
│       ├── validators.py     # Input validation
│       ├── logging.py        # Logging configuration
│       └── helpers.py        # Helper functions
├── examples/                 # Example scripts
├── demos/                    # Interactive demos
├── tests/                    # Test suite
├── docs/                     # Documentation
├── pyproject.toml           # Project configuration
└── README.md                # Main documentation
```

### Key Modules

#### 1. **memori/core/memory.py** - Main Entry Point
The `Memori` class is the primary interface for the library:
- Manages LiteLLM callbacks for intercepting LLM calls
- Handles memory injection and extraction
- Coordinates between agents and database

#### 2. **memori/agents/** - Intelligence Layer
- **MemoryAgent**: Processes conversations and extracts structured information
- **RetrievalAgent**: Searches and retrieves relevant memories
- **ConsciousAgent**: Background promotion of important memories

#### 3. **memori/database/** - Persistence Layer
- **Adapters**: Database-specific implementations (SQLite, PostgreSQL, MySQL, MongoDB)
- **Connectors**: Connection management and pooling
- **Queries**: Query builders for different operations
- **Search**: Full-text search implementations

#### 4. **memori/integrations/** - LLM Framework Support
- OpenAI wrapper
- Anthropic wrapper
- LiteLLM native callback integration

## Core Concepts

### 1. Memory Processing Pipeline

```
User Message → LLM Call → Memori Intercept → Context Injection → LLM Response → Memory Extraction → Storage
```

**Pre-Call Hook:**
1. User calls `client.chat.completions.create()`
2. Memori intercepts via LiteLLM callback
3. RetrievalAgent searches for relevant context
4. Context injected into messages
5. Call forwarded to LLM provider

**Post-Call Hook:**
6. LLM returns response
7. MemoryAgent processes conversation
8. Entities extracted and categorized
9. Memory stored in database
10. Response returned to user

### 2. Memory Classification System

Memories are classified into categories:

- **CONSCIOUS_INFO**: User context (auto-promoted to short-term)
- **ESSENTIAL**: Core facts and preferences
- **CONTEXTUAL**: Current work context
- **CONVERSATIONAL**: Regular discussions
- **REFERENCE**: Code examples and documentation
- **PERSONAL**: Life events and interests

### 3. Importance Levels

- **CRITICAL**: Must never be lost
- **HIGH**: Very important for context
- **MEDIUM**: Useful to remember
- **LOW**: Nice to have

### 4. Memory Storage Tiers

- **Short-term**: Working memory for current session (in-memory + database)
- **Long-term**: Persistent storage for all conversations
- **Conscious Context**: Promoted memories available to all sessions

### 5. Namespace Isolation

```python
memori = Memori(namespace="user_123")  # User-specific memory
memori = Memori(namespace="global", shared_memory=True)  # Shared memory
```

## Development Workflow

### 1. Feature Development

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Write tests first (TDD approach recommended)**
   ```python
   # tests/test_your_feature.py
   def test_your_feature():
       memori = Memori()
       result = memori.your_feature()
       assert result == expected
   ```

3. **Implement the feature**
   ```python
   # memori/core/memory.py
   def your_feature(self):
       # Implementation
       pass
   ```

4. **Run tests and linting**
   ```bash
   pytest tests/test_your_feature.py
   black memori/
   ruff check memori/
   mypy memori/
   ```

5. **Update documentation**
   - Add docstrings
   - Update relevant docs
   - Add examples if needed

6. **Commit and push**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   git push origin feature/your-feature-name
   ```

### 2. Bug Fixes

1. **Create a bug fix branch**
   ```bash
   git checkout -b fix/bug-description
   ```

2. **Write a failing test that reproduces the bug**
   ```python
   def test_bug_reproduction():
       # Test that currently fails
       pass
   ```

3. **Fix the bug**

4. **Verify test passes**
   ```bash
   pytest tests/test_bug_reproduction.py
   ```

5. **Submit PR**

### 3. Code Review Process

1. All PRs require at least one approval
2. CI checks must pass (tests, linting, type checking)
3. Documentation must be updated
4. No breaking changes without discussion
5. Follow conventional commit messages

## Testing

### Test Structure

```
tests/
├── unit/                    # Unit tests
│   ├── test_memory.py
│   ├── test_agents.py
│   └── test_database.py
├── integration/             # Integration tests
│   ├── test_openai_integration.py
│   └── test_database_integration.py
└── conftest.py             # Pytest fixtures
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/unit/test_memory.py

# Run specific test
pytest tests/unit/test_memory.py::test_memori_initialization

# Run with coverage
pytest --cov=memori --cov-report=html

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### Writing Tests

```python
import pytest
from memori import Memori

class TestMemori:
    def test_initialization(self):
        """Test Memori initializes correctly"""
        memori = Memori()
        assert memori is not None
        assert memori.namespace == "default"

    def test_enable_disable(self):
        """Test enable/disable functionality"""
        memori = Memori()
        memori.enable()
        assert memori._enabled is True

        memori.disable()
        assert memori._enabled is False

    @pytest.mark.asyncio
    async def test_async_memory_processing(self):
        """Test async memory processing"""
        memori = Memori()
        result = await memori.process_memory_async(
            user_input="Test input",
            ai_output="Test output"
        )
        assert result is not None
```

### Test Fixtures

```python
# conftest.py
import pytest
from memori import Memori

@pytest.fixture
def memori_instance():
    """Provide a clean Memori instance for each test"""
    memori = Memori(database_connect="sqlite:///:memory:")
    yield memori
    memori.disable()

@pytest.fixture
def mock_openai_client(mocker):
    """Mock OpenAI client for testing"""
    mock = mocker.patch("openai.OpenAI")
    return mock
```

## Code Style and Standards

### Python Style Guide

We follow PEP 8 with some modifications:
- **Line length**: 88 characters (Black default)
- **String quotes**: Double quotes preferred
- **Import order**: isort with Black profile
- **Type hints**: Required for public APIs

### Code Formatting

```bash
# Format code with Black
black memori/ tests/

# Sort imports
isort memori/ tests/

# Check linting
ruff check memori/

# Auto-fix linting issues
ruff check --fix memori/
```

### Type Checking

```bash
# Run mypy
mypy memori/

# Check specific file
mypy memori/core/memory.py
```

### Docstring Format

We use Google-style docstrings:

```python
def process_memory(
    self,
    user_input: str,
    ai_output: str,
    namespace: str | None = None
) -> ProcessedMemory:
    """
    Process a conversation and extract memory.

    Args:
        user_input: The user's input message
        ai_output: The AI's response
        namespace: Optional namespace for memory isolation

    Returns:
        ProcessedMemory object containing extracted information

    Raises:
        MemoriError: If memory processing fails
        ValidationError: If inputs are invalid

    Example:
        >>> memori = Memori()
        >>> memory = memori.process_memory(
        ...     user_input="I love Python",
        ...     ai_output="Python is great!"
        ... )
        >>> print(memory.summary)
    """
    pass
```

### Commit Message Format

We follow Conventional Commits:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Test additions or changes
- `chore`: Build process or auxiliary tool changes

**Examples:**
```
feat(agents): add conscious memory promotion
fix(database): resolve connection pool leak
docs(api): update Memori class documentation
refactor(core): simplify memory injection logic
test(integration): add PostgreSQL integration tests
```

## Contributing

### Getting Started

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Update documentation
6. Submit a pull request

### Pull Request Guidelines

1. **Clear description**: Explain what and why
2. **Tests**: Add or update tests for your changes
3. **Documentation**: Update relevant docs
4. **Linting**: Ensure code passes all checks
5. **Small PRs**: Keep changes focused and atomic
6. **No breaking changes**: Discuss first if needed

### Code Review Checklist

- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] Code follows style guidelines
- [ ] Type hints added for public APIs
- [ ] No breaking changes (or discussed)
- [ ] Commit messages follow convention
- [ ] No merge conflicts

## Troubleshooting

### Common Issues

#### 1. Import Errors

**Problem**: `ModuleNotFoundError: No module named 'memori'`

**Solution**:
```bash
# Install in editable mode
pip install -e .

# Or reinstall
pip uninstall memorisdk
pip install -e ".[dev]"
```

#### 2. Database Connection Issues

**Problem**: `DatabaseError: Connection failed`

**Solution**:
```python
# Check connection string
from memori import Memori

# Explicit connection
memori = Memori(database_connect="sqlite:///test.db")

# For PostgreSQL
memori = Memori(database_connect="postgresql://user:pass@localhost/memori")
```

#### 3. API Key Issues

**Problem**: `AuthenticationError: Invalid API key`

**Solution**:
```bash
# Set environment variable
export MEMORI_AGENTS__OPENAI_API_KEY="sk-..."

# Or pass directly
memori = Memori(openai_api_key="sk-...")
```

#### 4. Test Failures

**Problem**: Tests fail with database errors

**Solution**:
```bash
# Use in-memory database for tests
pytest --memori-db="sqlite:///:memory:"

# Or clean test database
rm test_memori.db
pytest
```

#### 5. Type Checking Errors

**Problem**: `mypy` reports many errors

**Solution**:
```bash
# Check specific file
mypy memori/core/memory.py

# Ignore certain errors (in pyproject.toml)
[tool.mypy]
disable_error_code = ["import-untyped"]
```

### Debug Mode

Enable debug logging:

```python
from memori import Memori, LogLevel

memori = Memori(
    debug=True,
    verbose=True,
    logging_level=LogLevel.DEBUG
)
```

### Getting Help

- **Documentation**: https://www.gibsonai.com/docs/memori
- **Discord**: https://discord.gg/abD4eGym6v
- **GitHub Issues**: https://github.com/GibsonAI/memori/issues
- **Discussions**: https://github.com/GibsonAI/memori/discussions

### Performance Profiling

```python
import cProfile
from memori import Memori

memori = Memori()

# Profile a specific operation
cProfile.run('memori.process_memory(user_input, ai_output)')
```

### Memory Debugging

```python
# Enable SQL echo to see database queries
memori = Memori(echo_sql=True)

# Check memory stats
stats = memori.get_memory_stats()
print(f"Total memories: {stats['total']}")
print(f"Short-term: {stats['short_term']}")
print(f"Long-term: {stats['long_term']}")
```

---

## Next Steps

- Read the [API Reference](./api-reference.md) for detailed API documentation
- Check out [Architecture Deep Dive](./architecture-deep-dive.md) for system design
- Explore [Examples](../examples/) for usage patterns
- Join our [Discord](https://discord.gg/abD4eGym6v) community

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
