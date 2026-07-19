from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import EstadoReserva
from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.cancha import Cancha
    from src.models.pago import Pago
    from src.models.reserva_evento import ReservaEvento
    from src.models.token_cancelacion import TokenCancelacion


class Reserva(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "reservas"

    cancha_id: Mapped[str] = mapped_column(
        ForeignKey("canchas.id", ondelete="cascade"), nullable=False, index=True
    )

    jugador_nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    jugador_whatsapp: Mapped[str] = mapped_column(String(50), nullable=False)
    jugador_email: Mapped[Optional[str]] = mapped_column(String(255))

    inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fin: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    precio_total_centavos: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_senia_centavos: Mapped[Optional[int]] = mapped_column(Integer)

    estado: Mapped[EstadoReserva] = mapped_column(
        String(20), nullable=False, default=EstadoReserva.pendiente_pago, index=True
    )

    origen_publico: Mapped[bool] = mapped_column(Boolean, default=True)
    notas_internas: Mapped[Optional[str]] = mapped_column(Text)
    email_enviado: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    cancha: Mapped["Cancha"] = relationship(back_populates="reservas")
    pagos: Mapped[list["Pago"]] = relationship(
        back_populates="reserva", cascade="all, delete-orphan"
    )
    tokens_cancelacion: Mapped[list["TokenCancelacion"]] = relationship(
        back_populates="reserva", cascade="all, delete-orphan"
    )
    eventos: Mapped[list["ReservaEvento"]] = relationship(
        back_populates="reserva", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_reservas_cancha_inicio", "cancha_id", "inicio"),
        Index(
            "ix_reservas_cancha_inicio_no_cancelada",
            "cancha_id",
            "inicio",
            postgresql_where=text("estado != 'cancelada'"),
            unique=True,
        ),
        Index("ix_reservas_inicio", "inicio"),
    )
