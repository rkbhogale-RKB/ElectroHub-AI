from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, String, Text,
    UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class GoodsReceipt(Base):
    __tablename__ = "goods_receipts"
    __table_args__ = (
        UniqueConstraint("id", "purchase_order_id", name="uq_gr_id_po"),
        CheckConstraint(
            "status IN ('DRAFT', 'POSTED', 'CANCELLED')", name="ck_gr_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    receipt_number: Mapped[str] = mapped_column(String(30), unique=True)
    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id", ondelete="RESTRICT"), index=True
    )
    received_by: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), index=True
    )
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    status: Mapped[str] = mapped_column(String(20), server_default="DRAFT")

    items: Mapped[list["GoodsReceiptItem"]] = relationship(back_populates="goods_receipt")


class GoodsReceiptItem(Base):
    __tablename__ = "goods_receipt_items"
    __table_args__ = (
        ForeignKeyConstraint(
            ["goods_receipt_id", "purchase_order_id"],
            ["goods_receipts.id", "goods_receipts.purchase_order_id"],
            ondelete="RESTRICT",
            name="fk_gri_receipt_po",
        ),
        ForeignKeyConstraint(
            ["purchase_order_item_id", "purchase_order_id"],
            ["purchase_order_items.id", "purchase_order_items.purchase_order_id"],
            ondelete="RESTRICT",
            name="fk_gri_poitem_po",
        ),
        UniqueConstraint(
            "goods_receipt_id", "purchase_order_item_id", name="uq_gri_receipt_poitem"
        ),
        CheckConstraint("quantity_received >= 0", name="ck_gri_received_nonneg"),
        CheckConstraint("quantity_rejected >= 0", name="ck_gri_rejected_nonneg"),
        CheckConstraint(
            "quantity_received + quantity_rejected > 0", name="ck_gri_not_empty"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    goods_receipt_id: Mapped[int] = mapped_column(index=True)
    purchase_order_id: Mapped[int] = mapped_column(index=True)
    purchase_order_item_id: Mapped[int] = mapped_column(index=True)
    quantity_received: Mapped[int] = mapped_column(server_default="0")
    quantity_rejected: Mapped[int] = mapped_column(server_default="0")
    notes: Mapped[str | None] = mapped_column(Text)

    goods_receipt: Mapped["GoodsReceipt"] = relationship(back_populates="items")