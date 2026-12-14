# fde-cafeteria — Motor LLM base (PE2)

## 1. Descripción del proyecto

Proyecto académico desarrollado para la Pre-Entrega 2 del programa FDE.

El objetivo de esta etapa es construir un motor de interpretación basado en un modelo de lenguaje (LLM), capaz de procesar mensajes de empleados de una cafetería relacionados con necesidades de insumos y convertirlos en información estructurada.

El sistema interpreta solicitudes, identifica información relevante, detecta datos faltantes y propone una acción para su revisión.

**Límite del alcance:** el motor no consulta inventarios, no calcula compras, no aprueba pedidos y no ejecuta acciones sobre sistemas externos. Las decisiones operativas permanecen bajo responsabilidad humana.

## 2. Arquitectura y componentes

El proyecto está organizado en los siguientes componentes:

- **Motor LLM (`src/motor.py`):** coordina la comunicación con Anthropic, procesa las respuestas, mide latencia y consumo de tokens, valida los resultados y gestiona reintentos.
- **Contratos (`src/contratos.py`):** define los modelos de entrada y salida mediante Pydantic. Garantiza que las respuestas cumplan una estructura y reglas de validación.
- **Configuración (`src/configuracion.py`):** centraliza la lectura de parámetros desde `config.toml` y variables de entorno.

- **Prompts (`prompts/`):** contiene `sistema_v1.txt`, que es el prompt general utilizado actualmente por el motor, y `solicitud_insumo.txt`, que conserva una definición complementaria del comportamiento esperado para las solicitudes de insumos y todavía no está integrado directamente en la ejecución.

- **Pruebas (`tests/`):** verifica los contratos y el comportamiento del motor mediante pruebas automatizadas.

### Flujo de procesamiento

1. El empleado proporciona un mensaje.
2. El motor prepara el contexto y las instrucciones del modelo.
3. Anthropic procesa la solicitud.
4. El motor extrae la respuesta estructurada.
5. Pydantic valida los datos recibidos.
6. Si la respuesta no cumple el formato esperado, se permite un reintento.
7. El sistema devuelve un resultado estructurado o un error controlado.

## 3. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.11+ | Lenguaje de desarrollo |
| Anthropic API | Acceso al modelo LLM |
| Claude Haiku 5.5 | Modelo configurado |
| Pydantic 2 | Validación de datos |
| python-dotenv | Gestión de variables de entorno |
| TOML | Configuración del proyecto |
| pytest | Pruebas automatizadas |
| Git | Control de versiones |

## 4. Requisitos

- Python 3.11 o superior.
- Una API key de Anthropic.
- Git.

La API de Anthropic se factura según el consumo. Una suscripción a Claude no equivale a disponer de saldo o acceso facturable a la API.

## 5. Instalación y configuración

### 5.1. Crear entorno virtual

En Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 5.2. Instalar dependencias

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5.3. Configurar variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
ANTHROPIC_API_KEY=tu_api_key
```

Opcionalmente, se puede especificar otro modelo:

```env
ANTHROPIC_MODEL=identificador_del_modelo
```

El archivo `.env` contiene información sensible y no debe subirse al repositorio.

### 5.4. Parámetros de configuración

Los parámetros generales se encuentran en `config.toml`.

Configuración actual:

| Parámetro | Valor |
|---|---|
| Proveedor | anthropic |
| Modelo | claude-haiku-5-5 |
| Máximo de tokens | 700 |
| Reintentos por validación | 1 |
| Meta de latencia p95 | 5.000 ms |
| Precio de entrada configurado | USD 0,10 por millón de tokens |
| Precio de salida configurado | USD 0,50 por millón de tokens |

Los precios son parámetros de referencia utilizados para estimar costos. Deben verificarse y actualizarse según la tarifa vigente del modelo antes de realizar nuevas mediciones.

## 6. Estructura del proyecto

```text
fde-cafeteria/
│
├── evidencias/
│   └── pe2_resultados.json
│
├── prompts/
│   ├── sistema_v1.txt
│   └── solicitud_insumo.txt
│
├── src/
│   ├── __init__.py
│   ├── configuracion.py
│   ├── contratos.py
│   └── motor.py
│
├── tests/
│   ├── test_contratos.py
│   └── test_motor.py
│
├── .env                  # Local, no versionado
├── .gitignore
├── config.toml
├── requirements.txt
├── prueba.py
└── README.md
```

## 7. Ejecución

Desde la raíz del proyecto y con el entorno virtual activado:

```powershell
python -m src.motor
```

Esta ejecución realiza cinco consultas de demostración contra la API de Anthropic y presenta los resultados individuales y las métricas agregadas.

**Importante:** esta ejecución genera consumo de API y puede tener un costo. No es necesario repetirla para ejecutar las pruebas automatizadas.

## 8. Pruebas automatizadas

Para ejecutar la suite completa:

```powershell
python -m pytest -v
```

Las pruebas verifican:

- Validación de solicitudes completas.
- Detección de solicitudes sin cantidad.
- Interpretación de consultas derivadas.
- Interpretación de mensajes fuera de alcance.
- Rechazo de acciones incoherentes.
- Reintento ante respuestas con JSON inválido.

La prueba del motor utiliza un cliente simulado, por lo que no necesita realizar llamadas reales a Anthropic.

### Resultado de la ejecución de PE2

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 7 |
| Pruebas aprobadas | 7 |
| Pruebas fallidas | 0 |
| Tiempo de ejecución | 7,12 segundos |

## 9. Resultados de evaluación del motor LLM

Se realizaron cinco consultas reales para evaluar el comportamiento del motor.

### Resultados generales

| Indicador | Resultado |
|---|---:|
| Consultas ejecutadas | 5 |
| Respuestas validadas | 5 |
| Tokens de entrada promedio | 1.748 |
| Tokens de salida promedio | 417,2 |
| Costo promedio estimado | USD 0,0003834 |
| Costo total estimado | USD 0,001917 |
| Latencia promedio | 2.033,78 ms |
| Latencia p95 observada | 3.050,72 ms |

### Evaluación del KPI de latencia

La meta técnica recuperada de PE1 establece una latencia p95 menor o igual a 5.000 ms.

**Resultado: CUMPLIDO.**

La medición observada fue de 3.050,72 ms, inferior al límite establecido.

Debe considerarse que el conjunto de evaluación contiene únicamente cinco consultas. Por tanto, el p95 calculado corresponde al máximo de la muestra y constituye una evidencia inicial de desempeño, no una prueba de rendimiento bajo carga sostenida.

Los resultados agregados se encuentran documentados en `evidencias/pe2_resultados.json`.

## 10. Alcance y limitaciones actuales

En esta etapa el sistema:

- Interpreta mensajes en lenguaje natural.
- Identifica solicitudes de insumos.
- Estructura información mediante un contrato Pydantic.
- Detecta información faltante.
- Identifica consultas fuera del alcance.
- Propone acciones sujetas a revisión humana.
- Controla respuestas inválidas mediante reintentos.
- Registra métricas de latencia, tokens y costos estimados.

Todavía no:

- Consulta el inventario real de la cafetería.
- Determina automáticamente cantidades de compra.
- Genera órdenes de compra.
- Modifica registros operativos.
- Ejecuta acciones sin aprobación humana.
- Se encuentra desplegado como servicio productivo.

## 11. Estado de PE2

- [x] Integración con Anthropic.
- [x] Configuración centralizada.
- [x] Contratos de entrada y salida con Pydantic.
- [x] Prompt inicial del sistema.
- [x] Interpretación de solicitudes.
- [x] Detección de información faltante.
- [x] Identificación de consultas fuera de alcance.
- [x] Reintentos ante respuestas inválidas.
- [x] Manejo de resultados y errores.
- [x] Medición de tokens, costos y latencia.
- [x] Ejecución de cinco consultas reales.
- [x] Registro de métricas agregadas.
- [x] Siete pruebas automatizadas aprobadas.
- [ ] Revisión final de documentación y evidencias.
- [ ] Commit y etiqueta de versión PE2.

---

**Proyecto:** fde-cafeteria
**Etapa:** Pre-Entrega 2 — Motor LLM base
**Proveedor LLM:** Anthropic
**Lenguaje:** Python
