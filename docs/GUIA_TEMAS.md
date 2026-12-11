# ParadigmasLab — guía de temas y código

Sistema didáctico web construido con **FastAPI + HTML/CSS/JavaScript**. Los tres módulos están conectados desde la misma interfaz, pero su lógica se mantiene separada.

## Ejecutar

Desde la carpeta raíz del proyecto:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abrir [http://127.0.0.1:8000](http://127.0.0.1:8000). Documentación interactiva de la API: `/docs`.

## Arquitectura

- [app/main.py](/source/main.py): FastAPI, rutas API y entrega de HTML.
- [index.html](/source/static/index.html): interfaz y navegación por módulos.
- [styles.css](/source/static/styles.css): diseño visual adaptable.
- [app.js](/source/static/app.js): llamadas `fetch`, eventos y representación de resultados.
- [requirements.txt](/project/requirements.txt): dependencias.

## Módulo 1 — Lenguajes y programación funcional

Código principal: [app/modules/paradigms.py](/source/modules/paradigms.py)

| Tema de clase | Dónde se muestra |
|---|---|
| Paradigmas: POO, funcional y lógico | tarjetas de paradigmas en `index.html`; descripción de los módulos |
| Descripción del lenguaje: léxico | `normalize_words()` tokeniza palabras; `language_pipeline()` extrae tokens del código |
| Semántica | fase simulada de análisis semántico en `language_pipeline()` |
| Intérprete, compilador y fases | `language_pipeline()` expone código fuente, léxico, sintaxis, semántica, traducción y ejecución |
| Recuperación de errores | detección sencilla de paréntesis desbalanceados y mensaje para corregir/reintentar |
| Comparación de lenguajes | `LANGUAGE_COMPARISON`, endpoint `/api/languages`, tabla en la interfaz |
| Programas como funciones | `summarize_text()` y transformaciones que reciben/devuelven valores |
| Variables y funciones | variables locales en cada función y funciones con parámetros |
| Definición declarativa | `filter_long_words()` expresa qué elementos cumplen la condición |
| Valores inmutables | tokens y longitudes se representan como tuplas; no se altera el texto original |
| Listas | los resultados JSON se presentan como listas; `map`, `filter` y `reduce` procesan colecciones |
| Funciones definidas | `normalize_words`, `word_lengths`, `filter_long_words`, `count_words`, `compose`, `summarize_text` |
| Funciones anónimas | `lambda` en filtrado, composición y conversión a mayúsculas |
| Funciones como parámetros | `apply_to_all(values, function)` recibe una función |
| Funciones en listas | se pueden componer varias funciones y aplicarlas a una entrada |
| Funciones de orden superior | `compose()` devuelve una función; `apply_to_all()` recibe función |
| Funciones genéricas | `TypeVar T` y anotaciones de `apply_to_all()` permiten reutilizarla con distintos tipos |
| Ámbitos | variables locales, parámetros y constantes de módulo (`LANGUAGE_COMPARISON`) |

API: `POST /api/functional`, `POST /api/translation`, `GET /api/languages`.

## Módulo 2 — Programación lógica con kanren

Código principal: [app/modules/logic.py](/source/modules/logic.py)

`kanren` es una biblioteca relacional estilo miniKanren para Python. El sistema representa conocimiento como relaciones y busca sustituciones que satisfacen consultas.

| Tema de clase | Dónde se muestra |
|---|---|
| Términos, átomos y constantes | constantes como `"Ana"`, `"Python"`; variables lógicas creadas con `var()` |
| Predicados | `student_course`, `teaches`, `prerequisite` |
| Hechos | llamadas a `facts()` que cargan inscripciones, docentes y prerrequisitos |
| Reglas/programas | `enrolled_in()` y `eligible_for()` |
| Extracción de respuestas | `run(0, variable, goal)` devuelve todas las soluciones |
| Unificación | `eq()` y metas de relaciones emparejan variables con valores |
| Resolución | `lall()` combina metas; el motor conecta hechos y regla |
| Control de ejecución | `run(0, ...)` solicita todas las respuestas; el motor explora alternativas |
| Estructura lista | ejemplo de respuestas de miembro de lista en el resultado visual |
| Indeterminismo | consulta de estudiantes/miembros devuelve varias soluciones posibles |

API: `GET /api/logic`.

> Nota: la unificación se explica con una sustitución ilustrativa y el ejemplo de lista es una visualización conceptual. Las consultas principales sí se ejecutan con `kanren`.

## Módulo 3 — Python multiparadigma, POO y ciencia de datos

Código principal: [app/modules/data_science.py](/source/modules/data_science.py)

| Tema de clase | Dónde se muestra |
|---|---|
| Lenguaje multiparadigma | funciones, clases y consultas relacionales en distintos módulos |
| Tipos, variables y operadores | anotaciones, números, cadenas, listas y operaciones NumPy |
| `print()` / entrada por teclado | UI captura texto por formulario; `print()` puede añadirse al ejecutar localmente para inspección; API devuelve datos al navegador |
| Secuencial, condicional y repetitivo | métodos de análisis, `status()` con `if/else`, iteración para formar registros |
| Cadenas | nombres, especialidad y etiquetas de estado |
| Arreglos | `numpy.array` con matriz de calificaciones |
| Listas, tuplas y diccionarios | lista de objetos, secuencias de notas, diccionarios de perfiles y JSON |
| Funciones y módulos | métodos de clases e importaciones `numpy`, `pandas`, `dataclasses` |
| Clases y objetos | `Learner`, `DataLearner`, `ClassroomAnalytics` |
| Herencia | `DataLearner(Learner)` extiende la clase base |
| NumPy | suma, promedio, máximo y mínimo sobre matriz numérica |
| pandas | `DataFrame`, `describe()`, `groupby()` y conteo de aprobados |

API: `GET /api/data`.

Demostración adicional de `input()` y `print()`: [app/console_demo.py](/source/console_demo.py). Ejecútala con `python -m app.console_demo` (desde la raíz) para capturar notas en consola.

## Endpoints

| Método | Ruta | Propósito |
|---|---|---|
| GET | `/` | interfaz HTML |
| GET | `/api/overview` | resumen de módulos |
| POST | `/api/functional` | ejecutar análisis funcional sobre texto |
| POST | `/api/translation` | simular fases de traducción |
| GET | `/api/languages` | comparación de lenguajes |
| GET | `/api/logic` | consultas relacionales kanren |
| GET | `/api/data` | análisis de aula NumPy/pandas |

## Alcance académico

El análisis léxico/sintáctico de código es una **simulación simplificada**, no un compilador real. La interfaz usa entrada por formulario en lugar de `input()` para funcionar como aplicación web. La salida de servidor/API cumple el papel de presentación de resultados; `print()` puede utilizarse para depuración en consola.
