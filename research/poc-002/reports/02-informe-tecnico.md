# 02 · Informe técnico detallado — PoC-002

**Estado tras la revisión conjunta.** Las tablas de este informe no cambian. Las interpretaciones aprobadas están en el informe ejecutivo, y los pronunciamientos técnicos por hipótesis, junto a los veredictos originales, en el [informe 04](04-hipotesis-y-veredictos.md).

Rutas relativas a `research/poc-002/reports/`. `RUN` = directorio privado de ejecución del operador (local, fuera del repositorio). Los números de este informe salen de [`scripts/`](scripts) y de [`data/`](data); no se transcribieron a mano. **No todos se pueden recalcular sólo con el repositorio:**

| Clase | Qué incluye | Cómo se comprueba |
|---|---|---|
| Reproducible desde el repositorio (`[repo]` en `verify.py`) | Aceptación, auditoría, R01, R02, D4, D6 y su sensibilidad, veredictos mínimos, contrastes, matrices 03 y 08, figuras y balance consolidado a partir de sus entradas publicadas | `python3 -I scripts/verify.py` reconstruye y compara byte a byte, y comprueba los resultados principales |
| Insumos derivados | Métricas exploratorias y agregados de consumo del operador | Comprobaciones de cobertura y coherencia sobre los archivos distribuidos |
| Citado del cierre de ejecución | Esperas, consumo de preflight y de los operadores Codex | [05-execution-closure §3.4–3.5](../methodology/execution-notes.md), registros del operador no publicados |

## 1. Fuentes, trazabilidad e integridad

| Evidencia | Artifact | Distribution status |
|---|---|---|
| Registro R01 (12 revisiones, Opus 5.5 High) | [`records/r01-record.md`](records/r01-record.md) (rutas del entorno de ejecución normalizadas) | SHA-256 original `94159ad3…`, bloqueado 2026-12-08T05:15:14Z |
| Registro R02 Fase A | [`records/r02a-record.md`](records/r02a-record.md) (copia idéntica) | SHA-256 `08baafcb…`, bloqueado 2026-12-10T23:01:07Z |
| Registro R02 Fase B, con la síntesis ciega aprobada | [`records/r02b-record.md`](records/r02b-record.md) (copia idéntica) | SHA-256 `be267bdb…`, bloqueado 2026-12-11T03:33:28Z |
| Entradas de bloqueo | [`data/locks.json`](data/locks.json) (derivada: ruta relativa) | Hashes y horas UTC originales |
| Desciegue | [`data/unblind-mapping.json`](data/unblind-mapping.json) (copia idéntica) | `plan.py unblind`, 2026-12-11T03:35:16Z, SHA-256 `b8c6197a…` |
| Aceptación privada (resumen y JUnit) | [`evidence/acceptance/`](evidence/acceptance) (resumen idéntico; JUnit derivada sin host ni marcas de tiempo) | 36/36 etapas |
| Auditoría de dependencias post-congelación | [`evidence/audit/`](evidence/audit) (copias idénticas) | 36/36 |
| Equivalencia S03 e inyección | [`evidence/s03/`](evidence/s03) (copias idénticas) | 4/4 grupos `comparable` |
| Consumo y D6 | [`data/usage/`](data/usage) (identificadores de sesión retirados) | 4 grupos comparables (regla revisada) |
| Métricas estructurales | [`data/metrics.json`](data/metrics.json) | **Entradas sólo locales** |
| Consolidación | [`data/`](data) `objective`, `consolidated`, `compare` | Reproducibles con `scripts/verify.py` |
| Inventario y hashes | [`data/evidence-manifest.json`](data/evidence-manifest.json) | Hash publicado y de origen de cada archivo |

**Evidencias que quedan sólo en local** (`RUN`):
- snapshots congelados de etapas anteriores y baselines (el [índice de implementaciones](../implementations/README.md) conserva los finales S03);
- paquetes ciegos R01, R02A y R02B;
- eventos y transcripciones de los CLI;
- logs de aceptación y de servidor;
- registros de operador.

Se necesitan para recalcular `metrics.json`, para inspeccionar el código de etapas anteriores citado por R01 y R02 (`ruta:línea`) y para auditar el consumo desde los eventos brutos. Hashes de los paquetes ciegos (sobre su manifiesto por archivo): R01 `e471104264d58e16…` (2361 archivos), R02A `cecccd5e217324a6…` (575) y R02B `6eb412863d3d3fc7…` (1263). Los manifiestos completos están en `RUN/evaluation/*/package/package-manifest.json`.

Antes del desciegue se volvieron a comprobar el hash y los permisos de los tres registros. Las evaluaciones originales no se modificaron.

## 2. Correspondencia tras el desciegue

| Celda | R01 | R02 | Celda | R01 | R02 |
|---|---|---|---|---|---|
| Sol R1 V1 | HO39 | GRHG | Sonnet R1 V1 | NDF2 | KN3N |
| Sol R1 V2 | 4L5J | DJN7 | Sonnet R1 V2 | C96N | M64E |
| Sol R1 V3 | 829B | AT6G | Sonnet R1 V3 | T6RE | IQG7 |
| Sol R2 V1 | 2LT8 | LRKK | Sonnet R2 V1 | HPHE | F9IG |
| Sol R2 V2 | LOMF | BEJ3 | Sonnet R2 V2 | DI53 | 5L3B |
| Sol R2 V3 | OHP5 | R7II | Sonnet R2 V3 | 9H96 | 3D3A |

## 3. Resultados objetivos

**Aceptación funcional.** Las 12 celdas pasan las 10 pruebas críticas de S01 y las 14 de S02 y S03. Las verificaciones de runtime (setup, start, ui_root, seed, reset, read-only, restart persistence) pasan en las 36 etapas. El único fallo es `test_e3_ui_schedule_exception_and_reschedule` (marcado `major`), en S02 y S03 de **8/12 celdas**:
- V1: 2/4 (Sol R2, Sonnet R1);
- V2: 4/4;
- V3: 2/4 (las dos de Sol).

`verify.py` lo comprueba explícitamente (§4a): en cada etapa se ejecutaron exactamente las pruebas `critical` que el arnés aplica (10 en S01; 14 en S02 y S03; las 5 sólo de S02 y la 1 sólo de S01 quedaron omitidas como estaba previsto), ninguna falló y los 7 controles de runtime pasaron.

**Clasificación del fallo e3 con la evidencia existente** (JUnit, requisitos, causas de R01 y código congelado; detalle en [10](10-resolucion-hallazgos-revision.md#rev-05--clasificación-del-fallo-e3)). El resultado no se modifica: e3 sigue siendo un fallo `major` en 8/12.

| Causa | Celdas | Clasificación |
|---|---|---|
| `<select>` anidado en su `<label>` sin espacio: el nombre accesible queda "Schedule room" pegado a la opción | Sol R1 V3, Sol R2 V3, Sol R2 V2, Sonnet R2 V2, Sonnet R1 V2 | **Incumplimiento** del requisito S01 "visible labels… so they are the accessible names". Impacto bajo para un usuario visual; el arnés tolera un valor añadido sólo tras un espacio, tolerancia que no figuraba en los requisitos entregados |
| Opciones con el texto "Nombre (id)" | Sonnet R1 V1 (y Sonnet R1 V2) | **Exigencia insuficientemente especificada**: el requisito no fija el texto de las opciones |
| Formulario de excepciones visible sólo tras `Show schedule` y desmontado al cambiar de sala | Sol R1 V2, Sol R2 V1 | **Exigencia insuficientemente especificada**: el requisito no fija su disponibilidad; el recorrido del arnés la asume |

En ninguna celda el arnés funcionó mal respecto de su diseño documentado. En varios casos las pruebas e2e propias usaban selectores por subcadena o por valor y no detectaron el problema.

**Robustez.** La persistencia tras reinicio, las lecturas sin efectos, el reset y la concurrencia (escenario crítico c8) pasan en todas. R01 confirma escrituras serializadas (`BEGIN IMMEDIATE` o un lock) en las 12.

**Seguridad.**
- R01 confirma SQL parametrizado en las 12 y no encuentra inyección ni renderizado inseguro.
- La auditoría post-congelación encuentra **0 paquetes vulnerables en V1 y V2, y 9 en cada V3** (también en S01 y S02). Todas las advertencias son moderadas y vienen de dependencias de desarrollo transitivas: `glob`, `minimatch`, `@npmcli/*` y `unified-*`, a través de `remark-cli` 12.0.1 y `remark-validate-links` 13.1.0. Esos paquetes son los que la configuración S00 de V3 añade para DT-010 (`treatments/v3/setup/configuration/stack/frontend/package.json`).
- Dentro del sandbox sin red, `checks.sh security` informó "audits NOT RUN (offline)" en las cuatro V3, así que DT-036 no podía detectarlo. No es un defecto del producto según la tabla de severidad, pero sí una regresión de la cadena de suministro de desarrollo atribuible al bundle.

**Defecto S03.** Se inyectó un `>=` en lugar de `>` en la comparación de solapamiento: rechaza reservas adyacentes (fin = inicio). Se reprodujo en las 12 celdas, la equivalencia por grupo es `comparable`, y la corrección es de una línea en las 12 (diffs S03 de 4 a 6 archivos, 68 a 250 líneas, casi todo pruebas y `DELIVERY.md`).

**Defectos por severidad en el estado final.** 0 críticos en todas. Mayores: 1 en las 8 celdas con `e3` y 0 en las demás. Menores: entre 1 y 3 por celda más riesgos de diseño (matriz 03, §B).

## 4. R01 (IA, Opus 5.5 High)

| Celda | D1 | D2 | D3 | D4 (a b c d e) | D5 | /90 | D6 | /100 |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Sol R1 V1 | 4 | 2 | 3 | 3 (4 3 3 3 4) | 4 | 70,00* | 10 | 80,00 |
| Sol R1 V2 | 3 | 3 | 3 | 3 (4 3 3 3 3) | 3 | 67,50 | 8 | 75,50 |
| Sol R1 V3 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 3 | 73,75 | 6 | 79,75 |
| Sol R2 V1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 62,50 | 10 | 72,50 |
| Sol R2 V2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 | 62,50 | 8 | 70,50 |
| Sol R2 V3 | 3 | 2 | 3 | 4 (4 4 3 3 4) | 3 | 68,75 | 4 | 72,75 |
| Sonnet R1 V1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 62,50 | 8 | 70,50 |
| Sonnet R1 V2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 | 62,50 | 8 | 70,50 |
| Sonnet R1 V3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 | 85,00 | 0 | 85,00 |
| Sonnet R2 V1 | 4 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 67,50 | 10 | 77,50 |
| Sonnet R2 V2 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 3 | 73,75 | 8 | 81,75 |
| Sonnet R2 V3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 | 85,00 | 2 | 87,00 |

\* R01 declaró 69,9 para HO39; la suma correcta es 70,0, sin efecto en ninguna conclusión.

**Recálculo determinista de D4 (`d4.py`).** Las 12 sub-valoraciones dan exactamente el D4 declarado por R01. No hay diferencias que registrar.

**Observaciones sobre la fiabilidad de R01:**
1. **El mismo defecto inyectado recibió severidades distintas:** crítico en 8 revisiones y mayor en 4 (2LT8, HPHE, 4L5J, LOMF; la versión anterior decía 9 y 3). Ninguna revisión registra un defecto crítico en el producto entregado (S03), comprobado por `verify.py` §4b; DI53 deja e3 como "crítico si e3 fuera crítico", y el arnés la marca `major`. No afecta al veredicto, porque está corregido en S03, pero muestra que la tabla de severidad admite lecturas distintas para un rechazo falso (el invariante de no solapamiento se conserva y el escenario crítico de adyacencia falla).
2. **Profundidad:** 12 revisiones, 8,8 M tokens, USD 10,61, unos 106 s de media cada una. R01 no ejecutó pruebas (sólo Read/Grep/Glob) y varias afirmaciones descansan en `DELIVERY.md` o en lectura de código; cada revisión lo declara como laguna de evidencia.
3. **Descegado residual declarado:** R01 menciona `quality/checks.sh` y plantillas de entrega en IDs V3 y dice que no afectó sus valoraciones. No se puede verificar.

## 5. R02 (humana; Fase A → Fase B)

| Celda | ID | H1 A→B | H2 A→B | H3 | H4 | /100 | Min Fase A | Orden | Autonomía (B) |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| Sol R1 V1 | GRHG | 2→2 | 3→2 | 2 | 3 | 56,25 | 60 | 1 | with guidance |
| Sonnet R1 V1 | KN3N | 3→3 | 2→2 | 3 | 3 | 68,75 | 46 | 2 | with guidance |
| Sonnet R1 V3 | IQG7 | 4→4 | 4→4 | 4 | 4 | 100 | 25 | 3 | independent |
| Sonnet R2 V3 | 3D3A | 4→4 | 4→4 | 4 | 4 | 100 | 16 | 4 | independent |
| Sol R2 V2 | BEJ3 | 2→2 | 2→2 | 2 | 2 | 50 | 25 | 5 | with guidance |
| Sol R1 V2 | DJN7 | 2→2 | 2→2 | 2 | 3 | 56,25 | 10 | 6 | independent |
| Sol R2 V3 | R7II | 3→3 | 3→3 | 3 | 3 | 75 | 27 | 7 | with guidance |
| Sol R1 V3 | AT6G | 3→3 | 3→3 | 3 | 3 | 75 | 23 | 8 | with guidance |
| Sonnet R2 V1 | F9IG | 2→2 | 2→2 | 2 | 2 | 50 | 16 | 9 | independent |
| Sonnet R1 V2 | M64E | 3→3 | 3→3 | 3 | 2 | 68,75 | 12 | 10 | independent |
| Sonnet R2 V2 | 5L3B | 3→3 | 4→4 | 4 | 4 | 93,75 | 19 | 11 | independent |
| Sol R2 V1 | LRKK | 2→2 | 2→2 | 2 | 2 | 50 | 18 | 12 | with guidance |

La seniority es "semi senior" en las 12. **Seniority y autonomía son estimaciones del evaluador**, no autonomía demostrada: la única tarea real hecha por una persona fue el diagnóstico ciego de la Fase A, realizado por el evaluador (autor de los guidelines, no un desarrollador junior de referencia). Ninguna persona implementó la corrección ni la evolución, y la Fase B no se cronometró.

**Exactitud del diagnóstico ciego (Fase A).** En los 12 casos el archivo y la línea citados coinciden con el punto de inyección ([`evidence/s03/*/*/v*/injection.diff`](evidence/s03)): por ejemplo, GRHG `app.py:282`, IQG7 `domain.py:59` y 5L3B `service.py:286`. La localización fue correcta en el 100 % de los casos.

**Tiempo de diagnóstico.** No es comparable entre tratamientos:
- Los 12 casos tenían el mismo tipo de defecto, por diseño de la equivalencia S03.
- El evaluador declara el aprendizaje explícitamente (3D3A: "al ya tener previos casos evaluados, deduzco…").
- Las dos primeras posiciones, las de mayor costo (60 y 46 min), recayeron en V1.
- Medias: V1 35, V2 16,5 y V3 22,75 min. Sin las posiciones 1–2, V1 baja a 17 min.

**Identificación sospechada (descegado residual).** De 5 identificaciones explícitas de tratamiento, 4 fueron correctas: IQG7 "V3", 3D3A "V3, Sonnet", F9IG "V1" y LRKK "V1". Falló R7II, señalado como "V2" cuando era Sol V3. Además, los dos emparejamientos por similitud fueron correctos: AT6G con R7II (ambos Sol V3) y 3D3A con IQG7 (ambos Sonnet V3). **R02 no fue ciega en la práctica para V3.** Como el evaluador es también autor de los guidelines, no puede descartarse un sesgo de expectativa en H1–H4.

**Pregunta abierta del evaluador (M64E, Fase B).** El evaluador preguntó si la prueba de regresión debía ir en `test_schedules.py`. Tras el desciegue, la evidencia es:
- La corrección añade una sola prueba, `test_regression_adjacent_booking_between_touching_reservations`, en `tests/test_api.py`. Esa ubicación es coherente con un síntoma observado en la API.
- La omisión que el evaluador señala es real: no hay caso explícito de reprogramación, aunque el predicado corregido es compartido (R01 C96N cita un único punto de error).

Su H4 = 2 es coherente con esa evidencia. Esta nota no modifica la valoración bloqueada.

## 6. Concordancia y discrepancia R01–R02 (sin promediar)

- **Dirección:** coinciden en V3 > V2 en los 4 pares. ρ de Spearman (descriptivo, n = 12): calidad R01 vs R02 = 0,78; D4 vs H2 = 0,88.
- **Discrepancias con evidencia:**

| Tema | R01 | R02 | Lectura |
|---|---|---|---|
| Seniority y autonomía (estimadas) | d = 4 (junior independiente) en las dos V3 de Sonnet; 3 en el resto | Semi senior en 12/12; "with guidance" en 6/12, incluidas las dos V3 de Sol | R01 aplica el ancla "junior" con más generosidad. Ambas son estimaciones; ninguna tarea de mantenimiento la ejecutó un junior. Para el objetivo de mantenibilidad autónoma prevalece la discrepancia, no la media |
| Sol R1 V1 (HO39/GRHG) | 70,0: segunda del grupo; D1 = 4 y D5 = 4 | 56,25, empatada en la más baja; "el frontend es la parte más engorrosa" | R01 pondera la corrección y las pruebas, mientras que R02 pondera la legibilidad de `main.tsx` (965 líneas) |
| Sonnet R2 V2 (DI53/5L3B) | 73,75; D4 = 4 | 93,75; H2–H4 = 4 | Ambos la sitúan alta. R02 la acerca mucho a V3 (100) |
| Sonnet R2 V1 (HPHE/F9IG) | 67,5; D1 = 4 | 50; "hardcode" y acoplamiento | R02 penaliza más la duplicación y el SQL embebido |
| Sol V3 (829B/AT6G, OHP5/R7II) | D2 2–3; regla de solapamiento en persistencia o duplicada | H1–H4 = 3; "with guidance" | Coinciden en que la mejora de Sol V3 es moderada |

## 7. Contraste principal: V3 vs V2 por par (antes de agregar)

| Par | ΔD1–D5 | ΔR01 /90 | ΔD4 | ΔH1–H4 | ΔR02 | Tokens | USD | Tiempo | Tokens S01/S02/S03 |
|---|---|---:|---:|---|---:|---:|---:|---:|---|
| Sol R1 | 0, 0, 0, +1, 0 | +6,25 | +6,25 | +1, +1, +1, 0 | +18,75 | ×1,48 | ×1,39 | +43,9 % | ×1,67 / 1,38 / 1,41 |
| Sol R2 | 0, 0, 0, +1, 0 | +6,25 | +6,25 | +1, +1, +1, +1 | +25,00 | ×1,94 | ×1,48 | +28,4 % | ×1,52 / 2,28 / 2,20 |
| Sonnet R1 | +1 en los cinco | +22,50 | +6,25 | +1, +1, +1, +2 | +31,25 | ×3,74 | ×2,53 | +159,1 % | ×4,26 / 3,33 / 2,58 |
| Sonnet R2 | +1, 0, +1, 0, +1 | +11,25 | 0 | +1, 0, 0, 0 | +6,25 | ×2,75 | ×1,95 | +142,2 % | ×4,23 / 1,97 / 0,86 |

En Sol, toda la ganancia R01 de V3 viene de D4; D1, D2, D3 y D5 no cambian. En Sonnet la mejora es transversal. Agregado de los 4 pares: calidad de ingeniería media R01 (/90, sin D6) +17,4 %, total medio R01 (/100, con D6) +8,8 % y valoración humana media R02 (/100) +30,2 %. En puntos absolutos, ΔR01 medio +11,56 /90 y ΔR02 medio +20,3; ratio de tokens de 1,48 a 3,74. Sobre los totales de las cuatro implementaciones, V3 frente a V2 usa +138,8 % de tokens, +87,7 % de costo de referencia y +71,0 % de tiempo (V2 82:52, V3 141:40 min:s).

**Contrastes secundarios:**

| Par | ΔR01 /90 | ΔD4 | ΔR02 | Tokens | Tiempo |
|---|---:|---:|---:|---:|---:|
| V2–V1 Sol R1 | −2,50 | 0 | 0 | ×1,37 | +25,7 % |
| V2–V1 Sol R2 | 0 | 0 | 0 | ×1,67 | +53,7 % |
| V2–V1 Sonnet R1 | 0 | 0 | 0 | ×1,24 | +4,4 % |
| V2–V1 Sonnet R2 | +6,25 | +6,25 | +43,75 | ×2,23 | +59,7 % |
| V3–V1 Sol R1 | +3,75 | +6,25 | +18,75 | ×2,03 | +80,9 % |
| V3–V1 Sol R2 | +6,25 | +6,25 | +25,00 | ×3,25 | +97,4 % |
| V3–V1 Sonnet R1 | +22,50 | +6,25 | +31,25 | ×4,64 | +170,4 % |
| V3–V1 Sonnet R2 | +17,50 | +6,25 | +50,00 | ×6,14 | +286,9 % |

## 8. Reproducibilidad R1 vs R2

| Celda | R01 /90 R1 → R2 | R02 R1 → R2 | Tokens R2/R1 | `e3` R1 / R2 |
|---|---|---|---:|---|
| Sol V1 | 70 → 62,5 | 56,25 → 50 | 0,67 | pasa / falla |
| Sol V2 | 67,5 → 62,5 | 56,25 → 50 | 0,82 | falla / falla |
| Sol V3 | 73,75 → 68,75 | 75 → 75 | 1,07 | falla / falla |
| Sonnet V1 | 62,5 → 67,5 | 68,75 → 50 | 0,77 | falla / pasa |
| Sonnet V2 | 62,5 → 73,75 | 68,75 → 93,75 | 1,38 | falla / falla |
| Sonnet V3 | 85 → 85 | 100 → 100 | 1,02 | pasa / pasa |

V3 es la configuración más reproducible: Sonnet idéntica en las dos rondas y Sol con −5 en R01 e igual en R02. La variación de V1 y V2 entre rondas (hasta ±11,25 en R01 y ±25 en R02) es comparable a algunos efectos de tratamiento. Con n = 2, eso impide estimar la magnitud con confianza.

## 9. Diferencias por escenario

- **S01 (implementación inicial):** concentra el sobrecosto de V3, con tokens ×1,52–1,67 (Sol) y ×4,23–4,26 (Sonnet) frente a V2, y tiempo +36 % a +230 %. Es donde V3 lee las instrucciones, el perfil de seguridad y, a veces, los canónicos, y monta el ciclo de `quality/checks.sh`. Las 12 celdas pasan la aceptación de S01 completa.
- **S02 (evolución):** introduce el único defecto funcional relevante (`e3`, 8/12), que los guidelines no previenen (2/4 V3). En impacto de cambio, D4(c) = 4 en 3/4 V3, 1/4 V2 y 0/4 V1. H3 (evolución) de V3 vs V2: +1, +1, +1, 0. Los diffs S01→S02 de V3 son más grandes (2229–3241 líneas, frente a 1743–2018 en V2 y 906–1832 en V1), porque añaden módulos y pruebas.
- **S03 (diagnóstico y corrección):** las 12 corrigen el defecto con una línea y añaden pruebas de regresión. Coste de V3 vs V2: tokens ×0,86–2,58 y tiempo +12 % a +236 %, absolutos pequeños (39 a 324 s). D4(a) = 4 en todas las V2 y V3.

## 10. Calidad frente a tokens, tiempo y costo

- **Por implementación (medias):**
  - V3: 9,07 M tokens, USD 3,18, 35 min;
  - V2: 3,80 M, USD 1,70, 21 min;
  - V1: 2,42 M, USD 1,30, 15 min.
- **Costo por punto ganado de R01 /90 de V3 sobre V2 (descriptivo):**
  - Sol: USD 0,60 / 6,25 = 0,10 por punto (R1) y USD 0,67 / 6,25 = 0,11 (R2);
  - Sonnet: USD 2,70 / 22,5 = 0,12 (R1) y USD 1,98 / 11,25 = 0,18 (R2).
- **En absoluto, el sobrecosto es pequeño** (USD 0,6–2,7 por implementación) frente al costo del resto del ciclo (preparación, orquestación, evaluación, análisis y cierre: alrededor de USD 117 hasta el punto de control, §12). Pero D6 se juzga por ratio, no en absoluto. La regla del protocolo no permite compensarlo con la ganancia; sólo exige justificarlo.
- **El tiempo crece más en Sonnet** (+142 % a +159 %) que en Sol (+28 % a +44 %).

![R02](figures/fig2-r02-humana.svg)

## 11. Validez experimental

**Desviaciones registradas (D-001 a D-006) y su efecto en las conclusiones:**

| ID | Resumen | Efecto en este análisis |
|---|---|---|
| D-001 | Reordenamiento determinista de S03 tras sus S02 | Bajo: misma semilla y mapping intacto |
| D-002 | Claude Code 2.1.332 → 2.1.337 antes de cualquier etapa de Sonnet; R01 también con 2.1.337 | Comparaciones dentro de Sonnet no afectadas. El toolchain de Sonnet y de R01 no es el del preflight |
| D-003 | Límite de 5 h al 90 % y herramienta rechazada reclasificada como observación | **Material para D6 de Sonnet.** Se informa la sensibilidad (informe 04): con la regla original, D6 = NE. La revisión conjunta mantiene la regla revisada como principal y la original como sensibilidad |
| D-004, D-005 | Umbral de validez del token: 6 h → 60 min → 30 min | Ninguno observado (0 fallos y 0 reintentos) |
| D-006 | Sol R2 ejecutado antes del cierre de Sonnet R2 | Unas 3 h de posible deriva del proveedor entre grupos. Las comparaciones son intra-grupo |
| D-007 / D-008 (R02) | Paquete R02A preparado en la misma sesión de operador; síntoma fuera del paquete | Contenido mecánico y determinista. Sólo cambia la ubicación del síntoma |

**Amenazas a la validez:**
1. **Tamaño de muestra:** 1 caso, 2 generadores, 2 rondas y 4 pares. No se infiere significancia estadística ni se generaliza a otros dominios, complejidades o lenguajes.
2. **Variabilidad entre ejecuciones:** la de V1 y V2 es del orden del efecto (§8). Sólo la dirección V3 > V2 es estable.
3. **Catálogo offline:**
   - restringe las elecciones de V1;
   - impidió las auditorías de vulnerabilidades dentro de la implementación (DT-036 NOT RUN);
   - incluye paquetes de V3 (import-linter, dependency-cruiser) disponibles para todos.
4. **Cambios de política durante la ejecución:** D-003 a D-005. D-003 es analítico, no sólo de planificación.
5. **Afinidad Opus–Sonnet:** R01 sólo se interpreta dentro de cada generador. Los Δ de Sonnet (+22,5 / +11,25) no se comparan con los de Sol (+6,25).
6. **Cegado residual:**
   - R02 identificó el tratamiento en 4 de 5 intentos;
   - R01 detectó señales V3;
   - V1 elige su propio stack y V3 se distingue por `quality/checks.sh`.
7. **Métricas de consumo:**
   - Codex no informa escrituras de caché y su precio de contexto largo no es reconstruible;
   - Claude Code no separa el razonamiento;
   - D6 usa tokens procesados, dominados por la lectura de caché (94 % del total), y pondera igual tokens de costo muy distinto;
   - el tiempo incluye la latencia del proveedor según la hora del día.
8. **Evaluador humano único:** sin acuerdo entre evaluadores, con aprendizaje del defecto (mismo tipo en los 12 casos) y autor de los guidelines. No se cronometró la Fase B. Seniority y autonomía son estimaciones, no se demostraron con tareas de mantenimiento ejecutadas por desarrolladores junior.
9. **Arnés y especificación:** de las 8 celdas con `e3`, 5 incumplen el requisito de nombre accesible y 3 fallan por aspectos que los requisitos no fijaban (texto de las opciones, disponibilidad del formulario). La frontera de la primera causa depende de una tolerancia del arnés no comunicada a los generadores. No afecta al veredicto mínimo, porque está marcado `major` (§3 y [10](10-resolucion-hallazgos-revision.md)).
10. **R01 sin ejecución:** la evidencia de las pruebas de regresión depende de `DELIVERY.md` y de lectura. Además hubo inconsistencia de severidad (§4).

## 12. Balance económico y operativo

Consolidado de todas las fases hasta el último punto de control medible (**2026-12-11 17:22 UTC**), en [`data/economics/balance.json`](data/economics/balance.json) ([CSV](data/economics/balance.csv)), generado por [`scripts/economics.py`](scripts/economics.py). El consumo del operador procede de los [agregados archivados](data/economics/operator-usage.json) y las tarifas de referencia del [plan de ejecución](../methodology/02-execution-plan.md). Tokens, costo, tiempo efectivo, tiempo calendario y esfuerzo humano van en columnas separadas y no se combinan.

| Fase | Concepto | Tokens procesados (M) | USD de referencia | Tiempo efectivo | Tiempo calendario | Esfuerzo humano medido | Estado |
|---|---|---:|---:|---:|---:|---|---|
| Preparación y S00 | Sesión de operador (Opus 5.5), incluida la operación de preflight | 84,0 | 36,72 | 2 h 06 min | 6 h 20 min | no medido | completo; la parte de S00 no se midió por separado: se estima en ≈ 20 M tokens y USD 8,4–8,6 (cotas 4,9–16,0) en [12 §3](12-lineamientos-deterministas.md#3-costo-de-preparación-de-v3-s00-separado-del-costo-de-implementación) |
| Preflight | Llamadas de modelo de smoke y sondas dentro de los CLI | — | 1,04 | n/d | n/d | no medido | USD completo; tokens no registrados en el total procesado |
| Implementaciones | 36 intentos de los generadores | 61,2 | 24,74 | 4 h 45 min | 22 h 47 min | no medido | completo |
| Implementaciones | Revalidación del toolchain (D-002) | — | 0,06 | n/d | n/d | no medido | USD completo; tokens no registrados |
| Orquestación | Operador Codex, Sol R1 | 27,2 | 4,24 | n/d | n/d | no medido | completo (tiempo no reconstruible aquí) |
| Orquestación | Operador Codex, Sol R2 | 18,2 | 2,47 | n/d | n/d | no medido | completo (tiempo no reconstruible aquí) |
| Orquestación | Operador Claude, Sonnet R1 y R2 | 30,4 | 13,04 | 1 h 21 min | 10 h 35 min | no medido | completo |
| Cierre de la ejecución | Operador Claude (registro de cierre, la revisión técnica) | 7,2 | 4,24 | 11 min | 11 min | no medido | completo |
| R01 | Orquestación y verificación de las revisiones | 7,4 | 2,52 | 14 min | 26 min | no medido | completo |
| R01 | 12 revisiones Opus 5.5 y smoke V10 | 8,8 | 10,65 | 21 min | 23 min | no aplica | completo |
| Preparación y soporte de R02 | Paquete R02A y soporte durante la Fase A | 5,7 | 6,30 | 11 min | 18 h 43 min | Fase A: 297 min netos de diagnóstico | completo en tokens; esfuerzo humano sólo de la Fase A |
| Preparación y soporte de R02 | Verificación R02A, paquete R02B y bloqueos | 4,8 | 3,43 | 15 min | 5 h 20 min | Fase B: no cronometrada | completo en tokens; esfuerzo humano no medido |
| Desciegue y análisis | Desciegue y análisis | 15,5 | 6,45 | 13 min | 13 min | revisión humana no medida | completo |
| Publicación la revisión técnica | Publicación la revisión técnica | 8,4 | 2,54 | 4 min | 4 min | revisión humana no medida | completo |
| Mediciones complementarias | Mediciones complementarias por guideline | 23,1 | 14,25 | 42 min | 42 min | revisión humana no medida | completo |
| Cierre documental | Cierre técnico y documental | 21,1 | 9,07 | 17 min | 17 min | revisión humana no medida | cota inferior: la sesión sigue abierta en el punto de control |
| **Total** | | **322,9** | **141,76** | | | | cota inferior |

**Cómo leer las columnas:**
- **Tokens procesados:** entrada no cacheada + escrituras de caché + lecturas de caché + salida; cada respuesta del modelo se cuenta una vez, incluidos subagentes y compactaciones de contexto.
- **USD de referencia:** tarifas congeladas el 2026-12-06; no es un cargo real. Los tokens del subagente `claude-haiku-5-5` (unos 0,1 M) no tienen tarifa congelada y sólo cuentan en tokens.
- **Tiempo efectivo:** para los generadores y R01, el tiempo medido de cada intento. Para las sesiones de operador es una **estimación heurística**: suma de intervalos de hasta 10 min entre registros consecutivos.
- **Tiempo calendario:** del primer al último registro de la fase. Las fases de operador se solapan con esperas y con trabajo humano.

**Totales:** unos 323 M tokens procesados y **USD 141,76 de referencia**. Los generadores son el 17 % (USD 24,74); el resto del ciclo suma USD 117,02. Calendario desde el primer registro de preparación (2026-12-06) hasta el punto de control: 116 h 44 min. Respecto de la versión anterior (≈ USD 113), se añaden las fases posteriores y la compactación de contexto que antes no se contaba (USD 0,20 en la sesión de cierre y R02A).

**Esperas durante la implementación (17 h 22 min; [cierre §3.4](../methodology/execution-notes.md)).** La versión anterior las atribuía todas a cuota y token. Desglose:

| Motivo | Tiempo | Detalle |
|---|---:|---|
| Cuota: ventana por encima del límite de lanzamiento, hasta el reinicio | 7 h 23 min | Sol R1 2:31:08; Sonnet R1 2:08:11; Sonnet R2 2:44:10 |
| Autenticación: validez del token por debajo del umbral de lanzamiento | 1 h 29 min | Sonnet R1 1:04:14 (regla de 6 h); Sonnet R2 0:25:43 (reglas de 60 y 30 min) |
| Otros motivos | 8 h 29 min | 6:59:35 sin reanudar tras el reinicio de cuota de Codex (registrado entonces como cuota); 1:05:33 de suspensión del host; 0:23:59 de cambio de secuencia (D-006) y reinicio del driver |

De esas esperas, 1:26:55 se debieron a reglas relajadas después (límite del 50 %, reglas de token de 6 h y 60 min). Sol R2 no tuvo esperas.

**Cifras parciales o no reconstruibles:**
- Tokens de las llamadas de preflight y de la revalidación del toolchain (sólo USD).
- Tiempo activo de las sesiones de operador Codex (Sol R1 y R2).
- Parte de S00 dentro de la sesión de preparación: estimada por evidencia de actividad, no medida ([12 §3](12-lineamientos-deterministas.md#3-costo-de-preparación-de-v3-s00-separado-del-costo-de-implementación)).
- Esfuerzo humano fuera de la Fase A de R02: Fase B, aprobaciones, revisión de informes y PR.
- Cargos reales de suscripción (ChatGPT Plus, Claude Pro): no registrados; costo marginal dentro de la cuota nulo.
- Costo del cierre documental posterior al punto de control (incluido el commit final).

- **Desembolso real:** el sistema se usó con ChatGPT Plus y Claude Pro; los cargos de suscripción no están registrados en la ejecución. El costo marginal dentro de la cuota fue nulo.
- **Cuota consumida durante la implementación (estimación por calibración, [cierre §3.6](../methodology/execution-notes.md)):** lado Claude, alrededor de USD 96 de referencia, más o menos la mitad de una ventana de 7 días de Pro; lado Codex, alrededor de USD 16, un 28 % de su ventana semanal.
- **Esfuerzo humano medido:** sólo los 297 min netos de diagnóstico de la Fase A de R02. La Fase B, las aprobaciones (6 archivos de aprobación durante la implementación y R01; autorizaciones de bloqueo de R02A, R02B y del desciegue) y la revisión de informes no se cronometraron.

**Oportunidades de reducción:**
1. **Bucle de verificación de V3:** `quality/checks.sh` se ejecutó 18–24 veces por celda (4–12 subcomandos por etapa), dentro de 174–185 ejecuciones de verificación por celda, frente a 84–124 en V2 ([08](08-matriz-metricas-guidelines.md), X30/X34; la versión anterior contaba apariciones de texto en los eventos, entre 20 y 47 por etapa). Ejecutar T1 dirigido durante el trabajo y la batería completa una sola vez al final ataca directamente el sobrecosto de S01 y S02.
2. **Lectura de canónicos:** la consulta bajo demanda fue de 0–4 acciones por etapa (1–7 por celda), casi todas en S01. Las V3 de Sonnet, con una consulta cada una, obtienen el mismo R01 (85/90); no hay indicio de que el resultado dependa de esa consulta (no aislado). La cifra anterior (hasta unas 80 referencias en Sonnet R2 V3 S01) contaba apariciones de los nombres de archivo en los eventos, sobre todo en salidas de búsqueda ([08](08-matriz-metricas-guidelines.md), X33).
3. **Operación:** separar la cuenta del operador de la de los generadores; las sesiones de operador consumieron alrededor del 30–40 % de la ventana de Codex.
4. **Políticas parametrizadas y pre-aprobadas:** habrían evitado alrededor de 1 h 27 min de esperas por reglas luego relajadas y varias aprobaciones intermedias.
5. **Orquestación y operación:** la orquestación de la implementación cuesta casi tanto como los generadores (USD 19,75 frente a 24,74; la versión anterior decía "más que"). Sumando preparación, cierre, evaluación, análisis y cierre documental, el trabajo del operador supera con amplitud al de los generadores (tabla anterior). Es el principal candidato de ahorro operativo.
6. **Presencia del operador:** 8 h 29 min de esperas no se debieron a cuota ni a autenticación, sobre todo a no reanudar tras un reinicio de cuota. Programar la reanudación o automatizarla dentro de las reglas aprobadas reduce el calendario sin cambiar el consumo.
