from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, ForeignKey, ForeignKeyConstraint, Numeric, String,
    Text, UniqueConstraint, Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import CreatedAtMixin


class SaleReturn(CreatedAtMixin, Base):
    __tablename__ = "returns"
    __table_args__ = (
        ForeignKeyConstraint(
            ["sale_id", "store_id"],
            ["sales.id", "sales.store_id"],
            ondelete="RESTRICT",
            name="fk_returns_sale_store",
        ),
        UniqueConstraint("id", "store_id", name="uq_returns_id_store"),
        CheckConstraint("refund_amount >= 0", name="ck_returns_refund_nonneg"),
        CheckConstraint(
            "return_status IN ('REQUESTED', 'APPROVED', 'REJECTED', 'COMPLETED')",
            name="ck_returns_status",
        ),
        CheckConstraint(
            "return_status NOT IN ('APPROVED', 'COMPLETED') OR approved_by IS NOT NULL",
            name="ck_returns_approval_required",
        ),
        CheckConstraint(
            "approved_by IS DISTINCT FROM requested_by",
            name="ck_returns_approver_differs",
        ),
        Index("ix_returns_store_created", "store_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    return_number: Mapped[str] = mapped_column(String(30), unique=True)
    sale_id: Mapped[int] = mapped_column(index=True)
    store_id: Mapped[int]
    requested_by: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    approved_by: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT")
    )
    return_reason: Mapped[str] = mapped_column(Text)
    return_status: Mapped[str] = mapped_column(String(20), server_default="REQUESTED")
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default="0")

    items: Mapped[list["ReturnItem"]] = relationship(back_populates="sale_return")