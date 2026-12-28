"""Add constraints and indexes

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-27 10:01:04.471437

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        op.f("ix_allocation_debt_id"), "allocation", ["debt_id"], unique=False
    )
    op.create_index(
        op.f("ix_allocation_payment_id"), "allocation", ["payment_id"], unique=False
    )
    op.create_index(op.f("ix_debt_debtor_id"), "debt", ["debtor_id"], unique=False)
    op.create_unique_constraint(op.f("uq_debtor_name"), "debtor", ["name"])
    op.create_index(
        op.f("ix_payment_debtor_id"), "payment", ["debtor_id"], unique=False
    )

    for table in ("debt", "payment", "allocation"):
        op.create_check_constraint(
            op.f(f"ck_{table}_amount_positive"), table, "amount > 0"
        )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_payment_debtor_id"), table_name="payment")
    op.drop_constraint(op.f("uq_debtor_name"), "debtor", type_="unique")
    op.drop_index(op.f("ix_debt_debtor_id"), table_name="debt")
    op.drop_index(op.f("ix_allocation_payment_id"), table_name="allocation")
    op.drop_index(op.f("ix_allocation_debt_id"), table_name="allocation")

    for table in ("allocation", "payment", "debt"):
        op.drop_constraint(op.f(f"ck_{table}_amount_positive"), table, type_="check")
