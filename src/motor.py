
"""Motor LLM para interpretar requerimientos de insumos."""

import json
import time
from dataclasses import dataclass
from typing import Any

import anthropic
from pydantic import ValidationError

from src.configuracion import CONFIG, RAIZ, Configuracion
from src.contratos import Entrada, Salida


@dataclass
class ErrorMotor:
    etapa: str
    tipo: str
    campo: str
    mensaje: str


@dataclass
class ResultadoMotor:
    salida: Salida | None
    error: ErrorMotor | None
    tokens_entrada: int
    tokens_salida: int
    costo_usd: float
    latencia_ms: float
    intentos: int

    @property
    def exitoso(self) -> bool:
        return self.salida is not None and self.error is None


def _extraer_json(texto: str) -> dict:
    """Convierte el texto recibido en un objeto JSON."""

    texto = texto.strip()

    if texto.startswith("```"):
        lineas = texto.splitlines()
        lineas = [
            linea for linea in lineas
            if not linea.strip().startswith("```")
        ]
        texto = "\n".join(lineas).strip()

    resultado = json.loads(texto)

    if not isinstance(resultado, dict):
        raise ValueError("La respuesta JSON debe ser un objeto.")

    return resultado


def _crear_error_validacion(error: ValidationError) -> ErrorMotor:
    """Convierte los errores Pydantic en un error estructurado."""

    errores = error.errors()

    if errores:
        primero = errores[0]
        campo = ".".join(str(x) for x in primero["loc"])
        mensaje = primero["msg"]

        if not campo:
            campo = "respuesta_completa"
    else:
        campo = "respuesta_completa"
        mensaje = "La respuesta no superó la validación."

    return ErrorMotor(
        etapa="validacion",
        tipo="respuesta_invalida",
        campo=campo,
        mensaje=mensaje,
    )


def interpretar_solicitud(
    datos: Entrada,
    cliente: Any = None,
    configuracion: Configuracion = CONFIG,
) -> ResultadoMotor:
    """
    Interpreta un mensaje y devuelve una ficha validada.

    Permite inyectar un cliente simulado para las pruebas.
    """

    inicio = time.perf_counter()

    tokens_entrada = 0
    tokens_salida = 0
    intentos = 0

    def crear_resultado(salida=None, error=None):
        costo = (
            tokens_entrada * configuracion.precio_entrada
            + tokens_salida * configuracion.precio_salida
        ) / 1_000_000

        return ResultadoMotor(
            salida=salida,
            error=error,
            tokens_entrada=tokens_entrada,
            tokens_salida=tokens_salida,
            costo_usd=costo,
            latencia_ms=(time.perf_counter() - inicio) * 1000,
            intentos=intentos,
        )

    # Crear el cliente solamente cuando se ejecuta una consulta real.
    if cliente is None:
        if not configuracion.api_key:
            return crear_resultado(
                error=ErrorMotor(
                    etapa="configuracion",
                    tipo="clave_ausente",
                    campo="ANTHROPIC_API_KEY",
                    mensaje="No se encontró la clave API en el archivo .env.",
                )
            )

        cliente = anthropic.Anthropic(
            api_key=configuracion.api_key
        )

    # Cargar el prompt general.
    ruta_prompt = RAIZ / "prompts" / "sistema_v1.txt"

    try:
        prompt_sistema = ruta_prompt.read_text(encoding="utf-8")
    except OSError as error:
        return crear_resultado(
            error=ErrorMotor(
                etapa="configuracion",
                tipo="prompt_no_disponible",
                campo="sistema_v1.txt",
                mensaje=str(error),
            )
        )

    # Proporcionar al modelo el esquema real de Pydantic.
    esquema = json.dumps(
        Salida.model_json_schema(),
        ensure_ascii=False,
        indent=2,
    )

    prompt_sistema += (
        "\n\nESQUEMA JSON OBLIGATORIO:\n"
        + esquema
    )

    mensajes = [
        {
            "role": "user",
            "content": (
                f"Empleado: {datos.empleado}\n"
                f"Mensaje: {datos.mensaje}"
            ),
        }
    ]

    ultimo_error = None

    max_intentos = (
        configuracion.max_reintentos_validacion + 1
    )

    for numero_intento in range(1, max_intentos + 1):
        intentos = numero_intento

        try:
            respuesta = cliente.messages.create(
                model=configuracion.modelo,
                max_tokens=configuracion.max_tokens,
                system=prompt_sistema,
                messages=mensajes,
            )

            tokens_entrada += respuesta.usage.input_tokens
            tokens_salida += respuesta.usage.output_tokens

            texto = "".join(
                bloque.text
                for bloque in respuesta.content
                if bloque.type == "text"
            )

            resultado_json = _extraer_json(texto)
            salida = Salida.model_validate(resultado_json)

            return crear_resultado(salida=salida)

        except ValidationError as error:
            ultimo_error = _crear_error_validacion(error)

        except (json.JSONDecodeError, ValueError) as error:
            ultimo_error = ErrorMotor(
                etapa="interpretacion",
                tipo="json_invalido",
                campo="respuesta_json",
                mensaje=str(error),
            )


        except anthropic.APIError as error:
            return crear_resultado(
                error=ErrorMotor(
                    etapa="proveedor",
                    tipo="error_api",
                    campo="anthropic",
                    mensaje=str(error),
                )
            )

        except Exception as error:
            return crear_resultado(
                error=ErrorMotor(
                    etapa="motor",
                    tipo="error_interno",
                    campo="respuesta",
                    mensaje=str(error),
                )
            )

        # Si todavía hay intentos disponibles, pedir una corrección.
        if numero_intento < max_intentos:
            mensajes.append(
                {
                    "role": "assistant",
                    "content": texto,
                }
            )

            mensajes.append(
                {
                    "role": "user",
                    "content": (
                        "Tu respuesta anterior no cumplió el contrato. "
                        "Corregila y devolvé únicamente un objeto JSON válido. "
                        f"Error detectado: {ultimo_error.mensaje}"
                    ),
                }
            )

    return crear_resultado(error=ultimo_error)

if __name__ == "__main__":
    from statistics import mean
    import math

    consultas = [
        (
            "Solicitud completa",
            "Necesitamos 2 kg de harina para mañana.",
        ),
        (
            "Solicitud incompleta",
            "Nos estamos quedando sin leche para el turno de la tarde.",
        ),
        (
            "Solicitud confusa",
            "Comprá lo de siempre para el fin de semana.",
        ),
        (
            "Consulta",
            "¿Cuánto café queda disponible en el depósito?",
        ),
        (
            "Fuera de tema",
            "¿Qué película me recomendás para ver esta noche?",
        ),
    ]

    resultados = []
    latencias = []
    costos = []
    tokens_entrada = []
    tokens_salida = []

    for numero, (nombre, mensaje) in enumerate(consultas, start=1):
        print(f"\n{'=' * 55}")
        print(f"CONSULTA {numero}: {nombre}")
        print(f"Mensaje: {mensaje}")

        entrada = Entrada(
            empleado="Ana",
            mensaje=mensaje,
        )

        resultado = interpretar_solicitud(entrada)
        resultados.append(resultado)

        print("\n¿Validó?:", "Sí" if resultado.exitoso else "No")

        if resultado.exitoso:
            print(
                json.dumps(
                    resultado.salida.model_dump(mode="json"),
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            print("ERROR:")
            print(resultado.error)

        print("\nMÉTRICAS:")
        print(f"Tokens entrada: {resultado.tokens_entrada}")
        print(f"Tokens salida: {resultado.tokens_salida}")
        print(f"Costo USD: {resultado.costo_usd:.8f}")
        print(f"Latencia: {resultado.latencia_ms:.2f} ms")
        print(f"Intentos: {resultado.intentos}")

        latencias.append(resultado.latencia_ms)
        costos.append(resultado.costo_usd)
        tokens_entrada.append(resultado.tokens_entrada)
        tokens_salida.append(resultado.tokens_salida)

    print(f"\n{'=' * 55}")
    print("RESUMEN DE LAS CINCO CONSULTAS")
    print(f"{'=' * 55}")

    print(f"Consultas ejecutadas: {len(resultados)}")
    print(f"Respuestas validadas: {sum(r.exitoso for r in resultados)}")

    print(f"Promedio tokens entrada: {mean(tokens_entrada):.2f}")
    print(f"Promedio tokens salida: {mean(tokens_salida):.2f}")
    print(f"Promedio costo USD: {mean(costos):.8f}")
    print(f"Latencia promedio: {mean(latencias):.2f} ms")

    p95 = sorted(latencias)[math.ceil(0.95 * len(latencias)) - 1]

    print(f"Latencia p95 observada: {p95:.2f} ms")

    meta_p95 = CONFIG.meta_latencia_p95_ms

    print(f"Meta PE1: {meta_p95} ms")

    print(
        "Meta de latencia p95: ",
        "CUMPLIDA" if p95 <= meta_p95 else "NO CUMPLIDA",
    )