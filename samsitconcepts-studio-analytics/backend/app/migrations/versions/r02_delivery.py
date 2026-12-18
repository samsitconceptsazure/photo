"""Add nullable delivery status without breaking old readers."""
import sqlalchemy as sa
from alembic import op

revision = "m08_02_delivery"
down_revision = "m08_01_orders"
branch_labels = None
depends_on = None


def upgrade():
    schema = "studio_analytics" if op.get_context().dialect.name == "postgresql" else None
    op.add_column("studio_orders", sa.Column("delivery_status", sa.String(32), nullable=True), schema=schema)


def downgrade():
    raise RuntimeError("Contract migration requires separate change approval")
