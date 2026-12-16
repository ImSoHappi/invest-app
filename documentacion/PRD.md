# PRD — Servicio de Optimización de Portafolios

## 1. Resumen Ejecutivo
Servicio API REST en Python orientado a calcular la asignación óptima de capital (*long-only*) para un universo de activos financieros a partir de sus retornos diarios históricos, respetando un presupuesto máximo de riesgo y un límite de concentración por activo.

El servicio está diseñado para ser **stateless, determinista y confiable**: ante entradas válidas y factibles devuelve siempre un portafolio óptimo cuya suma de pesos es `1.0`, y ante datos inválidos o restricciones matemáticamente imposibles responde con un mensaje claro explicando la causa exacta.

---

## 2. Objetivo y Alcance

### En alcance (v1)
* Endpoint `POST /optimize-portfolio` consumiendo `multipart/form-data`.
* Optimización de portafolios mediante el modelo clásico de **Markowitz**.
* Limpieza básica y validación del CSV de retornos y parámetros de entrada.
* Detección previa de infactibilidades matemáticas antes de ejecutar el optimizador.

---

## 3. Decisiones de Negocio y Modelo Financiero

| Aspecto | Decisión | Justificación |
| :--- | :--- | :--- |
| **Modelo** | Markowitz | transparente, determinista y alineado 1:1 con los inputs disponibles. |
| **Criterio de optimalidad** | Ofrece la mejor rentabilidad esperada posible sin exceder el riesgo ni la concentración permitida. |
| **Métrica de riesgo** | Volatilidad anualizada compatible con valores como `risk_level=1.0` (100% anual) o `0.15` (15% anual). |
| **Suma de pesos** | $\sum w_i = 1.0$ y $w_i \ge 0$ | El 100% del capital se distribuye entre los activos, sin pesos negativos ni apalancamiento. |
| **Peso máximo por activo (`max_weight`)** | $0 \le w_i \le \text{max\_weight}$ | Limita la exposición máxima en cada activo según el parámetro `max_weight` enviado en la petición. |

---

## 4. Contrato Funcional

### Entrada (`POST /optimize-portfolio`, `multipart/form-data`)
* `file` (archivo CSV): Matriz de retornos diarios simples en formato fecha/ticker.
  * Primera columna: fechas (puede venir sin nombre en el encabezado).
  * Columnas restantes: encabezados con el nombre del ticker y valores numéricos de retorno diario.
* `risk_level` (float): Volatilidad anualizada máxima permitida (ej. `0.20` para 20%, `1.0` para 100%).
* `max_weight` (float): Peso máximo permitido por activo en escala `[0, 1]` (ej. `0.15` para 15%).

### Salida exitosa (`200 OK`, JSON)
```json
{
  "optimal_portfolio": {
    "ticker_1": 0.15,
    "ticker_2": 0.10
  }
}
```
* Las llaves corresponden exactamente a los tickers del CSV de entrada.
* Los pesos cumplen $0 \le w_i \le \text{max\_weight}$ y $\sum w_i = 1.0$.

---

## 5. Reglas de Negocio y Manejo de Casos Borde

Para garantizar respuestas confiables y evitar fallos silenciosos o errores `500`:

1. **Parámetros fuera de rango:**
   * `risk_level <= 0` → Error `422` (el riesgo máximo debe ser estrictamente positivo).
   * `max_weight <= 0` o `max_weight > 1` → Error `422` (el peso máximo debe estar en `(0, 1]`).
2. **Integridad del CSV:**
   * Filas completamente vacías se descartan automáticamente antes de validar.
   * Si tras limpiar quedan valores faltantes (`NaN`), no numéricos o infinitos (`inf`) → Error `422` indicando la causa.
   * Se requieren al menos **2 activos** y **2 observaciones diarias válidas** para estimar covarianzas → Error `422` si no se cumple.
3. **Infactibilidad por `max_weight`:**
   * Si `num_activos * max_weight < 1.0`, es matemáticamente imposible invertir el 100% del portafolio → Error `422` explicando el mínimo `max_weight` requerido (`1 / num_activos`).
4. **Infactibilidad por presupuesto de riesgo:**
   * Si `risk_level` es menor que la volatilidad mínima alcanzable para ese universo y `max_weight` → Error `422` informando cuál es la volatilidad mínima alcanzable.
5. **Estabilidad numérica del solver:**
   * Si el optimizador no converge o falla numéricamente → Error `422`/`500` controlado con detalle claro, nunca pesos `NaN`.

---

## 6. Criterios de Éxito
* El servicio responde correctamente al `curl` de referencia con el CSV de prueba (`returns.csv`, `risk_level=1.0`, `max_weight=0.15`).
* Todos los casos borde definidos en la sección 5 están cubiertos por pruebas automatizadas y devuelven respuestas claras y consistentes.
* Código modular, funciones simples y fáciles de mantener, listo para desplegar en Render.
