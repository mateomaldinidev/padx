from typing import Any


class AppError(Exception):
    """Base domain exception with structured error envelope fields."""

    def __init__(
        self,
        code: str,
        message: str,
        status: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status = status
        self.details = details or {}
        super().__init__(self.message)


# ─── Auth & Token ────────────────────────────────────────────────────────

class TokenInvalido(AppError):
    def __init__(self, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            code="TOKEN_INVALIDO",
            message="Token de autenticación inválido o expirado.",
            status=401,
            details=details,
        )


class AdminSinClub(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="ADMIN_SIN_CLUB",
            message="El administrador no tiene un club asociado.",
            status=403,
        )


class ClubInvalido(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="CLUB_INVALIDO",
            message="Acceso a club no autorizado.",
            status=403,
        )


class TrialExpirado(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="TRIAL_EXPIRADO",
            message="El período de prueba ha expirado. Renové tu plan para continuar.",
            status=402,
        )


class FirmaInvalida(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="FIRMA_INVALIDA",
            message="Firma del webhook inválida.",
            status=401,
        )


# ─── Club ────────────────────────────────────────────────────────────────

class ClubNotFound(AppError):
    def __init__(self, slug: str) -> None:
        super().__init__(
            code="CLUB_NOT_FOUND",
            message=f"No se encontró el club '{slug}'.",
            status=404,
            details={"slug": slug},
        )


class SlugDuplicado(AppError):
    def __init__(self, slug: str) -> None:
        super().__init__(
            code="SLUG_DUPLICADO",
            message=f"El slug '{slug}' ya está en uso.",
            status=422,
            details={"slug": slug},
        )


class MPSinConfigurar(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="MP_NO_CONFIGURADO",
            message="MercadoPago no está configurado para este club.",
            status=409,
        )


class MPCredencialesFaltantes(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="MP_CREDENCIALES_FALTANTES",
            message="Debe configurar las credenciales de MercadoPago "
            "antes de activar el cobro anticipado.",
            status=422,
        )


# ─── Cancha ──────────────────────────────────────────────────────────────

class CanchaNotFound(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="CANCHA_NOT_FOUND",
            message="No se encontró la cancha.",
            status=404,
        )


class CanchaRequerida(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="CAMPO_REQUERIDO",
            message="Debe crear al menos una cancha antes de completar la configuración.",
            status=422,
        )


# ─── Franja ──────────────────────────────────────────────────────────────

class FranjaSolapada(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="FRANJA_SOLAPADA",
            message="La franja horaria se superpone con una existente.",
            status=422,
        )


# ─── Reserva ─────────────────────────────────────────────────────────────

class SlotOcupado(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="SLOT_OCUPADO",
            message="El horario seleccionado ya está ocupado.",
            status=409,
        )


class ReservaNotFound(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="RESERVA_NOT_FOUND",
            message="No se encontró la reserva.",
            status=404,
        )


class ReservaYaCancelada(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="RESERVA_YA_CANCELADA",
            message="La reserva ya fue cancelada.",
            status=409,
        )


class TransicionInvalida(AppError):
    def __init__(self, desde: str, hacia: str) -> None:
        super().__init__(
            code="TRANSICION_INVALIDA",
            message=f"No se puede cambiar el estado de '{desde}' a '{hacia}'.",
            status=409,
            details={"desde": desde, "hacia": hacia},
        )


# ─── Token Cancelación ──────────────────────────────────────────────────

class TokenNotFound(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="TOKEN_NOT_FOUND",
            message="El token de cancelación no existe.",
            status=404,
        )


class TokenYaUsado(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="TOKEN_YA_USADO",
            message="El token de cancelación ya fue utilizado.",
            status=410,
        )


class TokenExpirado(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="TOKEN_EXPIRADO",
            message="El token de cancelación ha expirado.",
            status=410,
        )


# ─── Validación ──────────────────────────────────────────────────────────

class ValidacionCampo(AppError):
    def __init__(self, detalles: dict[str, Any]) -> None:
        super().__init__(
            code="VALIDACION_CAMPO",
            message="Error de validación en los datos enviados.",
            status=422,
            details=detalles,
        )


class WhatsAppInvalido(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="WHATSAPP_INVALIDO",
            message="El formato del WhatsApp es inválido. Debe ser +549XXXXXXXXX.",
            status=422,
        )
