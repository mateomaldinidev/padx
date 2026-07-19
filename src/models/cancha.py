from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.club import Club
    from src.models.franja import FranjaPrecio
    from src.models.reserva import Reserva
    from src.models.turno_fijo import TurnoFijo


class Cancha(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "canchas"

    club_id: Mapped[str] = mapped_column(
        ForeignKey("clubs.id", ondelete="cascade"), nullable=False, index=True
    )
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    descripcion: Mapped[Optional[str]] = mapped_column(Text)
    orden: Mapped[int] = mapped_column(Integer, default=1)
    activa: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    club: Mapped["Club"] = relationship(back_populates="canchas")
    franjas = relationship("FranjaPrecio", back_populates="cancha", cascade="all, delete-orphan")
    reservas = relationship("Reserva", back_populates="cancha", cascade="all, delete-orphan")
    turnos_fijos = relationship("TurnoFijo", back_populates="cancha", cascade="all, delete-orphan")
