"""Add direction to payment

Revision ID: 0002
Revises: b408c3a0a161
Create Date: 2026-12-26 19:31:43.778862

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: str | Sequence[str] | None = "b408c3a0a161"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE debtdireciton RENAME TO debtdirection")

    payment_direction = sa.Enum(
        "DEBTOR_RETURN", "OWNER_RETURN", name="paymentdirection"
    )
    payment_direction.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "payment",
        sa.Column("direction", payment_direction, nullable=False),
    )


def downgrade() -> None:
    op.drop_column("payment", "direction")
    sa.Enum(name="paymentdirection").drop(op.get_bind(), checkfirst=True)

    op.execute("ALTER TYPE debtdirection RENAME TO debtdireciton")
