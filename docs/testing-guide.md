# Memori Testing Guide

## Table of Contents
1. [Overview](#overview)
2. [Test Structure](#test-structure)
3. [Running Tests](#running-tests)
4. [Writing Tests](#writing-tests)
5. [Test Fixtures](#test-fixtures)
6. [Mocking and Stubbing](#mocking-and-stubbing)
7. [Integration Tests](#integration-tests)
8. [Database Testing](#database-testing)
9. [Async Testing](#async-testing)
10. [Coverage and Reporting](#coverage-and-reporting)
11. [Continuous Integration](#continuous-integration)
12. [Best Practices](#best-practices)

---

## Overview

Memori uses **pytest** as the testing framework with support for:
- Unit tests
- Integration tests
- Async tests
- Database tests
- Mock/stub testing
- Coverage reporting

### Test Philosophy

1. **Comprehensive coverage**: Aim for >80% code coverage
2. **Fast unit tests**: Keep unit tests under 1 second each
3. **Isolated tests**: No dependencies between tests
4. **Realistic integration tests**: Test actual database operations
5. **Clear assertions**: One logical assertion per test

---

## Test Structure

### Directory Organization

```
tests/
├── conftest.py                # Global fixtures and configuration
├── unit/                      # Unit tests (fast, isolated)
│   ├── test_memory.py
│   ├── test_agents.py
│   ├── test_database.py
│   ├── test_config.py
│   └── test_utils.py
├── integration/               # Integration tests (slower, real dependencies)
│   ├── test_openai_integration.py
│   ├── test_anthropic_integration.py
│   ├── test_database_integration.py
│   └── test_end_to_end.py
├── fixtures/                  # Test data and fixtures
│   ├── test_data.json
│   └── sample_conversations.json
└── performance/               # Performance benchmarks
    └── test_benchmarks.py
```

### Test File Naming

- Unit tests: `test_<module_name>.py`
- Integration tests: `test_<integration_name>_integration.py`
- Test classes: `Test<ClassName>`
- Test functions: `test_<functionality>`

---

## Running Tests

### Basic Test Execution

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_memory.py

# Run specific test
pytest tests/unit/test_memory.py::test_memori_initialization

# Run specific test class
pytest tests/unit/test_memory.py::TestMemori

# Run specific test method
pytest tests/unit/test_memory.py::TestMemori::test_enable_disable
```

### Test Selection by Markers

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"

# Run specific markers
pytest -m "unit and not slow"
```

### Test Discovery

```bash
# Show all tests without running
pytest --collect-only

# Show test execution order
pytest --collect-only -q
```

### Parallel Execution

```bash
# Install pytest-xdist
pip install pytest-xdist

# Run tests in parallel (4 workers)
pytest -n 4

# Auto-detect number of CPUs
pytest -n auto
```

---

## Writing Tests

### Basic Test Structure

```python
import pytest
from memori import Memori

class TestMemori:
    """Test suite for Memori class"""

    def test_initialization(self):
        """Test Memori initializes correctly"""
        # Arrange
        database_connect = "sqlite:///:memory:"

        # Act
        memori = Memori(database_connect=database_connect)

        # Assert
        assert memori is not None
        assert memori.database_connect == database_connect
        assert memori.namespace == "default"

    def test_enable_disable(self):
        """Test enable/disable functionality"""
        # Arrange
        memori = Memori()

        # Act & Assert - Enable
        memori.enable()
        assert memori._enabled is True

        # Act & Assert - Disable
        memori.disable()
        assert memori._enabled is False

    def test_invalid_database_connection(self):
        """Test initialization with invalid database"""
        # Arrange & Act & Assert
        with pytest.raises(ValueError):
            Memori(database_connect="invalid://connection")
```

### Parametrized Tests

```python
import pytest
from memori import Memori

@pytest.mark.parametrize("database_type,connection_string", [
    ("sqlite", "sqlite:///:memory:"),
    ("sqlite", "sqlite:///test.db"),
    ("postgresql", "postgresql://user:pass@localhost/test"),
    ("mysql", "mysql://user:pass@localhost/test"),
])
def test_database_initialization(database_type, connection_string):
    """Test initialization with different databases"""
    memori = Memori(database_connect=connection_string)
    assert memori is not None
    assert memori.database_connect == connection_string
```

### Testing Exceptions

```python
import pytest
from memori import Memori
from memori.utils import DatabaseError, ValidationError

def test_invalid_namespace():
    """Test that invalid namespace raises ValidationError"""
    with pytest.raises(ValidationError, match="Invalid namespace"):
        Memori(namespace="invalid namespace!")

def test_database_connection_error():
    """Test database connection failure"""
    with pytest.raises(DatabaseError):
        memori = Memori(database_connect="postgresql://invalid/db")
        memori.enable()
```

---

## Test Fixtures

### Global Fixtures (conftest.py)

```python
# tests/conftest.py
import pytest
from memori import Memori

@pytest.fixture
def memori_instance():
    """Provide a clean Memori instance for each test"""
    memori = Memori(database_connect="sqlite:///:memory:")
    yield memori
    # Cleanup
    memori.disable()

@pytest.fixture
def test_database():
    """Provide a test database connection"""
    connection_string = "sqlite:///:memory:"
    # Setup
    yield connection_string
    # Teardown (if needed)

@pytest.fixture
def mock_openai_client(mocker):
    """Mock OpenAI client for testing"""
    mock_client = mocker.patch("openai.OpenAI")
    mock_response = {
        "choices": [{
            "message": {
                "content": "Test response"
            }
        }]
    }
    mock_client.return_value.chat.completions.create.return_value = mock_response
    return mock_client

@pytest.fixture
def sample_conversation():
    """Provide sample conversation data"""
    return {
        "user_input": "I'm building a FastAPI project",
        "ai_output": "Great! FastAPI is excellent for building APIs.",
        "chat_id": "test_chat_123",
        "session_id": "test_session"
    }
```

### Using Fixtures

```python
def test_with_fixtures(memori_instance, sample_conversation):
    """Test using fixtures"""
    # Fixtures automatically injected
    memori = memori_instance
    conversation = sample_conversation

    # Use fixtures in test
    memory = memori.process_memory(
        user_input=conversation["user_input"],
        ai_output=conversation["ai_output"]
    )

    assert memory is not None
    assert "FastAPI" in memory.summary
```

### Fixture Scopes

```python
@pytest.fixture(scope="session")
def database_engine():
    """Session-scoped fixture (created once per test session)"""
    from sqlalchemy import create_engine
    engine = create_engine("sqlite:///:memory:")
    yield engine
    engine.dispose()

@pytest.fixture(scope="module")
def module_memori():
    """Module-scoped fixture (created once per test module)"""
    memori = Memori()
    yield memori
    memori.disable()

@pytest.fixture(scope="function")
def function_memori():
    """Function-scoped fixture (created for each test function - default)"""
    memori = Memori()
    yield memori
    memori.disable()
```

---

## Mocking and Stubbing

### Mocking OpenAI API

```python
import pytest
from unittest.mock import Mock, patch
from memori import Memori

def test_memory_processing_with_mock(mocker):
    """Test memory processing with mocked OpenAI"""
    # Mock OpenAI client
    mock_client = mocker.patch("openai.OpenAI")

    # Setup mock response
    mock_response = Mock()
    mock_response.choices = [
        Mock(message=Mock(
            parsed=Mock(
                content="User is working on FastAPI",
                summary="FastAPI project",
                classification="contextual",
                importance="medium"
            )
        ))
    ]

    mock_client.return_value.beta.chat.completions.parse.return_value = mock_response

    # Test
    memori = Memori(openai_api_key="sk-test")
    result = memori.process_memory(
        user_input="I'm building a FastAPI project",
        ai_output="Great!"
    )

    assert result is not None
```

### Mocking Database

```python
def test_memory_storage_with_mock(mocker):
    """Test memory storage with mocked database"""
    # Mock database manager
    mock_db = mocker.patch("memori.database.sqlalchemy_manager.SQLAlchemyDatabaseManager")

    # Setup mock
    mock_session = Mock()
    mock_db.return_value.get_session.return_value.__enter__.return_value = mock_session

    # Test
    memori = Memori()
    memori.process_memory("test input", "test output")

    # Verify database interaction
    assert mock_session.add.called
    assert mock_session.commit.called
```

### Stubbing External Services

```python
from unittest.mock import patch

@patch('memori.agents.memory_agent.MemoryAgent.process_conversation_async')
async def test_with_stubbed_agent(mock_process):
    """Test with stubbed memory agent"""
    # Setup stub
    mock_process.return_value = Mock(
        content="Test content",
        classification="conversational",
        importance="low"
    )

    # Test
    memori = Memori()
    result = await memori.process_memory_async("input", "output")

    # Verify
    assert mock_process.called
    assert result.content == "Test content"
```

---

## Integration Tests

### OpenAI Integration Test

```python
import pytest
import os
from memori import Memori
from openai import OpenAI

@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OpenAI API key not available"
)
def test_openai_integration():
    """Test real OpenAI integration"""
    # Setup
    memori = Memori(
        database_connect="sqlite:///:memory:",
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )
    memori.enable()

    # Test
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say hello"}]
    )

    # Verify
    assert response is not None
    assert len(response.choices) > 0

    # Verify memory was stored
    memories = memori.search_memories("hello", limit=1)
    assert len(memories) > 0
```

### Database Integration Test

```python
import pytest
from memori import Memori

@pytest.mark.integration
@pytest.mark.parametrize("database_url", [
    "sqlite:///:memory:",
    "postgresql://test:test@localhost/test_memori",
    "mysql://test:test@localhost/test_memori"
])
def test_database_integration(database_url):
    """Test real database operations"""
    # Skip if database not available
    try:
        memori = Memori(database_connect=database_url)
    except Exception:
        pytest.skip(f"Database not available: {database_url}")

    # Test memory storage
    memory = memori.process_memory(
        user_input="Test input",
        ai_output="Test output"
    )

    assert memory is not None

    # Test retrieval
    memories = memori.search_memories("test", limit=1)
    assert len(memories) > 0
```

### End-to-End Test

```python
import pytest
from memori import Memori
from openai import OpenAI

@pytest.mark.integration
@pytest.mark.slow
def test_end_to_end_workflow():
    """Test complete workflow from conversation to retrieval"""
    # Setup
    memori = Memori(
        database_connect="sqlite:///test_e2e.db",
        conscious_ingest=True
    )
    memori.enable()

    client = OpenAI()

    # Step 1: First conversation
    response1 = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "I love Python programming"}]
    )
    assert response1 is not None

    # Step 2: Search for memory
    memories = memori.search_memories("Python", limit=5)
    assert len(memories) > 0
    assert any("Python" in m.content for m in memories)

    # Step 3: Second conversation (should have context)
    response2 = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "What programming language do I like?"}]
    )
    assert "Python" in response2.choices[0].message.content

    # Cleanup
    memori.disable()
```

---

## Database Testing

### In-Memory Database Tests

```python
import pytest
from memori import Memori

def test_with_in_memory_database():
    """Test using in-memory SQLite database"""
    memori = Memori(database_connect="sqlite:///:memory:")

    # Perform operations
    memory = memori.process_memory("input", "output")

    # Verify
    assert memory is not None

    # Database is automatically cleaned up
```

### Database Fixtures

```python
@pytest.fixture
def postgres_test_db():
    """Provide PostgreSQL test database"""
    from sqlalchemy import create_engine

    # Create test database
    engine = create_engine("postgresql://test:test@localhost/postgres")
    with engine.connect() as conn:
        conn.execute("CREATE DATABASE test_memori")

    yield "postgresql://test:test@localhost/test_memori"

    # Cleanup
    with engine.connect() as conn:
        conn.execute("DROP DATABASE test_memori")

def test_with_postgres(postgres_test_db):
    """Test with real PostgreSQL database"""
    memori = Memori(database_connect=postgres_test_db)
    # Test operations...
```

### Testing Migrations

```python
import pytest
from memori.database import DatabaseManager

def test_database_migration():
    """Test database schema migration"""
    db_manager = DatabaseManager("sqlite:///:memory:")

    # Initialize schema
    db_manager.initialize()

    # Verify tables exist
    tables = db_manager.get_table_names()
    assert "chat_history" in tables
    assert "short_term_memory" in tables
    assert "long_term_memory" in tables
```

---

## Async Testing

### Basic Async Test

```python
import pytest
from memori import Memori

@pytest.mark.asyncio
async def test_async_memory_processing():
    """Test async memory processing"""
    memori = Memori()

    # Async operation
    result = await memori.process_memory_async(
        user_input="Test input",
        ai_output="Test output"
    )

    # Assertions
    assert result is not None
    assert result.content != ""
```

### Testing Async Agents

```python
import pytest
from memori.agents import MemoryAgent

@pytest.mark.asyncio
async def test_memory_agent_async():
    """Test MemoryAgent async processing"""
    agent = MemoryAgent(api_key="sk-test")

    # Mock the OpenAI call
    # ... (setup mock)

    result = await agent.process_conversation_async(
        chat_id="test_123",
        user_input="Hello",
        ai_output="Hi there!"
    )

    assert result is not None
    assert result.classification is not None
```

### Async Fixtures

```python
@pytest.fixture
async def async_memori():
    """Async fixture for Memori instance"""
    memori = Memori()
    yield memori
    await memori.cleanup_async()  # If cleanup is async

@pytest.mark.asyncio
async def test_with_async_fixture(async_memori):
    """Test using async fixture"""
    result = await async_memori.process_memory_async("input", "output")
    assert result is not None
```

---

## Coverage and Reporting

### Running Coverage

```bash
# Install coverage plugin
pip install pytest-cov

# Run tests with coverage
pytest --cov=memori

# Generate HTML report
pytest --cov=memori --cov-report=html

# Generate XML report (for CI)
pytest --cov=memori --cov-report=xml

# Show missing lines
pytest --cov=memori --cov-report=term-missing
```

### Coverage Configuration

```ini
# pyproject.toml
[tool.coverage.run]
source = ["memori"]
omit = [
    "*/tests/*",
    "*/test_*",
    "archive/*",
    "examples/*"
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "if self.debug:",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
]
```

### Coverage Reports

```bash
# Terminal report
pytest --cov=memori --cov-report=term

# HTML report (opens in browser)
pytest --cov=memori --cov-report=html
open htmlcov/index.html

# Minimum coverage threshold
pytest --cov=memori --cov-fail-under=80
```

---

## Continuous Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v4
        with:
          python-version: ${{ matrix.python-version }}

      - name: Install dependencies
        run: |
          pip install -e ".[dev]"

      - name: Run linting
        run: |
          black --check memori/
          ruff check memori/
          mypy memori/

      - name: Run tests
        run: |
          pytest --cov=memori --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
```

---

## Best Practices

### 1. Test Organization

```python
# Good: Organized with clear sections
class TestMemori:
    """Test suite for Memori class"""

    # Initialization tests
    def test_initialization_default(self):
        pass

    def test_initialization_with_params(self):
        pass

    # Enable/disable tests
    def test_enable(self):
        pass

    def test_disable(self):
        pass

    # Memory processing tests
    def test_process_memory(self):
        pass
```

### 2. Clear Test Names

```python
# Good: Descriptive names
def test_memory_storage_with_valid_input_succeeds():
    pass

def test_memory_retrieval_with_empty_database_returns_empty_list():
    pass

# Bad: Vague names
def test_memory():
    pass

def test_function():
    pass
```

### 3. One Assertion Per Test

```python
# Good: Single logical assertion
def test_memori_initialization():
    memori = Memori()
    assert memori is not None

def test_memori_default_namespace():
    memori = Memori()
    assert memori.namespace == "default"

# Bad: Multiple unrelated assertions
def test_memori():
    memori = Memori()
    assert memori is not None
    assert memori.namespace == "default"
    assert memori._enabled is False
    # Too many things tested at once
```

### 4. Use Fixtures for Setup

```python
# Good: Use fixtures
@pytest.fixture
def memori():
    return Memori(database_connect="sqlite:///:memory:")

def test_with_fixture(memori):
    result = memori.process_memory("input", "output")
    assert result is not None

# Bad: Repeated setup
def test_without_fixture():
    memori = Memori(database_connect="sqlite:///:memory:")
    result = memori.process_memory("input", "output")
    assert result is not None
```

### 5. Test Edge Cases

```python
def test_empty_input():
    """Test with empty input"""
    memori = Memori()
    with pytest.raises(ValidationError):
        memori.process_memory("", "")

def test_very_long_input():
    """Test with very long input"""
    memori = Memori()
    long_input = "x" * 100000
    result = memori.process_memory(long_input, "output")
    assert result is not None

def test_special_characters():
    """Test with special characters"""
    memori = Memori()
    result = memori.process_memory("Test 'with' \"quotes\"", "Output")
    assert result is not None
```

---

## Troubleshooting

### Common Issues

#### 1. Tests Fail Randomly

**Problem**: Tests pass sometimes, fail other times

**Solution**: Check for:
- Shared state between tests
- Race conditions in async tests
- External dependencies (API calls)

```python
# Fix: Isolate tests
@pytest.fixture(autouse=True)
def reset_state():
    """Reset global state before each test"""
    # Reset any global variables
    yield
    # Cleanup after test
```

#### 2. Slow Tests

**Problem**: Test suite takes too long

**Solution**:
- Use in-memory database
- Mock external services
- Run tests in parallel

```bash
# Run tests in parallel
pytest -n auto

# Skip slow tests
pytest -m "not slow"
```

#### 3. Import Errors

**Problem**: `ModuleNotFoundError` when running tests

**Solution**:
```bash
# Install package in editable mode
pip install -e .

# Or add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

---

## See Also

- [Developer Guide](./developer-guide.md) - Development setup
- [Contributing Guide](../CONTRIBUTING.md) - Contribution guidelines
- [pytest Documentation](https://docs.pytest.org/) - Official pytest docs

---

## License

Apache 2.0 - see [LICENSE](../LICENSE) for details
