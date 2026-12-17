# 05 · Efectividad de los guidelines (v0.3) en PoC-002

**Alcance del juicio.** V3 recibió el bundle completo: tarjeta de instrucciones (`AGENTS.md`/`CLAUDE.md`, 8,9 KB), perfil de seguridad (8,1 KB), configuración determinista (DT) y los canónicos bajo demanda (106 KB + 11 KB). El diseño **sólo aísla el efecto del bundle** (V3 vs V2). Ninguna contribución individual se aisló experimentalmente.

**Tres niveles que este informe mantiene separados:**

| Nivel | Qué afirma | Cómo se mide aquí | Qué no permite decir |
|---|---|---|---|
| **Cumplimiento** | V3 hizo lo que el guideline pide | Snapshots V3, `DELIVERY.md` y eventos; métricas de [08](08-matriz-metricas-guidelines.md) y revisión de señales (08 §6) | Que eso mejore el resultado |
| **Asociación** | Donde se cumple, los resultados (R01, R02, aceptación, consumo) son distintos | Comparación descriptiva de las 4 celdas V3 con V1/V2, dentro del bundle | Que el guideline sea la causa: otras reglas del bundle varían a la vez y n = 4 |
| **Causalidad** | El guideline produce el efecto | **No evaluable con este diseño**; sólo para el bundle completo (V3 vs V2) | — |

**Estado tras la revisión conjunta.** Las mediciones de este informe no cambian. La revisión aprobó las interpretaciones sobre complejidad local y global, mantenibilidad de las pruebas, seguridad del entorno de construcción, estilo visual, alcance de las herramientas deterministas y criterios de promoción. El [informe ejecutivo](01-informe-ejecutivo.md) resume estas conclusiones. La clasificación resultante está en el [informe 11](11-clasificacion-promocion-guidelines.md).

La matriz de cobertura del S00 ya advertía que "coverage does not mean compliance or effectiveness". El detalle por guideline (29 canónicos, DT-001–DT-042 y T01–T12) está en [08](08-matriz-metricas-guidelines.md); la sección 7 resume sus resultados. La sección 8 registra una observación fuera del marco: el estilo visual de la interfaz. Esas métricas son **exploratorias**: se midieron después del desciegue, no cambian veredictos ni umbrales y no aíslan el efecto de ningún guideline.

## 1. Efecto del conjunto (atribuible al bundle)

| Resultado | V3 vs V2 (4 pares) | Valoración |
|---|---|---|
| Calidad R01 /90 | +6,25, +6,25, +22,5, +11,25 | Favorable |
| Mantenibilidad D4 | +6,25, +6,25, +6,25, 0 | Favorable |
| Percepción humana R02 | +18,75, +25, +31,25, +6,25 | Favorable con reserva (descegado) |
| Aceptación funcional | Igual en críticos; `e3` falla en 2/4 V3 (Sol, por nombre accesible) y 4/4 V2 | Neutral a ligeramente favorable |
| Seguridad del producto | Sin diferencia: 0 defectos en todas | Inconclusa (caso de bajo riesgo) |
| Cadena de suministro de desarrollo | 9 advertencias moderadas en V3, 0 en V2 | **Desfavorable** |
| Autonomía y seniority **estimadas** (R02) | "independent": V3 2/4, V2 3/4; semi senior en todas | Sin mejora; autonomía demostrada no medida |
| Reproducibilidad | V3 la más estable entre rondas | Favorable |
| Consumo (D6) | ×1,48 a ×3,74 en tokens; ×1,39 a ×2,53 en USD | **Desfavorable** (fuera de la banda de adopción) |
| Tiempo | +28 % a +159 % | Desfavorable |

## 2. Lineamientos: cumplimiento, asociación y candidatura

Valores en el orden Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2 cuando se dan cuatro. "Asociación" es siempre descriptiva y dentro del bundle; la causalidad individual no es evaluable y no se repite en cada fila.

| Lineamiento | Cumplimiento en V3 (medido) | Asociación descriptiva con resultados | Lectura | Candidatura |
|---|---|---|---|---|
| **D-01** complejidad y longitud de funciones (DT-001/002) | **Complejidad.** Python (Radon): máximo V3 10 · 10 · 12 · 12, frente a V2 9 · 11 · 9 · 9 y V1 12–14. TS: máximo V3 8 · 8 · 9 · 9, frente a V2 8–14 y V1 11–22. **Longitud.** Función Python más larga V3 34–138 (V2 34–149; V1 164–319), con > 60 líneas en V3 1 · 0 · 0 · 1. Función TS más larga V3 60–164 (V2 145–589; V1 144–868), con > 60 líneas en V3 4 · 4 · 0 · 1 (V2 6 · 2 · 4 · 4). Las señales sobre la referencia quedaron registradas y justificadas (08 §6) | R02 H1 de V3 es 3–4, frente a 2–3; el evaluador critica los archivos y funciones grandes de V1. R01 D2 sólo mejora en Sonnet R1 | Cumplimiento: claro en longitud TS (sobre todo Sonnet) y en la cota superior; **no** hay menor complejidad Python que en V2. Asociación favorable en longitud | **Conservar** la regla de longitud. **Ajustar** el registro de señales: la justificación se pierde al sobrescribir `DELIVERY.md`; conviene un registro acumulado |
| **D-02** tamaño de archivo (DT-004/005) | Ningún archivo de producción V3 supera la referencia (Py > 800, TS > 240): 0/4. V2 1/4 y V1 3/4 en TS. El mayor archivo de producción V3 mide 265–367 líneas | El evaluador humano critica `main.tsx` de 965 líneas (Sol R1 V1) | Cumplimiento alto; asociación favorable | **Conservar** |
| **D-03/ENG-05** documentación, README y mapa de cambios | Docstrings públicos Python 80–100 % (V1/V2: 0–28 %). README de 90–155 líneas (V2: 62–78) con tablas de "dónde cambiar". **Archivo de recursos de UI presente**: V3 4/4, V2 0/4, V1 0/4. **Externalización** (heurística X41): en V3 no quedan textos visibles como literales en componentes, salvo 8 `placeholder` de formato en Sonnet R2; en V1/V2 quedan 52–93 literales por celda | R01 D3 = 4 en Sonnet V3; R01 y R02 citan los mapas del README como evidencia de navegación (D4 b = 4 en 3/4 V3) | Cumplimiento alto; asociación favorable | **Conservar** |
| **D-07** ocultación de información y fronteras | Desigual. Sonnet V3 aísla la regla en el dominio (`Slot.overlaps`, `domain.py`); Sol V3 la deja en persistencia (`Session.occupied`) o en SQL duplicado. Sin ciclos de importación en ninguna celda | Donde se cumple, R01 da D2 = 3 y D4 = 4 con a–e = 4; donde no, D2 = 2 (OHP5) | Cumplimiento irregular (juicio de R01); asociación favorable donde se cumple | **Ajustar**: exigir un propietario único y explícito de cada regla central, declarado en el README |
| **D-09** reutilización y duplicación | Sin herramienta; es una regla de juicio. Duplicación **textual** baja en las 12 celdas: 0–4 ventanas de clon, 0–24 líneas duplicadas y 0–3,9 % por lenguaje (sección 7). No detecta la duplicación **semántica** de OHP5 (solapamiento y capacidad en Python y SQL), donde vivía el defecto inyectado | R01 la señala en V1, V2 y Sol R2 V3 | No se cumplió de forma fiable en Sol R2 V3; la métrica textual no informa sobre la duplicación relevante | **Experimentar** una prueba de "propietario único" de cada regla |
| **D-05/T01–T12/ENG-04** pruebas | Volumen: **declaradas** en código 66–251 funciones Python por V3 (V2: 38–76) y 19–51 casos de frontend (V2: 8–31); **ejecutadas** con parametrizaciones 196–452 casos Python (V2: 97–169; V1: 45–174). Ratio de LOC de prueba/producción 1,10–1,25 (V2: 0,80–0,99). Regresión S03 presente en las 12. Re-ejecutadas, las suites propias pasan en 12/12. **Cobertura total** Python igual de alta en los tres tratamientos (97–100 %); ramas del frontend algo mayores en V3 (89–95 % frente a 80–87 %) | R01 D5 = 4 en Sonnet V3 y 3 en Sol V3, igual que V2. No detectó `e3` en Sol V3: sus e2e localizan la etiqueta por subcadena | Cumplimiento alto en volumen; asociación débil con calidad; costo alto | **Ajustar**: pruebas de contrato de UI por nombre accesible exacto; priorizar suficiencia sobre volumen |
| **Mantenibilidad del código de pruebas** (D-05, DT-019) | Ruff PT en pruebas: V3 0 en 4/4, V1/V2 1–16. Aserciones Python ×2 (V3 249–343, V2 109–150) | Las 6 valoraciones "with guidance" de R02 citan la necesidad de apoyo de IA para las pruebas, también en las dos V3 de Sol | Estilo consistente, pero más volumen que entender. Asociación desfavorable posible con la autonomía estimada | **Experimentar** suites más pequeñas y organizadas por regla |
| **ENG-03** evidencia de entrega (`DELIVERY.md`) | Presente en 12/12; V3 la usa para justificar señales, NOT RUN y limitaciones | R01 y R02 la usan como evidencia: rutas, comandos, limitaciones (p. ej. auditoría NOT RUN) | Cumplimiento alto; asociación favorable con la evaluabilidad | **Conservar**, recortando las listas T01–T12 a lo que cambia |
| **ENG-06/DT-011–014** cobertura y comprobaciones automáticas | `checks.sh` se ejecutó 18–24 veces por celda (4–12 subcomandos por etapa). Hubo 174–185 ejecuciones de verificación por celda (V2: 84–124; V1: 15–32). Ninguna etapa terminó con una verificación fallida. **Cobertura de código modificado:** consta, informada por el implementador, en los `DELIVERY.md` congelados de las cuatro V3 (valor en 9 de 12 etapas, 95–100 %; [11 §4.1](11-clasificacion-promocion-guidelines.md)). No se re-ejecutó de forma uniforme; la medida de esta tabla es cobertura total | La cobertura no sube ratings (por diseño de la rúbrica). Probable motor del sobrecosto de S01/S02, no aislado | Cumplimiento alto; asociación nula con calidad y desfavorable con costo | **Ajustar**: batería completa y cobertura una sola vez antes de la entrega |
| **DT-010** validez de referencias (remark) | Implementado | Introdujo 9 dependencias con advertencias moderadas en las 4 V3. El vínculo es mecánico: son los paquetes que añade la configuración S00 de DT-010 | Efecto adverso trazable a su configuración | **Retirar o sustituir** por una comprobación sin dependencias vulnerables. Validar `npm audit` del template en S00 |
| **DT-036** dependencias vulnerables | Parcial por diseño: NOT RUN sin red, informado como exige la instrucción | No detectó lo que introdujo DT-010; la auditoría post-congelación del operador sí | El bundle no puede cumplir su propia regla en el entorno congelado | **Ajustar**: auditar el template en S00 con red y mantener la auditoría del operador como control |
| **DT-021** import-linter (condicional) | Declarado sólo en 1/4 V3 (Sonnet R1) | Sin diferencia observable con Sonnet R2 V3, que no lo declaró y obtuvo el mismo resultado | Inconclusa | **Simplificar** (opcional) o **experimentar** con fronteras declaradas por defecto |
| **DT-020/025/026/038** ciclos, capturas, promesas, patrones inseguros | Lint bloqueante. Sin ciclos ni capturas amplias en ninguna celda. SQL armado por formato de cadena (Ruff S608): V1 2 · 0 · 6 · 4, V2 0/4 y V3 sólo Sonnet R1, con 3 supresiones sin motivo escrito | No se observaron defectos de esas clases en ningún tratamiento (la aceptación de inyección pasa en 12/12) | Sin contraste observable | **Conservar** (bajo costo); exigir el motivo de cada supresión de forma verificable |
| **SEC-01…06** perfil de seguridad | Leído en S01 | V1/V2 igual de seguros en este caso de nivel Basic | Sin contraste observable | **Experimentar** en un caso con superficie de seguridad material |
| **RF-01…05, ENG-07, DT-034** refactorización y separación de cambios | Declarado en `DELIVERY.md` ("no refactoring was performed") | D4 c = 4 en 3/4 V3, frente a 1/4 V2 | Asociación favorable débil | **Conservar** |
| **§0.3–0.4 proporcionalidad y flujo** | Seguido | El sobrecosto de V3 en S01 (×4,2 en Sonnet) contradice el principio de proporcionalidad en un caso de baja complejidad | Desfavorable en costo | **Ajustar**: perfiles proporcionales por complejidad (p. ej. un modo ligero) |
| **Canónicos bajo demanda (RF-03 y otros)** | Consultados 0–4 veces por etapa (1–7 por celda: 5 · 7 · 1 · 1), casi todas en S01. Sus nombres aparecen hasta 91 veces en los eventos de una etapa, sobre todo en salidas de búsqueda | Las V3 de Sonnet, con 1 consulta cada una, obtienen 85/90 y 100/100 | Uso bajo; nada indica que el resultado dependa de su consulta (no aislado) | **Experimentar**: sólo la tarjeta frente a la tarjeta más los canónicos |

## 3. Asociaciones por guideline: hipótesis para una ablación (no efectos)

1. **La coincidencia más clara**: propietario único de la regla, mapa de cambios en el README y archivos y funciones TS pequeños (D-07, D-03, D-01/02). En las V3 de Sonnet se cumplen juntos y todos los indicadores son máximos. En las de Sol falla el propietario único y la mejora se limita a D4. Con n = 4 celdas y reglas que varían a la vez, es una hipótesis para aislar, no un efecto.
2. **Más pruebas y más comprobaciones no se acompañan de más calidad** en la misma proporción, pero sí de más costo. D5 de V3 es igual que V2 en Sol.
3. **Herramientas añadidas por los DT** (remark, import-linter): poco efecto observable y, en un caso, un daño trazable a su configuración en la cadena de suministro de desarrollo.

## 4. Contradicciones, redundancias y costos innecesarios

- **Contradicción:** ENG-06 dice que "high/critical vulnerabilities block", pero DT-036 informa NOT RUN sin red. El bundle no puede cumplir su propia regla en el entorno congelado y además añade dependencias con advertencias. La versión v1.0 lo corrige (correcciones 4, 5 y 8 la revisión técnica).
- **Contradicción:** la proporcionalidad (§0.3–0.4) choca con aplicar T01–T12, cobertura y `checks.sh` completos en cada iteración de un caso pequeño.
- **Redundancia:**
  - cobertura de líneas cambiadas (DT-011–014), más T01–T12, más la evidencia de `DELIVERY.md` sobre lo mismo;
  - DT-003/DT-033, parciales, que repiten métricas sin un umbral que guíe la acción.
- **Costo innecesario probable:** reiterar `checks.sh` (18–24 ejecuciones por celda) y la verificación en general (174–185 ejecuciones por celda en V3, frente a 84–124 en V2) sin efecto diferencial observable en la aceptación.

## 5. Brechas respecto del objetivo de mantenibilidad autónoma por humanos

- **Ninguna implementación alcanza el objetivo junior según la estimación de R02**: semi senior en 12/12. Es una estimación del evaluador. La autonomía **demostrada** no se midió: ningún desarrollador junior ejecutó tareas de mantenimiento, y la única tarea real (el diagnóstico de la Fase A) la hizo el evaluador.
- Los guidelines no contienen un criterio operativo de "legible por un junior", como recorridos de onboarding, ejemplos de cambio guiado o una explicación del modelo de dominio para principiantes.
- El evaluador humano penaliza de forma recurrente el **SQL embebido, los literales en duro** y la **dispersión entre frontend y backend**, también en V3 de Sol. Esos temas están poco cubiertos por reglas verificables. Los textos de UI sí quedaron externalizados en V3 (sección 7), así que los "literales" que señala R02 en V3 son de otro tipo.
- La autonomía estimada ("independent") no mejora con V3: 2/4, frente a 3/4 en V2. Las seis valoraciones "with guidance" atribuyen el apoyo necesario a las pruebas. Eso sugiere que suites extensas aumentan la carga de entendimiento.

## 6. Resumen de candidatos (sin modificar los canónicos)

| Acción | Lineamientos |
|---|---|
| Conservar | D-01 (longitud de funciones), D-02 (tamaño de archivo), D-03/ENG-05, ENG-03, RF/ENG-07, DT-020/025/026/038 |
| Ajustar | D-07 (propietario único declarado); D-05/T01–T12 (contrato de UI accesible; suficiencia frente a volumen); ENG-06/DT-011–014 (una ejecución final); DT-036 (auditoría en S00); §0.3–0.4 (perfil proporcional); señales DT-001/002 (registro acumulado de las señales aceptadas, que hoy se pierde entre etapas); supresiones inline (motivo verificable) |
| Retirar o sustituir | DT-010 tal como está configurado (remark-cli/remark-validate-links) |
| Experimentar de nuevo | D-09 con una prueba de propietario único de cada regla; suites de prueba más pequeñas; DT-021 por defecto; tarjeta sola frente a tarjeta con canónicos; SEC en un caso con riesgo material; ablación tarjeta frente a tooling |

La clasificación completa para promover una v1.0, con todos los lineamientos y criterios explícitos, está en [11](11-clasificacion-promocion-guidelines.md). Allí D-09 pasa de "experimentar" a P-A (promover y ajustar).

**Reformulado en esta revisión:** "Conservar D-01/D-02 (tamaño y complejidad)" pasa a "Conservar D-01 (longitud) y D-02". La complejidad Python de V3 no es menor que la de V2, así que no hay base para atribuirle mejora. La recomendación sobre ENG-06 se mantiene, pero ya no se apoya en la cobertura de cambios, que no es reconstruible. La revisión posterior de DT-011 encontró esa medida documentada, por etapa, en los `DELIVERY.md` congelados ([11 §4.1](11-clasificacion-promocion-guidelines.md)).

## 7. Métricas por guideline (complemento exploratorio)

Fuente: [08-matriz-metricas-guidelines.md](08-matriz-metricas-guidelines.md) y [`data/guidelines/`](data/guidelines). Cada celda muestra 4 valores en el orden Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2.

**Cómo se midió.**

- **Métricas establecidas (E):** las del protocolo, ya publicadas: aceptación, diffs, auditoría, consumo, R01 y R02.
- **Métricas exploratorias (X):** medidas sobre los 48 snapshots congelados (S01, S02, S03-baseline y S03 de las 12 celdas) y los 36 registros de eventos. Se aplicó un único instrumento a todos los tratamientos: Ruff 0.16.3, Radon 6.0.1, Pylint 4.1.5 y ESLint 9.39.5 (las versiones fijadas en V3), sin la configuración ni las supresiones de cada snapshot. Las suites propias de pruebas se re-ejecutaron sobre copias de S03, con los entornos que el harness de aceptación instaló desde cada snapshot.
- **Tipo de métrica:** *determinista* (algoritmo o herramienta fija), *heurística* (clasificación léxica o por regex, o agrupación del operador) o *cualitativa* (juicio de R01, R02 o del operador). Va en la columna "Tipo" y en el catálogo de 08.
- **Referencias, no umbrales.** Los valores > 10, > 60, > 240 y > 800 son los escritos en los propios guidelines y sólo sirven para contar. No se introducen umbrales nuevos.
- **Sin causalidad individual.** Las diferencias V3–V2 pertenecen al bundle.

### 7.1 Resultados por guideline

| Guideline | Métrica (origen; tipo) | V1 | V2 | V3 | Lectura descriptiva |
|---|---|---|---|---|---|
| D-01 / DT-001 | Complejidad máxima por función, Python, Radon (X; determinista) | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | V3 no es menor que V2 en Python; ambos por debajo de V1 |
| D-01 / DT-001 | Funciones Python con complejidad > 10, Radon (X; determinista) | 1 · 1 · 3 · 2 | 0 · 1 · 0 · 0 | 0 · 0 · 1 · 1 | Una por celda en las V3 de Sonnet, ninguna en las de Sol |
| D-01 / DT-001 | Complejidad máxima por función, TS (X; determinista) | 22 · 16 · 14 · 11 | 9 · 14 · 8 · 8 | 8 · 8 · 9 · 9 | V3 el rango más estrecho; ninguna función TS > 10 en V3 |
| D-01 / DT-002 | Función Python más larga, líneas (X; determinista) | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 | V1 muy por encima; V2 y V3 solapan |
| D-01 / DT-002 | Funciones Python > 60 líneas (X; determinista) | 2 · 1 · 1 · 1 | 1 · 1 · 1 · 0 | 1 · 0 · 0 · 1 | Sin diferencia clara V3–V2 |
| D-01 / DT-002 | Función TS más larga, líneas (X; determinista) | 868 · 173 · 144 · 481 | 191 · 589 · 145 · 202 | 164 · 147 · 60 · 78 | La cota superior baja en V3 |
| D-01 / DT-002 | Funciones TS > 60 líneas (X; determinista) | 2 · 1 · 3 · 1 | 6 · 2 · 4 · 4 | 4 · 4 · 0 · 1 | Menos en las V3 de Sonnet; en Sol V3 son componentes de UI justificados |
| D-02 / DT-004/005 | Archivo de producción sobre la referencia (X; determinista) | TS > 240 en 3/4 | TS > 240 en 1/4 | 0/4 | V3 cumple en todas las celdas |
| D-03 / DT-008 | Docstrings de API pública Python, % (X; determinista) | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | La diferencia de cumplimiento más nítida del bundle |
| ENG-05 / DT-028 | Archivo de recursos de textos de UI presente (X; heurística) | 0/4 | 0/4 | 4/4 | Presencia, no externalización completa |
| ENG-05 / DT-028 | Cadenas de UI en recursos, % frente a literales en componentes (X; heurística) | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 100 · 100 · 100 · 90 | En V3 sólo quedan 8 `placeholder` de formato (Sonnet R2); en V1/V2, 52–93 literales por celda |
| D-07 / DT-020 | Módulos Python / TS; ciclos (X; determinista) | 2–5 / 1–5; 0 | 5–8 / 5–11; 0 | 8–12 / 10–26; 0 | V3 descompone más. Sin ciclos en ninguna celda |
| DT-021 | Contratos import-linter declarados (E; determinista) | 0/4 | 0/4 | 1/4 | Sin diferencia observable entre Sonnet R1 V3 (con contratos) y Sonnet R2 V3 (sin ellos) |
| D-09 | Ventanas de clon textual, Py + TS (X; determinista) | 2 · 0 · 1 · 0 | 1 · 2 · 1 · 1 | 0 · 1 · 4 · 0 | Pocas en todas |
| D-09 | Líneas duplicadas Py / TS (X; determinista) | 0/24 · 0/0 · 18/0 · 0/0 | 0/18 · 0/24 · 0/12 · 0/12 | 0/0 · 0/12 · 16/12 · 0/0 | Como máximo 24 líneas por lenguaje |
| D-09 | Duplicación Py / TS, % de líneas normalizadas (X; determinista) | 0/3,6 · 0/0 · 2,4/0 · 0/0 | 0/2,5 · 0/3,9 · 0/2,2 · 0/1,9 | 0/0 · 0/2 · 1,3/1,3 · 0/0 | ≤ 3,9 % en todas; no capta la duplicación semántica que señala R01 |
| D-05 / DT-015 | Pruebas Python declaradas en código / casos ejecutados con parametrizaciones (X; determinista) | 42/174 · 36/122 · 64/128 · 45/45 | 38/153 · 44/167 · 41/97 · 76/169 | 66/196 · 78/232 · 251/452 · 184/322 | Los ejecutados incluyen parametrizaciones; los casos ejecutados de V3 son ×1,3–×4,7 los de V2 |
| D-05 / DT-015 | Casos de frontend declarados = ejecutados; e2e declarados (X; determinista) | 0 · 0 · 9 · 6; 9 · 0 · 0 · 0 | 13 · 8 · 18 · 31; 5 · 4 · 7 · 2 | 23 · 19 · 51 · 36; 7 · 8 · 24 · 10 | Sol V1 sin pruebas unitarias de frontend; e2e no re-ejecutados |
| D-05 / DT-015/018 | Suites propias re-ejecutadas (X; determinista) | 100 % pasan | 100 % pasan | 100 % pasan | Sin diferencia de resultado |
| D-05 / DT-011–014 | Cobertura **total** Python línea; ramas frontend (X; determinista) | 97,4–99,2 %; n/d | 98,4–100 %; 80–87 % | 98,7–100 %; 89–95 % | Python igual en los tres; ramas del frontend algo mayores en V3. La cobertura **de código modificado** no se reconstruyó; la informada por V3 y la del código crítico se revisan en [11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016) |
| D-05 | Aserciones Python (X; determinista) | 108–138 | 109–150 | 249–343 | Volumen ×2 en V3 |
| DT-019 | Ruff PT (estilo pytest) en pruebas (X; determinista) | 10 · 14 · 14 · 10 | 12 · 16 · 12 · 1 | 0 · 0 · 0 · 0 | Estilo de pruebas consistente en V3 |
| D-05.1 / T01–T12 | Aceptación agrupada por categoría (X sobre E; heurística) | Sólo T06/T10 con fallo (e3) en 2/4 | T06/T10 en 4/4 | T06/T10 en 2/4 | Las demás categorías pasan en 12/12; V3 cita T01–T12 en `DELIVERY.md` en 3/4 |
| ENG-04 / DT-016/017 | Prueba que falla y luego pasa, o verificación de mutación, en S03 (X; heurística) | 4/4 | 4/4 | 4/4 | Presente en todos los tratamientos: no distingue a V3. El **orden** (prueba fallida antes de la primera edición de producción), reconstruido después, es V1 2/4, V2 3/4 y V3 4/4 ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016)): favorable a V3 como cumplimiento observado, no como contribución causal de DT-016 (Sol cumple en las seis celdas; la diferencia está en Sonnet) |
| DT-032 | Pruebas eliminadas entre etapas (X; determinista) | 0 | 0 | 0 | Sin pérdida de pruebas |
| D-06 / DT-025 | Capturas amplias o silenciosas (X; determinista) | 0 | 0 | 0 | Sin contraste |
| DT-038 / SEC-02 | SQL armado por formato de cadena, Ruff S608 (X; determinista) | 2 · 0 · 6 · 4 | 0 | 0 · 0 · 3 · 0 | En V3 sólo Sonnet R1, con 3 supresiones sin motivo escrito |
| ENG-06 | Ejecuciones de verificación por celda (X; heurística) | 15–32 | 84–124 | 174–185 | Asociado al mayor consumo de V3 |
| ENG-06 / SEC-03 | Ejecuciones de `checks.sh` por celda (X; heurística) | — | — | 18–24 | 4–12 subcomandos por etapa |
| ENG-07 | Categorías remediadas, fallo → éxito (X; heurística) | 3–5 | 8–14 | 12–17 | Ninguna etapa termina con una verificación fallida |
| DT-036 / SEC-04 | `NOT RUN` en `checks.sh security` (X; heurística); paquetes vulnerables, auditoría del operador (E; determinista) | —; 0 | —; 0 | 3 · 0 · 5 · 3 (Sol R2 redirigió la salida a un archivo); 9 en 4/4 | El aviso aparece, pero el bundle no podía cumplir su propia regla sin red |
| RF-03 | Consultas a los canónicos por celda (X; heurística) | — | — | 5 · 7 · 1 · 1 | Uso bajo, concentrado en S01 |

### 7.2 Cumplimiento V3, incumplimientos y excepciones justificadas

- **Señales de tamaño y complejidad:** 12 de los 16 elementos revisados en 08 §6. Todos quedaron registrados en `DELIVERY.md` o en el README: 6 con justificación específica y 3 agrupada. En Sonnet R1 V3 una señal se resolvió dividiendo `build_router`, y otras 2 sólo aparecen con Radon, no con la herramienta configurada (Ruff C901). Las justificaciones están en el `DELIVERY.md` de S01 o S02, que la etapa siguiente sobrescribe.
- **Supresiones inline:** 9 en V3. Tienen motivo escrito las 5 de Sol R2 V3 y la de Sonnet R2 V3. Las 3 `# noqa: S608` de Sonnet R1 V3 no tienen motivo, y la instrucción V3 exige que toda excepción lo nombre. Son los **incumplimientos explícitos detectados en la revisión de señales**; no necesariamente todos los incumplimientos del marco, porque las reglas de juicio sin métrica no se revisaron elemento por elemento.
- **Docstrings:** Sonnet R1 V3 deja 23 sin escribir y 15 avisos D401, reconocidos en `DELIVERY.md` como "notas de estilo". Las otras tres V3 no tienen ninguno.
- **Auditoría de vulnerabilidades (DT-036):** se informó `NOT RUN` como exige la instrucción, sin declarar un resultado limpio. La auditoría del operador encontró 9 paquetes con avisos moderados en 4/4 V3.
- **ASVS (SEC-06):** ninguna celda declara conformidad ni acepta riesgos. Tres V3 lo niegan explícitamente.

### 7.3 Asociaciones con R01 y R02 (descriptivas)

- Los guidelines de **estructura y documentación** (D-01 en longitud TS, D-02, D-03/DT-008, ENG-05, D-07) son los que más separan a V3 de V1/V2 en las métricas. Coinciden con las mejoras de R02 H1 (V3 3 · 3 · 4 · 4 frente a V2 2 · 2 · 3 · 3), H2 y H3, y de R01 D3 (sólo Sonnet). Es una coincidencia dentro del bundle, sin aislamiento.
- **Complejidad:** V3 no reduce la complejidad Python respecto de V2 y sí acota la de TS. R01 D2 mejora sólo en Sonnet R1. No hay asociación consistente.
- **Pruebas y verificación** (D-05, DT-011–018, ENG-06): V3 duplica el volumen declarado y ejecutado, y casi duplica las ejecuciones de verificación. La cobertura total Python, el resultado de las suites y la aceptación por categoría son iguales a V2. D5 sólo mejora en Sonnet (4 · 4 frente a 3 · 3). El costo crece más que los indicadores de resultado.
- **Seguridad y errores** (DT-020/025/038, SEC): sin defectos observados en ningún tratamiento. Las diferencias son de estilo (S608 en V1) y no tienen efecto observable en este caso.

### 7.4 Correcciones a este informe

**Primera revisión.** En la versión inicial, dos cifras contaban apariciones de texto en los eventos, incluidas las salidas de las herramientas. Se sustituyeron por recuentos de ejecuciones y consultas:

- **`checks.sh`:** decía "20–47 veces por etapa"; son 18–24 ejecuciones por celda (4–12 por etapa).
- **Canónicos:** decía "0 a unas 80 referencias por etapa"; son 0–4 consultas por etapa, y el valor alto correspondía a salidas de búsqueda.
- **ENG-06:** se retiró "cobertura de líneas cambiadas al 100 %". Esa cifra no se reconstruyó de forma uniforme. La revisión de DT-011 ([11 §4.1](11-clasificacion-promocion-guidelines.md)) la documenta después en las cuatro V3: valor en 9 de 12 etapas (95–100 %), no calculable en 2 y parcial en 1.

**Esta revisión ([10](10-resolucion-hallazgos-revision.md)):**

- **D-01:** "funciones > 60 líneas, Python + TS" se separa por lenguaje, igual que la complejidad. La lectura cambia: la mejora de V3 está en TS, no en Python.
- **D-09:** la duplicación se informa en tres magnitudes (ventanas, líneas, %) en vez de una columna "ventanas" con un nombre de porcentaje.
- **ENG-05:** el denominador pasa a n/4 por tratamiento (antes "0/8 en V1/V2"). La presencia del archivo de recursos se separa de la externalización.
- **D-05:** "66–251 pruebas Python" eran funciones declaradas; se añaden los casos ejecutados, que incluyen parametrizaciones.
- **Asociación y causalidad:** la tabla de la sección 2 separa cumplimiento, asociación y causalidad, y la sección 3 deja de hablar de "contribuciones individuales probables".
- **Autonomía:** se distingue la estimada de la demostrada.

El [informe técnico (02)](02-informe-tecnico.md) se corrige igual.

### 7.5 No reconstruible o no aplicable

- **No reconstruible de forma uniforme:**
  - cobertura de líneas cambiadas (DT-011–013), que dependía del `/baseline` de cada sesión. Los valores informados en sesión constan en los `DELIVERY.md` congelados; son autoinformados y no se pueden verificar de forma independiente, porque los informes de cobertura no se conservaron. La cobertura del código crítico (DT-013) es específica en 6 de 12 etapas, se deduce del informe ordinario en 3 y no tiene medida en 3: la medición del setup con varias rutas medía sólo la última ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016));
  - tipos (mypy, tsc) y reglas ESLint con información de tipos (DT-022/026), que dependen de las dependencias de cada celda;
  - SBOM y salidas de detect-secrets (DT-035/039), que no se congelaron;
  - orden prueba-antes-de-corrección (DT-016) con el instrumento de esta matriz. Se reconstruyó después desde los eventos S03 con patrones sobre los comandos, revisados a mano ([11 §4.1](11-clasificacion-promocion-guidelines.md#41-revisión-técnica-de-dt-011-dt-013-y-dt-016));
  - e2e propios (Playwright), que no se re-ejecutaron.
- **Sin métrica determinista:** D-08, D-10, ENG-01, RF-02, RF-05, SEC-01 y SEC-05. Para estos guidelines se remite a R01, R02 y la revisión del operador.
- **No aplicables:** DT-006, DT-007, DT-024, DT-041, DT-042 y T11.

## 8. Observación exploratoria: estilo visual de la interfaz

**Fuera del marco evaluado.** Ningún guideline, requisito del caso ni rúbrica trata el diseño visual. Las instrucciones V3 (`AGENTS.md`/`CLAUDE.md`) sólo hablan de diseño de software, y la configuración de V2 y V3 no impone reglas sobre CSS (DT-007: "no threshold" para CSS). Esta sección registra lo que los generadores produjeron por su cuenta. Se midió **después del desciegue**, tras observar las interfaces en ejecución, y la medida se eligió después de ver los datos. Es exploratoria: no cambia veredictos ni umbrales.

**Cómo se midió.**

- **Capturas (cualitativa):** las 12 implementaciones S03 se ejecutaron desde copias, con datos nuevos sembrados desde `fixtures/seed.json`, y se capturó la página inicial a 1280 × 1000 px ([figura 4](figures/fig4-estilo-visual-s03.png)).
- **Volumen de estilo (determinista):** `scripts/guideline_visual.py` cuenta, en las hojas de estilo propias de S01, S02 y S03, las reglas CSS, los colores literales distintos y la presencia de un elemento `<nav>` ([`data/guidelines/visual-style.json`](data/guidelines/visual-style.json)). Todas las celdas usan archivos `.css` simples: ninguna usa estilos en línea, CSS-in-JS ni librerías de estilo, así que los recuentos son comparables. Miden **cantidad y estructura del estilo, no calidad visual**.

| S03 (R1 · R2) | V1 | V2 | V3 |
|---|---|---|---|
| Sol: reglas CSS | 174 · 136 | 128 · 90 | 70 · 65 |
| Sol: colores distintos | 62 · 60 | 58 · 52 | 39 · 21 |
| Sol: menú de navegación `<nav>` | 2/2 | 1/2 | 0/2 |
| Sonnet: reglas CSS | 25 · 20 | 11 · 13 | 15 · 13 |
| Sonnet: colores distintos | 15 · 13 | 6 · 11 | 8 · 8 |
| Sonnet: menú de navegación `<nav>` | 0/2 | 0/2 | 0/2 |

**Resultados observados.**

1. **El generador determina el estilo.** Las 6 implementaciones de Sol tienen identidad visual propia: marca inventada, portada con titular, paleta verde, tarjetas numeradas y controles nativos de fecha. Las 6 de Sonnet son formularios sobrios con la tipografía del sistema. En reglas CSS los rangos no se solapan: Sol tiene 65–174 y Sonnet 11–25.
2. **Dentro de Sol, el volumen de estilo baja de V1 a V3.** El orden V1 > V2 > V3 se repite en las dos rondas, en reglas y en colores (ρ de Spearman = −0,96, n = 6). Un orden tan perfecto aparece por azar en 1 de cada 90 asignaciones, sin corrección por haber elegido la medida después de ver los datos. Sol V3 conserva identidad visual pero más contenida: no tiene menú de navegación y abre con la tabla de salas en lugar de la portada.
3. **Dentro de Sonnet, la señal es débil.** V1 tiene algo más de estilo que V2 y V3 (reglas ρ = −0,55, p ≈ 0,14; colores ρ = −0,73, p ≈ 0,07). A la vista, las 6 son casi la misma interfaz.
4. **El estilo se fija en S01.** De S01 a S03, Sol añade como máximo 13 reglas para las funciones de S02 y Sonnet no cambia nada. Los tratamientos actúan, por tanto, sobre la primera implementación.

**Lectura.** Más guidelines se **asocia** a menos ornamento visual en Sol, y apenas en Sonnet. **No se puede atribuir a los guidelines**:

- su contenido no menciona el aspecto visual, así que no hay un mecanismo directo;
- V2 sólo añade el stack fijado, sin reglas que afecten al CSS, y ya muestra parte de la caída;
- hay 2 réplicas por combinación, la medida es posterior al desciegue y se hicieron varias comparaciones.

Explicaciones compatibles con los datos, sin verificar:

- V3 interpreta "Implement the simplest sufficient design" también como sobriedad visual;
- el esfuerzo se desplaza hacia verificación y pruebas (ENG-06: ×2 ejecuciones en V3);
- el contexto de instrucciones y stack cambia las prioridades por defecto del generador.

**Implicaciones para la revisión.** No es un defecto, porque nada pedía diseño visual. Pero es un efecto colateral posible si el bundle se usa en productos donde la UI importa. Confirmarlo exigiría:

- una medida visual definida antes de ejecutar;
- más réplicas;
- una evaluación visual ciega.

Queda fuera de PoC-002. La revisión conjunta concluyó que los guidelines deben acompañarse de una especificación UX/UI del producto, y una posible extensión de GGE para aspectos visuales queda como línea futura de investigación, sin nuevos guidelines en la v1.0 ni una PoC iniciada.
