"""Contratos de entrada y salida del motor LLM de la cafetería."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Entrada(BaseModel):
    """Mensaje enviado por un empleado de la cafetería."""

    empleado: str = Field(min_length=2, max_length=80)
    mensaje: str = Field(min_length=10, max_length=1500)


class TipoSolicitud(str, Enum):
    solicitud_insumo = "solicitud_insumo"
    consulta = "consulta"
    modificacion = "modificacion"
    fuera_de_alcance = "fuera_de_alcance"


class Unidad(str, Enum):
    unidad = "unidad"
    kg = "kg"
    g = "g"
    litro = "litro"
    ml = "ml"
    paquete = "paquete"
    caja = "caja"
    bolsa = "bolsa"
    botella = "botella"
    otro = "otro"


class CampoFaltante(str, Enum):
    producto = "producto"
    cantidad = "cantidad"
    unidad = "unidad"


class AccionSugerida(str, Enum):
    pedir_aclaracion = "pedir_aclaracion"
    enviar_a_revision = "enviar_a_revision"
    derivar_a_propietario = "derivar_a_propietario"
    fuera_de_alcance = "fuera_de_alcance"


class Salida(BaseModel):
    """Ficha estructurada que prepara el motor para revisión humana."""

    model_config = ConfigDict(extra="forbid")

    tipo: TipoSolicitud
    producto: str | None = Field(default=None, min_length=2, max_length=100)
    cantidad: float | None = Field(default=None, gt=0)
    unidad: Unidad | None = None
    observaciones: str | None = Field(default=None, max_length=500)
    resumen: str = Field(min_length=10, max_length=180)
    campos_faltantes: list[CampoFaltante] = Field(default_factory=list, max_length=3)
    accion_sugerida: AccionSugerida
    requiere_revision_humana: Literal[True] = True
    confianza: float = Field(ge=0, le=1)


    @model_validator(mode="after")
    def validar_solicitud(self):
        """Comprueba la coherencia entre el tipo, los datos y la acción."""

        # 1. Solicitudes de insumos
        if self.tipo == TipoSolicitud.solicitud_insumo:
            faltantes = []

            if not self.producto:
                faltantes.append(CampoFaltante.producto)

            if self.cantidad is None:
                faltantes.append(CampoFaltante.cantidad)

            if self.unidad is None:
                faltantes.append(CampoFaltante.unidad)

            if set(self.campos_faltantes) != set(faltantes):
                raise ValueError(
                    "campos_faltantes debe coincidir con los datos ausentes"
                )

            accion_esperada = (
                AccionSugerida.pedir_aclaracion
                if faltantes
                else AccionSugerida.enviar_a_revision
            )

        # 2. Consultas, modificaciones y mensajes fuera de alcance
        else:
            acciones_por_tipo = {
                TipoSolicitud.consulta:
                    AccionSugerida.derivar_a_propietario,

                TipoSolicitud.modificacion:
                    AccionSugerida.derivar_a_propietario,

                TipoSolicitud.fuera_de_alcance:
                    AccionSugerida.fuera_de_alcance,
            }

            accion_esperada = acciones_por_tipo[self.tipo]

            if self.campos_faltantes:
                raise ValueError(
                    "Los campos_faltantes solo corresponden "
                    "a solicitudes de insumos."
                )

        # 3. Comprobar que la acción sea coherente
        if self.accion_sugerida != accion_esperada:
            raise ValueError(
                f"Para el tipo '{self.tipo.value}', "
                f"accion_sugerida debe ser "
                f"'{accion_esperada.value}'."
            )

        return self
