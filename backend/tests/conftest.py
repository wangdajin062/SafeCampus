"""tests/conftest.py — pytest configuration for backend tests"""
import os


def pytest_configure(config):
    """Set DATABASE_URL before any project modules are imported."""
    os.environ.setdefault(
        "DATABASE_URL",
        "sqlite+aiosqlite:///test_campus_safety.db",
    )
