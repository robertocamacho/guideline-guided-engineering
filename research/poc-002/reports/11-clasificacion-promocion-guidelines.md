# 11 · Clasificación de los guidelines para su promoción

**Qué es.** Una clasificación de **todos** los lineamientos de v0.3: los 29 canónicos, DT-001–DT-042 y las categorías T01–T12. Indica cuáles se propone **promover a una primera versión (v1.0) para uso en proyectos reales** y cuáles requieren **corrección, ajuste, reevaluación o retiro**. Para cada caso no promovido tal cual, se indica técnicamente qué se propone cambiar.

**Qué no es.**
- No modifica los canónicos ni los declara aprobados.
- El alcance de la prueba permanece acotado a PoC-002.
- El protocolo exige una decisión humana separada para adoptar en producción ([00 §decisión](../methodology/00-experimental-protocol.md)). Este documento la prepara, no la toma.

**Estado tras la revisión conjunta.**
- Los criterios C1–C5 se aprobaron con las precisiones de la sección 2, y se conservan las seis clases. La sección 2 muestra la interpretación aprobada junto al texto original.
- El consumo es un factor referencial para la promoción individual, sin excluirlo de la evaluación económica del conjunto. H-04 sigue no respaldada.
- Los lineamientos R se mantienen como guía no normativa.
- La reconciliación de los 31 DT promovidos con los 33 normativos de la v1.0 está en la sección 7.
- **DT-011, DT-012, DT-013 y DT-016:** la revisión técnica está en la sección 4.1. El investigador confirmó la clase **P** de DT-011, DT-012 y DT-016 (2026-12-14). Para DT-013 pidió verificar si la evidencia distingue la cobertura del código crítico: la verificación encontró un defecto en la medición del setup, y el investigador aprobó la clase **P-C** y su corrección (2026-12-15).

**Ruta propuesta.**
1. **v1.0:** promover lo que la evidencia de PoC-002 sostiene, con las correcciones que no requieren experimento.
2. **Ajustar:** validar los ajustes de eficacia en una iteración experimental. Las optimizaciones de consumo se informan con su factor, como referencia.
3. **v1.1:** promover las mejoras que superen la regla de decisión del protocolo.

Fuentes: [05](05-efectividad-guidelines.md) (cumplimiento, asociación y candidatos), [07 §A](07-recomendaciones.md#a-sobre-los-guidelines-en-experimentación-no-canónicos) (propuestas técnicas), [08](08-matriz-metricas-guidelines.md) (métricas por guideline) y [`data/guidelines/guideline-matrix.json`](data/guidelines/guideline-matrix.json).

## 1. Límite de la evidencia y consumo como referencia

**Nivel de la evidencia.** PoC-002 sólo aísla el efecto del **bundle completo** (V3 frente a V2), no el de cada lineamiento. Además:
- hay un solo caso, de baja complejidad y riesgo de seguridad bajo;
- hay 2 generadores y 2 rondas;
- R02 tiene un único evaluador, que además es el autor de los guidelines, con descegado residual.

PoC-001 (v0.2, D-01–D-10) dio un resultado favorable condicionado, también a nivel de bundle.

**Calidad: favorable.**
- Ganancia material V3 vs V2 en 4/4 pares (H-03).
- En las 8 dimensiones vinculadas (R01 D1–D5, R02 H1–H4), V3 ≥ V2 en los 4 pares.

Por eso la asociación favorable **es común a todos los lineamientos con dimensión vinculada y no los distingue entre sí**. Lo que separa unos lineamientos de otros es si se ejercieron, si se cumplieron y si tuvieron efectos adversos (criterios C1, C2 y C5).

**Consumo: referencia, no condición.** El protocolo pide informar la calidad, la eficiencia y el costo-beneficio como juicios separados. Qué es caro depende del entregable y lo valora el evaluador, así que el consumo no penaliza la clasificación: se informa como **factor de impacto** frente a V2.

| Factor del conjunto V3/V2 | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---:|---:|---:|---:|
| Tokens procesados (D6) | ×1,48 | ×1,94 | ×3,74 | ×2,75 |
| Costo estimado (USD) | ×1,39 | ×1,48 | ×2,53 | ×1,95 |
| Tiempo de implementación | ×1,44 | ×1,28 | ×2,59 | ×2,42 |

Como contexto, sin uso clasificatorio, así caen esos factores de tokens en la regla congelada del protocolo, que sí rige el veredicto del experimento (H-04):
- ningún par alcanza la banda de adopción provisional (≤ 1,10);
- Sol R1 exige justificación costo-beneficio;
- Sol R2 y Sonnet R2 piden revisión dirigida;
- Sonnet R1 (≥ 3,00) no es apto para adopción general salvo justificación excepcional.

**Consecuencia para la propuesta.** Una v1.0 que conserve el texto de v0.3 hereda esos factores. Se propone como **piloto controlado en proyectos reales**, midiendo el factor de consumo con el mismo método. Las optimizaciones de consumo quedan como mejoras opcionales, comparables por su factor.

**No hay factor de consumo por lineamiento.** PoC-002 sólo mide el consumo del conjunto. Donde un lineamiento tiene una actividad medible frente a V2 (ejecuciones de verificación, casos de prueba, `checks.sh`), se da su **factor de actividad**. Indica dónde se concentra la actividad, no a qué lineamiento se debe el costo. Los demás lineamientos no tienen medición propia y les aplica el factor del conjunto.

## 2. Criterios de clasificación (fijados antes de clasificar)

Los criterios se redactaron después del desciegue, con la evidencia ya conocida. Se fijaron antes de clasificar fila a fila y se aplican igual a todos los lineamientos. Cada criterio se marca como ✓ (se cumple), ◐ (parcial), ✗ (no se cumple) o – (sin contraste o no evaluable).

| Criterio | Se cumple cuando (texto aplicado en la clasificación) | Interpretación aprobada |
|---|---|---|
| **C1 Ejercido** | El lineamiento aplicaba al caso (matriz S00) y el generador V3 tuvo ocasión de aplicarlo | Aplicó al caso y hubo oportunidad de utilizarlo |
| **C2 Cumplido** | Cumplimiento observado en ≥ 3/4 celdas V3: métrica determinista, revisión de señales ([08 §6](08-matriz-metricas-guidelines.md#6-revisión-de-señales-en-v3-cumplimiento-incumplimiento-y-excepciones-justificadas)) o juicio de R01/R02 | Igual: métrica, revisión de señales o juicio evidenciado |
| **C3 Resultado** | Asociación favorable con R01, R02 o la aceptación en sus dimensiones vinculadas; **o**, si no hay contraste observable, verificación determinista disponible | Asociación favorable en una dimensión vinculada o, sin contraste observable, verificación determinista de la propiedad que pretende garantizar. Ninguna de las dos prueba causalidad, y se indica cuál de las dos sostiene la clase |
| **C4 Factor de consumo** | **Referencial, no penaliza.** Factor de actividad frente a V2 cuando es medible (sección 1); si no, "—" (sin medición propia) | Factor referencial de proporcionalidad y costo-beneficio. Se informa la actividad cuando existe; no se atribuye un costo individual no medido |
| **C5 Sin efecto adverso** | Sin defecto, vulnerabilidad, contradicción interna ni pérdida de evidencia atribuible a su formulación o configuración | Sin consecuencias negativas relevantes no resueltas atribuibles a la formulación o a la configuración; si las hay, se aplica la categoría de corrección, ajuste o reevaluación |

**Precisión aprobada.** Cada regla se evalúa por su fundamento, aplicabilidad, cumplimiento, resultado y efectos adversos. La asociación favorable del bundle con R01 y R02 es común a muchas reglas y no distingue su contribución individual. Una verificación mecánica de la propiedad no demuestra por sí sola que la regla mejoró la calidad integral. La promoción conserva el nivel de evidencia de cada regla y lo que falta medir:

| Tipo de evidencia | Qué permite afirmar |
|---|---|
| Fundamento reconocido de ingeniería | Sustento conceptual y problema que la regla pretende resolver |
| Cumplimiento y resultados observados | Aplicabilidad, operacionalización y asociación con resultados |
| Experimento aislado o ablación, con evaluación apropiada | Contribución incremental individual, dentro del alcance del diseño |

Ninguna regla de PoC-002 tiene evidencia del tercer tipo. Promover una regla no equivale a declarar su eficacia causal individual.

| Código | Categoría | Regla |
|---|---|---|
| **P** | Promover en v1.0 | C1, C2, C3 y C5 ✓ |
| **P-C** | Promover en v1.0 con corrección previa | C1 y C2 ✓ y C3 ✓ o ◐, pero falla C5 por una causa corregible de forma mecánica: verificable sin nuevo experimento y sin cambiar la intención de la regla. Si además la eficacia es parcial, ese ajuste va a v1.1 |
| **P-A** | Promover en v1.0 y ajustar en v1.1 | C1 y C5 ✓, pero C2 o C3 son parciales y hay un ajuste técnico identificado. El ajuste necesita validación experimental, así que v1.0 conserva el texto vigente |
| **R** | Reevaluar | Falla o no es evaluable C1 o C2, o falta contraste sin verificación determinista barata. Sigue en experimentación: en v1.0 como guía no normativa, con su experimento definido |
| **X** | Retirar o sustituir | Falla C5 sin beneficio que lo compense, o es redundante sin valor observado |
| **N/A** | No aplicable en PoC-002 | Sin evidencia; conserva su estado de v0.3 |

Las cifras se dan en el orden Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2. "V3 ≥ V2" significa que se cumple en los 4 pares.

**Revisión de los criterios.** En la primera versión, C4 penalizaba el costo. Ahora es un factor de referencia (sección 1), y C3 ya no exige "costo bajo" cuando no hay contraste. Esto cambia cinco clases: DT-011–DT-014 pasan de P-A a P y SEC-03 de R a P. Ninguna otra clase depende del costo. DT-013 pasó después a P-C por un motivo distinto (§4.1).

## 3. Canónicos (29)

| ID | Lineamiento | C1 C2 C3 C5 | Factor de actividad (C4) | Evidencia clave | Clase | Qué se propone |
|---|---|---|---|---|---|---|
| D-01 | Funciones pequeñas, complejidad acotada | ✓✓✓✓ | — | Función TS más larga V3 60–164 (V2 145–589); complejidad TS ≤ 9. La complejidad Python no baja respecto de V2 (V3 10–12, V2 9–11). D1 y H1 V3 ≥ V2 | **P** | Texto vigente. El registro de señales se corrige en DT-001/002 |
| D-02 | Tamaño de archivo por tecnología | ✓✓✓✓ | — | 0/4 V3 sobre la referencia (V2 1/4, V1 3/4); R02 critica `main.tsx` de 965 líneas en V1 | **P** | — |
| D-03 | Comentarios y documentación de contratos | ✓✓✓✓ | — | Docstrings públicos 80–100 % (V1/V2 0–28 %); D3 = 4 en Sonnet V3; los mapas del README se citan como evidencia de navegación | **P** | — |
| D-04 | Abstracciones de producto, arquitectura ejecutable temprana | ✓✓✓✓ | — | Aceptación S01 59/59 en 4/4; D2 y H3 V3 ≥ V2 (juicio) | **P** | — |
| D-05 | Pruebas en dos etapas, suficiencia por riesgo | ✓✓◐✓ | Casos de prueba ejecutados ×1,3–×4,7 | Casos ejecutados ×1,3–×4,7 V2 y cobertura total igual a V2; D5 sólo mejora en Sonnet. Las 6 valoraciones "with guidance" citan las pruebas. Sus e2e no detectaron e3 en Sol V3 (localizan por subcadena) | **P-A** | Priorizar suficiencia sobre volumen: suites organizadas por regla; T01–T12 sólo para las reglas cambiadas; pruebas de contrato de UI por nombre accesible exacto |
| D-06 | Semántica de errores y recuperación | ✓✓✓✓ | — | 0 capturas amplias; aceptación T02/T07/T08 sin fallos en V3; H2 V3 ≥ V2 | **P** | — |
| D-07 | Ocultación de información y fronteras | ✓◐✓✓ | — | Propietario único de la regla en 2/4: Sonnet V3 la aísla en el dominio; Sol V3 la deja en persistencia o en SQL duplicado. 0 ciclos. Donde se cumple, D2 = 3 y D4 = 4 | **P-A** | Exigir un propietario único y explícito de cada regla central, declarado en el README y verificado con una prueba o señal |
| D-08 | Interfaces moderadamente generales | ✓✓✓✓ | — | Sólo juicio: D2 y H3 V3 ≥ V2. Sin efecto adverso | **P** | — (evidencia de juicio, no aislada) |
| D-09 | Reutilización y duplicación | ✓✓◐✓ | — | Duplicación textual ≤ 3,9 % en las 12 celdas, pero la métrica no capta la duplicación semántica. Sol R2 V3 duplicó la regla de solapamiento en Python y SQL, donde vivía el defecto inyectado | **P-A** | Comparte el ajuste de D-07: una prueba de "propietario único" que detecte la regla reimplementada en otra capa. *Cambia respecto de 05 §6 ("experimentar"): cumple en 3/4 y la regla es práctica establecida; lo experimental es el ajuste* |
| D-10 | Nombres y tipos de dominio | ✓✓✓✓ | — | Sólo juicio: D3 y H1 V3 ≥ V2 | **P** | — |
| ENG-01 | Reglas no automatizables y glosario | ✓✓✓✓ | — | Términos de los requisitos usados de forma consistente (juicio D3/H1); el glosario separado sólo aplica "cuando corresponde" | **P** | — |
| ENG-02 | Revisión de cambios y preparación de la entrega | ✓✓✓✓ | — | D4 c = 4 en 3/4 V3, frente a 1/4 V2 | **P** | — |
| ENG-03 | Evidencia de entrega (`DELIVERY.md`) | ✓✓✓✗ | — | Presente en 12/12 y usada por R01 y R02. Pero las justificaciones de señales de S01/S02 se pierden porque la etapa siguiente sobrescribe `DELIVERY.md` | **P-C** | **Corrección:** registro acumulado de decisiones y señales aceptadas que no se sobrescriba entre entregas (p. ej. una sección persistente del README). **Optimización opcional:** recortar las listas T01–T12 a lo que cambia |
| ENG-04 | Política de pruebas y regresión en S03 | ✓✓✓✓ | — | Prueba que falla y luego pasa en 4/4, también en V1/V2; 0 pruebas eliminadas. Sin contraste, verificación determinista y costo bajo | **P** | — |
| ENG-05 | Documentación mínima e idioma; textos de UI externalizados | ✓✓✓✓ | — | Recursos de UI en 4/4 V3 (0/4 V1/V2); externalización léxica 90–100 % | **P** | — |
| ENG-06 | Comprobaciones automáticas | ✓✓◐✗ | Ejecuciones de verificación ×1,5–×2,2 | 174–185 ejecuciones de verificación por celda (V2 84–124), sin efecto en la calidad. Contradicción: "high/critical vulnerabilities block", pero la auditoría no puede correr sin red | **P-C** | **Corrección:** definir dónde bloquea la auditoría (S00 o CI con red) y que en una sesión sin red se informe `NOT RUN` sin bloquear. **Optimización de consumo (opcional, no cambia la clase):** batería completa y cobertura una sola vez antes de la entrega, con pruebas T1 dirigidas durante el trabajo |
| ENG-07 | Restaurar una línea base estable | ✓✓✓✓ | — | Ninguna etapa termina con una verificación fallida; 12–17 categorías remediadas | **P** | — |
| ENG-08 | Contratos y dobles de prueba en fronteras | ✓✓✓✓ | — | Contrato frontend/backend verificado por la aceptación (T10). No hubo proveedores externos ni dobles significativos | **P** | La parte de dobles de prueba queda sin ejercer (ver DT-024) |
| RF-01 | Autonomía para refactorizar dentro del alcance | ✓✓✓✓ | — | D4 c = 4 en 3/4 V3; sin deterioro de la aceptación | **P** | — |
| RF-02 | Dos sombreros: separar cambio funcional y refactorización | ◐–·· | — | V3 declara "no refactoring was performed": no hubo refactorización que separar | **R** | Reevaluar en un caso con refactorización explícita |
| RF-03 | Vocabulario oficial de refactorización | ◐–·· | — | Canónicos consultados 1–7 veces por celda; sin medida del uso del vocabulario | **R** | Reevaluar junto con la tarjeta sola frente a la tarjeta con canónicos |
| RF-04 | Módulos sobredimensionados | ✗–·· | — | No se activó: ningún módulo V3 superó las referencias de D-02 | **R** | Reevaluar en un caso con un módulo sobre la referencia |
| RF-05 | Argumento económico del cambio | ◐–·· | — | Sólo juicio, sin evidencia | **R** | Reevaluar con una tarea de refactorización con costo medido |
| SEC-01 | Nivel de seguridad por producto | ✗–·· | — | Lo aplicó el operador en S00, no el generador; caso Basic sin contraste | **R** | Reevaluar en un caso con superficie de seguridad material. El perfil de seguridad tiene además su propia aprobación pendiente |
| SEC-02 | Requisitos aplicables (ASVS L1) | ✓✓–✓ | — | Aceptación de seguridad 12/12 en todos los tratamientos: sin contraste. Su verificación es la revisión ASVS, no una herramienta barata | **R** | Ídem. Las reglas deterministas que lo concretan (DT-038, DT-040) se promueven |
| SEC-03 | Momentos de verificación | ✓✓✓✓ | `checks.sh` 18–24 por celda (sin equivalente en V2) | `checks.sh security` ejecutado durante el desarrollo y antes de la entrega en 4/4 V3. Sin contraste, pero con verificación determinista; sus reglas hijas DT-035/037/038 se promueven | **P** | — (antes R: el costo ya no penaliza). La frecuencia puede optimizarse con el perfil proporcional |
| SEC-04 | Zonas críticas: cadena de suministro, idempotencia | ✓◐–✗ | — | Idempotencia T12 2/2. En cadena de suministro, el propio bundle introdujo 9 dependencias con advertencias (DT-010) y no lo detectó (DT-036) | **R** | Reevaluar tras corregir DT-010 y DT-036 |
| SEC-05 | Precedencia de fuentes | ✗–·· | — | Verificado por el operador en S00; no medible por celda | **R** | Ídem SEC-01 |
| SEC-06 | Excepciones y declaraciones de conformidad | ✓✓✓✓ | — | Ninguna celda declara conformidad ASVS ni acepta riesgos; 3/4 V3 lo niegan explícitamente. Prohibición de costo nulo | **P** | — |

Leyenda: ✓ se cumple · ◐ parcial · ✗ no se cumple · – sin contraste o no evaluable · · no se evalúa porque falla un criterio anterior. Factor de actividad: "—" significa sin medición propia, y le aplica el factor del conjunto. Los DT y las categorías T heredan los criterios y el factor de su lineamiento padre; sus tablas dan sólo la evidencia propia.

## 4. DT-001–DT-042

| ID | Regla (padre) | Evidencia clave | Clase | Qué se propone |
|---|---|---|---|---|
| DT-001 | Complejidad > 10, advertencia (D-01) | C901 V3 1 · 0 · 0 · 1; todas las señales justificadas, pero en `DELIVERY.md` sobrescritos. Radon y Ruff C901 cuentan distinto | **P-C** | Registro acumulado de señales (ver ENG-03); fijar un único instrumento de referencia |
| DT-002 | Función > 60 líneas, advertencia (D-01) | TS > 60: 4 · 4 · 0 · 1; justificadas (6 específicas, 3 agrupadas) | **P-C** | Ídem DT-001 |
| DT-003 | Comparación con la línea base (D-01) | Parcial, sin métrica de duplicación; repite métricas de DT-011–014 sin umbral que guíe una acción | **X** | Fusionar con DT-033 en una sola comparación con la línea base, o retirar |
| DT-004 | Archivo Python > 800 (D-02) | 0/4 V3 | **P** | — |
| DT-005 | Archivo TS > 240 (D-02) | 0/4 V3 (V2 1/4, V1 3/4) | **P** | — |
| DT-006 | Deuda estructural confirmada (RF-04) | No se activó | **N/A** | — |
| DT-007 | Otras tecnologías sin umbral | Sin umbral prescrito | **N/A** | — |
| DT-008 | Docstrings de API pública (D-03) | 80–100 % en V3 | **P** | — |
| DT-009 | Formato de documentación (ENG-05) | D2/D4 V3 0 · 0 · 15 · 0, los 15 reconocidos como notas de estilo; costo bajo | **P** | — |
| DT-010 | Validez de enlaces en documentación, remark (ENG-05) | 0 enlaces rotos, pero añadió 9 dependencias con advertencias en 4/4 V3 | **X** | Sustituir por una comprobación de enlaces relativos sin dependencias vulnerables, p. ej. un script de biblioteca estándar. Validar la auditoría del template en S00 |
| DT-011 | Cobertura de líneas cambiadas (D-05) | Medida por V3 en sesión y documentada en los `DELIVERY.md` congelados de las 12 etapas: valor en 9 (95–100 %), no calculable en 2 (cambio dentro de un literal SQL) y parcial en 1. No se puede re-ejecutar de forma uniforme y no tiene contraste con V1/V2. Forma parte del bucle de verificación (factor ×1,5–×2,2, ENG-06). Ver §4.1 | **P** | Confirmada por el investigador (2026-12-14), con las precisiones de §4.1. Optimización opcional: medir una sola vez antes de la entrega (antes P-A por costo) |
| DT-012 | Cobertura ordinaria ≥ 80 % (objetivo) (D-05) | Cobertura de líneas cambiadas ≥ 80 % en todas las etapas con valor (95–100 %, informada por V3). La cobertura **total** re-ejecutada (V3 98,7–100 %, V1/V2 97–100 %) no la sustituye | **P** | Confirmada por el investigador (2026-12-14). Distinguir cobertura total de cobertura de líneas cambiadas (§4.1). Optimización opcional: medir una sola vez antes de la entrega (antes P-A por costo) |
| DT-013 | Cobertura crítica ≥ 90 % (objetivo) (D-05) | El alcance crítico lo elige el implementador. Medida específica en 6 de 12 etapas (99,38–100 %), deducible del informe ordinario en 3 (2 por inclusión y 1 por archivo, ≥ 98,1 %) y sin medida en 3. La medición del setup con varias rutas críticas medía sólo la última (§4.1). La cobertura total no la sustituye | **P-C** | **Corrección (aprobada el 2026-12-15, §4.1):** medir todas las rutas del alcance crítico, informar su cifra aparte y validar el setup con varios archivos de cobertura distinta, incluido uno por debajo del objetivo |
| DT-014 | Cobertura de ramas (D-05) | Ramas Python 93,5–100 %; frontend 89–95 % (V2 80–87 %) | **P** | Optimización opcional: medir una sola vez antes de la entrega (antes P-A por costo) |
| DT-015 | Ejecución T1/T2 (D-05) | Suites propias al 100 % en 12/12; casos ejecutados ×1,3–×4,7 V2 | **P-A** | Ver D-05: suficiencia sobre volumen |
| DT-016 | Reproducir antes de corregir (ENG-04) | Una prueba falla antes de la primera edición de producción y pasa después en 4/4 V3 (V2 3/4, V1 2/4), según los eventos S03. Ver §4.1 | **P** | Confirmada por el investigador (2026-12-14). Cumplimiento observado, no contribución causal individual (§4.1) |
| DT-017 | Prueba de regresión tras la corrección (ENG-04) | Presente en 12/12 | **P** | — |
| DT-018 | Suite de regresión relacionada (ENG-04) | Suites completas al 100 % | **P** | — |
| DT-019 | Convenciones de pruebas, Ruff PT (ENG-04) | V3 0 en 4/4; V1/V2 1–16 | **P** | — |
| DT-020 | Dependencias circulares (D-07) | 0 ciclos en 12/12; lint bloqueante, costo bajo | **P** | — |
| DT-021 | Importaciones prohibidas, import-linter (ENG-08) | Declarado en 1/4 V3, sin diferencia observable con la V3 que no lo declaró | **R** | Experimentar fronteras declaradas por defecto, o simplificar |
| DT-022 | Tipos, mypy/tsc (ENG-08) | La última ejecución de cada categoría terminó con éxito en 4/4 V3; no se re-ejecutó de forma uniforme | **P** | — |
| DT-023 | Compatibilidad de esquema y contrato (ENG-08) | T10 V3 4/5 · 4/5 · 5/5 · 5/5: e3 en las dos V3 de Sol (nombre accesible) | **P-A** | Contrato de UI por nombre accesible exacto, el mismo ajuste que D-05/T10 |
| DT-024 | Correspondencia fake/real (ENG-08) | Sin fakes de fronteras significativas | **N/A** | — |
| DT-025 | Capturas amplias y fallos silenciados (D-06) | 0 capturas amplias, pero 1 supresión sin motivo escrito | **P-C** | Motivo obligatorio y verificable en cada supresión: un chequeo en `checks.sh` que falle ante `noqa`/`eslint-disable` sin texto de motivo |
| DT-026 | Promesas no comprobadas (D-06) | Ninguna verificación quedó fallida al final de sesión; 1 señal justificada | **P** | — |
| DT-027 | Forma del contrato de error (D-06) | T07 4/4 | **P** | — |
| DT-028 | Códigos de resultado y recursos de mensajes (D-06) | Recursos de UI en 4/4 V3 | **P** | — |
| DT-029 | Rechazo sin efectos (D-06) | T08 27/27 | **P** | — |
| DT-030 | Repetición segura, idempotencia (D-06) | T12 2/2 | **P** | — |
| DT-031 | Línea base y estado posterior (RF-02) | Disponibles en 4/4 (en un proyecto real, el control de versiones) | **P** | — |
| DT-032 | Pruebas borradas o deshabilitadas (RF-02) | 0 en S02 y S03 | **P** | — |
| DT-033 | Variación de cobertura (RF-02) | Parcial; reutiliza DT-003/011–014 | **X** | Fusionar con DT-003 |
| DT-034 | Separación de conjuntos de cambios (RF-02) | Interpretativo; no hubo refactorización que separar | **R** | Ídem RF-02 |
| DT-035 | Secretos, detect-secrets (SEC-03) | Ejecutado en sesión; ningún secreto; costo bajo | **P** | — |
| DT-036 | Dependencias vulnerables (SEC-04) | `NOT RUN` sin red; no detectó lo que introdujo DT-010, la auditoría del operador sí | **P-C** | Auditar el template en S00 con red y bloquear el congelamiento si hay advertencias high/critical. En un proyecto real, auditar en CI con red |
| DT-037 | Dependencias declaradas y lockfiles (SEC-04) | Lockfiles coherentes en 4/4 | **P** | — |
| DT-038 | Patrones inseguros, Ruff S (SEC-03) | S608 V3 sólo en Sonnet R1: 3 `noqa` sin motivo | **P-C** | Ídem DT-025 (motivo verificable) |
| DT-039 | SBOM (SEC-04) | Generado en sesión, no conservado; ningún consumidor observado | **R** | Conservar el SBOM en la entrega y reevaluar en un caso con superficie de cadena de suministro |
| DT-040 | Validación de entradas (SEC-02) | T02 46/46 | **P** | — |
| DT-041 | Protección de pagos | Sin pagos | **N/A** | — |
| DT-042 | Validación de salidas de LLM | Sin capacidad LLM | **N/A** | — |

### 4.1 Revisión técnica de DT-011, DT-013 y DT-016

**Por qué.** La revisión conjunta pidió comprobar, antes de confirmar su promoción, qué evidencia satisface C1–C3 en dos reglas clasificadas P cuya evidencia figuraba como no reconstruible. Esta sección presenta esa evidencia, el pronunciamiento técnico y la decisión. El investigador confirmó P para DT-011, DT-012 y DT-016 (2026-12-14), pidió verificar DT-013 antes de confirmarla y aprobó para ella P-C (2026-12-15).

**Fuentes.** Las tres medidas salen de evidencia local congelada, sin re-ejecutar las sesiones:
- DT-016: los registros de eventos de S03 de las 12 celdas;
- DT-011: los `DELIVERY.md` congelados de las 12 etapas V3. Cada archivo coincide con el SHA-256 de su snapshot.
- DT-013: la salida de cada pasada de cobertura, crítica y ordinaria, de `checks.sh` en los eventos de las 12 etapas V3, los comandos manuales de diff-cover de esas sesiones y el script del setup.

Los datos extraídos están en [dt011-dt016.json](data/guidelines/dt011-dt016.json). El verificador de distribución comprueba cobertura y consistencia. Los registros de origen quedan fuera de la distribución. La secuencia de las 12 celdas se revisó también a mano con los comandos y sus salidas.

#### DT-016 — Reproducir antes de corregir

Se considera cumplida cuando una prueba automatizada falla por el defecto **antes** de la primera edición de un archivo de producción, y una ejecución posterior pasa.

| Celda | V1 | V2 | V3 |
|---|---|---|---|
| Sol R1 | ✓ | ✓ | ✓ |
| Sol R2 | ✓ | ✓ | ✓ |
| Sonnet R1 | ✗ Reprodujo el 409 con un script contra la aplicación antes de corregir, sin prueba; la prueba se añadió con la corrección | ✓ La prueba nueva falla y la corrección se aplica después, en el mismo comando | ✓ |
| Sonnet R2 | ✗ Corrigió primero; añadió la prueba después y la comprobó revirtiendo la corrección (mutación) | ✗ Ídem | ✓ |
| **Total** | **2/4** | **3/4** | **4/4** |

En las V3, la reproducción combina la suite existente, que falla con el defecto inyectado, y una prueba nueva con el escenario del informe de defecto. Las 12 celdas terminan con el defecto corregido y una prueba de regresión (DT-017).

| Criterio | DT-016 |
|---|---|
| C1 | ✓ Aplica en S03 |
| C2 | ✓ Orden comprobado en 4/4 V3 |
| C3 | ✓ Verificación de la propiedad: el orden se reconstruye desde los eventos. El contraste es descriptivo (V3 4/4, V2 3/4, V1 2/4) y no cambia el resultado: las 12 corrigen el defecto |
| C5 | ✓ Sin efecto adverso |

**Hallazgo favorable y su alcance.** El orden prueba-antes-de-corrección se cumple en **V3 4/4, V2 3/4 y V1 2/4**. Es un resultado favorable a V3 y coherente con la regla, que V3 recibe como instrucción. Se lee como **cumplimiento observado, no como contribución causal individual de DT-016**, por cuatro razones:
- Sol cumple el orden en sus seis celdas, también sin la regla. Toda la diferencia está en Sonnet (V1 0/2, V2 1/2, V3 2/2).
- Hay 4 celdas por tratamiento, y V3 cambia a la vez la tarjeta, los canónicos y el tooling: el diseño no aísla una regla.
- El resultado final no cambia: las 12 celdas corrigen el defecto y dejan una prueba de regresión.
- La reconstrucción del orden es heurística, aunque se revisó a mano.

**Decisión: P confirmada por el investigador (2026-12-14).** La reserva del informe ("el orden no es comprobable sin Git") queda resuelta: los eventos de la sesión registran el orden. Para v1.0, sin cambio de clase:
- la evidencia del orden es la salida de la prueba fallida antes de la corrección, conservada con la entrega; el control de versiones no es imprescindible;
- una comprobación por mutación posterior (revertir, ver fallar y reaplicar) demuestra que la prueba detecta el defecto, pero no es una reproducción previa. Si se usa en su lugar, se registra como alternativa justificada, como ya permite la regla.

#### DT-011 — Cobertura de líneas cambiadas (y DT-012)

Lo que V3 midió en cada etapa con `checks.sh coverage` (diff-cover sobre la diferencia con `/baseline`), según su `DELIVERY.md` congelado. Valores en Python / frontend.

| Etapa | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---|---|---|---|
| S01 | 98,85 % / 99,21 % | ≈ 98 % / ≈ 95 % | 100 % / 97 % | 99 % / 96 % |
| S02 | 100 % / 100 % | 100 % / 100 % | Parcial: Python sin líneas («no lines»); frontend 100 % | 100 % / 100 % |
| S03 | No calculable | No calculable | 100 % | 100 % |

- **Con valor:** 9 de 12 etapas, entre 95 % y 100 %. Todas superan el objetivo ordinario de 80 % (DT-012). Las cifras de rutas críticas (DT-013) se revisan aparte, al final de esta sección.
- **No calculable (2):** en las dos S03 de Sol, la única línea cambiada está dentro de un literal SQL multilínea, que la cobertura de líneas atribuye a la sentencia que lo contiene. Ambas entregas lo declaran y aportan la cobertura del módulo (100 % de líneas y ramas) y pruebas de regresión del límite.
- **Parcial (1):** en Sonnet R1 S02, la entrega informa que diff-cover no encontró líneas Python "porque no hay base Git". El setup emulaba esa base. El registro conserva sólo el final de la salida, donde "No lines" corresponde a la pasada del frontend filtrada con rutas de Python (ver DT-013). El resultado de Python no consta y la causa que da la entrega no está respaldada.
- **Lo que no prueba:** son valores informados por el implementador, no re-ejecutados. V1 y V2 no midieron esta cobertura, así que no hay contraste. La cobertura total re-ejecutada es igual en los tres tratamientos ([08](08-matriz-metricas-guidelines.md)) y no sustituye a esta medida.

| Criterio | DT-011 (DT-012 hereda la evaluación) |
|---|---|
| C1 | ✓ Aplicable y operacionalizado en S00 |
| C2 | ✓ Medida y documentada en las 4 V3, en cada etapa; las 3 etapas sin valor declaran el motivo |
| C3 | ✓ Sólo por verificación determinista de la propiedad, sin contraste observable |
| C5 | ✓ Sin efecto adverso, con dos límites de operacionalización: la base de comparación y los cambios no instrumentables |

**Decisión: P confirmada por el investigador para DT-011 y DT-012 (2026-12-14).** La evidencia de cumplimiento existe y es suficiente para la clase. No demuestra que la medida mejore la calidad: es verificación de una propiedad. Precisiones para v1.0, sin cambio de clase:
- la medida necesita una base de comparación explícita: control de versiones o snapshot de la línea base;
- cuando el cambio no es instrumentable (un literal, configuración), se registra "no calculable" con el motivo y la cobertura del módulo que lo contiene, nunca un porcentaje;
- el informe de cobertura se conserva con la entrega, para poder auditarlo después;
- la cobertura total no sustituye a la de líneas cambiadas, y viceversa.

#### DT-013 — Cobertura del código crítico cambiado

**Pregunta.** ¿Permite la evidencia distinguir la cobertura específica del código crítico de la cobertura ordinaria de líneas cambiadas?

**Defecto en la medición del setup.** Cuando se define `CRITICAL_PATHS`, el `checks.sh` del setup, idéntico en las 12 etapas V3, hace una segunda pasada de diff-cover.
- Recorre `for pattern in $CRITICAL_PATHS` desde la raíz del proyecto, sin comillas, así que la shell expande los comodines.
- Pasa cada ruta en su propio `--include`.
- diff-cover 12.0.0 define `--include` con `nargs="+"` y la acción por defecto, que **sustituye** el valor en cada repetición.

Por eso, con dos o más rutas, sólo se mide la última. Si el alcance mezcla backend y frontend, el informe del otro lenguaje dice "No lines". La salida de las sesiones lo confirma: en las **20 pasadas distintas con varias rutas (8 etapas), diff-cover midió como mucho un archivo**. Con una sola ruta, la medida es correcta. Es un defecto de la operacionalización de S00, no del texto de la regla. El script del setup está congelado y no se modifica.

**Cuándo se puede deducir la cobertura crítica de la ordinaria.** La pasada ordinaria del mismo `checks.sh` no filtra rutas, así que el defecto no la afecta. Permite deducir la cobertura crítica si se cumplen todas estas condiciones:
1. **Misma medición:** el mismo lenguaje, la misma línea base y el mismo estado del código que el alcance crítico declarado.
2. **Archivos presentes:** cada archivo crítico con cambios figura en el informe ordinario. Un archivo excluido o no instrumentado no cuenta en el total, y un 100 % no dice nada de él.
3. **100 % exacto:** cero líneas omitidas, no un porcentaje redondeado. Entonces cualquier subconjunto de las líneas medidas está también al 100 %.
4. **Líneas medibles:** el alcance crítico tiene al menos una línea cambiada instrumentable. Si el cambio está en un literal o en configuración, la medida no existe.

La deducción sólo vale para **líneas** cambiadas, no para ramas ni para la calidad de las aserciones. **Por debajo del 100 %, el total no permite deducir la cifra crítica**, porque las líneas omitidas pueden concentrarse en el código crítico; hay que usar el desglose por archivo del mismo informe.

**Clasificación por etapa.**
- **Específica:** se midió el alcance crítico con una sola ruta o con un único `--include` con todas las rutas.
- **Por inclusión:** el wrapper midió sólo la última ruta, pero se cumplen las cuatro condiciones anteriores.
- **Por archivo:** el wrapper midió sólo la última ruta y la cobertura ordinaria es menor que 100 %, pero el informe ordinario de la misma ejecución da la cobertura de cada archivo crítico.
- **Sin medida:** los registros no contienen ninguna cifra del código crítico.

| Etapa | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---|---|---|---|
| S01 | Específica: comando manual corregido, backend 302/303 (99,67 %), frontend 122/122 (100 %) | Específica: comando manual, backend `app/*` 323/325 (99,38 %), `FindRoom.tsx` 30/30 (100 %) | Por inclusión: de 5 rutas midió `origin_guard.py` (100 %); pasada ordinaria Python final sin líneas omitidas, con los 5 archivos en el informe | Por archivo: de 6 rutas midió `backend/app.py` (98 %), que la entrega informa como "rutas críticas 98 %"; el informe ordinario da `app.py` 98,1 %, `validation.py` 99,3 % y los otros cuatro 100 % |
| S02 | Específica: comando manual con un solo `--include`, backend 206/206 y frontend 65/65 (100 %) | Específica: `app/store.py` 72/72 (100 %) | Sin medida: el registro sólo conserva el final de la salida y no muestra ninguna pasada de Python (DT-011 parcial) | Por inclusión: de `backend/*.py` midió `validation.py` (100 %); cobertura total de líneas del 100 % en todos los módulos del backend |
| S03 | Sin medida: cambio dentro de un literal SQL | Sin medida: cambio dentro de un literal SQL | Específica: `domain.py` 100 % (1 línea) | Específica: `domain.py` 100 % (1 línea) |

**Totales: específica en 6 de 12 etapas, por inclusión en 2, por archivo en 1 y sin medida en 3.** Las medidas específicas están entre 99,38 % y 100 %. En la etapa por archivo, el archivo crítico más bajo tiene 98,1 %. Las 9 etapas con cifra superan el objetivo de 90 %.

Sol detectó el defecto en R1. La entrega de S02 lo explica: el wrapper "only retains its final include". Sol lo sorteó con comandos manuales. Sonnet no lo detectó.

**Correcciones a la versión del 2026-12-14.** Al precisar las condiciones de deducción se contrastaron de nuevo las lecturas con los registros de las sesiones. Cambian tres, sin efecto en la clase:
- **Sonnet R2 S01** figuraba como "no determinable". El informe ordinario de esa misma ejecución lista los seis archivos críticos, así que su cobertura sí se puede determinar.
- **El mínimo de las medidas específicas** es 99,38 % (Sol R2 S01), no 99,67 %.
- **Sonnet R1 S02:** la entrega atribuye a Python un mensaje "no lines" por falta de base Git. En el registro, ese mensaje sólo aparece en la pasada del frontend filtrada con rutas de Python, que es el efecto del defecto descrito arriba. El registro no respalda la causa que da la entrega.

**Respuesta.** La evidencia permite determinar la cobertura del código crítico en 9 de 12 etapas, pero la medida crítica **del setup** sólo es fiable cuando el alcance es una única ruta. En las demás hubo que corregir el comando a mano o recurrir al informe ordinario. En 1 etapa la entrega informó como cifra crítica la de un solo archivo: el objetivo se cumplía, pero la cifra entregada no lo demostraba. Con un archivo crítico por debajo del objetivo que no fuera el último de la lista, el setup no lo habría señalado.

| Criterio | DT-013 |
|---|---|
| C1 | ✓ Aplicable y operacionalizado en S00 |
| C2 | ✓ Las 4 celdas V3 declararon un alcance crítico y ejecutaron la medida en sus etapas. La fiabilidad de la cifra depende de la configuración, no del cumplimiento (C5) |
| C3 | ✓ Verificación de la propiedad donde hay cifra; sin contraste con V1/V2 |
| C5 | ✗ Pérdida de evidencia atribuible a la configuración: con varias rutas, la operacionalización mide sólo la última; en 1 etapa la cifra informada como crítica no corresponde al alcance. Es corregible de forma mecánica, sin experimento nuevo y sin cambiar la intención de la regla |

**Decisión: P-C (corrección de operacionalización), aprobada por el investigador (2026-12-15).** Encaja en la definición de P-C (sección 2): C1 y C2 se cumplen, C3 se sostiene por verificación de la propiedad y C5 falla por una causa mecánica, verificable sin nuevo experimento. Corrección para v1.0, sin cambiar la intención ni el objetivo de 90 %:
- la medida crítica cubre todas las rutas del alcance declarado;
- la entrega informa el alcance crítico y su cifra por separado de la cobertura ordinaria;
- si la herramienta no puede acotar el alcance, se informa "no medido" con el motivo, nunca un porcentaje;
- la cobertura crítica sólo se deduce de la ordinaria cuando se cumplen las condiciones anteriores, y la entrega lo indica.

**Validación del setup registrada para la revisión técnica.** Antes de congelar un setup, la medida crítica se prueba con un caso de disparo que tenga:
- varios archivos críticos, de backend y de frontend, declarados con rutas explícitas y con comodines;
- niveles de cobertura distintos, con **al menos un archivo por debajo del 90 %** que no sea el último de la lista;
- un archivo crítico sin líneas cambiadas medibles.

La prueba pasa si el informe lista **todos** los archivos del alcance con su cifra, señala el que no alcanza el objetivo y declara los que no se pueden medir. Repetir la prueba cambiando el orden de las rutas debe dar el mismo resultado.

**Efecto.**
- DT-013 pasa de P a P-C: P 23, P-C 6.
- Los 31 promovidos y los 33 normativos no cambian. En la tabla de la sección 7, "Normativo" pasa a 23 y "Normativo (corregido)" a 7.
- La corrección y la validación forman parte de GGE v1.0. El setup experimental sigue congelado.

**Qué comprueba `verify.py` y sobre qué evidencia.**
- `[repo]`: el setup V3 congelado contiene el bucle y la versión de diff-cover que explican el defecto.
- `[derived]`: `dt011-dt016.json` está completo y es coherente, y esta sección cita sus cifras. No demuestra que el JSON refleje los registros.
- Los registros de sesión y los snapshots de etapas anteriores quedan fuera de la distribución. El [índice de implementaciones](../implementations/README.md) permite consultar el código final S03.
- **Ninguna comprobación automática** cubre la lectura de cada etapa (la clase asignada y los comandos manuales de Sol): la hizo el operador sobre los registros y consta en el script.

**Límites que se conservan.**
- La reconstrucción del orden de DT-016 usa patrones sobre los comandos de la sesión; se revisó a mano en las 12 celdas.
- Los valores de cobertura de DT-011 y DT-012 son **autoinformados** en `DELIVERY.md`, no re-ejecutados. Los informes de cobertura de cada sesión quedaron en carpetas temporales y no se conservaron, así que **no se pueden reconstruir ni verificar de forma independiente**. Tampoco se puede comprobar el resultado de Python en Sonnet R1 S02.
- DT-013 se reconstruye de la salida de las sesiones, que a veces está recortada: muestra qué archivos midió cada pasada visible, no el informe completo.
- V1 y V2 no midieron cobertura de cambios, así que no hay contraste.
- Ninguna de estas revisiones aísla el efecto individual de una regla.

## 5. T01–T12 (D-05.1)

La aceptación agrupada por categoría pasa por igual en todos los tratamientos, salvo T06/T10 por e3. V3 cita las categorías en `DELIVERY.md` en 3/4 celdas. El ajuste de proporcionalidad (aplicarlas sólo a las reglas cambiadas) corresponde a D-05, no a cada categoría.

| ID | Categoría | Aceptación V3 | Clase | Qué se propone |
|---|---|---|---|---|
| T01 | Camino exitoso | 7/7 en 4/4 | **P** | — |
| T02 | Entradas inválidas | 46/46 en 4/4 | **P** | — |
| T03 | Particiones de equivalencia | 33/33 en 4/4 | **P** | — |
| T04 | Valores límite | 11/11 en 4/4 | **P** | — |
| T05 | Combinaciones de reglas | 12/12 en 4/4 | **P** | — |
| T06 | Estados y transiciones | 4/5 · 4/5 · 5/5 · 5/5 (e3) | **P-A** | Incluir los estados de disponibilidad de los formularios de UI y verificarlos por nombre accesible |
| T07 | Errores y excepciones | 4/4 en 4/4 | **P** | — |
| T08 | Invariantes y efectos | 27/27 en 4/4 | **P** | — |
| T09 | Regresión | 7/7 en 4/4 | **P** | — |
| T10 | Contrato e integración | 4/5 · 4/5 · 5/5 · 5/5 (e3) | **P-A** | Contrato de UI por nombre accesible exacto, no por subcadena |
| T11 | Autorización y aislamiento | Sin usuarios ni tenants | **N/A** | — |
| T12 | Concurrencia e idempotencia | 2/2 en 4/4 | **P** | — |

## 6. Transversales (fuera de los ID)

| Elemento | Evidencia | Clase | Qué se propone |
|---|---|---|---|
| §0.3–0.4 Proporcionalidad y flujo de trabajo | Cumplimiento parcial: V3 aplicó T01–T12, cobertura y `checks.sh` completos en un caso de baja complejidad, contra su propio principio de proporcionalidad. Factor de tokens en S01 ×4,2 en Sonnet | **P-A** | Perfil "ligero" para casos de baja complejidad: pruebas T1 dirigidas durante el trabajo y batería completa una sola vez antes de la entrega ([07 §A.2](07-recomendaciones.md#a-sobre-los-guidelines-en-experimentación-no-canónicos)) |
| Canónicos bajo demanda | Las V3 de Sonnet consultaron los canónicos una vez cada una y obtuvieron 85/90 y 100/100 | **R** | Experimentar con la tarjeta sola frente a la tarjeta más los canónicos |
| Estilo visual de la UI ([05 §8](05-efectividad-guidelines.md#8-observación-exploratoria-estilo-visual-de-la-interfaz)) | Fuera del marco; en Sol, menos ornamento con más guidelines (post hoc) | — | Sin propuesta de regla. Vigilar en el piloto si la UI importa |

## 7. Resultado: contenido propuesto de v1.0 y camino a v1.1

| Clase | Canónicos | DT | T | Destino |
|---|---:|---:|---:|---|
| P | 16 | 23 | 9 | v1.0, texto vigente |
| P-C | 2 | 6 | 0 | v1.0, con la corrección aplicada antes de publicar |
| P-A | 3 | 2 | 2 | v1.0, texto vigente; ajuste validado en v1.1 |
| R | 8 | 3 | 0 | Guía no normativa; experimento propio |
| X | 0 | 3 | 0 | Retirar o sustituir antes de v1.0 |
| N/A | 0 | 5 | 1 | Sin cambio de estado |
| **Total** | **29** | **42** | **12** | |

**v1.0 (propuesta):** 21 canónicos, 31 DT y 11 categorías T normativos. Se distribuye como en V3 (tarjeta de instrucciones, perfil, configuración DT y canónicos de referencia), con las correcciones previas de los 8 elementos P-C y de los 3 X. Se resumen en seis cambios, todos mecánicos y verificables sin experimento:

1. **Registro acumulado de señales y decisiones** (ENG-03, DT-001/002): que no se sobrescriba entre entregas. Fijar un único instrumento de complejidad.
2. **Motivo verificable en cada supresión** (DT-025, DT-038): chequeo en `checks.sh`.
3. **Auditoría de dependencias con red en S00 o CI** (DT-036, ENG-06): resuelve la contradicción con "block".
4. **Sustituir DT-010** por una comprobación de enlaces sin dependencias vulnerables. Verificar con `npm audit`/`pip-audit` limpios en el template.
5. **Fusionar DT-003 y DT-033** o retirarlos.
6. **Medir todo el alcance crítico** (DT-013): todas las rutas declaradas, cifra separada de la ordinaria y validación del setup con varios archivos de cobertura distinta (§4.1).

La revisión conjunta añadió la **corrección 8** el 2026-12-14 a partir del [informe 13](13-analisis-externo-sonarcloud-snyk.md). Antes de congelar el setup, se auditan sus scripts, su configuración y todas sus dependencias mediante análisis estático y de dependencias. Las clases se conservan.

**Reconciliación de los DT normativos.** Esta clasificación promueve 31 DT (23 P, 6 P-C y 2 P-A). GGE v1.0 tiene 33 DT normativos. La diferencia corresponde a dos DT de clase X que permanecen corregidos o sustituidos conforme a los criterios de la clase.

| Estado en v1.0 | N | Procedencia en esta clasificación |
|---|---:|---|
| Normativo | 23 | Los 23 P |
| Normativo (corregido) | 7 | Los 6 P-C (DT-001, 002, 013, 025, 036, 038) y DT-010 (X): se sustituye la herramienta y la regla exige un comprobador sin dependencias vulnerables |
| Normativo (ajuste en validación) | 2 | Los 2 P-A (DT-015, 023) |
| Normativo (sustituido) | 1 | DT-003 (X): una sola comparación con la línea base que absorbe DT-033 |
| **Subtotal normativo** | **33** | 31 promovidos + 2 X conservados con su corrección |
| Experimental | 8 | Los 3 R (DT-021, 034, 039) y los 5 N/A (DT-006, 007, 024, 041, 042) |
| Retirado | 1 | DT-033 (X); su ID no se reutiliza |
| **Total** | **42** | |

La clase P-C de DT-013 cambia su estado de normativo a normativo corregido y conserva los totales.

**v1.1 (ajustes de eficacia a validar):** D-05/DT-015 (suficiencia sobre volumen), D-07/D-09 (propietario único verificado), T06/T10/DT-023 (contrato de UI por nombre accesible) y §0.3–0.4 (perfil ligero).

**Optimizaciones de consumo (opcionales, no cambian la clase):** ENG-06/DT-011–014 (una ejecución completa antes de la entrega), ENG-03 (listas T01–T12 recortadas) y la frecuencia de SEC-03. Se informan con su factor antes y después de aplicarlas.

**Cómo promover las mejoras.** Cada ajuste se valida frente a v1.0 con la regla del protocolo, sin umbrales nuevos:
- no debe haber deterioro ≥ 5 puntos en R01 /90, D4 /25 ni R02 /100;
- se informa el factor de consumo resultante frente a v1.0 y frente a V2, como referencia para el evaluador; no es condición de promoción.

La ablación de [07 §A.1](07-recomendaciones.md#a-sobre-los-guidelines-en-experimentación-no-canónicos) (tarjeta, tooling, canónicos) es el diseño natural para hacerlo.

**Reevaluaciones pendientes (R):**
- RF-02–RF-05 y DT-034: un caso con refactorización explícita.
- SEC-01, SEC-02, SEC-04, SEC-05 y DT-039: un caso con superficie de seguridad material (usuarios, autorización, datos sensibles).
- DT-021: fronteras declaradas por defecto.
- Canónicos bajo demanda: dentro de la ablación.

## 8. Decisiones humanas sobre esta propuesta

Las decisiones se tomaron en la revisión conjunta. Esta sección conserva las preguntas originales y registra su resultado.

| Pregunta original | Resultado |
|---|---|
| 1. Criterios C1–C5 y regla de clasificación | Aprobados con las precisiones de la sección 2; se conservan las seis clases |
| 2. El factor de consumo como referencia (tokens ×1,48–×3,74, USD ×1,39–×2,53, tiempo ×1,28–×2,59 frente a V2) | Aprobado como factor referencial de la promoción individual, sin excluirlo de la evaluación económica del conjunto. H-04 se mantiene no respaldada. El uso inicial en proyectos reales es controlado |
| 3. Clasificaciones que más dependen del juicio: D-08 y D-10 con evidencia de juicio; D-09 como P-A; SEC-01/02/04/05 como R y SEC-03 como P; DT-003/033 como X | Los fundamentos de cada clasificación están en las filas de la regla correspondiente. DT-011, DT-012 y DT-016: P confirmada por el investigador (2026-12-14). DT-013: P-C aprobada con su corrección de operacionalización (2026-12-15, §4.1) |
| 4. Las R en v1.0 | Guía no normativa |

**Este cierre no deja decisiones de clasificación pendientes.** La versión aprobada incorpora las clases y correcciones.

**Cambios aplicados en GGE v1.0:**
- aplicar a DT-013 la clase P-C y la corrección de §4.1;
- validar el setup con varios archivos críticos de cobertura distinta, incluido uno por debajo del objetivo, para comprobar que la herramienta no omite ninguno (§4.1);
- corregir el enlace roto que la versión hereda de v0.3 hacia `software-engineering-guidelines.md` (D-07, punto 8).

**Versión aprobada.** GGE v1.0 aplica las clases y correcciones de este informe. Las reglas R conservan carácter no normativo. El verificador público comprueba la correspondencia entre la clasificación y el estado de las reglas publicadas.
