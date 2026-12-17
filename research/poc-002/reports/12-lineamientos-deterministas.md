# 12 · Lineamientos deterministas: aplicabilidad, operacionalización, efectividad y consumo

**Qué responde.** Cuatro preguntas sobre [`deterministic-tooling-guidelines.md`](../experimental-setup/guidelines-v0.3/deterministic-tooling-guidelines.md) (DT-001–DT-042) que los informes anteriores dejaban repartidas o abiertas:
1. qué DT eran aplicables al caso y cómo se operacionalizaron en S00 (§1);
2. qué se concluye de cada DT después de la ejecución, separando el texto de la regla de la configuración elegida en S00 (§2);
3. cuánto costó preparar V3 (S00), separado del costo de aplicar los guidelines durante la implementación (§3);
4. en qué se consume, durante la implementación, el sobrecosto de V3 frente a V2 (§4).

El §5 indica qué cambia en las cifras ya publicadas.

**Qué no es.**
- No modifica los DT de v0.3, el registro S00 ni la matriz de cobertura, que están congelados.
- No cambia D6, H-04 ni ningún veredicto.
- Las cifras de §3 y §4 son **estimaciones con método declarado**, no mediciones.

**Estado tras la revisión conjunta.** La revisión conjunta aprobó este análisis. Se actualizaron sólo las referencias al cierre: la reconciliación 31/33 de los DT, la revisión de DT-011, DT-013 y DT-016 y la corrección 8 de v1.0. Las cifras de consumo no cambian. Cambia una sola clase: DT-013 pasa de P a P-C, aprobada por el investigador el 2026-12-15.

Fuentes:
- la [matriz de cobertura S00 §B](../experimental-setup/treatments/v3/setup/guideline-coverage.md#b-deterministic-tooling-dt-001dt-042) y el [registro S00](../experimental-setup/treatments/v3/setup/s00-record.md);
- la clasificación del [informe 11 §4](11-clasificacion-promocion-guidelines.md#4-dt-001dt-042);
- las métricas por DT del [informe 08](08-matriz-metricas-guidelines.md);
- [`data/economics/s00-attribution.json`](data/economics/s00-attribution.json);
- [`data/economics/runtime-layers.json`](data/economics/runtime-layers.json).

## 1. Aplicabilidad y operacionalización en S00

El protocolo pedía operacionalizar en S00 cada DT aplicable con herramientas existentes, validar su comportamiento con un caso que dispara y otro que no, y congelar el resultado antes de implementar ([00, S00](../methodology/00-experimental-protocol.md)). La matriz de cobertura registra una decisión por cada DT.

| Estado en S00 | DT | N |
|---|---|---:|
| Implementado | DT-001, 002, 004, 005, 008–015, 017–027, 029–032, 035, 037–040 | 31 |
| Parcial | DT-003 y DT-033 (sin métrica de duplicación), DT-016, DT-028 y DT-034 (interpretativos), DT-036 (sin red en la implementación) | 6 |
| No aplicable | DT-006 (sin deuda estructural confirmada), DT-007 (sin umbral prescrito), DT-024 (sin fakes de fronteras), DT-041 (sin pagos), DT-042 (sin capacidad LLM) | 5 |

**Cómo se aplicó cada uno.** Los 37 DT aplicables se reparten en seis mecanismos:

| Mecanismo | DT | N | Herramienta y efecto |
|---|---|---:|---|
| Señal no bloqueante | DT-001, 002, 003, 004, 005, 008, 009, 010, 011, 012, 013, 014, 020, 033 | 14 | Ruff C901/D, Radon, Pylint, ESLint (`complexity`, `max-lines*`), dependency-cruiser, remark, pytest-cov/Vitest con diff-cover. `checks.sh signals\|coverage\|docs` informa sin fallar; la IA valora y justifica |
| Lint o tipos bloqueantes | DT-019, 021, 022, 025, 026, 038 | 6 | Ruff `PT`, `BLE`, `S`; typescript-eslint; mypy/tsc; import-linter sólo si el implementador declara fronteras |
| Seguridad y cadena de suministro | DT-035, 036, 037, 039 | 4 | detect-secrets, pip-audit y `npm audit`, `uv lock --check` y `npm ci --dry-run`, SBOM CycloneDX |
| Pruebas y aceptación | DT-015, 017, 018, 023, 027, 029, 030, 040 | 8 | Suites del implementador y aceptación privada del operador |
| Orquestación | DT-031, 032 | 2 | Snapshots y diffs de `freeze.py` |
| Interpretativo | DT-016, 028, 034 | 3 | Instrucción y evidencia de sesión; lo juzgan R01 y R02 |

**Qué añadió S00 sobre el stack V2:**
- herramientas: Radon, Pylint, import-linter, diff-cover, detect-secrets, pip-audit, dependency-cruiser, remark-cli y remark-validate-links;
- reglas adicionales de Ruff y ESLint;
- `quality/checks.sh`, con modos `signals`, `coverage`, `security`, `docs` y `all`;
- un validador con 26 comprobaciones de disparo y limpio (`validation/validate.py`);
- una tarjeta de instrucciones por CLI (`instructions/AGENTS.md`, `instructions/CLAUDE.md`).

Siguiendo el protocolo, las advertencias siguieron siendo advertencias y no se añadieron controles institucionales.

**Lectura para un proyecto real.** El texto de los DT no nombra herramientas. Lo que se lleva a un proyecto es la regla y una **operacionalización por stack**: herramienta, configuración, severidad, comando y prueba de disparo y limpio. En PoC-002, 31 de 37 DT aplicables se pudieron operacionalizar por completo con herramientas existentes. Los 6 parciales se deben a tres límites:
- la herramienta no existe en el stack autorizado (duplicación);
- la regla es interpretativa;
- el entorno no tiene red (auditoría de vulnerabilidades).

## 2. Pronunciamiento por DT tras la ejecución

La clasificación completa, con evidencia por ID, está en el [informe 11 §4](11-clasificacion-promocion-guidelines.md#4-dt-001dt-042): **P 23 · P-C 6 · P-A 2 · R 3 · X 3 · N/A 5**. GGE v1.0 incorpora las clasificaciones aprobadas. Los **31 DT promovidos** (P, P-C y P-A) dan **33 DT normativos** en v1.0, porque se suman DT-010 corregido y DT-003 sustituido; la reconciliación está en el [informe 11 §7](11-clasificacion-promocion-guidelines.md). DT-016, interpretativo en S00, y la cobertura de cambios de DT-011 se revisaron después con los eventos y los `DELIVERY.md` congelados ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016)); el investigador confirmó P para DT-011, DT-012 y DT-016. La misma revisión encontró un problema de configuración en DT-013, que se añade a la tabla; el investigador aprobó para él P-C (2026-12-15).

Aquí se añade una distinción que el informe 11 no hace explícita: **si el problema está en el texto de la regla o en cómo la configuró S00**. La distinción importa porque una corrección del texto cambia el lineamiento, mientras que una corrección de la configuración cambia sólo la plantilla de un stack.

| DT | Clase | Dónde está el problema | Evidencia | Corrección en v1.0 |
|---|---|---|---|---|
| DT-010 | X → corregido | **Configuración S00.** La regla funcionó: 0 enlaces rotos en V3. La herramienta elegida en S00 (remark-cli + remark-validate-links) añadió 9 advertencias moderadas de dependencias en 4/4 V3 | [02 §3](02-informe-tecnico.md); auditoría del operador | El texto exige que el comprobador no añada dependencias vulnerables y que se audite antes de congelar el setup |
| DT-036 | P-C | **Configuración S00 y entorno.** Sin red, la auditoría informó `NOT RUN` y no detectó lo introducido por DT-010; la auditoría del operador, con red, sí | Matriz S00; [02 §3](02-informe-tecnico.md) | Ejecutar la auditoría donde haya datos de avisos (preparación del setup y CI); sin acceso, `NOT RUN`, nunca limpio. La corrección 8 extiende la auditoría previa al congelamiento a los scripts, la configuración y las dependencias del setup |
| DT-013 | P-C | **Configuración S00.** La pasada de cobertura crítica de `checks.sh` pasa cada ruta en su propio `--include`, y diff-cover 12.0.0 se queda sólo con el último: con varias rutas mide un archivo. Medida específica en 6 de 12 etapas, deducible del informe ordinario en 3 y sin medida en 3; en 1 etapa la cifra informada como "crítica" era la de un solo archivo | [11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016) | La medida crítica cubre todas las rutas del alcance y se informa aparte de la ordinaria. El setup se valida con varios archivos críticos de cobertura distinta, incluido uno por debajo del objetivo |
| DT-001, DT-002 | P-C | **Práctica de registro**, no la regla. Las señales se justificaron, pero `DELIVERY.md` se sobrescribió en cada etapa. Además, Radon y Ruff C901 cuentan distinto | [11 §4](11-clasificacion-promocion-guidelines.md#4-dt-001dt-042) | Registro persistente de señales aceptadas (ENG-03) y una sola convención de conteo por lenguaje |
| DT-025, DT-038 | P-C | **Texto de la regla.** No exigía motivo en las supresiones: hubo 1 supresión sin motivo y 3 `noqa` S608 sin motivo | [08](08-matriz-metricas-guidelines.md) | Motivo obligatorio y verificable en cada supresión |
| DT-003, DT-033 | X | **Texto de la regla.** Repetían métricas de DT-011–014 sin un umbral que guíe una acción | Matriz S00 (ambos parciales) | DT-003 absorbe DT-033; el ID DT-033 se retira |
| DT-015, DT-023 | P-A | **Texto de la regla**, ajuste de eficacia. Volumen de pruebas ×1,3–×4,7 frente a V2; el fallo e3 de las dos V3 de Sol (nombre accesible) | [05](05-efectividad-guidelines.md), [10](10-resolucion-hallazgos-revision.md) | Suficiencia sobre volumen; contrato de UI por nombre accesible exacto. Se valida en una iteración experimental |
| DT-021, DT-034, DT-039 | R | **Aplicabilidad condicional sin ejercicio suficiente**: fronteras declaradas en 1/4 V3, ninguna refactorización que separar y un SBOM generado pero no conservado | [11 §4](11-clasificacion-promocion-guidelines.md#4-dt-001dt-042) | Se mantienen como experimentales en v1.0 |

**Conclusión sobre el documento DT:**
- **23 DT** se sostienen tal cual (P). Son el núcleo determinista de la v1.0.
- **Ningún daño observado se debe al texto de una regla.** El único efecto adverso sobre el producto, las advertencias de dependencias, vino de la herramienta elegida en S00 para DT-010, y la auditoría prevista por DT-036 no lo detectó porque no tenía red. La pérdida de evidencia de DT-013 también viene de la configuración de S00, no del texto.
- Por eso las correcciones de DT-010, DT-013 y DT-036 se escriben como **condiciones sobre la operacionalización**, sin cambiar la intención de las reglas.
- **Que el daño no venga del texto no lo saca del resultado.** Según la revisión conjunta del [informe 13 §6.1](13-analisis-externo-sonarcloud-snyk.md#61-conclusiones-de-la-revisión-conjunta), los riesgos que introducen las herramientas, dependencias y scripts del setup forman parte del resultado experimental de GGE, y la operacionalización del setup requiere su propia evaluación de calidad y seguridad antes de congelarse. La revisión conjunta lo decidió como corrección 8 de v1.0.

## 3. Costo de preparación de V3 (S00), separado del costo de implementación

**Desviación declarada.** El protocolo pide registrar el consumo y el tiempo de S00 por separado ([00, S00](../methodology/00-experimental-protocol.md)). S00 se hizo en la misma sesión autónoma que la preparación compartida: caso funcional, stack V2, arnés, orquestación, evaluación y preflight. La sesión no etiquetó sus turnos por actividad, así que el registro S00 sólo dio una proporción cronológica aproximada ("about half"). Esta sección sustituye esa aproximación por una estimación reproducible. **El tiempo de S00 sigue sin separarse**: la sesión conjunta tuvo 2 h 06 min de tiempo activo.

**Método de atribución de S00**:
- se toman las 362 llamadas de modelo de la sesión, tras deduplicar los registros locales del operador;
- cada llamada se etiqueta por los archivos y comandos de las herramientas que invocó:
  - **S00** si toca el setup V3 o las fuentes de los guidelines;
  - **compartida** si toca el caso, el stack V2, el arnés, la orquestación, la evaluación o el preflight;
  - **mixta** si toca ambos; cuenta mitad y mitad;
- las llamadas sin evidencia (razonamiento o respuestas) se reparten con dos reglas:
  - **arrastre:** toman la etiqueta de la última llamada etiquetada;
  - **proporcional:** se reparten en la proporción de las llamadas etiquetadas;
- las cotas exterior e interior acotan el resultado.

| Evidencia | Llamadas | Tokens procesados (M) |
|---|---:|---:|
| S00 | 52 | 12,37 |
| Compartida | 199 | 48,00 |
| Mixta | 41 | 9,64 |
| Sin evidencia | 70 | 13,99 |
| **Sesión** | **362** | **83,99** (USD 36,72) |

| Estimación de S00 | Tokens (M) | USD | Parte de la sesión |
|---|---:|---:|---:|
| Arrastre | 19,75 | 8,36 | 23,5 % |
| Proporcional | 20,05 | 8,58 | 23,9 % |
| Cota inferior (sólo evidencia S00) | 12,37 | 4,92 | 14,7 % |
| Cota superior (S00 + mixtas + sin evidencia) | 36,00 | 15,99 | 42,9 % |

**Lectura:**
- S00 costó **alrededor de 20 M tokens y USD 8,4–8,6**, con cotas de USD 4,9 a 16,0. La preparación compartida queda en unos 64 M tokens y USD 28,1–28,4.
- El esfuerzo humano observable de S00 fue redactar el encargo; no hubo intervención durante la preparación.
- **Es un costo fijo por stack, no por implementación.** En PoC-002 se repartiría entre 4 implementaciones V3 (unos USD 2,1 cada una). En un proyecto real se reparte entre todos los cambios que usan la misma plantilla y se repite sólo cuando cambia el stack o la versión de los guidelines.
- **El registro S00 no está mal, pero se leyó mal.** Su "about half" se refería a la sesión hasta el momento del registro (≈ USD 19,7), lo que da unos USD 9,9, compatible con esta estimación. El [informe 01](01-informe-ejecutivo.md) aplicó esa mitad a la sesión completa (USD 36,72), lo que duplicaba la cifra.

## 4. Consumo de los guidelines durante la implementación, por capa

**Pregunta.** D6 mide el consumo total de V3 frente a V2, pero no en qué se va. Esta sección lo descompone en capas.

**Método de atribución de consumo por capa.** Se leen los eventos de los generadores en las tres etapas de cada celda V2 y V3, y cada salida de herramienta se asigna a una capa:

| Capa | Qué incluye | Existe en |
|---|---|---|
| Tarjeta | Instrucciones V3 cargadas al inicio de cada sesión: +1.911 tokens (Codex) y +3.189 (Claude), medidos en los smokes de S00 | V3 |
| Lectura de guidelines | Lectura de los documentos canónico, DT o del perfil de seguridad | V3 |
| Herramientas DT | Salida de `checks.sh`, Radon, Pylint, import-linter, dependency-cruiser, detect-secrets, auditorías y comprobación de lockfiles | sobre todo V3 |
| Verificación convencional | Pruebas, Ruff, ESLint, mypy, tsc, formato y build | V2 y V3 |
| Resto | Leer código, buscar, editar, ejecutar la aplicación | V2 y V3 |

Cada salida se cuenta como caracteres / 4 tokens. Como queda en el contexto, se multiplica por las llamadas posteriores de la misma sesión (**contexto arrastrado**). Codex no expone sus llamadas de modelo, así que se usan sus ítems posteriores como aproximación.

**Control de validez.** La razón V3/V2 del contexto estimado conserva el orden de D6 en los 4 pares. No coincide en valor absoluto, porque la estimación omite el prompt de sistema, la caché y la compactación:

| Par | D6 (medido) | Contexto estimado V3/V2 | Llamadas V2 → V3 |
|---|---:|---:|---|
| Sol R1 | ×1,48 | ×1,79 | 131 → 205 (+56 %) |
| Sol R2 | ×1,94 | ×2,22 | 119 → 186 (+56 %) |
| Sonnet R2 | ×2,75 | ×2,94 | 77 → 118 (+53 %) |
| Sonnet R1 | ×3,74 | ×4,14 | 62 → 115 (+85 %) |

**Reparto del aumento V3 − V2 del contexto estimado, en %:**

| Capa | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---:|---:|---:|---:|
| Tarjeta | 8 | 7 | 19 | 21 |
| Lectura de guidelines | 47 | 30 | 11 | 25 |
| Herramientas DT | 7 | −1 | 5 | 1 |
| **Directo de los guidelines** | **62** | **36** | **35** | **47** |
| Verificación convencional | −28 | −4 | 18 | 8 |
| Resto | 66 | 68 | 47 | 45 |

**Resultados:**
1. **Las capas directas de los guidelines (tarjeta, lecturas y salida de herramientas DT) explican entre un tercio y dos tercios del aumento (35–62 %).** El resto es indirecto: V3 hace un 53–85 % más de llamadas, con más código leído, más pruebas y más iteraciones de verificación.
2. **Las herramientas DT son baratas en contexto: 0–7 % del aumento.** Cuando no hay hallazgos, su salida es casi vacía; Sol R2 ejecutó 24 comandos de herramientas DT y su salida suma menos de 1 % del contexto. Su costo real está en otros dos sitios:
   - la preparación (S00, §3), que es fija;
   - las iteraciones que provocan: ejecuciones de verificación ×1,5–×2,2 y casos de prueba ×1,3–×4,7 frente a V2 ([11 §1](11-clasificacion-promocion-guidelines.md#1-límite-de-la-evidencia-y-consumo-como-referencia)).
3. **En Sol, la mayor capa directa es leer documentos completos** (30–47 % del aumento). Sol hizo `cat` del documento DT y del perfil de seguridad completos, hasta 57 KB en una sola lectura combinada, y los arrastró por el resto de la sesión.
4. **En Sonnet pesa más la tarjeta** (19–21 %), porque se procesa en cada llamada.
5. En Sol, la verificación convencional baja en V3 porque `checks.sh` absorbe ejecuciones que en V2 eran individuales. En Sonnet sube.

**Optimizaciones que se desprenden.** Son mejoras de consumo para v1.1, comparables por su factor; ninguna condiciona la v1.0:
- un **resumen por etapa** de los guidelines aplicables en lugar de los documentos completos;
- una **tarjeta más corta** para Claude Code;
- **medir la cobertura una sola vez antes de la entrega** (DT-011–014), como ya propone el informe 11.

**Límites:**
- caracteres / 4 no es el tokenizador de ningún modelo;
- no se modelan la compactación ni la caché: las lecturas de caché cuestan menos, así que el reparto en tokens no es el reparto en USD;
- en Codex el número de llamadas es aproximado;
- la capa "resto" mezcla trabajo que los guidelines inducen con trabajo que V2 también haría.

El resultado **localiza** el consumo; no lo atribuye a lineamientos individuales.

## 5. Impacto en las cifras ya informadas

| Cifra | ¿Cambia? | Motivo |
|---|---|---|
| D6, sensibilidad y veredicto H-04 ([04](04-hipotesis-y-veredictos.md)) | **No** | El protocolo deja S00 fuera de D6. El §4 descompone los mismos tokens de implementación, no añade ni quita ninguno |
| Factores del conjunto y de actividad del [informe 11](11-clasificacion-promocion-guidelines.md) | **No** | Se calculan sobre la implementación, sin S00 |
| Clasificación de los DT (informe 11) y versión v1.0 | **No** | El §2 explica las clases del informe 11; no las cambia. El cambio de DT-013 a P-C viene de la revisión técnica ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016)), no de este análisis |
| Sobrecosto de implementación V3 − V2 (USD 5,95; USD 1,49 por implementación) | **No** | Es implementación, sin S00 |
| Balance total del ciclo (323 M tokens, USD 142) ([02 §12](02-informe-tecnico.md)) | **No en el total** | La fila "Preparación y S00" (84,0 M, USD 36,72) se desglosa en S00 ≈ 20 M y USD 8,4–8,6, y preparación compartida ≈ 64 M y USD 28,1–28,4 |
| "S00 ≈ la mitad de los USD 36,72" ([01](01-informe-ejecutivo.md)) | **Sí: se corrige** | Pasa a ser alrededor de una cuarta parte (USD 8,4–8,6; cotas 4,9–16,0). El informe 01 aplicó a la sesión completa una proporción que el registro S00 daba para un punto intermedio de la sesión |
| "La parte de S00 no es separable" ([02 §12](02-informe-tecnico.md)) | **Se matiza** | No es separable por medición, pero sí estimable por evidencia de actividad (§3) |
| Registro S00 (congelado) | **No se modifica** | Su "about half" es compatible con la estimación a la fecha del registro |

**Para la decisión costo-beneficio.** El costo de V3 se compone de dos partes:
- una **parte fija de preparación**: USD 8,4–8,6 en este caso, amortizable por stack;
- una **parte variable de implementación**: el factor D6 por implementación, del que entre un tercio y dos tercios es carga directa de los guidelines y el resto, trabajo adicional que inducen.

Las optimizaciones del §4 actúan sobre la parte directa. La amortización de la plantilla S00 actúa sobre la fija.

**Mejora de protocolo para la próxima iteración:** hacer S00 en una sesión propia, o etiquetar sus turnos, para medir su consumo y su tiempo sin estimarlos.
