from typing import Optional

from sqlalchemy import String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class Waitlist(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "waitlist"

    email: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    nombre_club: Mapped[Optional[str]] = mapped_column(Text)
