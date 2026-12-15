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
- **Prompts (`prompts/`):** contiene `sistema_v1.txt`, utilizado actualmente como prompt general del motor, y `solicitud_insumo.txt`, que conserva una definición complementaria del comportamiento esperado para las solicitudes de insumos y todavía no está integrado directamente en la ejecución.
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

### 5.1. Obtener el proyecto

Clonar el repositorio:

```bash
git clone https://github.com/Hector3008/fde-cafeteria.git
cd fde-cafeteria
```

### 5.2. Crear entorno virtual

En Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 5.3. Instalar dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5.4. Configurar variables de entorno

El repositorio incluye un archivo `.env.example` que sirve como plantilla para configurar las variables necesarias.

Crear el archivo `.env` a partir de esa plantilla.

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Editar `.env` e incorporar la API key:

```env
ANTHROPIC_API_KEY=tu_api_key
ANTHROPIC_MODEL=claude-haiku-5-5
```

La variable `ANTHROPIC_MODEL` permite especificar el modelo que utilizará el motor.

**Importante:** el archivo `.env` contiene información sensible y está excluido del control de versiones mediante `.gitignore`. Nunca debe publicarse la API key.

### 5.5. Parámetros de configuración

Los parámetros generales se encuentran en `config.toml`.

Configuración actual:

| Parámetro | Valor |
|---|---|
| Proveedor | anthropic |
| Modelo | claude-haiku-5-5 |
| Máximo de tokens | 700 |
| Máximo de reintentos de validación | 1 |
| Precio de entrada configurado | USD 0.10 / millón de tokens |
| Precio de salida configurado | USD 0.50 / millón de tokens |
| Meta de latencia p95 | 5000 ms |

Los precios son valores de referencia registrados en la configuración del proyecto y deben contrastarse con las tarifas oficiales vigentes antes de realizar nuevas estimaciones de costos.

## 6. Estructura del proyecto

```text
fde-cafeteria/
│
├── evidencias/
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
├── .env.example
├── .gitignore
├── config.toml
├── prueba.py
├── README.md
└── requirements.txt
```

### Descripción de directorios

- `src/`: contiene la implementación del sistema.
- `tests/`: contiene las pruebas automatizadas.
- `prompts/`: conserva las instrucciones utilizadas y documentadas para el modelo.
- `evidencias/`: almacena los materiales de respaldo de la evaluación del proyecto.

El archivo `prueba.py` permite realizar una comprobación manual de los modelos de entrada y salida definidos mediante Pydantic.

## 7. Ejecución del motor

Con el entorno virtual activo y las variables de entorno configuradas, ejecutar:

```bash
python -m src.motor
```

Esta ejecución utiliza la API de Anthropic y puede generar consumo facturable.

No es necesario realizar llamadas reales al proveedor para ejecutar las pruebas automatizadas.

## 8. Pruebas automatizadas

El proyecto utiliza `pytest` y `unittest` para verificar el comportamiento de los contratos y del motor.

Ejecutar todas las pruebas:

```bash
python -m pytest -v
```

### 8.1. Pruebas de contratos

Archivo: `tests/test_contratos.py`

Se verifican seis escenarios:

1. Consulta derivada.
2. Mensaje fuera de alcance.
3. Modificación derivada.
4. Rechazo de acciones incoherentes.
5. Solicitud completa.
6. Solicitud sin cantidad.

### 8.2. Pruebas del motor

Archivo: `tests/test_motor.py`

Se verifican tres escenarios:

1. **Reintento ante JSON inválido:** comprueba que el motor pueda recuperarse de una respuesta que no cumple el formato JSON esperado.
2. **Error al agotar los reintentos:** comprueba que el motor devuelva un error estructurado cuando las respuestas continúan siendo inválidas.
3. **Error de conexión con la API:** comprueba que el motor capture errores pertenecientes a la jerarquía de excepciones de Anthropic.

Las pruebas del motor utilizan clientes simulados, por lo que no requieren llamadas reales a la API.

### 8.3. Resultado de las pruebas

Última ejecución registrada:

```text
============================= test session starts =============================

collected 9 items

tests/test_contratos.py
6 PASSED

tests/test_motor.py
3 PASSED

============================== 9 passed in 7.08s ===============================
```

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 9 |
| Pruebas aprobadas | 9 |
| Pruebas fallidas | 0 |

**Resultado:** todas las pruebas automatizadas finalizaron correctamente.

## 9. Resultados de evaluación del motor LLM

Se realizaron cinco consultas reales a través de la API de Anthropic para evaluar el comportamiento del motor ante distintos escenarios operativos.

### 9.1. Resultados individuales

| Consulta | Caso | Tokens entrada | Tokens salida | Costo USD | Latencia ms |
|---|---|---:|---:|---:|---:|
| 1 | Solicitud completa | 1747 | 319 | 0.0003342 | 2009.72 |
| 2 | Solicitud incompleta | 1751 | 364 | 0.0003571 | 1780.48 |
| 3 | Solicitud confusa | 1746 | 508 | 0.0004286 | 2429.14 |
| 4 | Consulta de stock | 1748 | 503 | 0.0004263 | 2421.16 |
| 5 | Fuera de tema | 1748 | 395 | 0.0003723 | 1941.95 |

Las cinco respuestas fueron validadas correctamente por los contratos Pydantic. Todas se procesaron en un único intento.

### 9.2. Métricas agregadas

| Indicador | Resultado |
|---|---:|
| Consultas ejecutadas | 5 |
| Respuestas validadas | 5 |
| Promedio tokens de entrada | 1748.00 |
| Promedio tokens de salida | 417.80 |
| Costo promedio por consulta | USD 0.0003837 |
| Costo total estimado | USD 0.0019185 |
| Latencia promedio | 2116.49 ms |
| Latencia p95 observada | 2429.14 ms |
| Meta de latencia | 5000 ms |
| Resultado de la meta | Cumplida |

### 9.3. Análisis de resultados

Las cinco consultas fueron procesadas correctamente y generaron respuestas compatibles con la estructura de salida definida mediante Pydantic.

El motor pudo interpretar solicitudes completas, detectar información faltante, identificar mensajes ambiguos, derivar consultas que requieren acceso a información externa y reconocer mensajes fuera del alcance operativo de la cafetería.

La latencia promedio fue de aproximadamente 2.12 segundos y la latencia p95 observada fue de 2.43 segundos, por debajo del objetivo de 5 segundos establecido para el proyecto.

El costo total estimado de las cinco consultas fue de USD 0.0019185.

### 9.4. Consideraciones sobre la evaluación

La muestra está compuesta por cinco consultas reales. Debido a su tamaño reducido, el p95 observado corresponde al máximo de las cinco mediciones y constituye una evidencia inicial de desempeño, no una prueba de rendimiento bajo carga sostenida.

Los resultados permiten comprobar el funcionamiento inicial del motor, pero no representan una evaluación exhaustiva de su comportamiento en producción.
## 10. Seguridad y control

El proyecto contempla las siguientes medidas:

- Uso de variables de entorno para almacenar credenciales.
- Exclusión del archivo `.env` mediante `.gitignore`.
- Separación entre configuración, contratos y lógica del motor.
- Validación de las respuestas generadas mediante Pydantic.
- Manejo controlado de errores del proveedor.
- Revisión humana antes de cualquier decisión operativa.

El motor no tiene autoridad para aprobar solicitudes ni ejecutar acciones sobre los sistemas de la cafetería.

## 11. Alcance y limitaciones de PE2

En esta etapa se implementa la base técnica para interpretar solicitudes de insumos mediante un modelo de lenguaje.

### Funcionalidades implementadas

- [x] Contratos de entrada y salida con Pydantic.
- [x] Integración con Anthropic.
- [x] Configuración mediante TOML y variables de entorno.
- [x] Interpretación de solicitudes de insumos.
- [x] Identificación de información faltante.
- [x] Generación de respuestas estructuradas.
- [x] Validación de respuestas.
- [x] Reintentos ante respuestas JSON inválidas.
- [x] Manejo de errores del proveedor.
- [x] Medición de latencia y consumo de tokens.
- [x] Nueve pruebas automatizadas aprobadas.
- [x] Documentación técnica del proyecto.

### Funcionalidades pendientes para etapas posteriores

- Integración con documentación operativa de la cafetería.
- Recuperación de información mediante mecanismos de consulta documental.
- Integración con sistemas externos.
- Ejecución de acciones con aprobación humana.
- Evaluación y mejora continua del comportamiento del agente.
- Despliegue en un entorno de producción.

## 12. Estado de la entrega

| Elemento | Estado |
|---|---|
| Motor LLM base | Implementado |
| Contratos Pydantic | Implementados |
| Integración con Anthropic | Implementada |
| Reintentos y manejo de errores | Implementados |
| Pruebas automatizadas | 9 aprobadas |
| Configuración | Implementada |
| Documentación | Actualizada |

**Proyecto:** FDE - Cafetería  
**Entrega:** Pre-Entrega 2 (PE2)  
**Etapa:** Motor LLM base  
**Lenguaje:** Python 3.11+
