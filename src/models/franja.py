from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.cancha import Cancha


class FranjaPrecio(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "franjas_precio"

    cancha_id: Mapped[str] = mapped_column(
        ForeignKey("canchas.id", ondelete="cascade"), nullable=False, index=True
    )
    dias_semana: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # CSV: "lunes,martes,miercoles"
    hora_inicio: Mapped[str] = mapped_column(Time, nullable=False)
    hora_fin: Mapped[str] = mapped_column(Time, nullable=False)
    precio_centavos: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    cancha: Mapped["Cancha"] = relationship(back_populates="franjas")
