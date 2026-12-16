# Invest App — Optimización de Portafolios

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat-square&logo=fastapi&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-2.2%2B-013243?style=flat-square&logo=numpy&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-150458?style=flat-square&logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-1.15%2B-8CAAE6?style=flat-square&logo=scipy&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)
![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?style=flat-square&logo=render&logoColor=black)

Mi solución al desafío técnico para aplicar a **Fintual**. Consiste en un servicio API REST en Python que recibe retornos diarios históricos de un universo de activos, un nivel máximo de riesgo y un peso máximo por activo, devolviendo la asignación óptima de pesos del portafolio.

* **URL del servicio desplegado:** `https://invest-app-49xp.onrender.com`
* **Swagger UI (pruebas visuales):** `https://invest-app-49xp.onrender.com/docs`
* *(Nota Render Free Tier: si el servicio estuvo inactivo más de 15 min, la primera petición puede tardar ~30–50s mientras despierta el contenedor).*

---

## Estructura del Proyecto y Tecnologías

```text
invest-app/
├── app/
│   ├── main.py          # API FastAPI, Swagger UI y mapeo de errores HTTP
│   ├── validation.py    # Limpieza de CSV, validación de parámetros y pre-checks
│   └── optimizer.py     # Motor matemático puro (GMV + Markowitz)
├── tests/
│   └── test_optimizer.py # 9 tests enfocados en casos borde del cálculo y validación
├── documentacion/
│   ├── PRD.md           # Definición de negocio y reglas antes de programar
│   ├── TECH_SPEC.md     # Decisiones técnicas y flujo de validaciones
│   └── tareas/          # Desglose incremental (OpenSpec) de 0 a 100
├── Dockerfile           # Contenedor estándar Python 3.11-slim
├── render.yaml          # Configuración de despliegue para Render
├── CHANGELOG.md         # Historial de versiones desde v0.1.0
└── requirements.txt
```

**Stack elegido:** FastAPI + Uvicorn + `python-multipart` para exponer la API REST y Swagger UI; NumPy, Pandas y SciPy (`SLSQP`) por ser livianos, rápidos y sin dependencias pesadas de compilación; `pytest` + `httpx` para pruebas; y Docker como estándar de empaquetado.

---

## Cómo Funciona (Validaciones en Cadena y *Early Return*)

Para evitar que el optimizador falle de forma silenciosa o consuma CPU en peticiones imposibles, diseñé una cadena de validaciones con *early return* (`422 Unprocessable Entity`) antes de ejecutar el cálculo principal:

```mermaid
flowchart TD
    A["POST /optimize-portfolio"] --> B{"Parámetros válidos? (risk_level > 0, 0 < max_weight <= 1)"}
    B -- No --> E1["422 Early Return: Parámetros fuera de rango"]
    B -- Sí --> C{"CSV válido? (>=2 activos, >=2 filas tras limpiar filas vacías, sin NaN/inf)"}
    C -- No --> E2["422 Early Return: CSV inválido o incompleto"]
    C -- Sí --> D{"N * max_weight >= 1.0?"}
    D -- No --> E3["422 Early Return: Imposible sumar 100%"]
    D -- Sí --> F["Calcular Volatilidad Mínima Alcanzable (GMV)"]
    F --> G{"risk_level >= volatilidad GMV?"}
    G -- No --> E4["422 Early Return: Riesgo menor al mínimo del mercado"]
    G -- Sí --> H["Resolver Markowitz (SLSQP) usando GMV como punto inicial"]
    H --> I["200 OK: optimal_portfolio (suma = 1.0)"]
```

---

## ¿Por qué elegí Markowitz? (Pregunta 1)

Decidí implementar **Markowitz** por dos motivos concretos:

1. **A nivel de negocio y matemática:**
   * Calza precisamente con lo que se necesita y con los inputs disponibles (`returns.csv`, `risk_level`, `max_weight`), sin tener que inventar datos externos que no existen en la API (como *views* o capitalización de mercado que exigiría Black-Litterman).
   * En palabras simples, el modelo busca **maximizar el retorno esperado anualizado** del portafolio sin pasarse del riesgo máximo permitido (`risk_level`, medido como volatilidad anualizada) ni del peso máximo por activo (`max_weight`), repartiendo el 100% del capital sin pesos negativos.
2. **A nivel técnico (MVP en API):**
   * Al ser una fórmula muy estándar y utilizada, tiene amplia compatibilidad con librerías livianas (`SciPy`), es rápida en memoria y encaja perfecto en una API REST para un MVP.

---

## Cómo Probar el Servicio (Swagger UI, `make` y `curl`)

### Opción 1: Visualmente con Swagger UI
FastAPI expone automáticamente una interfaz interactiva en **`/docs`** (`https://invest-app-49xp.onrender.com/docs` o `http://localhost:8000/docs`):
1. Despliega el endpoint `POST /optimize-portfolio`.
2. Presiona primero el botón **"Try it out"** (los campos para subir el CSV y escribir los parámetros aparecen recién después de presionar ese botón).
3. Sube tu archivo `returns.csv`, ingresa `risk_level` (ej. `1.0`) y `max_weight` (ej. `0.15`), y haz clic en **"Execute"**.

*(Si prefieres probar directo sin pasar por "Try it out", usa el `curl` de abajo).*

### Opción 2: Comandos rápidos con `Makefile`
```bash
make run          # Levanta la API en local (http://localhost:8000)
make docker-build # Construye la imagen Docker
make docker-run   # Levanta la API en contenedor en el puerto 8000
make test         # Ejecuta la suite de casos borde (pytest)
make lint         # Corre el linter (ruff)
make ci           # Ejecuta lint + validación de sintaxis + tests
```

### Opción 3: Prueba directa con `curl`
```bash
curl -X POST https://invest-app-49xp.onrender.com/optimize-portfolio \
  -H "Content-Type: multipart/form-data" \
  -F "file=@returns.csv" \
  -F "risk_level=1.0" \
  -F "max_weight=0.15"
```

**Respuesta esperada (`200 OK`):**
```json
{
  "optimal_portfolio": {
    "SPY US Equity": 0.1,
    "FTEC US Equity": 0.15,
    "SOXX US Equity": 0.15
  }
}
```

**Respuesta ante restricciones infactibles o datos inválidos (`422 Unprocessable Entity`):**
```json
{
  "detail": "Infeasible risk_level=0.01: minimum achievable annualized volatility for this universe and max_weight=0.15 is 0.094879."
}
```

---

## Cómo Trabajé con IA

En lugar de pedir código de golpe, utilicé un flujo guiado por especificaciones y revisión continua supervisada por mí:

1. **Primero negocio, después técnica:** Partí definiendo qué necesitaba el producto y sus reglas borde en [PRD.md](./documentacion/PRD.md), y recién a partir de eso bajé las decisiones técnicas en [TECH_SPEC.md](./documentacion/TECH_SPEC.md).
2. **Desglose incremental:** Separé el proyecto de 0 a 100 en 5 tareas acotadas dentro de [documentacion/tareas/](./documentacion/tareas/), permitiendo revisar cada bloque sin perder el control.
3. **Supervisión y *peer review*:** Cada paso fue ejecutado por el agente bajo mi revisión directa en commits cortos y versionados en [CHANGELOG.md](./CHANGELOG.md), corrigiendo nombres, separando responsabilidades (`validation.py` vs `optimizer.py`) y validando el comportamiento real contra el CSV del desafío.

---

## Arquitectura para Producción (Pregunta 2)

Si este servicio pasa a un entorno productivo con múltiples clientes, universos grandes de activos o modelos de optimización más pesados, **mantener el cálculo síncrono dentro de la API bloquearía las peticiones**, permitiendo asi crecer sin problemas y escalar junto con los nuevos requerimientos.

Mi propuesta es desacoplar la interfaz del cómputo extrayendo la lógica matemática a un **microservicio worker asíncrono**:

```mermaid
flowchart LR
    U["Frontend Web / Clientes"] -->|"HTTPS"| API["API FastAPI (Interfaz liviana)"]
    API <-->|"Usuarios / Portafolios"| PG[("PostgreSQL (Relacional)")]
    API -->|"Encola job + trace_id"| Q["Cola de Mensajes (SQS / RabbitMQ)"]
    Q -->|"Consume"| W1["Worker Cálculo MS (Docker)"]
    Q -->|"Auto-scaling por cola"| W2["Worker Cálculo MS (Docker)"]
    W1 -->|"Guarda resultado"| PG
    W1 -->|"Inputs, logs y traza"| MG[("MongoDB (Trazabilidad / Auditoría)")]
    W2 -->|"Error crítico"| SLACK["Alertas Slack"]
```

### Decisiones Técnicas Clave
* **Separación API vs Microservicio de Cálculo (Procesamiento Asíncrono):** La API queda como una capa liviana que solo valida el CSV, genera un `trace_id`, encola el trabajo y responde con un identificador de consulta (o notifica al Frontend Web). Al no cargar con el cálculo pesado, la API consume mínimos recursos y las instancias del microservicio escalan horizontalmente según el tamaño de la cola o frecuencia de consultas.
* **Arquitectura de Bases de Datos (PostgreSQL + MongoDB):**
  * **PostgreSQL (Relacional):** Almacena usuarios, portafolios resultantes y datos de negocio que alimentan directamente al Frontend Web.
  * **MongoDB (Documental):** Resguarda la trazabilidad completa de los procesos, logs, inputs exactos y resultados/errores de cada cálculo por `trace_id`. Si ocurre un problema, permite **replicar exactamente el cálculo o el error** con los mismos datos originales.
* **Evolución del modelo en el Worker:** Al aislar el cálculo en su propio microservicio, se le pueden asignar mayores recursos de CPU/RAM y evolucionar hacia modelos más complejos sin impactar la disponibilidad de la API ni de la web.
* **Trazabilidad completa (`trace_id`) y Alertas Rápidas:** Cada petición recibe un ID único que viaja desde la API, por la cola, hasta el worker y MongoDB, acompañado de alertas automáticas a **Slack** ante errores de cálculo o caídas de workers.
* **Estandarización con Docker y CI/CD:** Todos los servicios corren en contenedores **Docker** para garantizar el mismo comportamiento en local, QA y producción. El pipeline de **CI/CD** ejecuta automáticamente el linter y la suite de tests —especialmente reforzada en el *core* matemático por su sensibilidad y necesidad de precisión— antes de desplegar en la nube.
