# PoC-002 · Informe ejecutivo

**Fecha:** 2026-12-11; consolidado el 2026-12-14 con la revisión conjunta · **Estado:** aprobado por el investigador el 2026-12-15. Esta edición conserva las conclusiones técnicas y las decisiones aprobadas. 
**Alcance:** un caso de baja complejidad (reservas de salas), dos generadores (GPT-6.1 Sol High en Codex; Claude Sonnet 5.5 High en Claude Code), tres tratamientos (V1 vibe coding, V2 ingeniería convencional asistida, V3 guiada por guidelines), dos rondas: **12 implementaciones, 36 etapas**. Evaluaciones: R01 (Opus 5.5, ciega) y R02 (humana, ciega en dos fases), bloqueadas antes del desciegue (R01 2026-12-08T05:15:14Z; R02A 2026-12-10T23:01:07Z; R02B 2026-12-11T03:33:28Z; desciegue 2026-12-11T03:35:16Z).

## Conclusiones aprobadas por la revisión conjunta (leer primero)

Son interpretaciones técnicas aprobadas sobre la evidencia, no veredictos nuevos. Los veredictos experimentales del [informe 04](04-hipotesis-y-veredictos.md) no cambian; el 04 muestra al lado de cada uno el pronunciamiento técnico aprobado. Los informes enlazados documentan sus fundamentos y límites.

| Tema | Conclusión aprobada |
|---|---|
| Alcance | Mejoras materiales y consistentes de GGE sobre la ingeniería asistida convencional en aplicaciones web de baja complejidad en Python y TypeScript, dentro del alcance experimental. No equivale a significancia estadística ni a una demostración de adopción general |
| PoC-001 y PoC-002 | PoC-002 confirma y amplía el resultado favorable de PoC-001: cinco contrastes acumulados con mejora material de calidad y mejores valoraciones humanas. No se agregan en una estimación única |
| V1 (Vibe Coding) | Genera software funcional de baja complejidad rápido y barato, pero con deficiencias recurrentes de modularidad, encapsulamiento, duplicación de reglas, documentación y mantenibilidad. Eso no basta para el software empresarial sostenible |
| V2 (stack formal) | Mejora la estructura, la complejidad de funciones, el diagnóstico y la disciplina de verificación frente a V1, pero las herramientas no garantizan una mejora integral del diseño |
| V3 (GGE) | Sobre un stack formal, la calidad de ingeniería media R01 (/90, sin D6) sube 17,4 %, el total medio R01 (/100, con D6) sube 8,8 % y la valoración humana media R02 (/100) sube 30,2 %, con mejora material en los cuatro contrastes. Las mejoras más claras: comprensibilidad, mantenibilidad correctiva y evolutiva, localización del impacto, documentación de interfaces y organización del código |
| Modelos | GGE orienta a modelos de distintos proveedores, con distinta intensidad, estabilidad y consumo |
| Complejidad | Menor complejidad por función, sin garantía de menor complejidad global. Encapsulamiento y propiedad única de las reglas requieren atención |
| Evaluación | La evaluación por IA y la humana se complementan; la de IA no sustituye a la humana |
| Autonomía humana | GGE mejora las condiciones para comprender y evolucionar el código, pero no garantiza mantenerlo sin asistencia; el objetivo es un uso estratégico de la IA |
| Seguridad | Las herramientas, configuraciones y scripts del setup pueden introducir riesgos propios. Se decidió la corrección 8 de v1.0 |
| Estilo visual | Los guidelines deben acompañarse de una especificación UX/UI del producto; una extensión visual de GGE queda como línea futura |
| Herramientas deterministas | Evidencia objetiva y complementaria, con configuración validada y revisión contextual |
| Consumo | Mejor calidad a cambio de más consumo: frente a V2, tokens +138,8 %, costo de referencia +87,7 % y tiempo +71,0 % (totales exactos de las cuatro implementaciones). H-04 sigue no respaldada; el consumo se contrasta con el valor de ingeniería |
| Economía | Costo fijo de preparación (S00, USD 8,4–8,6) amortizable por stack y costo variable de USD 1,49 por implementación: indicios favorables, que requieren una evaluación del ciclo de vida completo |
| Operacionalización | La efectividad depende de los lineamientos y de su operacionalización por stack; separarlos permite la independencia tecnológica |
| Evolución | Optimizar el consumo con validación experimental; promover reglas por fundamento, cumplimiento, resultado y efectos adversos; evolucionar el estándar de forma incremental |
| Definición | GGE es un marco instructivo de ingeniería asistida por IA, con lineamientos versionados y operacionalizados, orientado a software comprensible y sostenible por humanos |
Los porcentajes de consumo se calculan sobre los totales exactos de [`data/consolidated.json`](data/consolidated.json). El cálculo usa los cuatro pares V3/V2 y redondea sólo el resultado final.

## 1. Resultados experimentales principales

1. **Las 12 implementaciones cumplen el veredicto mínimo de calidad de ingeniería**, incluidas las cuatro V1. `verify.py` comprueba explícitamente las cuatro condiciones de la rúbrica en cada celda: se ejecutaron y pasaron todas las pruebas críticas que aplican a cada etapa (10 en S01; 14 en S02 y S03) y los 7 controles de runtime; ninguna revisión R01 ni el registro R02 dejan un defecto crítico en el producto entregado (el único crítico registrado es el defecto inyectado en S03-baseline, corregido en S03); y ningún D1–D5 ni H1–H4 baja de 2. Varias quedan justo en el umbral: D2 = 2 en 7 celdas y algún H = 2 en 7 celdas (con solapamiento). En este caso, la generación muy delegada alcanza el mínimo, sin margen holgado.
2. **V3 supera materialmente a V2 en los cuatro pares emparejados** (generador × ronda), según la regla del protocolo: al menos +5 puntos de calidad R01 /90, sin deterioro de 5 o más en D4 ni en R02. Los Δ R01 son +6,25, +6,25, +22,5 y +11,25. R02 va en la misma dirección (+18,75, +25, +31,25, +6,25) y D4 no se deteriora (+6,25 en tres pares y 0 en uno).
3. **La ganancia no es eficiente según D6.** El ratio de tokens V3/V2 es 1,48 (Sol R1), 1,94 (Sol R2), 3,74 (Sonnet R1) y 2,75 (Sonnet R2). Ningún par queda en la banda de adopción provisional (≤ 1,10). Según la regla de decisión, Sol R1 requiere justificación costo-beneficio, Sol R2 y Sonnet R2 una revisión dirigida, y Sonnet R1 no es apto para adopción general salvo justificación excepcional. Con la regla original de D-003, el D6 de Sonnet es **no determinable**; la revisión conjunta mantiene la regla revisada como principal y la original como sensibilidad. El tiempo de implementación agregado de V3 es +71,0 % frente a V2.
4. **V2 no mejora de forma consistente a V1.** Su Δ R01 es −2,5, 0, 0 y +6,25, y R02 sólo mejora en un par (+43,75, Sonnet R2). Además consume entre 1,24 y 2,23 veces más tokens. En este caso, la ingeniería convencional prescrita no muestra un beneficio sistemático sobre V1. El veredicto experimental es "no respaldada"; el pronunciamiento técnico es "respaldada parcialmente", porque V2 sí mejora propiedades específicas (complejidad máxima, tamaño de archivo, diagnóstico) sin una mejora integral consistente ([04](04-hipotesis-y-veredictos.md)).
5. **La dirección del efecto de V3 se reproduce en ambos generadores y ambas rondas.** Las magnitudes no se comparan entre generadores, por la afinidad Opus–Sonnet y porque los entornos nativos son distintos. V3 es lo más estable entre rondas (Sonnet 85/85; Sol 73,75/68,75), mientras que V1 y V2 varían más.
6. **R01 y R02 concuerdan en la dirección**, con ρ de Spearman de 0,78 entre calidad R01 y R02 (descriptivo, n = 12). Discrepan en la **seniority estimada**: R01 da autonomía de nivel junior (d = 4) a ambas V3 de Sonnet, mientras que el evaluador humano juzga **semi senior** las 12 implementaciones. Ninguna alcanza, según la estimación de R02, el objetivo junior. Son estimaciones: ningún desarrollador junior ejecutó tareas reales de mantenimiento, así que la autonomía junior **demostrada** no es determinable con este diseño. La única tarea real fue el diagnóstico ciego de la Fase A, en la que el evaluador localizó el defecto en 12/12.
7. **Hay un efecto adverso atribuible al bundle V3.** Las cuatro V3 contienen 9 dependencias de desarrollo con advertencias moderadas, introducidas por `remark-cli`/`remark-validate-links` (DT-010), mientras que V1 y V2 tienen 0. La auditoría que debía detectarlas (DT-036) no pudo ejecutarse sin red durante la implementación. La versión v1.0 corrige ambas reglas, y la corrección 8 extiende la auditoría del setup a sus scripts, configuración y dependencias ([informe 13 §6.1](13-analisis-externo-sonarcloud-snyk.md#61-conclusiones-de-la-revisión-conjunta)).
8. **Los guidelines tampoco evitaron el defecto funcional mayor.** El fallo de UI de S02 (`test_e3`, "Schedule room") aparece en 8 de 12 celdas, entre ellas las dos V3 de Sol. Con la evidencia existente, 5 celdas incumplen el requisito de nombre accesible (incluidas las dos V3 de Sol) y 3 fallan por aspectos que los requisitos no fijaban (texto de las opciones, disponibilidad del formulario de excepciones). El resultado no se modifica y ninguna celda tiene fallos críticos ([10](10-resolucion-hallazgos-revision.md#rev-05--clasificación-del-fallo-e3)).
9. **Cumplimiento no es efectividad.** Las métricas exploratorias por guideline ([08](08-matriz-metricas-guidelines.md), [05 §7](05-efectividad-guidelines.md#7-métricas-por-guideline-complemento-exploratorio)) muestran que V3 cumple con claridad lo que se puede medir: docstrings públicos 80–100 % (V1/V2 0–28 %), textos de UI en recursos 4/4 (V1 0/4, V2 0/4) y menos funciones largas en TS en Sonnet. También que verifica mucho más: 174–185 ejecuciones de verificación por celda frente a 84–124 en V2. Un resultado favorable, reconstruido después desde los eventos: el orden "prueba que falla antes de corregir" (DT-016) se cumple en V3 4/4, V2 3/4 y V1 2/4 ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016)). Es cumplimiento observado, no contribución causal de la regla: Sol cumple en sus seis celdas, la diferencia está sólo en Sonnet y las 12 celdas corrigen el defecto. Pero la complejidad máxima en Python no es menor que en V2, la cobertura total Python es igual en los tres tratamientos y el diseño sólo permite atribuir la diferencia al bundle, no a cada guideline.
10. **Validez.** La muestra es muy pequeña (n = 2 por celda), así que no hay base para atribuir significancia estadística. Hay un único evaluador humano, que además es autor de los guidelines, con **descegado residual demostrado**: acertó el tratamiento en 4 de 5 identificaciones explícitas. La evidencia de R02 a favor de V3 debe leerse con esa reserva. La revisión conjunta la aceptó con estas limitaciones, sin repetirla, y recuerda que la investigación no descansa sólo en ella: también la sostienen R01 independiente, la aceptación objetiva, las métricas y el análisis externo.
11. **Evidencia externa complementaria.** Un análisis con SonarQube Cloud y Snyk de seis implementaciones publicadas, con plan preregistrado, sostiene las dos expectativas registradas (E2 con magnitud mínima). No es una réplica experimental ni demuestra superioridad generalizada, y muestra que el setup V3 aporta sus propios riesgos de herramientas, dependencias y scripts ([13](13-analisis-externo-sonarcloud-snyk.md)).

![R01 calidad](figures/fig1-r01-calidad.svg)
![V3 vs V2: ganancia y consumo](figures/fig3-ganancia-vs-consumo.svg)

## 2. Pares V3 vs V2 (contraste principal)

| Grupo | ΔR01 /90 | ΔD4 /25 | ΔR02 /100 | Ratio tokens (D6) | Ratio USD | Δ tiempo | Lectura según el protocolo |
|---|---:|---:|---:|---:|---:|---:|---|
| Sol · R1 | +6,25 | +6,25 | +18,75 | 1,48 | 1,39 | +43,9 % | Ganancia material; consumo 1,10–1,50 → **requiere justificación costo-beneficio** |
| Sol · R2 | +6,25 | +6,25 | +25,00 | 1,94 | 1,48 | +28,4 % | Ganancia material; 1,50–3,00 → **revisión dirigida** |
| Sonnet · R1 | +22,50 | +6,25 | +31,25 | 3,74 | 2,53 | +159,1 % | Ganancia material; ≥ 3,00 → **no apto para adopción general** salvo justificación excepcional (D6 NE con la regla original) |
| Sonnet · R2 | +11,25 | 0,00 | +6,25 | 2,75 | 1,95 | +142,2 % | Ganancia material; 1,50–3,00 → **revisión dirigida** (D6 NE con la regla original) |

## 3. Medias por tratamiento (descriptivas; no sustituyen a los pares)

| | V1 | V2 | V3 |
|---|---:|---:|---:|
| R01 calidad /90 | 65,6 | 66,6 | 78,1 |
| R02 /100 | 56,3 | 67,2 | 87,5 |
| Tokens por implementación (M) | 2,42 | 3,80 | 9,07 |
| USD de referencia por implementación | 1,30 | 1,70 | 3,18 |
| Tiempo de implementación (min) | 15,3 | 20,7 | 35,4 |
| Autonomía "independent" estimada por R02 | 1/4 | 3/4 | 2/4 |

## 4. Balance económico

Consolidado hasta el último punto de control medible (2026-12-11 17:22 UTC); detalle en el [informe 02 §12](02-informe-tecnico.md#12-balance-económico-y-operativo) y en [`data/economics/`](data/economics).

- **Implementación (generadores):** 61,2 M tokens procesados y USD 24,74 de referencia, en 4 h 46 min de tiempo de etapa.
- **Costo total del ciclo:** unos 323 M tokens y **USD 142 de referencia** (cota inferior). Incluye preparación y S00, preflight, implementaciones, orquestación, R01, preparación y soporte de R02, desciegue, análisis, mediciones complementarias y cierre documental. Los generadores son alrededor del 17 % del total.
- **Sobrecosto de V3 frente a V2:** USD 5,95 en las cuatro implementaciones, alrededor de USD 1,49 por implementación. El S00, exclusivo de V3, se hizo en la misma sesión que la preparación compartida y no se midió por separado. Por evidencia de actividad se estima en alrededor de una cuarta parte de los USD 36,72 de preparación: USD 8,4–8,6, con cotas de 4,9 a 16,0. Es un costo fijo por stack, no por implementación ([12 §3](12-lineamientos-deterministas.md#3-costo-de-preparación-de-v3-s00-separado-del-costo-de-implementación)).
- **Desembolso real:** suscripciones ChatGPT Plus y Claude Pro. El costo marginal dentro de la cuota es nulo, y la restricción real fue el **tiempo calendario**: 22 h 47 min de implementación con 17 h 22 min de esperas. De ellas, 7 h 23 min fueron por cuota, 1 h 30 min por validez del token de autenticación y 8 h 29 min por otros motivos (sobre todo 7 h sin reanudar tras el reinicio de cuota de Codex y 1 h de suspensión del host).
- **Esfuerzo humano medido:** 297 min netos de diagnóstico en la Fase A de R02. La Fase B, las aprobaciones y la revisión de informes no se cronometraron.
- **Cifras parciales:** tokens del preflight, tiempo de los operadores Codex, parte de S00 (estimada, no medida) y esfuerzo humano fuera de la Fase A (informe 02 §12).

## 5. Decisiones de la revisión conjunta

| Pregunta planteada en este informe | Decisión aprobada |
|---|---|
| 1. Leer la regla de decisión par a par | Se conservan los veredictos experimentales par a par y se añaden los pronunciamientos técnicos en el [informe 04](04-hipotesis-y-veredictos.md) |
| 2. Sensibilidad de D6 para Sonnet | Regla revisada como principal y original como sensibilidad; D-003 sigue siendo una desviación analítica material |
| 3. Peso de R02 | Se acepta con sus limitaciones, sin repetirla; se reconocen R01 y las mediciones complementarias |
| 4. Ajustes de los guidelines | El [informe 11](11-clasificacion-promocion-guidelines.md) documenta los criterios y las clases incorporadas en GGE v1.0. Las demás oportunidades quedan como líneas abiertas, sin nuevas PoC comprometidas |

**Decisiones del investigador en la consolidación ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016)):**
- **2026-12-14:** P confirmada para DT-011, DT-012 y DT-016.
- **2026-12-15:** P-C aprobada para DT-013, porque la medición del setup con varias rutas críticas medía sólo la última. La corrección se aplica en GGE v1.0; el setup experimental sigue congelado.
- **2026-12-15:** aprobado el contenido en español de este conjunto de informes, que se conserva como original de la traducción al inglés .

No queda ninguna decisión pendiente en este conjunto de informes. La v1.0 se aprobó por separado, en la revisión técnica (2026-12-15); su publicación y su adopción productiva son decisiones aparte.

Documentos: [02 técnico](02-informe-tecnico.md) · [03 matriz](03-matriz-consolidada.md) ([CSV](03-matriz-consolidada.csv)) · [04 hipótesis](04-hipotesis-y-veredictos.md) · [05 guidelines](05-efectividad-guidelines.md) · [06 lecciones](06-lecciones-aprendidas.md) · [07 recomendaciones](07-recomendaciones.md) · [08 métricas por guideline](08-matriz-metricas-guidelines.md) · [10 resolución de hallazgos](10-resolucion-hallazgos-revision.md) · [11 clasificación de guidelines](11-clasificacion-promocion-guidelines.md) · [12 lineamientos deterministas](12-lineamientos-deterministas.md) · [13 análisis externo](13-analisis-externo-sonarcloud-snyk.md)
