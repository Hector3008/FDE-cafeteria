"""Pruebas iniciales de los contratos; no requieren API key."""

import pytest
from pydantic import ValidationError

from src.contratos import (
    AccionSugerida,
    CampoFaltante,
    Entrada,
    Salida,
    TipoSolicitud,
    Unidad,
)


def test_entrada_valida():
    entrada = Entrada(
        empleado="Juan",
        mensaje="Necesitamos seis litros de leche para mañana.",
    )
    assert entrada.empleado == "Juan"


def test_entrada_mensaje_demasiado_corto():
    with pytest.raises(ValidationError):
        Entrada(empleado="Juan", mensaje="Leche")


def test_solicitud_completa_requiere_revision():
    salida = Salida(
        tipo=TipoSolicitud.solicitud_insumo,
        producto="Leche",
        cantidad=6,
        unidad=Unidad.litro,
        resumen="Solicitud de seis litros de leche.",
        campos_faltantes=[],
        accion_sugerida=AccionSugerida.enviar_a_revision,
        requiere_revision_humana=True,
        confianza=0.9,
    )
    assert salida.requiere_revision_humana is True


def test_solicitud_incompleta_pide_aclaracion():
    salida = Salida(
        tipo=TipoSolicitud.solicitud_insumo,
        producto="Leche",
        cantidad=None,
        unidad=Unidad.litro,
        resumen="Solicitud de leche sin cantidad indicada.",
        campos_faltantes=[CampoFaltante.cantidad],
        accion_sugerida=AccionSugerida.pedir_aclaracion,
        requiere_revision_humana=True,
        confianza=0.8,
    )
    assert salida.accion_sugerida == AccionSugerida.pedir_aclaracion
