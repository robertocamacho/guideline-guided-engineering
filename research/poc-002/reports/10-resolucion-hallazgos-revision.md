# 10 · Resolución de los hallazgos de revisión REV-01–REV-08 — PoC-002

Este documento registra cómo se resolvió cada hallazgo de la revisión externa la revisión técnica y con qué evidencia. No cambia resultados bloqueados, umbrales ni veredictos del protocolo: corrige afirmaciones de los informes, convierte cálculos en comprobaciones y documenta clasificaciones con la evidencia que ya existía.

## Matriz de resolución

| ID | Hallazgo | Disposición | Qué se hizo | Evidencia |
|---|---|---|---|---|
| REV-01 | Verificar explícitamente la ausencia de defectos críticos identificados por R01 en el veredicto mínimo | **Resuelto** | `verify.py` §4b lee la tabla de defectos y las entradas del veredicto mínimo de las 12 revisiones R01. Falla si alguna fila crítica no corresponde al defecto inyectado en S03-baseline y corregido, o si la revisión no declara "ninguno" en el producto entregado. También comprueba que los registros R02 no clasifiquen defectos como críticos. El veredicto mínimo se recalcula por celda con las cuatro condiciones de la rúbrica | Salida de `verify.py`: 12/12 sin críticos residuales. Filas críticas: sólo el defecto inyectado (8 revisiones lo clasifican crítico y 4 mayor: 2LT8, 4L5J, HPHE y LOMF; el informe 02 decía 9 y 3, y se corrige). DI53 marca e3 como "crítico si e3 fuera crítico"; el arnés lo marca `major`, así que no cuenta |
| REV-02 | Verificar que todas las pruebas críticas esperadas se ejecutaron y pasaron | **Resuelto** | `verify.py` §4a deriva del arnés las pruebas `critical` que aplican a cada etapa: 15 marcadas, de las que 5 son sólo de S02 y 1 sólo de S01. Comprueba en las 36 etapas que el conjunto ejecutado sea exactamente el esperado (10 en S01; 14 en S02 y S03), que las omitidas sean las previstas, que ninguna falle y que pasen los 7 controles de runtime | 12/12 celdas. Fuentes: `evidence/acceptance/*/*/*/s0?/acceptance-neutral.xml` y `../orchestrator/acceptance/test_acceptance.py` |
| REV-03 | Distinguir la reproducibilidad desde el repositorio de la que requiere evidencias locales | **Resuelto** | El verificador de distribución usa `[repo]` para reconstrucción e integridad y `[derived]` para comprobar la consistencia de los datos derivados distribuidos. Algunas mediciones siguen requiriendo los registros subyacentes del operador. | [Evidencia y verificación](evidence/README.md), [02 §1](02-informe-tecnico.md#1-fuentes-trazabilidad-e-integridad), salida de `verify.py` |
| REV-04 | Corregir la atribución de las 17 h 22 min de interrupciones | **Resuelto** | Los informes 01, 02 y 06 atribuían toda la espera a cuota y token. Se sustituye por el desglose del cierre: cuota 7:23:29, autenticación (validez del token por debajo del umbral de lanzamiento) 1:29:57 y otros motivos 8:29:07. Estos últimos son 6:59:35 sin reanudar tras el reinicio de cuota de Codex, 1:05:33 de suspensión del host y 0:23:59 de cambio de secuencia (D-006) y reinicio del driver. 1:26:55 se debieron a reglas relajadas después | [05-execution-closure §3.4](../methodology/execution-notes.md), [`data/economics/balance.json`](data/economics/balance.json) |
| REV-05 | Clasificar el fallo e3: incumplimiento funcional, exigencia insuficientemente especificada o limitación del arnés | **Resuelto sin modificar resultados** | Clasificación por celda con el JUnit, el texto de los requisitos, las causas de R01 y el código congelado. Ver la tabla siguiente | [02 §3](02-informe-tecnico.md#3-resultados-objetivos) |
| REV-06 | Ajustar las afirmaciones sobre efectividad individual de guidelines | **Resuelto** | El informe 05 distingue en columnas separadas cumplimiento (medido), asociación (descriptiva, dentro del bundle) y causalidad (no evaluable con este diseño). Se reformularon las frases de 05, 06 y 07 que sugerían efecto individual | [05 §2–§3](05-efectividad-guidelines.md), [06](06-lecciones-aprendidas.md), [07](07-recomendaciones.md) |
| REV-07 | Distinguir la autonomía y seniority estimadas por los evaluadores de la demostrada en tareas reales | **Resuelto** | La seniority y la autonomía de R01 (D4 d) y R02 son **estimaciones** de los evaluadores. La única tarea real hecha por una persona fue el diagnóstico ciego de la Fase A: el evaluador localizó el defecto en 12/12 y se midió el tiempo. No actuó como desarrollador junior de referencia, ninguna persona implementó correcciones ni evoluciones y la Fase B no se cronometró. H-10 queda "no respaldada" sólo como estimación; la autonomía junior demostrada es **no determinable** | [04 H-10](04-hipotesis-y-veredictos.md), [02 §5](02-informe-tecnico.md#5-r02-humana-fase-a--fase-b), [01 §1](01-informe-ejecutivo.md) |
| REV-08 | Convertir la sensibilidad de D6 y los contrastes principales en comprobaciones del verificador | **Resuelto** | `verify.py` §4d compara, por grupo, los intentos con herramienta rechazada y los puntos D6 revisados con el informe 04. §4e compara los cuatro contrastes V3–V2 (ΔR01, ΔD4, ΔR02, ratio y banda del protocolo) con `data/compare.json` y con los valores de 01/04. Además comprueba que ningún par alcanza la banda de adopción provisional. Antes eran sólo impresiones | Salida de `verify.py` |

## REV-05 · Clasificación del fallo e3

**Requisitos aplicables:**
- S01: "Use visible labels exactly as written (case-sensitive) so they are the accessible names".
- S02: "Field `Schedule room` (selection of a room)…; Fields `Exception date`, `Exception opening`… and a button `Save exception`".

**Tolerancia del arnés.** El arnés acepta un nombre accesible que empieza por la etiqueta y continúa tras un espacio, porque un control anidado en su `<label>` añade su valor. Esa tolerancia sólo consta en documentación del operador ([01-functional-case.md](../methodology/01-functional-case.md), "Label matching"); los generadores no la recibieron.

| Celda | ID R01 | Paso que falla (JUnit) | Causa (R01 y código congelado) | Clasificación |
|---|---|---|---|---|
| Sol R1 V3 | 829B | `select_option` sobre `Schedule room` | `<label>` con el texto y el `<select>` anidado sin separador: el nombre accesible queda "Schedule room" pegado al texto de la opción | **A. Incumplimiento del requisito de nombre accesible** |
| Sol R2 V3 | OHP5 | Igual | Igual (`<span>` + `<select>` dentro del `<label>`) | **A** |
| Sol R2 V2 | LOMF | Igual | Igual (componente `Field`) | **A** |
| Sonnet R2 V2 | DI53 | Igual | Igual (texto y `<select>` en líneas distintas; JSX elimina el espacio) | **A** |
| Sonnet R1 V2 | C96N | Igual | Igual, y además las opciones dicen "Atacama (atacama)" | **A + B** |
| Sonnet R1 V1 | NDF2 | Igual | Etiqueta correcta (`htmlFor`), pero las opciones dicen "Nombre (id)" y la prueba elige "Atacama" | **B. Exigencia insuficientemente especificada (texto de las opciones)** |
| Sol R1 V2 | 4L5J | `fill` sobre `Exception date` | El formulario de excepciones sólo existe tras `Show schedule` y desaparece al cambiar de sala | **C. Exigencia insuficientemente especificada (disponibilidad del formulario)** |
| Sol R2 V1 | 2LT8 | Igual | Igual (`setSchedule(null)` desmonta el formulario) | **C** |

**Lectura de la clasificación:**
- **A (5 celdas)** es un incumplimiento real y literal del requisito de accesibilidad. Su impacto es bajo para un usuario visual: un lector de pantalla anuncia la etiqueta pegada a la opción. La frontera entre pasar y fallar depende de un espacio, por la tolerancia del arnés.
- **B y C (3 celdas)** son huecos de especificación. El requisito no dice qué texto llevan las opciones ni si el formulario de excepciones debe estar siempre disponible, y el arnés asumió una respuesta concreta.
- **Limitación del arnés:** en ninguna celda el arnés funcionó mal respecto de su diseño documentado. Su recorrido y su tolerancia no estaban en los requisitos entregados.
- **Resultados sin cambios:** e3 sigue siendo un fallo `major` en 8/12 y el veredicto mínimo no cambia, porque e3 no es crítica.
- **Decisión de la revisión conjunta:** se acepta esta clasificación y se conservan los resultados.
- **Para el contraste principal:** las dos V3 de Sol fallan por la causa A (incumplimiento real); las V3 de Sonnet pasan. Entre las V2, 3/4 fallan por A y 1/4 por C.

## Correcciones de los informes asociadas

| Informe | Cambio |
|---|---|
| 01 | Veredicto mínimo con comprobación explícita (REV-01/02); esperas desglosadas (REV-04); seniority estimada frente a demostrada (REV-07); clasificación de e3 (REV-05); balance económico consolidado |
| 02 | Reproducibilidad (REV-03); e3 (REV-05); autonomía (REV-07); validez del arnés; §12 sustituida por el balance consolidado y el desglose de esperas |
| 04 | H-01/H-02 con la comprobación explícita; H-10 separada en estimada y demostrada; sensibilidades comprobadas por `verify.py` |
| 05 | Cumplimiento, asociación y causalidad separados; D-01 por lenguaje; duplicación en tres magnitudes; textos de UI con denominador n/4 por tratamiento y presencia separada de externalización; pruebas declaradas y ejecutadas; cobertura total frente a cobertura de cambios; mantenibilidad de pruebas; incumplimientos explícitos frente a totales |
| 06, 07 | Lecciones y recomendaciones reformuladas o retiradas cuando perdieron sustento (ver la nota final de cada documento) |
| 08 | Tipo de cada métrica (determinista, heurística, cualitativa); nuevas métricas exploratorias X41 (textos de UI) y X42 (pruebas declaradas y ejecutadas) |
