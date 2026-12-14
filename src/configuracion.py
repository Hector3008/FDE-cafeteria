"""Carga de configuración local y variables de entorno."""

import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")

with (RAIZ / "config.toml").open("rb") as archivo:
    CONFIG = tomllib.load(archivo)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
ANTHROPIC_MODEL = os.getenv(
    "ANTHROPIC_MODEL",
    CONFIG["modelo"]["modelo"],
).strip()
