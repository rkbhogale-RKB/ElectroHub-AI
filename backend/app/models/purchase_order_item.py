from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, ForeignKey, Numeric, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"
    __table_args__ = (
        UniqueConstraint("id", "purchase_order_id", name="uq_poi_id_po"),
        UniqueConstraint("purchase_order_id", "product_id", name="uq_po_product"),
        CheckConstraint("quantity_ordered > 0", name="ck_poi_qty_pos"),
        CheckConstraint("unit_cost >= 0", name="ck_poi_cost_nonneg"),
        CheckConstraint(
            "line_total = quantity_ordered * unit_cost", name="ck_poi_line_formula"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id", ondelete="RESTRICT"), index=True
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), index=True
    )
    quantity_ordered: Mapped[int]
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    line_total: Mapped[Decimal] = mapped_column(Numeric(14, 2))

    purchase_order: Mapped["PurchaseOrder"] = relationship(back_populates="items")