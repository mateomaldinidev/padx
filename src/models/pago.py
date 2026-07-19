from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import EstadoPago
from src.models.base import Base, TimestampMixin, UUIDMixin


class Pago(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "pagos"

    reserva_id: Mapped[str] = mapped_column(
        ForeignKey("reservas.id", ondelete="cascade"), nullable=False, index=True
    )

    mp_preferencia_id: Mapped[Optional[str]] = mapped_column(String(255))
    mp_pago_id: Mapped[Optional[str]] = mapped_column(String(255))
    mp_estado: Mapped[Optional[str]] = mapped_column(String(50))
    mp_estado_detalle: Mapped[Optional[str]] = mapped_column(Text)

    monto_centavos: Mapped[int] = mapped_column(Integer, nullable=False)

    estado: Mapped[EstadoPago] = mapped_column(
        String(20), nullable=False, default=EstadoPago.pendiente
    )

    pagado_en: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Relationships
    reserva = relationship("Reserva", back_populates="pagos")

    __table_args__ = (
        Index("ix_pagos_mp_pago_id", "mp_pago_id"),
    )
