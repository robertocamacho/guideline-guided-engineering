# 04 · Matriz de hipótesis y veredictos — PoC-002

**Origen de las hipótesis.** El protocolo ([00-experimental-protocol.md](../methodology/00-experimental-protocol.md), "Research design" y "Decisions and reporting") formula preguntas y reglas de decisión, no hipótesis numeradas. Las hipótesis de esta matriz se derivan literalmente de ese texto. Los umbrales aplicados son los congelados en el protocolo y en [03-evaluation-rubrics.md](../methodology/03-evaluation-rubrics.md); **no se ha redefinido ninguno** después de ver los resultados.

**Categorías de veredicto:**
- **Respaldada:** la evidencia cumple el criterio en todos los pares o celdas aplicables.
- **No respaldada:** la evidencia no lo cumple.
- **Inconclusa:** evidencia mixta o discordante.
- **No determinable:** falta evidencia, o un componente es NE.

Ningún veredicto implica significancia estadística. Con n = 2 rondas por celda, una regla aplicada en 4 pares de 4 es una consistencia descriptiva, no una inferencia.

**Veredictos y pronunciamientos.** La matriz separa dos juicios:
- el **veredicto experimental** aplica los umbrales congelados y es el resultado de la PoC. No se ha cambiado ninguno;
- el **pronunciamiento técnico** lo aprobó la revisión conjunta. Expresa el alcance real de la evidencia, sus implicaciones y las oportunidades de mejora.

El pronunciamiento no es una regla nueva aplicada a la PoC de forma retroactiva, ni sustituye al veredicto. Donde difieren (H-05 a H-13), el veredicto experimental es el que se cita como resultado de la PoC. En los contrastes secundarios (H-05, H-06), el umbral de +5 sobre R01 /90 es una referencia tomada del contraste principal; el pronunciamiento conserva esa lectura y señala además las mejoras específicas observadas.

## Matriz

| # | Hipótesis (derivada del protocolo) | Criterio preestablecido | Evidencia (ver informe 02 y matriz 03) | Veredicto experimental (original) | Pronunciamiento técnico de la revisión conjunta |
|---|---|---|---|---|---|
| H-01 | La generación muy delegada (V1) alcanza la calidad mínima de ingeniería | Veredicto mínimo: escenarios esenciales, 0 críticos, D1–D5 ≥ 2, H1–H4 ≥ 2 | 4/4 V1 satisfactorias, con las cuatro condiciones comprobadas por `verify.py` (pruebas críticas esperadas ejecutadas y superadas, sin defecto crítico de R01 ni de R02 en el producto entregado, D y H ≥ 2). V1 queda en el umbral en D2 (4/4) y en H (4/4 con algún H = 2); 2/4 tienen el defecto mayor `e3` | **Respaldada** (en este caso; margen mínimo) | Respaldada dentro del alcance. Ser funcional no equivale a ser sostenible para uso empresarial |
| H-02 | Todas las implementaciones alcanzan la calidad mínima | Igual | 12/12 satisfactorias (mismas comprobaciones que H-01) | **Respaldada** | Respaldada: 12/12 satisfactorias según el mínimo experimental; no es una certificación empresarial |
| H-03 | V3 mejora materialmente sobre V2 (contraste principal) | ≥ +5 en R01 /90, sin deterioro ≥ 5 en D4 /25 ni en R02 /100 | Pares: +6,25 / +6,25 / +22,5 / +11,25. ΔD4 ≥ 0 y ΔR02 > 0 en los 4 | **Respaldada** (4/4; R02 con reserva por descegado) | Respaldada: mejora material en 4/4 contrastes, sin deterioro de D4 ni de R02 |
| H-04 | La mejora de V3 no exige consumo desproporcionado | Con ganancia material: D6 r ≤ 1,10 respalda la adopción provisional | r = 1,48 / 1,94 / 3,74 / 2,75. Ningún par ≤ 1,10 | **No respaldada** | No respaldada con los umbrales experimentales. Optimizar el consumo y evaluar el costo-beneficio en el ciclo completo |
| H-04s | Igual que H-04, con la regla original de D-003 (herramienta rechazada = incidencia) | D6 NE si el grupo no es comparable | Sonnet R1 y R2: NE. Sol: igual que H-04 | Sol: **No respaldada**. Sonnet: **No determinable** | Se conserva íntegra como sensibilidad |
| H-05 | V2 mejora sobre V1 | Contraste secundario. Se aplica la misma regla material (≥ 5 /90) como referencia | ΔR01: −2,5 / 0 / 0 / +6,25. ΔR02: 0 / 0 / 0 / +43,75. Tokens ×1,24–2,23 | **No respaldada** (1/4) | **Respaldada parcialmente:** mejora propiedades específicas y la disciplina de verificación, sin una mejora integral material y consistente |
| H-06 | V3 mejora sobre V1 | Igual | ΔR01: +3,75 / +6,25 / +22,5 / +17,5 (3/4 ≥ 5). ΔR02: +18,75 / +25 / +31,25 / +50. Tokens ×2,03–6,14 | **Inconclusa** (3/4 en R01; 4/4 en R02) | **Respaldada:** mejora material de la calidad integral en 3/4 y de D4 y R02 en 4/4 |
| H-07 | El efecto V3 vs V2 es consistente entre generadores | Misma dirección dentro de cada generador. Magnitudes no comparables (afinidad, entornos nativos) | Dirección positiva en ambos generadores (4/4) | Dirección: **Respaldada**. Magnitud: **No determinable** por diseño | **Respaldada:** efectividad consistente en los dos entornos estudiados; no se requiere igualdad de magnitudes |
| H-08 | Los resultados se reproducen entre R1 y R2 | Misma dirección de los contrastes y estabilidad descriptiva | V3 > V2 en ambas rondas de cada generador. V3 estable (Sonnet 85/85; Sol 73,75/68,75). V1 y V2 varían más (Sonnet V2: 62,5 → 73,75 en R01; 68,75 → 93,75 en R02). Consumo R2/R1 por celda entre 0,67 y 1,38 | Dirección: **Respaldada**. Magnitud: **Inconclusa** | **Respaldada:** el efecto favorable se reproduce en ejecuciones independientes; la magnitud varía |
| H-09 | V3 mejora la mantenibilidad percibida por humanos (R02) | Sin deterioro ≥ 5 en R02; dirección | ΔR02 V3–V2: +18,75 / +25 / +31,25 / +6,25 | **Respaldada con reserva** (un evaluador; descegado residual 4/5) | **Respaldada**, con sus limitaciones metodológicas explícitas y en complemento con R01 y las medidas objetivas |
| H-10 | Las implementaciones son mantenibles por un desarrollador junior de forma autónoma | Rúbrica: seniority esperada (objetivo junior) y autonomía | **Estimada** por los evaluadores. R02: semi senior en 12/12; "independent" en V1 1/4, V2 3/4, V3 2/4. R01 (d): 4 sólo en las dos V3 de Sonnet. **Demostrada:** ningún desarrollador junior ejecutó tareas de mantenimiento. La única tarea real fue el diagnóstico de la Fase A, hecho por el evaluador (localización correcta en 12/12) | Estimación: **No respaldada** según R02; R01 y R02 **discordantes**. Autonomía junior demostrada: **No determinable** (no medida) | **Potencial favorable, pendiente de validación** mediante entrenamiento dirigido y tareas reales |
| H-11 | V3 reduce la dificultad de diagnóstico | R01 D4(a) y H2; tiempo de diagnóstico de la Fase A | D4(a) = 4 en 4/4 V3, 4/4 V2 y 1/4 V1. H2 V3 > V2 en 3/4. El fallo se localizó en 12/12 casos. El tiempo está confundido por el orden y el aprendizaje (mismo tipo de defecto; V1 ocupó las posiciones 1 y 2) | Dificultad: **Inconclusa**. Efecto en el tiempo: **No determinable** | **Respaldada parcialmente:** comprensión, localización y diagnóstico favorables, sin demostrar ahorro de tiempo |
| H-12 | V3 no deteriora la seguridad ni la robustez | 0 defectos críticos y escenarios esenciales; auditoría de dependencias | 0 críticos y runtime correcto en 12/12. V3: 9 advertencias moderadas en dependencias de desarrollo; V1 y V2: 0 | **Inconclusa** (producto equivalente; regresión en la cadena de suministro de desarrollo introducida por V3) | **Robustez satisfactoria; seguridad del entorno de ingeniería mejorable**, con correcciones identificadas (entre ellas la corrección 8) cuya eficacia falta verificar |
| H-13 | V3 no penaliza de forma desproporcionada el tiempo de implementación | Sin umbral en el protocolo (sólo se informa) | +28 % a +159 % frente a V2 | **No determinable** frente a un umbral (se informa como costo) | **Mejorable en eficiencia temporal:** el tiempo aumenta (agregado V3/V2 +71,0 %) sin un umbral que permita juzgar desproporción |
| H-14 | R01 y R02 concuerdan | Informar acuerdos y discrepancias, sin promediar | ρ = 0,78 (calidad R01 vs R02) y ρ = 0,88 (D4 vs H2), descriptivos. Coinciden en la dirección V3 > V2 en 4/4. Discrepan en seniority y en celdas concretas (informe 02, §6) | **Respaldada** en dirección; con discrepancias documentadas | Respaldada en dirección. No se promedian los evaluadores ni se ocultan las discrepancias |

## Regla de decisión del protocolo, aplicada par a par

| Par | ¿Ganancia material? | ¿Deterioro D4 o R02 ≥ 5? | D6 r | Resultado del protocolo |
|---|---|---|---:|---|
| Sol R1 | Sí (+6,25) | No | 1,48 | Ganancia material con 1,10 < r ≤ 1,50 → **requiere justificación costo-beneficio** |
| Sol R2 | Sí (+6,25) | No | 1,94 | 1,50 < r < 3,00 → **revisión dirigida** |
| Sonnet R1 | Sí (+22,5) | No | 3,74 | r ≥ 3,00 → **no apto para adopción general** salvo justificación excepcional. Regla original de D-003: **D6 NE → conclusión condicional o inconclusa** |
| Sonnet R2 | Sí (+11,25) | No | 2,75 | **Revisión dirigida**. Regla original de D-003: **NE → condicional o inconclusa** |

**Lectura agregada**, presentada después de los pares y sin reglas nuevas: los cuatro pares tienen ganancia material y ninguno cumple la condición de consumo para la adopción provisional. Tres de cuatro caen en revisión dirigida o peor. La evidencia apunta a **revisión dirigida del bundle V3 para reducir consumo**, no a su adopción. Con la regla original de D-003, la mitad de los pares queda condicional o inconclusa.

## Sensibilidad de D6 para Sonnet

**Decisión de la revisión conjunta.** La regla revisada de D-003 es la principal y la regla original se informa como sensibilidad. D-003 sigue registrada como una desviación analítica material: se cambió durante la ejecución, después de la primera aparición, y no se convierte en una regla preregistrada.

| Celda | Ratio r | D6 regla revisada (aplicada) | D6 regla original | R01 /100 revisada | R01 /100 original |
|---|---:|---:|---|---:|---|
| Sonnet R1 V1 | 0,806 | 8 | NE | 70,5 | NE (calidad 62,5 /90) |
| Sonnet R1 V2 | 1,000 | 8 | NE | 70,5 | NE (62,5 /90) |
| Sonnet R1 V3 | 3,745 | 0 | NE | 85,0 | NE (85 /90) |
| Sonnet R2 V1 | 0,448 | 10 | NE | 77,5 | NE (67,5 /90) |
| Sonnet R2 V2 | 1,000 | 8 | NE | 81,75 | NE (73,75 /90) |
| Sonnet R2 V3 | 2,752 | 2 | NE | 87,0 | NE (85 /90) |

Base de la regla original: llamadas a una herramienta inexistente (`bash`), rechazadas sin ejecutarse, en Sonnet R1 V3 (S01, S02) y Sonnet R2 V2 (S02). La regla se cambió durante la ejecución (D-003), después de la primera aparición.

**Sensibilidades informativas, que no sustituyen a la regla:**
- **Por costo (USD):** la banda de Sonnet R1 V3 pasaría de "≥ 3,00" a "1,50–3,00" (ratio 2,53).
- **Por etapa:** en S03 el ratio V3/V2 de Sonnet R2 es 0,86, porque el sobrecosto se concentra en S01 (4,2 a 4,3 veces).

Ninguna de estas variantes cambia la conclusión: no hay adopción provisional.

**Comprobación.** `verify.py` (§4d–4e) recalcula la sensibilidad de D6 y los cuatro contrastes V3 vs V2 desde los datos publicados. Falla si no coinciden con esta matriz o con `data/compare.json`: intentos con herramienta rechazada por grupo, puntos D6, ΔR01, ΔD4, ΔR02, ratio y banda del protocolo. También falla si algún par alcanzara la banda de adopción provisional.
