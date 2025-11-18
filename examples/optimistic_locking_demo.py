"""
Demonstration of optimistic locking implementation for LongTermMemory updates.

This script shows how to use the optimistic locking feature to prevent
concurrent update conflicts when modifying long-term memories.
"""

from memori.database.sqlalchemy_manager import SQLAlchemyDatabaseManager
from memori.utils.exceptions import ConcurrentUpdateError
from memori.utils.pydantic_models import ProcessedLongTermMemory, MemoryClassification, MemoryImportance


def demo_optimistic_locking():
    """Demonstrate optimistic locking functionality"""

    # Initialize database manager with SQLite for demo
    db_manager = SQLAlchemyDatabaseManager(
        database_connect="sqlite:///demo_optimistic_locking.db",
        schema_init=True
    )

    # Initialize schema
    db_manager.initialize_schema()

    # Create a sample memory
    sample_memory = ProcessedLongTermMemory(
        content="User prefers dark mode in applications",
        summary="Dark mode preference",
        classification=MemoryClassification.PREFERENCE,
        importance=MemoryImportance.HIGH,
        importance_score=0.9,
        topic="UI Preferences",
        entities=["dark mode", "UI"],
        keywords=["preference", "interface"],
        is_preference=True,
        is_user_context=False,
        is_skill_knowledge=False,
        is_current_project=False,
        promotion_eligible=False,
        duplicate_of=None,
        supersedes=[],
        related_memories=[],
        confidence_score=0.95,
        classification_reason="Explicit user preference statement"
    )

    # Store the memory
    memory_id = db_manager.store_long_term_memory_enhanced(
        memory=sample_memory,
        chat_id="demo_chat_001",
        user_id="demo_user",
        session_id="demo_session"
    )

    print(f"✓ Created memory with ID: {memory_id}")
    print(f"  Initial version: 1")

    # Scenario 1: Successful update with correct version
    try:
        new_version = db_manager.update_long_term_memory_with_locking(
            memory_id=memory_id,
            user_id="demo_user",
            current_version=1,  # We know this is version 1
            updates={
                "importance_score": 0.95,
                "conscious_processed": True
            }
        )
        print(f"✓ Successfully updated memory to version {new_version}")
    except ConcurrentUpdateError as e:
        print(f"✗ Concurrent update detected: {e}")

    # Scenario 2: Failed update with stale version (simulating concurrent update)
    try:
        db_manager.update_long_term_memory_with_locking(
            memory_id=memory_id,
            user_id="demo_user",
            current_version=1,  # This is now stale - actual version is 2
            updates={
                "importance_score": 0.99
            }
        )
        print("✗ Update should have failed but didn't!")
    except ConcurrentUpdateError as e:
        print(f"✓ Correctly detected concurrent update conflict:")
        print(f"  - Expected version: {e.context['expected_version']}")
        print(f"  - Actual version: {e.context['actual_version']}")
        print(f"  - Message: {e.message}")

    # Scenario 3: Successful update with current version
    try:
        new_version = db_manager.update_long_term_memory_with_locking(
            memory_id=memory_id,
            user_id="demo_user",
            current_version=2,  # Use the current version
            updates={
                "processed_for_duplicates": True
            }
        )
        print(f"✓ Successfully updated memory to version {new_version}")
    except ConcurrentUpdateError as e:
        print(f"✗ Unexpected error: {e}")

    print("\n--- Optimistic Locking Demo Complete ---")
    print("The version column successfully prevents concurrent update conflicts!")

    # Cleanup
    db_manager.close()


if __name__ == "__main__":
    print("=== Optimistic Locking Demonstration ===\n")
    demo_optimistic_locking()
