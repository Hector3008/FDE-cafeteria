# fde-cafeteria · Motor LLM base (PE2)

Proyecto académico para la Pre-Entrega 2 de FDE. El motor interpreta mensajes de empleados
relacionados con requerimientos de insumos y prepara una ficha estructurada para revisión
del propietario de la cafetería.

**Límite del alcance:** el motor no consulta stock, no calcula compras, no aprueba pedidos
y no ejecuta acciones. La decisión sigue siendo humana.

## Requisitos

- Python 3.11 o superior.
- Una API key de Anthropic (la API se factura por uso; no confundir con una suscripción de Claude).
- Git.

## Preparación en Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Luego abrir `.env` y completar `ANTHROPIC_API_KEY` con la clave creada en la consola de Anthropic.
No subir `.env` a GitHub.

## Configuración inicial

El proyecto propone `claude-haiku-5-5` para clasificación y extracción de datos por su perfil
rápido y de menor costo relativo. El identificador se puede cambiar en `.env` si fuera necesario.

## Estructura

```text
fde-cafeteria/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── config.toml
├── prompts/
│   └── sistema_v1.txt
├── src/
│   ├── __init__.py
│   ├── contratos.py
│   └── configuracion.py
└── tests/
```

## Estado

- [x] Estructura inicial.
- [x] Contratos Pydantic preliminares.
- [x] Prompt inicial.
- [ ] Cliente Anthropic y motor LLM.
- [ ] Reintento ante salida inválida y errores estructurados.
- [ ] Medición real de tokens, costo y latencia.
- [ ] Cinco consultas de prueba y evidencias PE2.

La estructura y el alcance se adaptarán a los criterios definitivos de la consigna PE2.
