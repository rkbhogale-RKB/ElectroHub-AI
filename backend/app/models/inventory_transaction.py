from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(store_id, warehouse_id) = 1",
            name="ck_invtx_one_location",
        ),
        CheckConstraint(
            "transaction_type IN ('PURCHASE_RECEIPT', 'SALE', 'CUSTOMER_RETURN', "
            "'STOCK_TRANSFER_IN', 'STOCK_TRANSFER_OUT', 'ADJUSTMENT', 'DAMAGE')",
            name="ck_invtx_type",
        ),
        CheckConstraint("quantity_change <> 0", name="ck_invtx_nonzero"),
        CheckConstraint(
            "(transaction_type IN ('PURCHASE_RECEIPT', 'CUSTOMER_RETURN', 'STOCK_TRANSFER_IN') "
            "AND quantity_change > 0) OR "
            "(transaction_type IN ('SALE', 'STOCK_TRANSFER_OUT', 'DAMAGE') "
            "AND quantity_change < 0) OR "
            "transaction_type = 'ADJUSTMENT'",
            name="ck_invtx_sign_matches_type",
        ),
        Index("ix_invtx_product_store", "product_id", "store_id"),
        Index("ix_invtx_product_warehouse", "product_id", "warehouse_id"),
        Index("ix_invtx_reference", "reference_type", "reference_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT")
    )
    store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT")
    )
    warehouse_id: Mapped[int | None] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT")
    )
    transaction_type: Mapped[str] = mapped_column(String(30))
    quantity_change: Mapped[int]
    reference_type: Mapped[str | None] = mapped_column(String(30))
    reference_id: Mapped[int | None]
    performed_by: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    notes: Mapped[str | None] = mapped_column(Text)