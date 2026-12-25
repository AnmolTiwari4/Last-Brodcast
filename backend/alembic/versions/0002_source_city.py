"""Add city to sources."""
from alembic import op
import sqlalchemy as sa

revision = "0002_source_city"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("sources", sa.Column("city", sa.String(120), nullable=False, server_default="bhopal"))
    op.create_index("ix_sources_city", "sources", ["city"])


def downgrade() -> None:
    op.drop_index("ix_sources_city", table_name="sources")
    op.drop_column("sources", "city")
