"""Create the store tables and default categories.

Revision ID: 0001
"""
from alembic import op
from sqlalchemy import inspect

from app import models

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

CATEGORIES = ("Beverages", "Snacks", "Canned Goods", "Household", "Personal Care",
              "Rice & Grains", "Condiments", "Frozen Goods")


def upgrade():
    bind = op.get_bind()
    if inspect(bind).has_table("ryan_sms_users"):
        return  # database was already created from database/schema.sql
    models.Base.metadata.create_all(bind)
    op.bulk_insert(models.Category.__table__, [{"name": name} for name in CATEGORIES])


def downgrade():
    models.Base.metadata.drop_all(op.get_bind())
