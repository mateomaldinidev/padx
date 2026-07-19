from datetime import date, time
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, ForeignKey, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import DiaSemana
from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.cancha import Cancha


class TurnoFijo(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "turnos_fijos"

    cancha_id: Mapped[str] = mapped_column(
        ForeignKey("canchas.id", ondelete="cascade"), nullable=False, index=True
    )

    jugador_nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    jugador_telefono: Mapped[Optional[str]] = mapped_column(String(50))

    dia_semana: Mapped[DiaSemana] = mapped_column(String(20), nullable=False)
    hora_inicio: Mapped[time] = mapped_column(Time, nullable=False)
    hora_fin: Mapped[time] = mapped_column(Time, nullable=False)

    notas_internas: Mapped[Optional[str]] = mapped_column(Text)

    inicio_vigencia: Mapped[date] = mapped_column(Date, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    cancha: Mapped["Cancha"] = relationship(back_populates="turnos_fijos")
