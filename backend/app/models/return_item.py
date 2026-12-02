from sqlalchemy import (
    CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ReturnItem(Base):
    __tablename__ = "return_items"
    __table_args__ = (
        ForeignKeyConstraint(
            ["return_id", "store_id"],
            ["returns.id", "returns.store_id"],
            ondelete="RESTRICT",
            name="fk_return_items_return_store",
        ),
        ForeignKeyConstraint(
            ["sale_item_id", "store_id"],
            ["sale_items.id", "sale_items.store_id"],
            ondelete="RESTRICT",
            name="fk_return_items_sale_item_store",
        ),
        UniqueConstraint("return_id", "sale_item_id", name="uq_return_sale_item"),
        CheckConstraint("quantity > 0", name="ck_return_items_qty_pos"),
        CheckConstraint(
            "condition IN ('NEW_SEALED', 'OPENED', 'DEFECTIVE', 'DAMAGED')",
            name="ck_return_items_condition",
        ),
        CheckConstraint(
            "NOT (condition IN ('DEFECTIVE', 'DAMAGED') AND restock_eligible)",
            name="ck_return_items_no_restock_if_damaged",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    return_id: Mapped[int] = mapped_column(index=True)
    store_id: Mapped[int] = mapped_column(index=True)
    sale_item_id: Mapped[int] = mapped_column(index=True)
    quantity: Mapped[int]
    condition: Mapped[str] = mapped_column(String(20))
    restock_eligible: Mapped[bool] = mapped_column(server_default="false")

    sale_return: Mapped["SaleReturn"] = relationship(back_populates="items")