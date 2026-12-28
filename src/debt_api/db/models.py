from datetime import UTC, date, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import CheckConstraint, ForeignKey, MetaData, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class DebtDirection(StrEnum):
    LENT = "lent"
    BORROWED = "borrowed"


class PaymentDirection(StrEnum):
    DEBTOR_RETURN = "debtor_return"
    OWNER_RETURN = "owner_return"


class Debt(Base):
    __tablename__ = "debt"

    id: Mapped[int] = mapped_column(primary_key=True)
    debtor_id: Mapped[str] = mapped_column(ForeignKey("debtor.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    description: Mapped[str] = mapped_column(String(300))
    direction: Mapped[DebtDirection]
    date_added: Mapped[date] = mapped_column(
        default=lambda: datetime.now(tz=UTC).date()
    )
    date_settled: Mapped[date | None] = mapped_column(nullable=True)

    debtor: Mapped["Debtor"] = relationship(back_populates="debts")

    __table_args__ = (CheckConstraint("amount > 0", name="amount_positive"),)


class Payment(Base):
    __tablename__ = "payment"

    id: Mapped[int] = mapped_column(primary_key=True)
    debtor_id: Mapped[int] = mapped_column(ForeignKey("debtor.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    description: Mapped[str] = mapped_column(String(300))
    direction: Mapped[PaymentDirection]
    date_added: Mapped[date] = mapped_column(
        default=lambda: datetime.now(tz=UTC).date()
    )

    __table_args__ = (CheckConstraint("amount > 0", name="amount_positive"),)


class Allocation(Base):
    __tablename__ = "allocation"

    payment_id: Mapped[int] = mapped_column(
        ForeignKey("payment.id"), primary_key=True, index=True
    )
    debt_id: Mapped[int] = mapped_column(
        ForeignKey("debt.id"), primary_key=True, index=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    __table_args__ = (CheckConstraint("amount > 0", name="amount_positive"),)


class Debtor(Base):
    __tablename__ = "debtor"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    date_added: Mapped[date] = mapped_column(
        default=lambda: datetime.now(tz=UTC).date()
    )

    debts: Mapped[list["Debt"]] = relationship(back_populates="debtor")
