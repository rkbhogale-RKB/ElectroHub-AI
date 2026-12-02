from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, Numeric, String,
    UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import CreatedAtMixin


class Sale(CreatedAtMixin, Base):
    __tablename__ = "sales"
    __table_args__ = (
        UniqueConstraint("id", "store_id", name="uq_sales_id_store"),
        CheckConstraint("subtotal >= 0", name="ck_sales_subtotal_nonneg"),
        CheckConstraint(
            "discount_amount >= 0 AND discount_amount <= subtotal",
            name="ck_sales_discount_range",
        ),
        CheckConstraint("tax_amount >= 0", name="ck_sales_tax_nonneg"),
        CheckConstraint(
            "total_amount = subtotal - discount_amount + tax_amount",
            name="ck_sales_total_formula",
        ),
        CheckConstraint(
            "sale_status IN ('DRAFT', 'COMPLETED', 'PARTIALLY_RETURNED', "
            "'RETURNED', 'CANCELLED')",
            name="ck_sales_status",
        ),
        CheckConstraint(
            "payment_status IN ('UNPAID', 'PARTIAL', 'PAID', 'REFUNDED')",
            name="ck_sales_payment_status",
        ),
        Index("ix_sales_store_date", "store_id", "sale_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sale_number: Mapped[str] = mapped_column(String(30), unique=True)
    store_id: Mapped[int] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT")
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    customer_id: Mapped[int | None] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"), index=True
    )
    sale_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default="0")
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default="0")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    sale_status: Mapped[str] = mapped_column(String(20), server_default="DRAFT")
    payment_status: Mapped[str] = mapped_column(String(20), server_default="UNPAID")

    items: Mapped[list["SaleItem"]] = relationship(back_populates="sale")
    payments: Mapped[list["Payment"]] = relationship(back_populates="sale")