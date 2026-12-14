
import json
import unittest

from types import SimpleNamespace

from src.contratos import Entrada
from src.motor import interpretar_solicitud


class ClienteSimulado:

    def __init__(self, respuestas):
        self.respuestas = respuestas
        self.messages = self
        self.llamadas = 0

    def create(self, **kwargs):
        self.llamadas += 1
        return self.respuestas.pop(0)


def respuesta_simulada(texto):
    return SimpleNamespace(
        content=[
            SimpleNamespace(
                type="text",
                text=texto,
            )
        ],
        usage=SimpleNamespace(
            input_tokens=100,
            output_tokens=50,
        ),
    )


class TestReintentosMotor(unittest.TestCase):

    def test_reintenta_ante_json_invalido(self):

        respuesta_correcta = {
            "tipo": "solicitud_insumo",
            "producto": "harina",
            "cantidad": 2,
            "unidad": "kg",
            "observaciones": "Para mañana.",
            "resumen": "Solicitud de harina para mañana.",
            "campos_faltantes": [],
            "accion_sugerida": "enviar_a_revision",
            "requiere_revision_humana": True,
            "confianza": 0.95,
        }

        cliente = ClienteSimulado([
            respuesta_simulada("Esto no es JSON"),
            respuesta_simulada(
                json.dumps(respuesta_correcta)
            ),
        ])

        configuracion = SimpleNamespace(
            modelo="modelo-simulado",
            max_tokens=300,
            max_reintentos_validacion=1,
            precio_entrada=1.0,
            precio_salida=2.0,
        )

        entrada = Entrada(
            empleado="Ana",
            mensaje="Necesitamos 2 kg de harina para mañana.",
        )

        resultado = interpretar_solicitud(
            datos=entrada,
            cliente=cliente,
            configuracion=configuracion,
        )

        self.assertTrue(resultado.exitoso)
        self.assertEqual(resultado.intentos, 2)
        self.assertEqual(cliente.llamadas, 2)
        self.assertEqual(resultado.salida.producto, "harina")
        self.assertEqual(resultado.salida.cantidad, 2)


if __name__ == "__main__":
    unittest.main()
