from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import TipoEvento
from src.models.base import Base, TimestampMixin, UUIDMixin


class ReservaEvento(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "reserva_eventos"

    reserva_id: Mapped[str] = mapped_column(
        ForeignKey("reservas.id", ondelete="cascade"), nullable=False, index=True
    )
    tipo: Mapped[TipoEvento] = mapped_column(String(30), nullable=False)
    descripcion: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    reserva = relationship("Reserva", back_populates="eventos")
