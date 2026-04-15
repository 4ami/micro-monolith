"""postgres_database_configuration

Revision ID: bbb0ef66e5d6
Revises: 
Create Date: 2026-04-15 12:49:32.453375

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from src.core import APP_SETTINGS

# revision identifiers, used by Alembic.
revision: str = 'bbb0ef66e5d6'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


## Assume Postgres version >= 18

def upgrade() -> None:
    """Upgrade schema."""
    # op.execute('CREATE EXTENSION IF NOT EXISTS postgis;') # in case you have installed PostGeo 
    op.execute('CREATE EXTENSION IF NOT EXISTS pgcrypto;')
    op.execute('CREATE EXTENSION IF NOT EXISTS citext;')
    op.execute(f'ALTER DATABASE "{APP_SETTINGS.DB_NAME}" SET timezone TO "Asia/Riyadh";')


def downgrade() -> None:
    """Downgrade schema."""
    op.execute('DROP EXTENSION IF EXISTS postgis;')
    op.execute('DROP EXTENSION IF EXISTS pgcrypto;')
    op.execute('DROP EXTENSION IF EXISTS citext;')
