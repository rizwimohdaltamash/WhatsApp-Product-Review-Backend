# Alembic Migration Setup

## Install Alembic

```bash
cd backend
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
pip install alembic
```

## Initialize Alembic

```bash
alembic init alembic
```

## Configure Alembic

### 1. Update `alembic.ini`

Find the line:
```ini
sqlalchemy.url = driver://user:pass@localhost/dbname
```

Comment it out or change to:
```ini
# sqlalchemy.url = driver://user:pass@localhost/dbname
```

### 2. Update `alembic/env.py`

Replace the file content with:

```python
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context

# Import your app's Base and models
from app.database import Base
from app.config import settings
import app.models  # Import to register models with Base

# this is the Alembic Config object
config = context.config

# Set SQLAlchemy URL from settings
config.set_main_option('sqlalchemy.url', settings.DATABASE_URL)

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata for autogenerate
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

## Create Initial Migration

```bash
# Generate initial migration from models
alembic revision --autogenerate -m "Initial migration"

# Review the generated migration in alembic/versions/

# Apply migration
alembic upgrade head
```

## Common Commands

```bash
# Create new migration after model changes
alembic revision --autogenerate -m "description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current revision
alembic current

# Show migration history
alembic history
```

## Notes

- Alembic will auto-detect changes to models
- Always review generated migrations before applying
- Keep migrations in version control
- For SQLite, some operations (like ALTER COLUMN) may require workarounds
