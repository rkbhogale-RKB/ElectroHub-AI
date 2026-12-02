from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, String, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class StockTransfer(Base):
    __tablename__ = "stock_transfers"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(source_store_id, source_warehouse_id) = 1",
            name="ck_transfer_one_source",
        ),
        CheckConstraint(
            "num_nonnulls(destination_store_id, destination_warehouse_id) = 1",
            name="ck_transfer_one_destination",
        ),
        CheckConstraint(
            "(source_store_id IS NULL OR source_store_id IS DISTINCT FROM destination_store_id) "
            "AND (source_warehouse_id IS NULL OR source_warehouse_id IS DISTINCT FROM destination_warehouse_id)",
            name="ck_transfer_source_ne_destination",
        ),
        CheckConstraint(
            "status IN ('REQUESTED', 'APPROVED', 'IN_TRANSIT', 'COMPLETED', "
            "'REJECTED', 'CANCELLED')",
            name="ck_transfer_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    transfer_code: Mapped[str] = mapped_column(String(30), unique=True)

    source_store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT"), index=True
    )
    source_warehouse_id: Mapped[int | None] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), index=True
    )
    destination_store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT"), index=True
    )
    destination_warehouse_id: Mapped[int | None] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), index=True
    )

    requested_by: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    approved_by: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT")
    )
    status: Mapped[str] = mapped_column(String(20), server_default="REQUESTED")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    items: Mapped[list["StockTransferItem"]] = relationship(back_populates="transfer")


class StockTransferItem(Base):
    __tablename__ = "stock_transfer_items"
    __table_args__ = (
        UniqueConstraint("transfer_id", "product_id", name="uq_transfer_product"),
        CheckConstraint("quantity_requested > 0", name="ck_sti_requested_pos"),
        CheckConstraint(
            "quantity_dispatched >= 0 AND quantity_dispatched <= quantity_requested",
            name="ck_sti_dispatched_range",
        ),
        CheckConstraint(
            "quantity_received >= 0 AND quantity_received <= quantity_dispatched",
            name="ck_sti_received_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    transfer_id: Mapped[int] = mapped_column(
        ForeignKey("stock_transfers.id", ondelete="CASCADE"), index=True
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), index=True
    )
    quantity_requested: Mapped[int]
    quantity_dispatched: Mapped[int] = mapped_column(server_default="0")
    quantity_received: Mapped[int] = mapped_column(server_default="0")

    transfer: Mapped["StockTransfer"] = relationship(back_populates="items")