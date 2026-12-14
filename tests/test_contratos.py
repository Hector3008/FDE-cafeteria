
import unittest

from pydantic import ValidationError

from src.contratos import (
    Salida,
    TipoSolicitud,
    Unidad,
    CampoFaltante,
    AccionSugerida,
)


class TestContratoSalida(unittest.TestCase):

    def test_solicitud_completa(self):
        salida = Salida(
            tipo=TipoSolicitud.solicitud_insumo,
            producto="harina",
            cantidad=2,
            unidad=Unidad.kg,
            resumen="Solicitud de harina para mañana.",
            campos_faltantes=[],
            accion_sugerida=AccionSugerida.enviar_a_revision,
            requiere_revision_humana=True,
            confianza=0.95,
        )

        self.assertEqual(
            salida.accion_sugerida,
            AccionSugerida.enviar_a_revision,
        )

    def test_solicitud_sin_cantidad(self):
        salida = Salida(
            tipo=TipoSolicitud.solicitud_insumo,
            producto="harina",
            cantidad=None,
            unidad=Unidad.kg,
            resumen="Solicitud de harina sin cantidad.",
            campos_faltantes=[CampoFaltante.cantidad],
            accion_sugerida=AccionSugerida.pedir_aclaracion,
            requiere_revision_humana=True,
            confianza=0.90,
        )

        self.assertIsNone(salida.cantidad)
        self.assertEqual(
            salida.accion_sugerida,
            AccionSugerida.pedir_aclaracion,
        )

    def test_consulta_derivada(self):
        salida = Salida(
            tipo=TipoSolicitud.consulta,
            resumen="Consulta sobre el funcionamiento.",
            accion_sugerida=AccionSugerida.derivar_a_propietario,
            confianza=0.95,
        )

        self.assertEqual(
            salida.accion_sugerida,
            AccionSugerida.derivar_a_propietario,
        )

    def test_modificacion_derivada(self):
        salida = Salida(
            tipo=TipoSolicitud.modificacion,
            resumen="Solicitud de modificación de un pedido.",
            accion_sugerida=AccionSugerida.derivar_a_propietario,
            confianza=0.90,
        )

        self.assertEqual(
            salida.accion_sugerida,
            AccionSugerida.derivar_a_propietario,
        )

    def test_mensaje_fuera_de_alcance(self):
        salida = Salida(
            tipo=TipoSolicitud.fuera_de_alcance,
            resumen="Mensaje sin relación con la cafetería.",
            accion_sugerida=AccionSugerida.fuera_de_alcance,
            confianza=0.98,
        )

        self.assertEqual(
            salida.accion_sugerida,
            AccionSugerida.fuera_de_alcance,
        )

    def test_rechaza_accion_incoherente(self):
        with self.assertRaises(ValidationError):
            Salida(
                tipo=TipoSolicitud.consulta,
                resumen="Consulta sobre el funcionamiento.",
                accion_sugerida=AccionSugerida.enviar_a_revision,
                confianza=0.95,
            )


if __name__ == "__main__":
    unittest.main()
