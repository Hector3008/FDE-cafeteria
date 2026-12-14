from src.contratos import Entrada, Salida

entrada = Entrada(
    empleado="Ana",
    mensaje="Necesitamos 2 kg de harina para mañana."
)

salida = Salida(
    tipo="solicitud_insumo",
    producto="harina",
    cantidad=2,
    unidad="kg",
    resumen="Solicitud de 2 kg de harina.",
    campos_faltantes=[],
    accion_sugerida="enviar_a_revision",
    requiere_revision_humana=True,
    confianza=0.94
)

print("ENTRADA:")
print(entrada.model_dump())

print("\nSALIDA:")
print(salida.model_dump())