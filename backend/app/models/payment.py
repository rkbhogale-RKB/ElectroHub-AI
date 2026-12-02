from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKeyConstraint, Numeric, String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["sale_id", "store_id"],
            ["sales.id", "sales.store_id"],
            ondelete="RESTRICT",
            name="fk_payments_sale_store",
        ),
        CheckConstraint("amount > 0", name="ck_payments_amount_pos"),
        CheckConstraint(
            "payment_method IN ('CASH', 'CARD', 'UPI', 'NET_BANKING', 'EMI')",
            name="ck_payments_method",
        ),
        CheckConstraint(
            "payment_status IN ('PENDING', 'SUCCESS', 'FAILED', 'REFUNDED')",
            name="ck_payments_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sale_id: Mapped[int] = mapped_column(index=True)
    store_id: Mapped[int] = mapped_column(index=True)
    payment_method: Mapped[str] = mapped_column(String(20))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    payment_reference: Mapped[str | None] = mapped_column(String(100))
    payment_status: Mapped[str] = mapped_column(String(20), server_default="PENDING")
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    sale: Mapped["Sale"] = relationship(back_populates="payments")