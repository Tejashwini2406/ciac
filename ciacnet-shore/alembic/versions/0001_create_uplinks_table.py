"""Initial migration: create uplinks table

Revision ID: 0001_create_uplinks_table
Revises: 
Create Date: 2025-11-14
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_uplinks_table'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'uplinks',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('timestamp', sa.DateTime, nullable=False),
        sa.Column('topic', sa.String(length=256), nullable=False),
        sa.Column('payload', sa.Text, nullable=False),
    )


def downgrade():
    op.drop_table('uplinks')
