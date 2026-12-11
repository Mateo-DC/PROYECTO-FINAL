# VetData 2.0 — guía práctica

## Flujo y ejecución

Ejecutar `docker compose up --build` y abrir http://localhost:8000/veterinaria. Cargar el ejemplo (8 atenciones) o un CSV/XLSX con fecha, mascota, especie, servicio, importe; cliente y veterinario opcionales. Los datos viven en memoria compartida: no utilizar información personal real. El importe admite decimal con punto o coma, no separadores de miles. Las filas inválidas y duplicadas se descartan.

## 1. Programación funcional

Código: [functional.py](../app/modules/veterinary/functional.py) · [ver en aplicación](/source/modules/veterinary/functional.py).

| Concepto | Aplicación concreta |
|---|---|
| Función definida | `normalizar_fila`, `texto`, `importe`, `es_valida` |
| Función anónima | `lambda fila: {...}` crea una copia con importe redondeado |
| Orden superior y genérica | `transformar_lista` recibe Callable y utiliza TypeVar T/U |
| Función como retorno y alcance | `componer` devuelve lambda que captura funciones de su ámbito |
| Funciones en listas/tuplas | `componer` recibe una tupla de funciones y las ejecuta en orden |
| map y list | Materializa la transformación de cada fila |
| filter | Conserva filas que satisfacen el predicado de validación |
| functools.partial | Fija el texto por defecto de los campos opcionales |
| functools.reduce | Encadena etapas y acumula el total de importes desde 0 |
| Inmutabilidad | Se crean diccionarios nuevos y claves de deduplicación en tuplas; no se altera el DataFrame de entrada |

La interfaz muestra dos filas de ejemplo por etapa y sus cantidades. La transformación es declarativa: expresa qué aplicar y qué conservar. Python no impone inmutabilidad de diccionarios; se respeta por diseño. El reporte local sí se construye con operaciones imperativas.

## 2. Programación lógica

Código: [logic_queries.py](../app/modules/veterinary/logic_queries.py) · [ver en aplicación](/source/modules/veterinary/logic_queries.py).

Cada fila representa un hecho del predicado `atencion(Mascota, Especie, Servicio, Cliente, Importe, Fecha, Veterinario)`. Los nombres concretos son constantes; las variables lógicas se crean con `var()`. Un átomo es un predicado aplicado a términos. Regla conceptual (notación Prolog, no código ejecutable):

```prolog
respuesta(M, E, S, C, I, F, V) :-
    atencion(M, E, S, C, I, F, V), E = gato, I >= 100.
```

El generador `iterar_resolucion` implementa la resolución de esta regla fija, por alternativas en orden de entrada. `eq` y `run` de kanren realizan la unificación real; la comparación numérica se realiza en Python. Las restricciones no seleccionadas se omiten. Cada rama muestra sustituciones, éxito o fallo de cada meta y respuesta o retroceso. No es un intérprete Prolog general ni una traza interna de kanren: el controlador didáctico ejecuta y registra las metas que realmente evalúa. El no determinismo se representa mediante múltiples alternativas y soluciones; el orden de exploración es determinista.

Prueba: selecciona Gato e importe mínimo 100. Luna falla en especie; Michi (vacunación, 120) y Nala (laboratorio, 210) son respuestas; Michi (consulta, 75) falla en importe. El árbol se recibe por NDJSON durante la ejecución, con ritmo visual configurable y botón detener. El servidor puede producir pasos más rápido que el navegador los dibuja; detener cancela la lectura, no garantiza detener instantáneamente el cálculo del servidor.

## 3. POO y ciencia de datos

Código: [analytics.py](../app/modules/veterinary/analytics.py) · [ver en aplicación](/source/modules/veterinary/analytics.py).

`ConjuntoAtenciones` es la clase base; su constructor recibe registros, `set_registros` construye el DataFrame y `get_registros` devuelve una copia. `_datos` es un atributo protegido por convención. `AnalisisVeterinario` hereda la base, invoca `super()` y sobrescribe `resumen` (polimorfismo). `agrupar` es un método reutilizable. Los objetos se crean en el orquestador; `VeterinaryAnalytics` conserva el nombre de integración anterior.

NumPy: `to_numpy(dtype=float)` convierte la columna importe en un ndarray; `sum`, `mean`, `median`, `min`, `max`, `std` calculan ingresos, promedio, mediana, extremos y desviación poblacional. pandas: DataFrame, selección de columnas, `to_datetime`, `groupby`, `agg`, `to_dict`. Los grupos resumen volumen e ingresos por servicio, especie y mes. La pantalla muestra ejemplos de ambas estructuras. El conjunto de ejemplo suma S/ 795, promedio S/ 99.38 y 8 atenciones.

## 4. Integración y pruebas

[Orquestador](../app/modules/veterinary/orchestrator.py) · [API](../app/main.py) · [HTML](../app/static/veterinary.html) · [JavaScript](../app/static/veterinary.js) · [Pruebas](../tests/test_veterinaria.py).

API: POST `/api/veterinary/sample`, POST `/api/veterinary/upload`, GET `/api/veterinary/records`, GET `/api/veterinary/query`, GET `/api/veterinary/trace`, GET `/api/veterinary/analytics`. Los filtros de query y trace son species, service, min_amount. Ejecutar `python -m unittest discover -s tests` con dependencias instaladas. Los nombres públicos anteriores se mantienen por compatibilidad.

## V3: comparación independiente sobre una fuente común

El orquestador conserva una fuente normalizada y entrega copias independientes a cada paradigma. No se reutilizan los resultados de selección o agregación entre paradigmas: la repetición es intencional y didáctica. La limpieza inicial sigue siendo compartida para garantizar un esquema válido.

| Módulo | Selección | Transformación y agregación |
|---|---|---|
| [Funcional](/source/modules/veterinary/functional.py) | `filter`, predicados lambda, `all`, cierre con `lru_cache` | `map`, tuplas, `reduce`, funciones de orden superior |
| [Lógico](/source/modules/veterinary/logic_queries.py) | Resolución y unificación con kanren | Relación de hechos identificados, proyección de variables y consultas por servicio; suma aritmética en Python |
| [Datos](/source/modules/veterinary/analytics.py) | Máscara booleana NumPy/pandas | `loc`, arreglos, `groupby`, `sum`, `mean`, herencia y encapsulamiento |

El botón Comparar utiliza los filtros del formulario lógico y llama a `/api/veterinary/compare`. Cada resultado incluye cantidad, total, promedio, grupos y registros seleccionados. El árbol previo sigue mostrando la resolución de la consulta lógica. La interfaz limita la vista de registros a 100 por módulo, pero los cálculos incluyen todos los registros.

Limitaciones: no es un intérprete general de Prolog; la agregación numérica lógica se realiza en Python. Los datos siguen en memoria compartida. Docker y navegador no se han probado en este entorno.
