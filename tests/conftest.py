"""Test configuration for the self-contained Phase 1 API suite."""

import os

# Standalone API tests use an in-memory database. When the suite runs through
# Docker Compose, the stack supplies its local PostgreSQL URL so the database
# readiness check also covers the intended lab data service.
os.environ.setdefault("AF_DATABASE_URL", "sqlite+pysqlite:///:memory:")
