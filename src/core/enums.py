from enum import StrEnum


class EstadoReserva(StrEnum):
    pendiente_pago = "pendiente_pago"
    confirmada = "confirmada"
    cancelada = "cancelada"
    completada = "completada"
    no_show = "no_show"


class EstadoPago(StrEnum):
    pendiente = "pendiente"
    aprobado = "aprobado"
    rechazado = "rechazado"
    reembolsado = "reembolsado"
    reembolso_parcial = "reembolso_parcial"


class TipoCobro(StrEnum):
    total = "total"
    senia = "senia"
    sin_cobro = "sin_cobro"


class DiaSemana(StrEnum):
    lunes = "lunes"
    martes = "martes"
    miercoles = "miercoles"
    jueves = "jueves"
    viernes = "viernes"
    sabado = "sabado"
    domingo = "domingo"


class TipoEvento(StrEnum):
    creada = "creada"
    confirmada = "confirmada"
    cancelada_jugador = "cancelada_jugador"
    cancelada_admin = "cancelada_admin"
    cancelada_sistema = "cancelada_sistema"
    completada = "completada"
    no_show = "no_show"
    pago_recibido = "pago_recibido"
    pago_reembolsado = "pago_reembolsado"
    modificada = "modificada"
