from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import TipoCobro
from src.models.base import Base, TimestampMixin, UUIDMixin


class Club(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "clubs"

    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, index=True, unique=True)
    direccion: Mapped[Optional[str]] = mapped_column(Text)
    telefono: Mapped[Optional[str]] = mapped_column(String(50))
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))

    admin_user_id: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )

    tipo_cobro: Mapped[TipoCobro] = mapped_column(
        String(20), nullable=False, default=TipoCobro.sin_cobro
    )
    porcentaje_senia: Mapped[int] = mapped_column(Integer, default=50)
    duracion_turno_minutos: Mapped[int] = mapped_column(Integer, default=90)
    anticipacion_maxima_semanas: Mapped[int] = mapped_column(Integer, default=4)
    minutos_para_cancelar_sin_pago: Mapped[int] = mapped_column(Integer, default=30)

    mp_access_token: Mapped[Optional[str]] = mapped_column(Text)
    mp_webhook_secret: Mapped[Optional[str]] = mapped_column(Text)

    en_periodo_prueba: Mapped[bool] = mapped_column(Boolean, default=True)
    trial_expira_en: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    canchas = relationship("Cancha", back_populates="club", cascade="all, delete-orphan")
