
import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from src.contratos import Entrada, Salida


# Cargar variables de entorno
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")

if not API_KEY:
    raise ValueError("No se encontró ANTHROPIC_API_KEY en el archivo .env")


# Inicializar cliente
cliente = anthropic.Anthropic(api_key=API_KEY)


def interpretar_solicitud(datos: Entrada) -> Salida:
    """
    Recibe un mensaje validado, consulta Claude
    y devuelve una salida validada mediante Pydantic.
    """

    # Leer plantilla del prompt
    prompt_path = ROOT_DIR / "prompts" / "solicitud_insumo.txt"
    plantilla = prompt_path.read_text(encoding="utf-8")

    prompt = plantilla.replace("{{mensaje}}", datos.mensaje)

    # Consultar Anthropic
    respuesta = cliente.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # Obtener respuesta textual
    texto = "".join(
        bloque.text
        for bloque in respuesta.content
        if bloque.type == "text"
    )

    # Convertir JSON a diccionario
    resultado = json.loads(texto)

    # Validar salida con Pydantic
    return Salida.model_validate(resultado)


if __name__ == "__main__":
    entrada = Entrada(
        empleado="Ana",
        mensaje="Necesitamos 2 kg de harina para mañana."
    )

    salida = interpretar_solicitud(entrada)

    print("\nENTRADA:")
    print(entrada.model_dump())

    print("\nSALIDA DE CLAUDE:")
    print(salida.model_dump())
