
"""Carga centralizada de configuración del proyecto."""

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]

# Cargar variables locales si existe el archivo .env.
load_dotenv(RAIZ / ".env")


@dataclass(frozen=True)
class Configuracion:
    proveedor: str
    modelo: str
    max_tokens: int
    precio_entrada: float
    precio_salida: float
    max_reintentos_validacion: int
    meta_latencia_p95_ms: int
    api_key: str


def cargar_configuracion() -> Configuracion:
    """Lee config.toml y combina sus valores con las variables de entorno."""

    ruta = RAIZ / "config.toml"

    with ruta.open("rb") as archivo:
        datos = tomllib.load(archivo)

    modelo_configurado = datos["modelo"]["modelo"]

    return Configuracion(
        proveedor=datos["modelo"]["proveedor"],
        modelo=os.getenv("ANTHROPIC_MODEL", "").strip()
        or modelo_configurado,
        max_tokens=datos["modelo"]["max_tokens"],
        precio_entrada=datos["precios_usd_por_millon"]["entrada"],
        precio_salida=datos["precios_usd_por_millon"]["salida"],
        max_reintentos_validacion=datos["motor"][
            "max_reintentos_validacion"
        ],
        meta_latencia_p95_ms=datos["kpi"]["meta_latencia_p95_ms"],
        api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
    )


CONFIG = cargar_configuracion()
