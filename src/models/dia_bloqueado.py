from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class DiaBloqueado(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "dias_bloqueados"

    club_id: Mapped[str] = mapped_column(
        ForeignKey("clubs.id", ondelete="cascade"), nullable=False, index=True
    )
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    motivo: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        Index("ix_dias_bloqueados_club_fecha", "club_id", "fecha"),
    )
