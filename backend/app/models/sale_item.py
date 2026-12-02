from decimal import Decimal
from sqlalchemy import UniqueConstraint  # add to the existing imports
from sqlalchemy import (
    CheckConstraint, ForeignKey, ForeignKeyConstraint, Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class SaleItem(Base):
    __tablename__ = "sale_items"
    __table_args__ = (
         UniqueConstraint("id", "store_id", name="uq_sale_items_id_store"),
        ForeignKeyConstraint(
            ["sale_id", "store_id"],
            ["sales.id", "sales.store_id"],
            ondelete="RESTRICT",
            name="fk_sale_items_sale_store",
        ),
        CheckConstraint("quantity > 0", name="ck_sale_items_qty_pos"),
        CheckConstraint("unit_price >= 0", name="ck_sale_items_price_nonneg"),
        CheckConstraint(
            "discount_amount >= 0 AND discount_amount <= quantity * unit_price",
            name="ck_sale_items_discount_range",
        ),
        CheckConstraint("tax_amount >= 0", name="ck_sale_items_tax_nonneg"),
        CheckConstraint(
            "line_total = quantity * unit_price - discount_amount + tax_amount",
            name="ck_sale_items_line_formula",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sale_id: Mapped[int] = mapped_column(index=True)
    store_id: Mapped[int] = mapped_column(index=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), index=True
    )
    quantity: Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default="0")
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default="0")
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    sale: Mapped["Sale"] = relationship(back_populates="items")