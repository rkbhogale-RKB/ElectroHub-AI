from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, func, text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Inventory(Base):
    __tablename__ = "inventory"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(store_id, warehouse_id) = 1",
            name="ck_inventory_one_location",
        ),
        CheckConstraint("quantity_on_hand >= 0", name="ck_inventory_onhand_nonneg"),
        CheckConstraint("quantity_reserved >= 0", name="ck_inventory_reserved_nonneg"),
        CheckConstraint(
            "quantity_reserved <= quantity_on_hand", name="ck_inventory_reserved_lte_onhand"
        ),
        CheckConstraint("reorder_level >= 0", name="ck_inventory_reorder_nonneg"),
        Index(
            "uq_inventory_product_store",
            "product_id", "store_id",
            unique=True,
            postgresql_where=text("store_id IS NOT NULL"),
        ),
        Index(
            "uq_inventory_product_warehouse",
            "product_id", "warehouse_id",
            unique=True,
            postgresql_where=text("warehouse_id IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), index=True
    )
    store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT"), index=True
    )
    warehouse_id: Mapped[int | None] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), index=True
    )
    quantity_on_hand: Mapped[int] = mapped_column(server_default="0")
    quantity_reserved: Mapped[int] = mapped_column(server_default="0")
    reorder_level: Mapped[int] = mapped_column(server_default="0")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )