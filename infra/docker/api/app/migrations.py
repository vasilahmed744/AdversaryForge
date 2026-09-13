"""Small, idempotent in-place upgrades for the Phase 1 PostgreSQL baseline."""

from sqlalchemy import Engine, inspect, text


PHASE_TWO_COLUMNS = {
    "roles": {
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "departments": {
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "employees": {
        "email": "VARCHAR(255)",
        "office_location": "VARCHAR(100)",
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "users": {
        "employee_id": "INTEGER",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "projects": {
        "department_id": "INTEGER",
        "status": "VARCHAR(32) DEFAULT 'active'",
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "documents": {
        "title": "VARCHAR(255)",
        "description": "TEXT",
        "department_id": "INTEGER",
        "access_requirements": "VARCHAR(255)",
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
        "updated_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "sessions": {
        "revoked_at": "TIMESTAMP WITH TIME ZONE",
        "source_ip": "VARCHAR(64)",
        "created_at": "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP",
    },
    "audit_logs": {
        "actor_user_id": "INTEGER",
        "resource_type": "VARCHAR(100)",
        "resource_id": "VARCHAR(100)",
        "result": "VARCHAR(32) DEFAULT 'success'",
        "source_ip": "VARCHAR(64)",
    },
}


def apply_phase_two_migrations(engine: Engine) -> None:
    """Add Phase 2 columns without dropping Phase 1 lab data.

    SQLAlchemy creates all missing tables. This upgrade specifically covers the
    already-present Phase 1 tables in the persistent PostgreSQL volume.
    """

    inspector = inspect(engine)
    with engine.begin() as connection:
        for table_name, additions in PHASE_TWO_COLUMNS.items():
            if table_name not in inspector.get_table_names():
                continue
            current_columns = {column["name"] for column in inspector.get_columns(table_name)}
            for column_name, definition in additions.items():
                if column_name not in current_columns:
                    connection.execute(
                        text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")
                    )
