from datetime import date
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, Date, ForeignKey, Numeric, String,
    UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import CreatedAtMixin


class PurchaseOrder(CreatedAtMixin, Base):
    __tablename__ = "purchase_orders"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(destination_store_id, destination_warehouse_id) = 1",
            name="ck_po_one_destination",
        ),
        CheckConstraint(
            "status IN ('DRAFT', 'PENDING_APPROVAL', 'APPROVED', "
            "'PARTIALLY_RECEIVED', 'RECEIVED', 'CANCELLED')",
            name="ck_po_status",
        ),
        CheckConstraint(
            "status NOT IN ('APPROVED', 'PARTIALLY_RECEIVED', 'RECEIVED') "
            "OR approved_by IS NOT NULL",
            name="ck_po_approval_required",
        ),
        CheckConstraint(
            "approved_by IS DISTINCT FROM created_by",
            name="ck_po_approver_differs",
        ),
        CheckConstraint("total_amount >= 0", name="ck_po_total_nonneg"),
        CheckConstraint(
            "expected_delivery_date IS NULL OR expected_delivery_date >= order_date",
            name="ck_po_dates",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    po_number: Mapped[str] = mapped_column(String(30), unique=True)
    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id", ondelete="RESTRICT"), index=True
    )
    destination_store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT"), index=True
    )
    destination_warehouse_id: Mapped[int | None] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), index=True
    )
    created_by: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    approved_by: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT")
    )
    order_date: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    expected_delivery_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), server_default="DRAFT")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), server_default="0")

    items: Mapped[list["PurchaseOrderItem"]] = relationship(back_populates="purchase_order")