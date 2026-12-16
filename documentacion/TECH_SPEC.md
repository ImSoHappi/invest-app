# Especificación Técnica — Servicio de Optimización de Portafolios

Documento conciso de decisiones técnicas, estructura de archivos y ubicación de validaciones.

---

## 1. Stack Tecnológico

| Componente | Elección | Motivo técnico |
| :--- | :--- | :--- |
| **API Web** | Python 3.11 + **FastAPI** + Uvicorn | Tipado claro, soporte nativo para `multipart/form-data` y respuestas de error HTTP estructuradas. |
| **Cálculo y Optimización** | **NumPy**, **Pandas**, **SciPy** | Paquetes livianos precompilados (build rápido y bajo uso de RAM en el *free tier* de Render, sin compilar solvers C++ pesados de las librerias). |
| **Testing** | **pytest** + **httpx** | Pruebas unitarias sobre el motor matemático y de integración sobre el endpoint. |
| **Despliegue** | **Docker** + `render.yaml` | Entorno reproducible en local y despliegue directo en Render desde GitHub. |

---

## 2. Estructura del Proyecto

Diseño plano y fácil de mantener, evitando fragmentar la lógica en demasiados módulos:

```text
invest-app/
├── app/
│   ├── __init__.py
│   ├── main.py          # Endpoint FastAPI, lectura de Form/UploadFile y mapeo de errores HTTP
│   ├── validation.py    # Limpieza del CSV, validación de parámetros y pre-checks de entrada
│   └── optimizer.py     # Solo lógica matemática: GMV y optimización Markowitz
├── tests/
│   └── test_optimizer.py # Tests acotados a casos borde de cálculo y validación
├── documentacion/
│   ├── PRD.md
│   ├── TECH_SPEC.md
│   └── tareas/
├── Dockerfile
├── render.yaml
└── requirements.txt
```

---

## 3. Dónde y Cómo se Hacen las Validaciones

Las validaciones siguen un flujo secuencial antes de ejecutar la optimización principal:

### A. Capa HTTP (`app/main.py`)
* **Parámetros de formulario:**
  * `risk_level > 0`
  * `0 < max_weight <= 1.0`
  * Si fallan → `422 Unprocessable Entity` con mensaje explícito.
* **Archivo recibido:** verificar que no esté vacío y sea decodificable como CSV UTF-8.

### B. Capa de Datos y Validación (`app/validation.py`)
1. **Validación de archivo y CSV (`parse_returns_csv`):**
   * Leer CSV tomando la columna `0` como índice de fechas (`index_col=0`).
   * Eliminar filas completamente vacías (`dropna(how="all")`), cubriendo el caso real de la primera fila sin retornos.
   * Convertir columnas a numérico y validar:
     * Mínimo **2 activos** (columnas) y **2 filas válidas** de retornos.
     * Cero valores `NaN`, `inf` o texto tras la limpieza.
     * Si falla → `ValueError` capturado en `main.py` como `422`.
2. **Pre-check de `max_weight`:** verificar `num_assets * max_weight >= 1.0 - 1e-9`. Si no, error explicando el mínimo requerido (`1 / num_assets`).

### C. Capa Matemática (`app/optimizer.py` → `optimize_markowitz`)
1. **Cálculo de estadísticas anualizadas:**
   * $\mu_{anual} = \text{mean} \times 252$
   * $\Sigma_{anual} = \text{cov} \times 252$
3. **Verificación de riesgo mínimo alcanzable:**
   * Resolver primero el portafolio de mínima volatilidad sujeto a $\sum w_i = 1$ y $0 \le w_i \le \text{max\_weight}$.
   * Si `risk_level < gmv_vol`, devolver error `422` indicando la volatilidad mínima alcanzable (`gmv_vol`).
4. **Optimización Markowitz:**
   * Maximizar $\mu_{anual}^T w$ sujeto a:
     * $\sqrt{w^T \Sigma_{anual} w} \le \text{risk\_level}$
     * $\sum w_i = 1.0$
     * $0 \le w_i \le \text{max\_weight}$
   * Punto inicial factible: partir desde los pesos (que ya cumplen todas las restricciones).
5. **Post-validación del resultado:**
   * Verificar `result.success` y ausencia de `NaN` en los pesos.
   * Limpiar ruido numérico (`< 1e-8` → `0.0`) y re-normalizar suavemente si hay desviación de punto flotante para garantizar $\sum w_i = 1.0$.
