"""Initial migration

Revision ID: c5b460eb0646
Revises: 925815476857
Create Date: 2025-08-29 10:31:56.323705

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c5b460eb0646'
down_revision: Union[str, Sequence[str], None] = '925815476857'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Добавляем столбец, разрешающий NULL
    op.add_column('items', sa.Column('price', sa.Numeric(precision=10, scale=2), nullable=True))
    # Заполняем существующие строки
    op.execute("UPDATE items SET price = 0.00 WHERE price IS NULL")
    # Изменяем столбец, чтобы он не допускал NULL
    with op.batch_alter_table('items') as batch_op:
        batch_op.alter_column('price', nullable=False)

def downgrade() -> None:
    op.drop_column('items', 'price')
