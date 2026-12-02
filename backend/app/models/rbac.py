from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, String, Text, func, text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str | None] = mapped_column(Text)


class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str | None] = mapped_column(Text)


class RolePermission(Base):
    __tablename__ = "role_permissions"
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True
    )
    permission_id: Mapped[int] = mapped_column(
        ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True
    )


class UserRole(Base):
    __tablename__ = "user_roles"
    __table_args__ = (
        CheckConstraint(
            "scope_type IN ('GLOBAL', 'REGION', 'STORE')", name="ck_user_roles_scope_type"
        ),
        CheckConstraint(
            "(scope_type = 'GLOBAL' AND region_id IS NULL AND store_id IS NULL) OR "
            "(scope_type = 'REGION' AND region_id IS NOT NULL AND store_id IS NULL) OR "
            "(scope_type = 'STORE' AND store_id IS NOT NULL AND region_id IS NULL)",
            name="ck_user_roles_scope_consistent",
        ),
        Index(
            "uq_user_role_global", "user_id", "role_id",
            unique=True, postgresql_where=text("scope_type = 'GLOBAL'"),
        ),
        Index(
            "uq_user_role_region", "user_id", "role_id", "region_id",
            unique=True, postgresql_where=text("scope_type = 'REGION'"),
        ),
        Index(
            "uq_user_role_store", "user_id", "role_id", "store_id",
            unique=True, postgresql_where=text("scope_type = 'STORE'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="RESTRICT"), index=True
    )
    scope_type: Mapped[str] = mapped_column(String(10), server_default="GLOBAL")
    region_id: Mapped[int | None] = mapped_column(
        ForeignKey("regions.id", ondelete="RESTRICT")
    )
    store_id: Mapped[int | None] = mapped_column(
        ForeignKey("stores.id", ondelete="RESTRICT")
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    assigned_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )