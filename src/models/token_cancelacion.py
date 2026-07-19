from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin


class TokenCancelacion(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "tokens_cancelacion"

    reserva_id: Mapped[str] = mapped_column(
        ForeignKey("reservas.id", ondelete="cascade"), nullable=False, index=True
    )
    token: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        unique=True,
        default=lambda: str(uuid4()),
    )
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usado: Mapped[bool] = mapped_column(Boolean, default=False)
    usado_en: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Relationships
    reserva = relationship("Reserva", back_populates="tokens_cancelacion")

    __table_args__ = (
        Index("ix_tokens_cancelacion_token", "token", unique=True),
    )
