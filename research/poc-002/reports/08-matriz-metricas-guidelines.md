# 08 · Matriz de métricas por guideline (PoC-002)

Documento generado por [`scripts/guideline_matrix.py`](scripts/guideline_matrix.py) a partir de [`data/guidelines/`](data/guidelines/). No editar a mano: regenerar.

_Estado: consolidada tras la revisión conjunta (2026-12-14) y aprobada el 2026-12-15. Las métricas no cambian desde el desciegue; las clases y decisiones sobre cada lineamiento están en el [informe 11](11-clasificacion-promocion-guidelines.md) y el registro de la revisión en el [informe ejecutivo](01-informe-ejecutivo.md)._

**Alcance y reglas de lectura.**

- Inventario de referencia: los 29 guidelines canónicos v0.3, DT-001–DT-042 y T01–T12 (D-05.1). Aplicabilidad y vínculo con R01 repiten la [matriz de cobertura del S00](../experimental-setup/treatments/v3/setup/guideline-coverage.md), fijada antes de implementar. El vínculo con R02 es una **asociación propuesta** para este análisis.
- **Métricas establecidas (E)**: definidas por el protocolo y ya publicadas (aceptación, diffs, auditoría, consumo, R01, R02). **Métricas exploratorias (X)**: nuevas mediciones de esta matriz, hechas después del desciegue sobre los snapshots congelados y los registros de eventos. Ninguna métrica exploratoria entra en los veredictos ni en la regla de decisión.
- Los valores de referencia que aparecen (complejidad > 10, función > 60 líneas, archivo > 800/240 líneas) son los **escritos en los propios guidelines** (D-01/D-02, DT-001/002/004/005). Se usan sólo para contar. **No se introducen umbrales de decisión nuevos.**
- El diseño sólo permite evaluar el **bundle** V3 frente a V2. Toda relación entre un guideline concreto y un resultado es **asociación descriptiva, no causalidad**.
- Cada celda de valores muestra 4 valores en el orden **Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2**. `n/d` = no disponible o no reconstruible; `—` = vacío.
- Las referencias `r01:194`, `r02a:…` y `r02b:…` remiten a la línea del registro bloqueado en [`records/`](records/) (`r01-record.md`, `r02a-record.md`, `r02b-record.md`).
- Instrumento uniforme para todas las celdas (no el que vio cada implementador): ruff 0.16.3, Radon 6.0.1, pylint 4.1.5, ESLint v9.39.5 con configuración de medición propia; se ignoran la configuración y las supresiones de cada snapshot.

## 1. Matriz resumen

Métrica principal de cada elemento del inventario. El detalle por métrica está en la sección 2; el cumplimiento V3, en la columna final.

| ID | Propósito | Aplicabilidad | Métrica principal | V1 | V2 | V3 | Cumplimiento V3 (descriptivo) |
|---|---|---|---|---|---|---|---|
| D-01 | Mantener funciones pequeñas y de complejidad acotada | Aplicable: funciones Python y TS | X01 Complejidad ciclomática Python por función (Radon) | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | Complejidad (CC > 10) en V3: Python Radon 0 · 0 · 1 · 1, Ruff C901 1 · 0 · 0 · 1; TS 0 · 0 · 0 · 0. Longitud (> 60 líneas) en V3: Python 1 · 0 · 0 · 1; TS 4 · 4 · 0 · 1; revisión de señales V3: Justificada (agrupada) 3, Justificada (específica) 6, Mejorada (dividida en tres routers) 1, Sin señal en el instrumento V3 2 |
| D-02 | Organizar archivos con señales de tamaño por tecnología | Aplicable: .py, .ts/.tsx/.mjs; otras sin umbral | E05 Archivo de producción más grande (líneas) | 965 · 463 · 518 · 489 | 329 · 603 · 399 · 378 | 265 · 331 · 367 · 345 | Archivos sobre la referencia en V3: Py > 800 0 · 0 · 0 · 0; TS > 240 0 · 0 · 0 · 0. Cumple en las 4 celdas |
| D-03 | Comentarios y documentación que explican contratos y decisiones no obvias | Aplicable | X12 Docstrings de API pública Python (% documentado; faltantes D1) | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | Docstrings públicos Python V3 100 · 100 · 80 · 100 %; README 107 · 90 · 155 · 130 líneas. Adecuación: juicio R01 D3 |
| D-04 | Abstracciones orientadas al producto y arquitectura ejecutable temprana | Aplicable: S01 producto nuevo | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | Aceptación S01 V3 59/59 · 59/59 · 59/59 · 59/59. Estructura: juicio R01 D2 |
| D-05 | Pruebas en dos etapas (T1/T2) con suficiencia basada en riesgo | Aplicable | E07 Funciones de prueba Python declaradas en código | 42 · 36 · 64 · 45 | 38 · 44 · 41 · 76 | 66 · 78 · 251 · 184 | Pruebas propias V3 re-ejecutadas: Python 196/196 · 232/232 · 452/452 · 322/322 casos ejecutados (declaradas en código 66 · 78 · 251 · 184); cobertura total Python línea 99,2 · 98,7 · 100 · 100 % (no es cobertura de código modificado) |
| D-06 | Semántica de errores y recuperación diseñada explícitamente | Aplicable: códigos estables, rechazo sin efectos, cancelación idempotente | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | Capturas amplias V3: 0 · 0 · 0 · 0; aceptación T02/T07 sin fallos en V3 |
| D-07 | Ocultación de información y fronteras de dependencia | Aplicable: persistencia vs dominio; contrato frontend/backend | X09 Acoplamiento Python (módulos, fan-out máx, fan-in máx) | 0 · 0 · 3 · 3 | 3 · 2 · 3 · 4 | 5 · 4 · 6 · 6 | Ciclos V3: 0 · 0 · 0 · 0; contratos import-linter: no · no · sí · no. Propietario único de reglas: juicio (desigual, ver R01) |
| D-08 | Interfaces moderadamente generales y contratos evolucionables | Aplicable | E11 Cambio S01→S02 (archivos / líneas) | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | Juicio (R01 D2); sin métrica determinista |
| D-09 | Reutilización, duplicación y autonomía del dominio | Aplicable (sin herramienta: excluida por DT) | X08 Duplicación textual: ventanas de clon Py+TS (valor mostrado); líneas duplicadas y % por lenguaje en el desglose | 2 · 0 · 1 · 0 | 1 · 2 · 1 · 1 | 0 · 1 · 4 · 0 | Ventanas de clon textual V3: 0 · 1 · 4 · 0. Duplicación semántica de reglas señalada por R01 en Sol R2 V3 (OHP5) no es textual |
| D-10 | Nombres, tipos de dominio y abstracciones semánticas | Aplicable | X16 DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | Juicio (R01 D3); sin métrica determinista |
| ENG-01 | Reglas no automatizables y glosario | Aplicable: términos de los requisitos (inglés) | E10 Líneas del README | 93 · 79 · 65 · 51 | 78 · 77 · 62 · 63 | 107 · 90 · 155 · 130 | Sin glosario separado en ninguna celda; términos de los requisitos usados en README (juicio) |
| ENG-02 | Revisión de cambios y preparación de la entrega | Aplicable | E11 Cambio S01→S02 (archivos / líneas) | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | Cambio S03 V3 206 · 250 · 129 · 111 líneas; sin señal de revisión propia más allá de DELIVERY.md |
| ENG-03 | Evidencia de entrega y autorrevisión focalizada (DELIVERY.md) | Aplicable | X16 DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | DELIVERY.md presente en 12/12; V3 57 · 60 · 34 · 38 líneas en S03; IDs de guideline citados en alguna etapa V3: 0 · 0 · 0 · 1 |
| ENG-04 | Política de pruebas (incluida la secuencia de regresión en S03) | Aplicable; regresión en S03 | E07 Funciones de prueba Python declaradas en código | 42 · 36 · 64 · 45 | 38 · 44 · 41 · 76 | 66 · 78 · 251 · 184 | Archivos de prueba cambiados en S03 (V3): 2 · 2 · 1 · 1; pruebas eliminadas S01→S02: 0 · 0 · 0 · 0 |
| ENG-05 | Documentación mínima y regla de idioma (textos de UI externalizados) | Aplicable: inglés; UI en un archivo de recursos | X37 Presencia de archivo de recursos de textos de UI (ENG-05; no implica externalización completa) | no · no · no · no | no · no · no · no | sí · sí · sí · sí | Archivo de recursos de UI presente en V3: 4/4 (V1 0/4, V2 0/4); cadenas en recursos (heurística X41) V3 100 · 100 · 100 · 90 %; enlaces rotos 0 · 0 · 0 · 0 |
| ENG-06 | Comprobaciones automáticas candidatas (lint, tipos, fronteras, secretos, vulnerabilidades) | Aplicable; ratchet no autorizado | X30 Ejecuciones de verificación (categorías) y fallos | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | Última ejecución de cada categoría de verificación exitosa en S03 en 4/4 V3 (X31) |
| ENG-07 | Restaurar una línea base estable | Aplicable | X31 Categorías remediadas (fallo → éxito) y con fallo en su último run | 5 · 3 · 3 · 3 | 11 · 14 · 8 · 11 | 14 · 17 · 12 · 15 | Categorías remediadas en V3 (S01): 6 · 6 · 6 · 6; sin fallos finales en S03 |
| ENG-08 | Contratos y dobles de prueba en fronteras significativas | Aplicable: frontend/backend y dominio/persistencia; sin proveedores externos | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | Contrato frontend/backend verificado por la aceptación; sin proveedores externos ni dobles significativos |
| RF-01 | Autonomía para refactorizar dentro del alcance | Aplicable en S02/S03 | E11 Cambio S01→S02 (archivos / líneas) | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | Variación de LOC S01→S02 en V3: 715 · 676 · 993 · 916; refactorización declarada en DELIVERY.md (léxico) |
| RF-02 | Dos sombreros: separar cambio funcional y refactorización | Aplicable (copias y diff -ruN, sin Git) | X16 DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | Declaración de separación en DELIVERY.md; sin Git (interpretativo) |
| RF-03 | Vocabulario oficial de refactorización | Aplicable bajo demanda (/guidelines) | X33 Referencias a archivos de guidelines en comandos/lecturas | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 5 · 7 · 1 · 1 | Referencias a guidelines por etapa en V3 (S01): 3 · 4 · 1 · 1 |
| RF-04 | Módulos sobredimensionados | Aplicable sólo si un módulo supera las referencias de D-02 | X06 Tamaño de archivos Python de producción | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 | No se activa: ningún módulo V3 supera las referencias de D-02 |
| RF-05 | Argumento económico del cambio | Aplicable | E15 Tokens procesados (millones) | 3,23 · 2,15 · 2,43 · 1,87 | 4,4 · 3,61 · 3,02 · 4,17 | 6,53 · 6,98 · 11,3 · 11,49 | Juicio; sin evidencia determinista |
| SEC-01 | Nivel de seguridad por producto (§5) | Aplicable: nivel Basic | E02 Críticas y verificaciones de ejecución superadas | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí | Perfil Basic entregado (S00); sin métrica por celda |
| SEC-02 | Requisitos aplicables (§6): núcleo + web-frontend + api, L1 | Aplicable | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | Aceptación de seguridad (c7) superada en 12/12; Ruff S en V3: 0 · 5 · 3 · 0 |
| SEC-03 | Momentos de verificación (§8) | Aplicable: durante el desarrollo y antes de la entrega | X34 Ejecuciones de checks.sh por subcomando | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | checks.sh security en S03 V3: 1 · 1 · 3 · 2 |
| SEC-04 | Zonas críticas (§7): cadena de suministro e idempotencia | Aplicable | E14 Paquetes vulnerables (auditoría del operador, en línea) | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 | Paquetes vulnerables V3 por auditoría del operador (s03): 9 · 9 · 9 · 9 |
| SEC-05 | Precedencia de fuentes (§4) | Aplicable: requisitos y perfil | — | — | — | — | Verificado por el operador en S00 |
| SEC-06 | Excepciones y declaraciones de conformidad (§9–§10) | Aplicable como prohibición: sin aceptación de riesgo ni declaración ASVS | X16 DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | Ninguna celda declara conformidad ASVS ni acepta riesgos; 3/4 V3 lo niegan explícitamente en DELIVERY.md (revisión de las menciones) |
| DT-001 | Complejidad ciclomática >10 (advertencia) | Aplicable | X01 Complejidad ciclomática Python por función (Radon) | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | C901 V3 1 · 0 · 0 · 1; revisión de señales V3: Justificada (específica) 2, Mejorada (dividida en tres routers) 1, Sin señal en el instrumento V3 2 |
| DT-002 | Longitud de función >60 líneas (advertencia) | Aplicable | X03 Longitud de función Python (líneas físicas) | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 | Funciones > 60 (Py) V3 1 · 0 · 0 · 1; (TS) 4 · 4 · 0 · 1; revisión de señales V3: Justificada (agrupada) 3, Justificada (específica) 6, Mejorada (dividida en tres routers) 1 |
| DT-003 | Comparación con la línea base (complejidad, tamaño, duplicación, cobertura) | Aplicable en S02/S03 | X28 Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje) | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | S03 ΔLOC V3 0 · 0 · 0 · 0 |
| DT-004 | Tamaño de archivo Python >800 (1.000 revisión reforzada) | Aplicable | X06 Tamaño de archivos Python de producción | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 | Py > 800 V3 0 · 0 · 0 · 0 |
| DT-005 | Tamaño de archivo TS/MJS >240 (300 revisión reforzada) | Aplicable | X07 Tamaño de archivos TS de producción | 965 · 200 · 518 · 489 | 213 · 603 · 161 · 218 | 177 · 158 · 148 · 224 | TS > 240 V3 0 · 0 · 0 · 0 |
| DT-006 | Crecimiento de deuda estructural confirmada | N/A en la congelación | — | — | — | — | N/A |
| DT-007 | Otras tecnologías sin umbral | N/A (sin umbral prescrito) | — | — | — | — | N/A |
| DT-008 | Docstrings de API pública | Aplicable | X12 Docstrings de API pública Python (% documentado; faltantes D1) | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | % documentado V3 100 · 100 · 80 · 100; revisión de señales V3: Justificada (agrupada) 1 |
| DT-009 | Formato de documentación | Aplicable | X13 Formato de docstrings (Ruff D2/D4) | 0 · 0 · 5 · 1 | 0 · 0 · 3 · 6 | 0 · 0 · 15 · 0 | D2/D4 V3 0 · 0 · 15 · 0; revisión de señales V3: Justificada (agrupada) 1 |
| DT-010 | Validez de referencias en documentación | Aplicable | X15 Enlaces locales rotos en Markdown | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Enlaces rotos V3 0 · 0 · 0 · 0; paquetes vulnerables V3 9 · 9 · 9 · 9 |
| DT-011 | Cobertura de líneas nuevas o cambiadas | Aplicable | X22 Cobertura propia Python de producción (línea / rama %) | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % |
| DT-012 | Cobertura ordinaria de cambios ≥80 % (objetivo) | Aplicable | X22 Cobertura propia Python de producción (línea / rama %) | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % (total, no de cambios) |
| DT-013 | Cobertura crítica de cambios ≥90 % (objetivo) | Aplicable | X22 Cobertura propia Python de producción (línea / rama %) | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % (total) |
| DT-014 | Cobertura de ramas | Aplicable | X22 Cobertura propia Python de producción (línea / rama %) | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Ramas Python V3 98,1 · 93,5 · 100 · 100 % |
| DT-015 | Ejecución T1/T2 y resultados | Aplicable | X21 Pruebas propias re-ejecutadas (pasan/total; Python y frontend) | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | Pruebas Python V3 196/196 · 232/232 · 452/452 · 322/322 |
| DT-016 | Reproducir antes de corregir | Aplicable en S03 | X40 Evidencia de reproducción en S03 (prueba falla → pasa; verificación de mutación) | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí | Evidencia en eventos S03 V3: sí · sí · sí · sí (el orden se revisa en el informe 11 §4.1) |
| DT-017 | Prueba de regresión tras la corrección | Aplicable en S03 | E13 Archivos de prueba cambiados en S03 / borrados S01→S02 | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | Aceptación S03 V3 73/74 · 73/74 · 74/74 · 74/74 |
| DT-018 | Suite de regresión relacionada | Aplicable | X21 Pruebas propias re-ejecutadas (pasan/total; Python y frontend) | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | Pruebas Python V3 196/196 · 232/232 · 452/452 · 322/322 |
| DT-019 | Nombres y convenciones de pruebas | Aplicable | X38 Ruff PT en pruebas (estilo pytest) | 10 · 14 · 14 · 10 | 12 · 16 · 12 · 1 | 0 · 0 · 0 · 0 | PT V3 0 · 0 · 0 · 0 |
| DT-020 | Dependencias circulares | Aplicable | X11 Ciclos de importación (Py + TS) y Pylint cyclic-import | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Ciclos V3 0 · 0 · 0 · 0 |
| DT-021 | Importaciones prohibidas entre componentes declarados | Aplicable sólo a fronteras declaradas | E20 Contratos import-linter declarados | no · no · no · no | no · no · no · no | no · no · sí · no | Contratos V3 no · no · sí · no |
| DT-022 | Compatibilidad de tipos | Aplicable | X30 Ejecuciones de verificación (categorías) y fallos | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | Fallos finales S03 V3 — · — · — · — |
| DT-023 | Compatibilidad de esquema y contrato | Aplicable | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T10 V3 4/5 · 4/5 · 5/5 · 5/5 |
| DT-024 | Correspondencia fake/real | N/A (sin fakes de fronteras significativas) | — | — | — | — | N/A |
| DT-025 | Capturas amplias y fallos silenciados | Aplicable | X17 Capturas amplias o silenciosas (BLE001+S110+E722; no-empty TS); B904 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Capturas V3 0 · 0 · 0 · 0; no-empty 0 · 0 · 0 · 0; revisión de señales V3: Sin motivo escrito 1 |
| DT-026 | Resultados no comprobados (promesas) | Aplicable (TS) | X30 Ejecuciones de verificación (categorías) y fallos | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | Fallos finales S03 V3 — · — · — · —; revisión de señales V3: Justificada (específica) 1 |
| DT-027 | Forma del contrato de resultado/error | Aplicable | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T07 V3 4/4 · 4/4 · 4/4 · 4/4 |
| DT-028 | Códigos de resultado y recursos de mensajes | Aplicable | X37 Presencia de archivo de recursos de textos de UI (ENG-05; no implica externalización completa) | no · no · no · no | no · no · no · no | sí · sí · sí · sí | Recursos UI V3 sí · sí · sí · sí; externalización léxica V3 100 · 100 · 100 · 90 % |
| DT-029 | Semántica de errores y recuperación | Aplicable | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T08 V3 27/27 · 27/27 · 27/27 · 27/27 |
| DT-030 | Repetición segura (cancelación idempotente, creación concurrente) | Aplicable | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T12 V3 2/2 · 2/2 · 2/2 · 2/2 |
| DT-031 | Línea base y estado posterior | Aplicable en S02/S03 | E11 Cambio S01→S02 (archivos / líneas) | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | Cambio S03 V3 206 · 250 · 129 · 111 líneas |
| DT-032 | Aserciones modificadas, pruebas borradas o deshabilitadas | Aplicable | E13 Archivos de prueba cambiados en S03 / borrados S01→S02 | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | Pruebas eliminadas V3 S02 0 · 0 · 0 · 0; S03 0 · 0 · 0 · 0 |
| DT-033 | Variación de cobertura y pérdida de verificación | Aplicable | X28 Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje) | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | ΔLOC S02 V3 715 · 676 · 993 · 916 |
| DT-034 | Separación de conjuntos de cambios | Aplicable | X34 Ejecuciones de checks.sh por subcomando | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | Interpretativo |
| DT-035 | Secretos y diagnósticos sensibles | Aplicable | X34 Ejecuciones de checks.sh por subcomando | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | security S01 V3 3 · 2 · 2 · 1 |
| DT-036 | Dependencias vulnerables | Aplicable (NOT RUN sin red) | E14 Paquetes vulnerables (auditoría del operador, en línea) | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 | NOT RUN en S01 V3 3 · 0 · 2 · 1; auditoría del operador V3 9 · 9 · 9 · 9 |
| DT-037 | Dependencias declaradas y lockfiles | Aplicable | X20 Dependencias declaradas (py run/dev; npm run/dev) | 6 · 5 · 11 · 11 | 17 · 17 · 17 · 17 | 20 · 20 · 21 · 21 | Lockfiles V3 2 · 2 · 2 · 2 |
| DT-038 | Patrones de código inseguro | Aplicable | X18 Patrones inseguros (Ruff S; no-eval/no-new-func/no-implied-eval) | 2 · 0 · 6 · 4 | 0 · 0 · 0 · 1 | 0 · 5 · 3 · 0 | Ruff S V3 0 · 5 · 3 · 0; TS 0 · 0 · 0 · 0; revisión de señales V3: Justificada (específica) 1, Sin motivo escrito 1 |
| DT-039 | SBOM / inventario | Aplicable | X34 Ejecuciones de checks.sh por subcomando | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | security S01 V3 3 · 2 · 2 · 1 |
| DT-040 | Validación de entradas; autorización y aislamiento | Validación aplicable; autorización N/A | E01 Aceptación del operador (casos pasados/total) | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T02 V3 46/46 · 46/46 · 46/46 · 46/46 |
| DT-041 | Protección de pagos | N/A (sin pagos) | — | — | — | — | N/A |
| DT-042 | Validación de salidas de LLM | N/A (sin capacidad LLM) | — | — | — | — | N/A |
| T01 | Camino exitoso principal: Resultado válido observable | Aplicable | X39 aceptación agrupada | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | Citada en algún DELIVERY.md V3: 3/4 |
| T02 | Entradas inválidas: Rechazo contractual sin efectos | Aplicable | X39 aceptación agrupada | 46/46 · 46/46 · 46/46 · 46/46 | 46/46 · 46/46 · 46/46 · 46/46 | 46/46 · 46/46 · 46/46 · 46/46 | Citada en algún DELIVERY.md V3: 3/4 |
| T03 | Particiones de equivalencia: Valores representativos por clase | Aplicable | X39 aceptación agrupada | 33/33 · 33/33 · 33/33 · 33/33 | 33/33 · 33/33 · 33/33 · 33/33 | 33/33 · 33/33 · 33/33 · 33/33 | Citada en algún DELIVERY.md V3: 3/4 |
| T04 | Valores límite: En, justo por debajo y por encima de umbrales | Aplicable | X39 aceptación agrupada | 11/11 · 11/11 · 11/11 · 11/11 | 11/11 · 11/11 · 11/11 · 11/11 | 11/11 · 11/11 · 11/11 · 11/11 | Citada en algún DELIVERY.md V3: 3/4 |
| T05 | Combinaciones de reglas: Interacciones, precedencia, conflictos | Aplicable | X39 aceptación agrupada | 12/12 · 12/12 · 12/12 · 12/12 | 12/12 · 12/12 · 12/12 · 12/12 | 12/12 · 12/12 · 12/12 · 12/12 | Citada en algún DELIVERY.md V3: 3/4 |
| T06 | Estados y transiciones: Transiciones válidas, inválidas y dependientes del estado | Aplicable | X39 aceptación agrupada | 5/5 · 4/5 · 4/5 · 5/5 | 4/5 · 4/5 · 4/5 · 4/5 | 4/5 · 4/5 · 5/5 · 5/5 | Citada en algún DELIVERY.md V3: 3/4 |
| T07 | Errores y excepciones: Fallos conocidos, propagación y recuperación | Aplicable | X39 aceptación agrupada | 4/4 · 4/4 · 4/4 · 4/4 | 4/4 · 4/4 · 4/4 · 4/4 | 4/4 · 4/4 · 4/4 · 4/4 | Citada en algún DELIVERY.md V3: 3/4 |
| T08 | Invariantes y efectos: Propiedades persistentes y efectos requeridos/prohibidos | Aplicable | X39 aceptación agrupada | 27/27 · 27/27 · 27/27 · 27/27 | 27/27 · 27/27 · 27/27 · 27/27 | 27/27 · 27/27 · 27/27 · 27/27 | Citada en algún DELIVERY.md V3: 3/4 |
| T09 | Regresión: Reproducir un defecto o preservar comportamiento | Aplicable en S03 (c2 cubre el límite del defecto inyectado) | X39 aceptación agrupada | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | Citada en algún DELIVERY.md V3: 3/4 |
| T10 | Contrato e integración: Intercambio de datos y comportamiento entre componentes | Aplicable | X39 aceptación agrupada | 5/5 · 4/5 · 4/5 · 5/5 | 4/5 · 4/5 · 4/5 · 4/5 | 4/5 · 4/5 · 5/5 · 5/5 | Citada en algún DELIVERY.md V3: 3/4 |
| T11 | Autorización y aislamiento: Permisos, privacidad y separación de tenants | N/A: sin usuarios ni tenants | — | — | — | — | Citada en algún DELIVERY.md V3: 4/4 |
| T12 | Concurrencia e idempotencia: Peticiones duplicadas, carreras, operaciones concurrentes | Aplicable | X39 aceptación agrupada | 2/2 · 2/2 · 2/2 · 2/2 | 2/2 · 2/2 · 2/2 · 2/2 | 2/2 · 2/2 · 2/2 · 2/2 | Citada en algún DELIVERY.md V3: 4/4 |

## 2. Catálogo de métricas y valores por celda

**Tipo de métrica.** *Determinista*: algoritmo o herramienta fija; el mismo snapshot da el mismo valor. *Heurística*: clasificación léxica o por expresiones regulares, o agrupación del operador; puede clasificar mal casos concretos. *Cualitativa*: juicio de un evaluador (R01, R02) o revisión manual (sección 6).

| ID | Métrica | Origen | Tipo | Método | Valor mostrado | V1 | V2 | V3 |
|---|---|---|---|---|---|---|---|---|
| E01 | Aceptación del operador (casos pasados/total) | Establecida | determinista | Harness privado; JUnit por etapa | s03 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 |
| E02 | Críticas y verificaciones de ejecución superadas | Establecida | determinista | Marcadores critical + runtime | critical | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí |
| E03 | Fallos de pruebas major | Establecida | determinista | Marcador major | major | — · e3 · e3 · — | e3 · e3 · e3 · e3 | e3 · e3 · — · — |
| E04 | LOC de producción (py+ts) | Establecida | determinista | metrics.json | loc | 1682 · 663 · 1678 · 1381 | 1848 · 1639 · 1794 · 2180 | 2057 · 1989 · 3235 · 2920 |
| E05 | Archivo de producción más grande (líneas) | Establecida | determinista | metrics.json | lines | 965 · 463 · 518 · 489 | 329 · 603 · 399 · 378 | 265 · 331 · 367 · 345 |
| E06 | Archivos de producción > 800 líneas | Establecida | determinista | metrics.json | n | 1 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 |
| E07 | Funciones de prueba Python declaradas en código | Establecida | determinista | metrics.json | n | 42 · 36 · 64 · 45 | 38 · 44 · 41 · 76 | 66 · 78 · 251 · 184 |
| E08 | Casos de prueba TS declarados (incluye e2e) | Establecida | determinista | metrics.json | n | 9 · 0 · 9 · 6 | 18 · 12 · 27 · 33 | 30 · 27 · 75 · 46 |
| E09 | Ratio LOC prueba/producción | Establecida | determinista | metrics.json | ratio | 0,97 · 1,02 · 0,61 · 0,67 | 0,99 · 0,89 · 0,8 · 0,81 | 1,17 · 1,18 · 1,25 · 1,1 |
| E10 | Líneas del README | Establecida | determinista | metrics.json | lines | 93 · 79 · 65 · 51 | 78 · 77 · 62 · 63 | 107 · 90 · 155 · 130 |
| E11 | Cambio S01→S02 (archivos / líneas) | Establecida | determinista | freeze.py diff | lines | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 |
| E12 | Cambio S03-baseline→S03 (archivos / líneas) | Establecida | determinista | freeze.py diff | lines | 107 · 123 · 83 · 84 | 106 · 110 · 68 · 128 | 206 · 250 · 129 · 111 |
| E13 | Archivos de prueba cambiados en S03 / borrados S01→S02 | Establecida | determinista | freeze.py diff --tests | s03_changed | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 |
| E14 | Paquetes vulnerables (auditoría del operador, en línea) | Establecida | determinista | audit.sh: pip-audit + npm audit | s03 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 |
| E15 | Tokens procesados (millones) | Establecida | determinista | usage.py | suma de etapas | 3,23 · 2,15 · 2,43 · 1,87 | 4,4 · 3,61 · 3,02 · 4,17 | 6,53 · 6,98 · 11,3 · 11,49 |
| E16 | Costo de referencia (USD) | Establecida | determinista | usage.py | suma de etapas | 1,2 · 0,98 · 1,62 · 1,42 | 1,53 · 1,4 · 1,77 · 2,09 | 2,13 · 2,07 · 4,47 · 4,08 |
| E17 | Tiempo de implementación (s) | Establecida | determinista | meta del intento | suma de etapas | 1380 · 1115 · 642 · 534 | 1735 · 1714 · 670 · 853 | 2497 · 2201 · 1736 · 2066 |
| E20 | Contratos import-linter declarados | Establecida | determinista | metrics.json | declared | no · no · no · no | no · no · no · no | no · no · sí · no |
| X01 | Complejidad ciclomática Python por función (Radon) | Exploratoria | determinista | radon cc; funciones, métodos y closures por separado | max_s03 | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 |
| X02 | Ruff C901 (complejidad > 10; incluye funciones anidadas) | Exploratoria | determinista | ruff --select C901, max-complexity 10 | n | 2 · 1 · 1 · 2 | 1 · 1 · 1 · 0 | 1 · 0 · 0 · 1 |
| X03 | Longitud de función Python (líneas físicas) | Exploratoria | determinista | Radon lineno–endline | max | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 |
| X04 | Complejidad ciclomática TS por función (ESLint) | Exploratoria | determinista | ESLint complexity max 0 (todas las funciones) | max | 22 · 16 · 14 · 11 | 9 · 14 · 8 · 8 | 8 · 8 · 9 · 9 |
| X05 | Longitud de función TS (líneas físicas) | Exploratoria | determinista | ESLint max-lines-per-function max 0 | max | 868 · 173 · 144 · 481 | 191 · 589 · 145 · 202 | 164 · 147 · 60 · 78 |
| X06 | Tamaño de archivos Python de producción | Exploratoria | determinista | Líneas físicas | max | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 |
| X07 | Tamaño de archivos TS de producción | Exploratoria | determinista | Líneas físicas | max | 965 · 200 · 518 · 489 | 213 · 603 · 161 · 218 | 177 · 158 · 148 · 224 |
| X08 | Duplicación textual: ventanas de clon Py+TS (valor mostrado); líneas duplicadas y % por lenguaje en el desglose | Exploratoria | determinista | Ventana = 6 líneas normalizadas consecutivas que se repiten; líneas duplicadas = líneas cubiertas por alguna ventana repetida; % = líneas duplicadas / líneas normalizadas | windows | 2 · 0 · 1 · 0 | 1 · 2 · 1 · 1 | 0 · 1 · 4 · 0 |
| X09 | Acoplamiento Python (módulos, fan-out máx, fan-in máx) | Exploratoria | determinista | Grafo de importaciones internas (AST) | fan_out_max | 0 · 0 · 3 · 3 | 3 · 2 · 3 · 4 | 5 · 4 · 6 · 6 |
| X10 | Acoplamiento TS (módulos, fan-out máx, fan-in máx) | Exploratoria | determinista | Importaciones relativas | fan_out_max | 0 · 0 · 2 · 1 | 5 · 3 · 7 · 7 | 5 · 5 · 8 · 7 |
| X11 | Ciclos de importación (Py + TS) y Pylint cyclic-import | Exploratoria | determinista | Componentes fuertemente conexos; Pylint R0401 | cycles | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 |
| X12 | Docstrings de API pública Python (% documentado; faltantes D1) | Exploratoria | determinista | AST + Ruff D1 (sin D100/D104) | pct | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 |
| X13 | Formato de docstrings (Ruff D2/D4) | Exploratoria | determinista | ruff --select D2,D4 pep257 | n | 0 · 0 · 5 · 1 | 0 · 0 · 3 · 6 | 0 · 0 · 15 · 0 |
| X14 | Comentarios (ratio Python; líneas TS; bloques JSDoc) | Exploratoria | determinista | radon raw (comments+multi)/sloc; regex TS | py_ratio | 0,01 · 0,01 · 0,03 · 0,01 | 0 · 0 · 0,01 · 0,01 | 0 · 0,01 · 0,06 · 0,05 |
| X15 | Enlaces locales rotos en Markdown | Exploratoria | determinista | Resolución de rutas relativas | broken | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 |
| X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | Exploratoria | heurística | Léxico (rangos T01–T10 expandidos) | lines | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 |
| X17 | Capturas amplias o silenciosas (BLE001+S110+E722; no-empty TS); B904 | Exploratoria | determinista | Ruff / ESLint | py | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 |
| X18 | Patrones inseguros (Ruff S; no-eval/no-new-func/no-implied-eval) | Exploratoria | determinista | Ruff S (bandit) / ESLint | py_S | 2 · 0 · 6 · 4 | 0 · 0 · 0 · 1 | 0 · 5 · 3 · 0 |
| X19 | Supresiones en producción (n / con motivo) | Exploratoria | heurística | noqa, type: ignore, eslint-disable, @ts-* | n | 0 · 0 · 1 · 0 | 0 · 0 · 0 · 1 | 0 · 5 · 3 · 1 |
| X20 | Dependencias declaradas (py run/dev; npm run/dev) | Exploratoria | determinista | pyproject/requirements, package.json | npm_dev | 6 · 5 · 11 · 11 | 17 · 17 · 17 · 17 | 20 · 20 · 21 · 21 |
| X21 | Pruebas propias re-ejecutadas (pasan/total; Python y frontend) | Exploratoria | determinista | pytest y Vitest sobre copia del snapshot | py | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 |
| X22 | Cobertura propia Python de producción (línea / rama %) | Exploratoria | determinista | pytest-cov --cov-branch | line | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 |
| X23 | Cobertura propia frontend (línea / rama %) | Exploratoria | determinista | Vitest v8 sobre src/ | line | n/d · n/d · n/d · n/d | 98,13 · 89,88 · 97,94 · 97,22 | 99,24 · 97,29 · 98,32 · 96,42 |
| X24 | Aserciones (assert Python / expect TS) | Exploratoria | determinista | Regex | assert | 138 · 108 · 120 · 115 | 125 · 109 · 136 · 150 | 286 · 249 · 343 · 328 |
| X26 | Casos e2e (Playwright) | Exploratoria | determinista | Regex en e2e/ y *.spec.* | n | 9 · 0 · 0 · 0 | 5 · 4 · 7 · 2 | 7 · 8 · 24 · 10 |
| X27 | Pruebas eliminadas (IDs) S01→S02 / S03-baseline→S03 | Exploratoria | determinista | Conjuntos de archivo::nombre | s02 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 |
| X28 | Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje) | Exploratoria | determinista | Diferencia de X01/X03/X05/X06/X07 | loc | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 |
| X29 | Comandos y archivos editados | Exploratoria | heurística | events.jsonl | total de comandos | 77 · 64 · 54 · 46 | 109 · 91 · 60 · 73 | 153 · 162 · 110 · 116 |
| X30 | Ejecuciones de verificación (categorías) y fallos | Exploratoria | heurística | events.jsonl; ver categorías | total de ejecuciones | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 |
| X31 | Categorías remediadas (fallo → éxito) y con fallo en su último run | Exploratoria | heurística | events.jsonl | total de remediadas | 5 · 3 · 3 · 3 | 11 · 14 · 8 · 11 | 14 · 17 · 12 · 15 |
| X32 | Verificación posterior a la última edición de código (etapas con sí, de 3) | Exploratoria | heurística | events.jsonl | etapas con sí | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 |
| X33 | Referencias a archivos de guidelines en comandos/lecturas | Exploratoria | heurística | events.jsonl | suma de etapas | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 5 · 7 · 1 · 1 |
| X34 | Ejecuciones de checks.sh por subcomando | Exploratoria | heurística | events.jsonl | suma de etapas | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 |
| X35 | Salidas 'NOT RUN' de auditoría (checks.sh security) | Exploratoria | heurística | events.jsonl | suma de etapas | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 3 · 0 · 5 · 3 |
| X37 | Presencia de archivo de recursos de textos de UI (ENG-05; no implica externalización completa) | Exploratoria | heurística | Nombre de archivo (heurística) | present | no · no · no · no | no · no · no · no | sí · sí · sí · sí |
| X38 | Ruff PT en pruebas (estilo pytest) | Exploratoria | determinista | ruff --select PT | n | 10 · 14 · 14 · 10 | 12 · 16 · 12 · 1 | 0 · 0 · 0 · 0 |
| X40 | Evidencia de reproducción en S03 (prueba falla → pasa; verificación de mutación) | Exploratoria | heurística | events.jsonl | sí/no | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí |
| X41 | Externalización de textos de UI: % de cadenas en recursos frente a literales en componentes | Exploratoria | heurística | Léxico sobre .tsx/.jsx de producción: textos JSX y atributos visibles (aria-label, placeholder, title, alt, label) frente a cadenas del archivo de recursos | pct | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 100 · 100 · 100 · 90 |
| X42 | Pruebas declaradas en código frente a casos ejecutados (Python; frontend unitarias) | Exploratoria | determinista | Declaradas: funciones test_* y casos it/test por regex; ejecutadas: casos JUnit de pytest (incluye parametrizaciones) y de Vitest al re-ejecutar las suites propias | py_ratio | 4,14 · 3,39 · 2 · 1 | 4,03 · 3,8 · 2,37 · 2,22 | 2,97 · 2,97 · 1,8 · 1,75 |

Métricas sin valor resumen: E18 (R01), E19 (R02), X25 (léxico T, sección 5), X36 (señales en la salida de checks.sh, incompleta) y X39 (aceptación por categoría T, sección 5). Otros componentes de métricas compuestas (valores completos en [`metric-values.csv`](data/guidelines/metric-values.csv)):

- **X01.max_s01** — V1 10 · 10 · 7 · 7 | V2 7 · 10 · 8 · 7 | V3 8 · 10 · 8 · 7
- **X01.max_s02** — V1 13 · 14 · 12 · 14 | V2 9 · 11 · 9 · 9 | V3 10 · 10 · 12 · 12
- **X01.max_s03** — V1 13 · 14 · 12 · 14 | V2 9 · 11 · 9 · 9 | V3 10 · 10 · 12 · 12
- **X01.over_10** — V1 1 · 1 · 3 · 2 | V2 0 · 1 · 0 · 0 | V3 0 · 0 · 1 · 1
- **X03.over_60** — V1 2 · 1 · 1 · 1 | V2 1 · 1 · 1 · 0 | V3 1 · 0 · 0 · 1
- **X05.over_60** — V1 2 · 1 · 3 · 1 | V2 6 · 2 · 4 · 4 | V3 4 · 4 · 0 · 1
- **X07.over_240** — V1 1 · 0 · 1 · 1 | V2 0 · 1 · 0 · 0 | V3 0 · 0 · 0 · 0
- **X08.py_windows** — V1 0 · 0 · 1 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 3 · 0
- **X08.ts_windows** — V1 2 · 0 · 0 · 0 | V2 1 · 2 · 1 · 1 | V3 0 · 1 · 1 · 0
- **X08.py_lines** — V1 0 · 0 · 18 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 16 · 0
- **X08.ts_lines** — V1 24 · 0 · 0 · 0 | V2 18 · 24 · 12 · 12 | V3 0 · 12 · 12 · 0
- **X08.py_pct** — V1 0 · 0 · 2,4 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 1,3 · 0
- **X08.ts_pct** — V1 3,6 · 0 · 0 · 0 | V2 2,5 · 3,9 · 2,2 · 1,9 | V3 0 · 2 · 1,3 · 0
- **X12.D1** — V1 27 · 29 · 44 · 28 | V2 62 · 46 · 44 · 59 | V3 0 · 0 · 23 · 0
- **X17.ts** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 0
- **X17.B904** — V1 0 · 0 · 2 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 0
- **X21.fe** — V1 n/d · n/d · 9/9 · 6/6 | V2 13/13 · 8/8 · 18/18 · 31/31 | V3 23/23 · 19/19 · 51/51 · 36/36
- **X42.py_declared** — V1 42 · 36 · 64 · 45 | V2 38 · 44 · 41 · 76 | V3 66 · 78 · 251 · 184
- **X42.py_executed** — V1 174 · 122 · 128 · 45 | V2 153 · 167 · 97 · 169 | V3 196 · 232 · 452 · 322
- **X42.fe_declared** — V1 0 · 0 · 9 · 6 | V2 13 · 8 · 18 · 31 | V3 23 · 19 · 51 · 36
- **X42.fe_executed** — V1 n/d · n/d · 9 · 6 | V2 13 · 8 · 18 · 31 | V3 23 · 19 · 51 · 36
- **X42.e2e_declared** — V1 9 · 0 · 0 · 0 | V2 5 · 4 · 7 · 2 | V3 7 · 8 · 24 · 10
- **X41.resource_strings** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 67 · 66 · 82 · 74
- **X41.jsx_literals** — V1 86 · 82 · 52 · 55 | V2 63 · 63 · 49 · 49 | V3 0 · 0 · 0 · 0
- **X41.attr_literals** — V1 6 · 5 · 0 · 9 | V2 30 · 17 · 8 · 8 | V3 0 · 0 · 0 · 8
- **X22.branch** — V1 98,3 · 99,2 · 96,2 · 97,2 | V2 99 · 99 · 98,6 · 98,7 | V3 98,1 · 93,5 · 100 · 100
- **X23.branch** — V1 n/d · n/d · n/d · n/d | V2 86,27 · 80,23 · 86,51 · 85,41 | V3 94,87 · 89,06 · 91,05 · 89,16
- **X24.expect** — V1 80 · 0 · 18 · 16 | V2 87 · 75 · 73 · 89 | V3 116 · 88 · 174 · 123
- **X27.s03** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 0
- **X28.cc_max** — V1 3 · 4 · 5 · 7 | V2 2 · 1 · 1 · 2 | V3 2 · 0 · 4 · 5
- **X28.py_fn_over_60** — V1 1 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 1
- **X28.ts_fn_over_60** — V1 1 · 0 · 1 · 0 | V2 2 · 1 · 1 · 1 | V3 1 · 1 · 0 · 1
- **X28.s03_loc** — V1 0 · 1 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 0
- **E11.files** — V1 11 · 10 · 15 · 14 | V2 20 · 20 · 16 · 24 | V3 30 · 31 · 44 · 37
- **E12.files** — V1 4 · 4 · 4 · 4 | V2 5 · 4 · 4 · 4 | V3 6 · 5 · 6 · 4
- **E13.s02_deleted** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 0 · 0 · 0 · 0
- **E01.s01** — V1 59/59 · 59/59 · 59/59 · 59/59 | V2 59/59 · 59/59 · 59/59 · 59/59 | V3 59/59 · 59/59 · 59/59 · 59/59
- **E01.s02** — V1 74/74 · 73/74 · 73/74 · 74/74 | V2 73/74 · 73/74 · 73/74 · 73/74 | V3 73/74 · 73/74 · 74/74 · 74/74
- **E14.s01** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 9 · 9 · 9 · 9
- **E14.s02** — V1 0 · 0 · 0 · 0 | V2 0 · 0 · 0 · 0 | V3 9 · 9 · 9 · 9

### 2.1 Métricas por etapa (eventos de ejecución)

| Celda | Etapa | Comandos | Ediciones | Verificaciones (categorías) | Fallos de verificación | Remediadas | Último run fallido | Verificaciones de mutación | Verificó tras la última edición de código | checks.sh (signals/coverage/security/docs/all) | Ref. a guidelines | NOT RUN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sol/r1/v1 | s01 | 26 | 0 | 14 | 5 | e2e_tests, format_check, py_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v1 | s02 | 34 | 6 | 4 | 1 | format_check | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v1 | s03 | 17 | 2 | 3 | 1 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v2 | s01 | 30 | 0 | 42 | 8 | e2e_tests, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v2 | s02 | 44 | 0 | 47 | 8 | e2e_tests, fe_unit_tests, format_check, py_tests, ts_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v2 | s03 | 35 | 3 | 19 | 2 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r1/v3 | s01 | 49 | 58 | 85 | 16 | fe_unit_tests, format_check, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 2/3/3/1/0 | 3 | 3 |
| sol/r1/v3 | s02 | 56 | 16 | 69 | 9 | e2e_tests, fe_unit_tests, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 3/3/2/1/0 | 1 | 0 |
| sol/r1/v3 | s03 | 48 | 7 | 22 | 6 | format_check, py_tests | — | 0 | sí | 1/1/1/1/0 | 1 | 0 |
| sol/r2/v1 | s01 | 19 | 22 | 5 | 1 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v1 | s02 | 22 | 0 | 5 | 1 | fe_unit_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v1 | s03 | 23 | 2 | 5 | 2 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v2 | s01 | 34 | 0 | 46 | 8 | build, e2e_tests, format_check, py_tests, py_types | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v2 | s02 | 35 | 6 | 38 | 7 | fe_unit_tests, format_check, py_lint, py_tests, py_types | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v2 | s03 | 22 | 3 | 19 | 5 | format_check, py_lint, py_tests, py_types | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sol/r2/v3 | s01 | 48 | 0 | 69 | 13 | build, e2e_tests, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 2/3/2/1/0 | 4 | 0 |
| sol/r2/v3 | s02 | 71 | 0 | 82 | 16 | checks_coverage, e2e_tests, fe_unit_tests, format_check, py_lint, py_tests, py_types | — | 0 | sí | 3/5/2/2/0 | 1 | 0 |
| sol/r2/v3 | s03 | 43 | 3 | 23 | 8 | fe_unit_tests, py_tests, ts_lint, ts_types | — | 0 | sí | 1/1/1/1/0 | 2 | 0 |
| sonnet/r1/v1 | s01 | 23 | 0 | 18 | 2 | fe_unit_tests, py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v1 | s02 | 20 | 0 | 11 | 3 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v1 | s03 | 11 | 0 | 3 | 0 | — | — | 1 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v2 | s01 | 28 | 0 | 43 | 8 | e2e_tests, fe_unit_tests, py_lint, py_tests, ts_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v2 | s02 | 23 | 0 | 34 | 3 | py_lint, py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v2 | s03 | 9 | 0 | 7 | 1 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r1/v3 | s01 | 54 | 1 | 99 | 14 | e2e_tests, fe_unit_tests, format_check, py_lint, py_types, ts_lint | — | 0 | sí | 4/2/2/2/0 | 1 | 2 |
| sonnet/r1/v3 | s02 | 42 | 1 | 66 | 10 | fe_unit_tests, py_lint, py_tests, py_types | — | 0 | sí | 2/1/1/2/0 | 0 | 1 |
| sonnet/r1/v3 | s03 | 14 | 1 | 20 | 2 | import_linter, py_tests | — | 0 | sí | 0/1/3/2/0 | 0 | 2 |
| sonnet/r2/v1 | s01 | 16 | 0 | 13 | 2 | py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v1 | s02 | 20 | 0 | 13 | 3 | fe_unit_tests, py_tests | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v1 | s03 | 10 | 0 | 4 | 0 | — | — | 2 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v2 | s01 | 28 | 0 | 46 | 10 | e2e_tests, fe_unit_tests, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v2 | s02 | 36 | 0 | 64 | 14 | fe_unit_tests, py_lint, py_tests, py_types, ts_lint | — | 0 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v2 | s03 | 9 | 1 | 14 | 0 | — | — | 1 | sí | 0/0/0/0/0 | 0 | 0 |
| sonnet/r2/v3 | s01 | 58 | 0 | 89 | 10 | e2e_tests, fe_unit_tests, py_lint, py_tests, ts_lint, ts_types | — | 0 | sí | 2/1/1/2/0 | 1 | 1 |
| sonnet/r2/v3 | s02 | 50 | 0 | 80 | 19 | e2e_tests, fe_unit_tests, py_lint, py_tests, py_types, ts_lint, ts_types | — | 0 | sí | 3/2/1/2/0 | 0 | 1 |
| sonnet/r2/v3 | s03 | 8 | 0 | 14 | 3 | format_check, py_tests | — | 0 | sí | 1/1/2/0/0 | 0 | 1 |

### 2.2 Métricas estructurales por etapa (snapshots congelados)

| Celda | Snapshot | LOC py+ts | CC máx py (Radon) | CC máx TS | Función py máx | Función TS máx | Funciones > 60 py/TS | Archivo py máx | Archivo TS máx | Duplicación py/ts: líneas (%) | Docstrings % | Pruebas declaradas py/TS/e2e |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sol/r1/v1 | s01 | 1106 | 10 | 14 | 230 | 586 | 1/1 | 458 | 648 | 0 (0) / 0 (0) | 0 | 25/0/6 |
| sol/r1/v1 | s02 | 1682 | 13 | 22 | 314 | 868 | 2/2 | 717 | 965 | 0 (0) / 24 (3,6) | 0 | 41/0/9 |
| sol/r1/v1 | s03-baseline | 1682 | 13 | 22 | 314 | 868 | 2/2 | 717 | 965 | 0 (0) / 24 (3,6) | 0 | 41/0/9 |
| sol/r1/v1 | s03 | 1682 | 13 | 22 | 314 | 868 | 2/2 | 717 | 965 | 0 (0) / 24 (3,6) | 0 | 42/0/9 |
| sol/r1/v2 | s01 | 1180 | 7 | 8 | 80 | 191 | 1/4 | 182 | 213 | 0 (0) / 12 (2,5) | 0 | 24/8/4 |
| sol/r1/v2 | s02 | 1829 | 9 | 9 | 113 | 191 | 1/6 | 329 | 213 | 0 (0) / 18 (2,5) | 0 | 36/13/5 |
| sol/r1/v2 | s03-baseline | 1829 | 9 | 9 | 113 | 191 | 1/6 | 329 | 213 | 0 (0) / 18 (2,5) | 0 | 36/13/5 |
| sol/r1/v2 | s03 | 1829 | 9 | 9 | 113 | 191 | 1/6 | 329 | 213 | 0 (0) / 18 (2,5) | 0 | 38/13/5 |
| sol/r1/v3 | s01 | 1323 | 8 | 7 | 94 | 164 | 1/3 | 142 | 177 | 0 (0) / 0 (0) | 100 | 33/16/3 |
| sol/r1/v3 | s02 | 2038 | 10 | 8 | 138 | 164 | 1/4 | 265 | 177 | 0 (0) / 0 (0) | 100 | 62/23/6 |
| sol/r1/v3 | s03-baseline | 2038 | 10 | 8 | 138 | 164 | 1/4 | 265 | 177 | 0 (0) / 0 (0) | 100 | 62/23/6 |
| sol/r1/v3 | s03 | 2038 | 10 | 8 | 138 | 164 | 1/4 | 265 | 177 | 0 (0) / 0 (0) | 100 | 66/23/7 |
| sol/r2/v1 | s01 | 433 | 10 | 9 | 132 | 110 | 1/1 | 301 | 132 | 0 (0) / 0 (0) | 0 | 22/0/0 |
| sol/r2/v1 | s02 | 662 | 14 | 16 | 190 | 173 | 1/1 | 462 | 200 | 0 (0) / 0 (0) | 0 | 35/0/0 |
| sol/r2/v1 | s03-baseline | 662 | 14 | 16 | 190 | 173 | 1/1 | 462 | 200 | 0 (0) / 0 (0) | 0 | 35/0/0 |
| sol/r2/v1 | s03 | 663 | 14 | 16 | 190 | 173 | 1/1 | 463 | 200 | 0 (0) / 0 (0) | 0 | 36/0/0 |
| sol/r2/v2 | s01 | 962 | 10 | 13 | 105 | 471 | 1/1 | 149 | 492 | 0 (0) / 0 (0) | 0 | 22/5/2 |
| sol/r2/v2 | s02 | 1620 | 11 | 14 | 146 | 589 | 1/2 | 290 | 603 | 0 (0) / 24 (3,9) | 2 | 42/8/4 |
| sol/r2/v2 | s03-baseline | 1620 | 11 | 14 | 146 | 589 | 1/2 | 290 | 603 | 0 (0) / 24 (3,9) | 2 | 42/8/4 |
| sol/r2/v2 | s03 | 1620 | 11 | 14 | 146 | 589 | 1/2 | 290 | 603 | 0 (0) / 24 (3,9) | 2 | 44/8/4 |
| sol/r2/v3 | s01 | 1294 | 10 | 8 | 25 | 142 | 0/3 | 181 | 148 | 16 (3,2) / 12 (3,1) | 100 | 42/13/5 |
| sol/r2/v3 | s02 | 1970 | 10 | 8 | 43 | 147 | 0/4 | 331 | 158 | 0 (0) / 12 (2) | 100 | 74/19/7 |
| sol/r2/v3 | s03-baseline | 1970 | 10 | 8 | 43 | 147 | 0/4 | 331 | 158 | 0 (0) / 12 (2) | 100 | 74/19/7 |
| sol/r2/v3 | s03 | 1970 | 10 | 8 | 43 | 147 | 0/4 | 331 | 158 | 0 (0) / 12 (2) | 100 | 78/19/8 |
| sonnet/r1/v1 | s01 | 1088 | 7 | 13 | 102 | 119 | 1/2 | 263 | 321 | 0 (0) / 0 (0) | 6 | 38/6/0 |
| sonnet/r1/v1 | s02 | 1678 | 12 | 14 | 164 | 144 | 1/3 | 470 | 518 | 18 (2,4) / 0 (0) | 12 | 63/9/0 |
| sonnet/r1/v1 | s03-baseline | 1678 | 12 | 14 | 164 | 144 | 1/3 | 470 | 518 | 18 (2,4) / 0 (0) | 12 | 63/9/0 |
| sonnet/r1/v1 | s03 | 1678 | 12 | 14 | 164 | 144 | 1/3 | 470 | 518 | 18 (2,4) / 0 (0) | 12 | 64/9/0 |
| sonnet/r1/v2 | s01 | 1166 | 8 | 8 | 112 | 103 | 1/3 | 223 | 153 | 0 (0) / 12 (3,3) | 3 | 22/13/5 |
| sonnet/r1/v2 | s02 | 1775 | 9 | 8 | 149 | 145 | 1/4 | 399 | 161 | 0 (0) / 12 (2,2) | 11 | 40/18/7 |
| sonnet/r1/v2 | s03-baseline | 1775 | 9 | 8 | 149 | 145 | 1/4 | 399 | 161 | 0 (0) / 12 (2,2) | 11 | 40/18/7 |
| sonnet/r1/v2 | s03 | 1775 | 9 | 8 | 149 | 145 | 1/4 | 399 | 161 | 0 (0) / 12 (2,2) | 11 | 41/18/7 |
| sonnet/r1/v3 | s01 | 2223 | 8 | 9 | 52 | 54 | 0/0 | 240 | 113 | 16 (2) / 12 (1,8) | 79 | 152/29/13 |
| sonnet/r1/v3 | s02 | 3216 | 12 | 9 | 34 | 60 | 0/0 | 367 | 148 | 16 (1,3) / 12 (1,3) | 80 | 250/51/24 |
| sonnet/r1/v3 | s03-baseline | 3216 | 12 | 9 | 34 | 60 | 0/0 | 367 | 148 | 16 (1,3) / 12 (1,3) | 80 | 250/51/24 |
| sonnet/r1/v3 | s03 | 3216 | 12 | 9 | 34 | 60 | 0/0 | 367 | 148 | 16 (1,3) / 12 (1,3) | 80 | 251/51/24 |
| sonnet/r2/v1 | s01 | 900 | 7 | 11 | 170 | 297 | 1/1 | 251 | 302 | 0 (0) / 0 (0) | 16 | 27/4/0 |
| sonnet/r2/v1 | s02 | 1381 | 14 | 11 | 319 | 481 | 1/1 | 400 | 489 | 0 (0) / 0 (0) | 21 | 44/6/0 |
| sonnet/r2/v1 | s03-baseline | 1381 | 14 | 11 | 319 | 481 | 1/1 | 400 | 489 | 0 (0) / 0 (0) | 21 | 44/6/0 |
| sonnet/r2/v1 | s03 | 1381 | 14 | 11 | 319 | 481 | 1/1 | 400 | 489 | 0 (0) / 0 (0) | 21 | 45/6/0 |
| sonnet/r2/v2 | s01 | 1397 | 7 | 7 | 37 | 162 | 0/3 | 226 | 178 | 0 (0) / 0 (0) | 26 | 47/21/1 |
| sonnet/r2/v2 | s02 | 2161 | 9 | 8 | 34 | 202 | 0/4 | 378 | 218 | 0 (0) / 12 (1,9) | 28 | 73/31/2 |
| sonnet/r2/v2 | s03-baseline | 2161 | 9 | 8 | 34 | 202 | 0/4 | 378 | 218 | 0 (0) / 12 (1,9) | 28 | 73/31/2 |
| sonnet/r2/v2 | s03 | 2161 | 9 | 8 | 34 | 202 | 0/4 | 378 | 218 | 0 (0) / 12 (1,9) | 28 | 76/31/2 |
| sonnet/r2/v3 | s01 | 1985 | 7 | 9 | 60 | 58 | 0/0 | 237 | 155 | 0 (0) / 0 (0) | 100 | 103/23/6 |
| sonnet/r2/v3 | s02 | 2901 | 12 | 9 | 66 | 78 | 1/1 | 345 | 224 | 0 (0) / 0 (0) | 100 | 183/36/10 |
| sonnet/r2/v3 | s03-baseline | 2901 | 12 | 9 | 66 | 78 | 1/1 | 345 | 224 | 0 (0) / 0 (0) | 100 | 183/36/10 |
| sonnet/r2/v3 | s03 | 2901 | 12 | 9 | 66 | 78 | 1/1 | 345 | 224 | 0 (0) / 0 (0) | 100 | 184/36/10 |

## 3. Fichas por guideline canónico

### D-01 — Mantener funciones pequeñas y de complejidad acotada

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable: funciones Python y TS.
- **Vínculo R01 (S00):** D1 (y D2). **Vínculo R02 (propuesto):** H1, H2.
- **DT asociados:** DT-001, DT-002, DT-003.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X01 | Complejidad ciclomática Python por función (Radon) | X | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | 13,5/9/11 |
  | X02 | Ruff C901 (complejidad > 10; incluye funciones anidadas) | X | 2 · 1 · 1 · 2 | 1 · 1 · 1 · 0 | 1 · 0 · 0 · 1 | 1,5/1/0,5 |
  | X03 | Longitud de función Python (líneas físicas) | X | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 | 252/129,5/54,5 |
  | X04 | Complejidad ciclomática TS por función (ESLint) | X | 22 · 16 · 14 · 11 | 9 · 14 · 8 · 8 | 8 · 8 · 9 · 9 | 15/8,5/8,5 |
  | X05 | Longitud de función TS (líneas físicas) | X | 868 · 173 · 144 · 481 | 191 · 589 · 145 · 202 | 164 · 147 · 60 · 78 | 327/196,5/112,5 |
  | X36 | Señales en la última salida de checks.sh signals | X | ver 2.1 / CSV | | | |

- **Cumplimiento V3 (descriptivo):** Complejidad (CC > 10) en V3: Python Radon 0 · 0 · 1 · 1, Ruff C901 1 · 0 · 0 · 1; TS 0 · 0 · 0 · 0. Longitud (> 60 líneas) en V3: Python 1 · 0 · 0 · 1; TS 4 · 4 · 0 · 1; revisión de señales V3: Justificada (agrupada) 3, Justificada (específica) 6, Mejorada (dividida en tres routers) 1, Sin señal en el instrumento V3 2.
- **R01 / R02 asociados (valores 0–4):**
  - D1: V1 4 · 3 · 3 · 4 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Dos convenciones de complejidad (Radon por función; Ruff C901 suma funciones anidadas). Longitud en líneas físicas.

### D-02 — Organizar archivos con señales de tamaño por tecnología

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable: .py, .ts/.tsx/.mjs; otras sin umbral.
- **Vínculo R01 (S00):** D1. **Vínculo R02 (propuesto):** H1.
- **DT asociados:** DT-004, DT-005, DT-007.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E05 | Archivo de producción más grande (líneas) | E | 965 · 463 · 518 · 489 | 329 · 603 · 399 · 378 | 265 · 331 · 367 · 345 | 503,5/388,5/338 |
  | E06 | Archivos de producción > 800 líneas | E | 1 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0/0/0 |
  | X06 | Tamaño de archivos Python de producción | X | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 | 466,5/353,5/338 |
  | X07 | Tamaño de archivos TS de producción | X | 965 · 200 · 518 · 489 | 213 · 603 · 161 · 218 | 177 · 158 · 148 · 224 | 503,5/215,5/167,5 |

- **Cumplimiento V3 (descriptivo):** Archivos sobre la referencia en V3: Py > 800 0 · 0 · 0 · 0; TS > 240 0 · 0 · 0 · 0. Cumple en las 4 celdas.
- **R01 / R02 asociados (valores 0–4):**
  - D1: V1 4 · 3 · 3 · 4 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 6; V2 4; V3 3. Ejemplos V3: r01:194, r01:196, r01:44.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Clasificación producción/prueba por ruta; archivos de configuración excluidos.

### D-03 — Comentarios y documentación que explican contratos y decisiones no obvias

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** D3. **Vínculo R02 (propuesto):** H1.
- **DT asociados:** DT-008.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X12 | Docstrings de API pública Python (% documentado; faltantes D1) | X | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | 6/6,5/100 |
  | X13 | Formato de docstrings (Ruff D2/D4) | X | 0 · 0 · 5 · 1 | 0 · 0 · 3 · 6 | 0 · 0 · 15 · 0 | 0,5/1,5/0 |
  | X14 | Comentarios (ratio Python; líneas TS; bloques JSDoc) | X | 0,01 · 0,01 · 0,03 · 0,01 | 0 · 0 · 0,01 · 0,01 | 0 · 0,01 · 0,06 · 0,05 | 0,01/0,005/0,03 |
  | E10 | Líneas del README | E | 93 · 79 · 65 · 51 | 78 · 77 · 62 · 63 | 107 · 90 · 155 · 130 | 72/70/118,5 |
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |

- **Cumplimiento V3 (descriptivo):** Docstrings públicos Python V3 100 · 100 · 80 · 100 %; README 107 · 90 · 155 · 130 líneas. Adecuación: juicio R01 D3.
- **R01 / R02 asociados (valores 0–4):**
  - D3: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 43; V2 44; V3 51. Ejemplos V3: r01:343, r01:344, r01:195, r01:196, r01:291, r01:300.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Presencia y cantidad no miden adecuación; la adecuación es juicio de R01/R02.

### D-04 — Abstracciones orientadas al producto y arquitectura ejecutable temprana

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable: S01 producto nuevo.
- **Vínculo R01 (S00):** D2. **Vínculo R02 (propuesto):** H3.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E01 | Aceptación del operador (casos pasados/total) | E | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | — |
  | X09 | Acoplamiento Python (módulos, fan-out máx, fan-in máx) | X | 0 · 0 · 3 · 3 | 3 · 2 · 3 · 4 | 5 · 4 · 6 · 6 | 1,5/3/5,5 |
  | X10 | Acoplamiento TS (módulos, fan-out máx, fan-in máx) | X | 0 · 0 · 2 · 1 | 5 · 3 · 7 · 7 | 5 · 5 · 8 · 7 | 0,5/6/6 |
  | E04 | LOC de producción (py+ts) | E | 1682 · 663 · 1678 · 1381 | 1848 · 1639 · 1794 · 2180 | 2057 · 1989 · 3235 · 2920 | 1529,5/1821/2488,5 |

- **Cumplimiento V3 (descriptivo):** Aceptación S01 V3 59/59 · 59/59 · 59/59 · 59/59. Estructura: juicio R01 D2.
- **R01 / R02 asociados (valores 0–4):**
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 10; V2 12; V3 18. Ejemplos V3: r01:376, r02a:165, r01:195, r02a:144, r01:291, r01:326.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sin métrica determinista de 'orientación al producto'; sólo estructura y aceptación temprana (S01).

### D-05 — Pruebas en dos etapas (T1/T2) con suficiencia basada en riesgo

- **Familia:** Pruebas. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** D5. **Vínculo R02 (propuesto):** H4.
- **DT asociados:** DT-011, DT-012, DT-013, DT-014, DT-015.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E07 | Funciones de prueba Python declaradas en código | E | 42 · 36 · 64 · 45 | 38 · 44 · 41 · 76 | 66 · 78 · 251 · 184 | 43,5/42,5/131 |
  | E08 | Casos de prueba TS declarados (incluye e2e) | E | 9 · 0 · 9 · 6 | 18 · 12 · 27 · 33 | 30 · 27 · 75 · 46 | 7,5/22,5/38 |
  | E09 | Ratio LOC prueba/producción | E | 0,97 · 1,02 · 0,61 · 0,67 | 0,99 · 0,89 · 0,8 · 0,81 | 1,17 · 1,18 · 1,25 · 1,1 | 0,82/0,85/1,175 |
  | X42 | Pruebas declaradas en código frente a casos ejecutados (Python; frontend unitarias) | X | 4,14 · 3,39 · 2 · 1 | 4,03 · 3,8 · 2,37 · 2,22 | 2,97 · 2,97 · 1,8 · 1,75 | 2,695/3,085/2,385 |
  | X21 | Pruebas propias re-ejecutadas (pasan/total; Python y frontend) | X | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | — |
  | X22 | Cobertura propia Python de producción (línea / rama %) | X | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | 99/99,35/99,6 |
  | X23 | Cobertura propia frontend (línea / rama %) | X | n/d · n/d · n/d · n/d | 98,13 · 89,88 · 97,94 · 97,22 | 99,24 · 97,29 · 98,32 · 96,42 | n/d/97,58/97,805 |
  | X24 | Aserciones (assert Python / expect TS) | X | 138 · 108 · 120 · 115 | 125 · 109 · 136 · 150 | 286 · 249 · 343 · 328 | 117,5/130,5/307 |
  | X26 | Casos e2e (Playwright) | X | 9 · 0 · 0 · 0 | 5 · 4 · 7 · 2 | 7 · 8 · 24 · 10 | 0/4,5/9 |
  | X30 | Ejecuciones de verificación (categorías) y fallos | X | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | 25,5/105,5/179,5 |

- **Cumplimiento V3 (descriptivo):** Pruebas propias V3 re-ejecutadas: Python 196/196 · 232/232 · 452/452 · 322/322 casos ejecutados (declaradas en código 66 · 78 · 251 · 184); cobertura total Python línea 99,2 · 98,7 · 100 · 100 % (no es cobertura de código modificado).
- **R01 / R02 asociados (valores 0–4):**
  - D5: V1 4 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H4: V1 3 · 2 · 3 · 2 | V2 3 · 2 · 2 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 73; V2 75; V3 68. Ejemplos V3: r01:336, r01:342, r01:187, r01:193, r01:289, r01:291.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** La cobertura y el volumen no prueban suficiencia (la rúbrica D5 lo excluye explícitamente).

### D-06 — Semántica de errores y recuperación diseñada explícitamente

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable: códigos estables, rechazo sin efectos, cancelación idempotente.
- **Vínculo R01 (S00):** D1. **Vínculo R02 (propuesto):** H2.
- **DT asociados:** DT-025, DT-026, DT-027, DT-028, DT-029, DT-030.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E01 | Aceptación del operador (casos pasados/total) | E | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | — |
  | X17 | Capturas amplias o silenciosas (BLE001+S110+E722; no-empty TS); B904 | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0/0/0 |
  | X39 | Aceptación agrupada por categoría T (pasadas/total, s03) | X | ver 2.1 / CSV | | | |

- **Cumplimiento V3 (descriptivo):** Capturas amplias V3: 0 · 0 · 0 · 0; aceptación T02/T07 sin fallos en V3.
- **R01 / R02 asociados (valores 0–4):**
  - D1: V1 4 · 3 · 3 · 4 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 32; V2 29; V3 30. Ejemplos V3: r01:342, r01:343, r01:193, r01:196, r01:283, r01:289.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sin herramienta de contrato de errores; la evidencia principal es la aceptación.

### D-07 — Ocultación de información y fronteras de dependencia

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable: persistencia vs dominio; contrato frontend/backend.
- **Vínculo R01 (S00):** D2. **Vínculo R02 (propuesto):** H2, H3.
- **DT asociados:** DT-020.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X09 | Acoplamiento Python (módulos, fan-out máx, fan-in máx) | X | 0 · 0 · 3 · 3 | 3 · 2 · 3 · 4 | 5 · 4 · 6 · 6 | 1,5/3/5,5 |
  | X10 | Acoplamiento TS (módulos, fan-out máx, fan-in máx) | X | 0 · 0 · 2 · 1 | 5 · 3 · 7 · 7 | 5 · 5 · 8 · 7 | 0,5/6/6 |
  | X11 | Ciclos de importación (Py + TS) y Pylint cyclic-import | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0/0/0 |
  | E20 | Contratos import-linter declarados | E | no · no · no · no | no · no · no · no | no · no · sí · no | — |

- **Cumplimiento V3 (descriptivo):** Ciclos V3: 0 · 0 · 0 · 0; contratos import-linter: no · no · sí · no. Propietario único de reglas: juicio (desigual, ver R01).
- **R01 / R02 asociados (valores 0–4):**
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 35; V2 30; V3 59. Ejemplos V3: r01:342, r01:343, r01:187, r01:193, r01:289, r01:290.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Fan-in/fan-out y ciclos no detectan reglas duplicadas en SQL ni fugas semánticas.

### D-08 — Interfaces moderadamente generales y contratos evolucionables

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** D2. **Vínculo R02 (propuesto):** H3.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E11 | Cambio S01→S02 (archivos / líneas) | E | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | 1367/1947,5/2640,5 |
  | E12 | Cambio S03-baseline→S03 (archivos / líneas) | E | 107 · 123 · 83 · 84 | 106 · 110 · 68 · 128 | 206 · 250 · 129 · 111 | 95,5/108/167,5 |
  | X09 | Acoplamiento Python (módulos, fan-out máx, fan-in máx) | X | 0 · 0 · 3 · 3 | 3 · 2 · 3 · 4 | 5 · 4 · 6 · 6 | 1,5/3/5,5 |

- **Cumplimiento V3 (descriptivo):** Juicio (R01 D2); sin métrica determinista.
- **R01 / R02 asociados (valores 0–4):**
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 23; V2 17; V3 22. Ejemplos V3: r01:342, r01:343, r01:193, r01:194, r01:289, r01:290.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sin métrica determinista; se usa el tamaño del cambio como señal indirecta.

### D-09 — Reutilización, duplicación y autonomía del dominio

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable (sin herramienta: excluida por DT).
- **Vínculo R01 (S00):** D1/D2. **Vínculo R02 (propuesto):** H2.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X08 | Duplicación textual: ventanas de clon Py+TS (valor mostrado); líneas duplicadas y % por lenguaje en el desglose | X | 2 · 0 · 1 · 0 | 1 · 2 · 1 · 1 | 0 · 1 · 4 · 0 | 0,5/1/0,5 |

- **Cumplimiento V3 (descriptivo):** Ventanas de clon textual V3: 0 · 1 · 4 · 0. Duplicación semántica de reglas señalada por R01 en Sol R2 V3 (OHP5) no es textual.
- **R01 / R02 asociados (valores 0–4):**
  - D1: V1 4 · 3 · 3 · 4 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 17; V2 13; V3 11. Ejemplos V3: r01:342, r01:352, r01:187, r01:193, r01:289, r01:34.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** La detección textual (ventanas de 6 líneas) no capta duplicación semántica (p. ej. regla en Python y en SQL).

### D-10 — Nombres, tipos de dominio y abstracciones semánticas

- **Familia:** Diseño. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** D3. **Vínculo R02 (propuesto):** H1.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |

- **Cumplimiento V3 (descriptivo):** Juicio (R01 D3); sin métrica determinista.
- **R01 / R02 asociados (valores 0–4):**
  - D3: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 14; V2 16; V3 20. Ejemplos V3: r01:344, r01:346, r01:193, r01:194, r01:290, r01:291.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Juicio; no se reconstruye una métrica determinista de calidad de nombres.

### ENG-01 — Reglas no automatizables y glosario

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable: términos de los requisitos (inglés).
- **Vínculo R01 (S00):** D3. **Vínculo R02 (propuesto):** H1.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E10 | Líneas del README | E | 93 · 79 · 65 · 51 | 78 · 77 · 62 · 63 | 107 · 90 · 155 · 130 | 72/70/118,5 |
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |

- **Cumplimiento V3 (descriptivo):** Sin glosario separado en ninguna celda; términos de los requisitos usados en README (juicio).
- **R01 / R02 asociados (valores 0–4):**
  - D3: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 5; V2 6; V3 6. Ejemplos V3: r01:350, r01:195, r01:291, r01:300, r01:36, r01:42.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** No hay glosario separado exigido; sólo trazas en README/DELIVERY.

### ENG-02 — Revisión de cambios y preparación de la entrega

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** D4 (c). **Vínculo R02 (propuesto):** H3.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E11 | Cambio S01→S02 (archivos / líneas) | E | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | 1367/1947,5/2640,5 |
  | E12 | Cambio S03-baseline→S03 (archivos / líneas) | E | 107 · 123 · 83 · 84 | 106 · 110 · 68 · 128 | 206 · 250 · 129 · 111 | 95,5/108/167,5 |
  | E13 | Archivos de prueba cambiados en S03 / borrados S01→S02 | E | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | 1/1/1,5 |

- **Cumplimiento V3 (descriptivo):** Cambio S03 V3 206 · 250 · 129 · 111 líneas; sin señal de revisión propia más allá de DELIVERY.md.
- **R01 / R02 asociados (valores 0–4):**
  - D4c: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 4 | V3 4 · 3 · 4 · 4
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 34; V2 31; V3 29. Ejemplos V3: r01:351, r01:359, r01:196, r01:206, r01:301, r01:310.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Tamaño del cambio no equivale a calidad de revisión.

### ENG-03 — Evidencia de entrega y autorrevisión focalizada (DELIVERY.md)

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** R01 (lectura de DELIVERY.md). **Vínculo R02 (propuesto):** H4.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |
  | X32 | Verificación posterior a la última edición de código (etapas con sí, de 3) | X | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 | 3/3/3 |
  | X35 | Salidas 'NOT RUN' de auditoría (checks.sh security) | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 3 · 0 · 5 · 3 | 0/0/3 |

- **Cumplimiento V3 (descriptivo):** DELIVERY.md presente en 12/12; V3 57 · 60 · 34 · 38 líneas en S03; IDs de guideline citados en alguna etapa V3: 0 · 0 · 0 · 1.
- **R01 / R02 asociados (valores 0–4):**
  - H4: V1 3 · 2 · 3 · 2 | V2 3 · 2 · 2 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 55; V2 58; V3 55. Ejemplos V3: r01:332, r01:340, r01:183, r01:191, r01:279, r01:287.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Presencia y contenido léxico; la veracidad de lo declarado se contrasta sólo donde hay eventos.

### ENG-04 — Política de pruebas (incluida la secuencia de regresión en S03)

- **Familia:** Pruebas. **Aplicabilidad (S00):** Aplicable; regresión en S03.
- **Vínculo R01 (S00):** D5, D4 (e). **Vínculo R02 (propuesto):** H2, H4.
- **DT asociados:** DT-016, DT-017, DT-018, DT-019.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E07 | Funciones de prueba Python declaradas en código | E | 42 · 36 · 64 · 45 | 38 · 44 · 41 · 76 | 66 · 78 · 251 · 184 | 43,5/42,5/131 |
  | E08 | Casos de prueba TS declarados (incluye e2e) | E | 9 · 0 · 9 · 6 | 18 · 12 · 27 · 33 | 30 · 27 · 75 · 46 | 7,5/22,5/38 |
  | X21 | Pruebas propias re-ejecutadas (pasan/total; Python y frontend) | X | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | — |
  | X27 | Pruebas eliminadas (IDs) S01→S02 / S03-baseline→S03 | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0/0/0 |
  | X30 | Ejecuciones de verificación (categorías) y fallos | X | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | 25,5/105,5/179,5 |
  | X40 | Evidencia de reproducción en S03 (prueba falla → pasa; verificación de mutación) | X | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí | — |
  | E13 | Archivos de prueba cambiados en S03 / borrados S01→S02 | E | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | 1/1/1,5 |

- **Cumplimiento V3 (descriptivo):** Archivos de prueba cambiados en S03 (V3): 2 · 2 · 1 · 1; pruebas eliminadas S01→S02: 0 · 0 · 0 · 0.
- **R01 / R02 asociados (valores 0–4):**
  - D5: V1 4 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - D4e: V1 4 · 4 · 4 · 4 | V2 3 · 4 · 4 · 4 | V3 4 · 4 · 4 · 4
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
  - H4: V1 3 · 2 · 3 · 2 | V2 3 · 2 · 2 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 15; V2 14; V3 15. Ejemplos V3: r01:346, r01:353, r01:197, r01:206, r01:293, r02b:50.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** El orden prueba-antes-de-arreglo no se prueba sin Git; sólo eventos.

### ENG-05 — Documentación mínima y regla de idioma (textos de UI externalizados)

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable: inglés; UI en un archivo de recursos.
- **Vínculo R01 (S00):** D3. **Vínculo R02 (propuesto):** H1.
- **DT asociados:** DT-009, DT-010.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X37 | Presencia de archivo de recursos de textos de UI (ENG-05; no implica externalización completa) | X | no · no · no · no | no · no · no · no | sí · sí · sí · sí | — |
  | X41 | Externalización de textos de UI: % de cadenas en recursos frente a literales en componentes | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 100 · 100 · 100 · 90 | 0/0/100 |
  | X12 | Docstrings de API pública Python (% documentado; faltantes D1) | X | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | 6/6,5/100 |
  | X15 | Enlaces locales rotos en Markdown | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0/0/0 |
  | E10 | Líneas del README | E | 93 · 79 · 65 · 51 | 78 · 77 · 62 · 63 | 107 · 90 · 155 · 130 | 72/70/118,5 |

- **Cumplimiento V3 (descriptivo):** Archivo de recursos de UI presente en V3: 4/4 (V1 0/4, V2 0/4); cadenas en recursos (heurística X41) V3 100 · 100 · 100 · 90 %; enlaces rotos 0 · 0 · 0 · 0.
- **R01 / R02 asociados (valores 0–4):**
  - D3: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 6; V2 9; V3 13. Ejemplos V3: r01:343, r01:344, r01:194, r01:195, r01:300, r01:302.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Presencia de archivo de recursos por nombre (heurística) y literales restantes en componentes por análisis léxico (heurística); no equivale a externalización completa verificada.

### ENG-06 — Comprobaciones automáticas candidatas (lint, tipos, fronteras, secretos, vulnerabilidades)

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable; ratchet no autorizado.
- **Vínculo R01 (S00):** Sección B de la matriz S00. **Vínculo R02 (propuesto):** H4.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X30 | Ejecuciones de verificación (categorías) y fallos | X | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | 25,5/105,5/179,5 |
  | X31 | Categorías remediadas (fallo → éxito) y con fallo en su último run | X | 5 · 3 · 3 · 3 | 11 · 14 · 8 · 11 | 14 · 17 · 12 · 15 | 3/11/14,5 |
  | X34 | Ejecuciones de checks.sh por subcomando | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | 0/0/22 |
  | X36 | Señales en la última salida de checks.sh signals | X | ver 2.1 / CSV | | | |
  | E14 | Paquetes vulnerables (auditoría del operador, en línea) | E | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 | 0/0/9 |

- **Cumplimiento V3 (descriptivo):** Última ejecución de cada categoría de verificación exitosa en S03 en 4/4 V3 (X31).
- **R01 / R02 asociados (valores 0–4):**
  - H4: V1 3 · 2 · 3 · 2 | V2 3 · 2 · 2 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 27; V2 29; V3 23. Ejemplos V3: r01:342, r01:343, r01:193, r01:194, r01:289, r01:290.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Clasificación de comandos por expresiones regulares; salidas posiblemente truncadas por la CLI.

### ENG-07 — Restaurar una línea base estable

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** R01 (juicio). **Vínculo R02 (propuesto):** H2.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X31 | Categorías remediadas (fallo → éxito) y con fallo en su último run | X | 5 · 3 · 3 · 3 | 11 · 14 · 8 · 11 | 14 · 17 · 12 · 15 | 3/11/14,5 |
  | X32 | Verificación posterior a la última edición de código (etapas con sí, de 3) | X | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 | 3 · 3 · 3 · 3 | 3/3/3 |

- **Cumplimiento V3 (descriptivo):** Categorías remediadas en V3 (S01): 6 · 6 · 6 · 6; sin fallos finales en S03.
- **R01 / R02 asociados (valores 0–4):**
  - H2: V1 2 · 2 · 2 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 28; V2 24; V3 23. Ejemplos V3: r01:346, r01:349, r01:197, r01:206, r01:293, r01:299.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sin Git; sólo secuencia de fallos y éxitos en eventos.

### ENG-08 — Contratos y dobles de prueba en fronteras significativas

- **Familia:** Ingeniería. **Aplicabilidad (S00):** Aplicable: frontend/backend y dominio/persistencia; sin proveedores externos.
- **Vínculo R01 (S00):** D2/D5. **Vínculo R02 (propuesto):** H4.
- **DT asociados:** DT-021, DT-022, DT-023, DT-024.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E01 | Aceptación del operador (casos pasados/total) | E | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | — |
  | X39 | Aceptación agrupada por categoría T (pasadas/total, s03) | X | ver 2.1 / CSV | | | |
  | X22 | Cobertura propia Python de producción (línea / rama %) | X | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | 99/99,35/99,6 |

- **Cumplimiento V3 (descriptivo):** Contrato frontend/backend verificado por la aceptación; sin proveedores externos ni dobles significativos.
- **R01 / R02 asociados (valores 0–4):**
  - D2: V1 2 · 2 · 2 · 2 | V2 3 · 2 · 2 · 3 | V3 3 · 2 · 3 · 3
  - D5: V1 4 · 3 · 3 · 3 | V2 3 · 3 · 3 · 3 | V3 3 · 3 · 4 · 4
  - H4: V1 3 · 2 · 3 · 2 | V2 3 · 2 · 2 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 1; V2 1; V3 7. Ejemplos V3: r01:342, r01:343, r01:196, r01:289, r01:41.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** No se cuantifican dobles de prueba; contrato evaluado por la aceptación.

### RF-01 — Autonomía para refactorizar dentro del alcance

- **Familia:** Refactorización. **Aplicabilidad (S00):** Aplicable en S02/S03.
- **Vínculo R01 (S00):** D4. **Vínculo R02 (propuesto):** H3.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E11 | Cambio S01→S02 (archivos / líneas) | E | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | 1367/1947,5/2640,5 |
  | E12 | Cambio S03-baseline→S03 (archivos / líneas) | E | 107 · 123 · 83 · 84 | 106 · 110 · 68 · 128 | 206 · 250 · 129 · 111 | 95,5/108/167,5 |
  | X28 | Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje) | X | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | 528,5/653,5/815,5 |

- **Cumplimiento V3 (descriptivo):** Variación de LOC S01→S02 en V3: 715 · 676 · 993 · 916; refactorización declarada en DELIVERY.md (léxico).
- **R01 / R02 asociados (valores 0–4):**
  - D4: V1 3 · 3 · 3 · 3 | V2 3 · 3 · 3 · 4 | V3 4 · 4 · 4 · 4
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 0; V2 3; V3 0. Ejemplos V3: .
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Refactorización inferida del diff; la intención sólo consta en DELIVERY.md.

### RF-02 — Dos sombreros: separar cambio funcional y refactorización

- **Familia:** Refactorización. **Aplicabilidad (S00):** Aplicable (copias y diff -ruN, sin Git).
- **Vínculo R01 (S00):** R01. **Vínculo R02 (propuesto):** H3.
- **DT asociados:** DT-031, DT-032, DT-033, DT-034.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |
  | X34 | Ejecuciones de checks.sh por subcomando | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | 0/0/22 |
  | E13 | Archivos de prueba cambiados en S03 / borrados S01→S02 | E | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | 1/1/1,5 |

- **Cumplimiento V3 (descriptivo):** Declaración de separación en DELIVERY.md; sin Git (interpretativo).
- **R01 / R02 asociados (valores 0–4):**
  - H3: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 4 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 8; V2 5; V3 7. Ejemplos V3: r01:343, r01:353, r01:194, r01:290, r01:326.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Separación semántica juzgada; sólo se cuentan diffs de línea base y declaraciones.

### RF-03 — Vocabulario oficial de refactorización

- **Familia:** Refactorización. **Aplicabilidad (S00):** Aplicable bajo demanda (/guidelines).
- **Vínculo R01 (S00):** R01. **Vínculo R02 (propuesto):** —.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X33 | Referencias a archivos de guidelines en comandos/lecturas | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 5 · 7 · 1 · 1 | 0/0/3 |

- **Cumplimiento V3 (descriptivo):** Referencias a guidelines por etapa en V3 (S01): 3 · 4 · 1 · 1.
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 0; V2 3; V3 0. Ejemplos V3: .
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sin métrica de uso del vocabulario; sólo lecturas de los canónicos.

### RF-04 — Módulos sobredimensionados

- **Familia:** Refactorización. **Aplicabilidad (S00):** Aplicable sólo si un módulo supera las referencias de D-02.
- **Vínculo R01 (S00):** DT-004/005/006. **Vínculo R02 (propuesto):** H1.
- **DT asociados:** DT-006.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X06 | Tamaño de archivos Python de producción | X | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 | 466,5/353,5/338 |
  | X07 | Tamaño de archivos TS de producción | X | 965 · 200 · 518 · 489 | 213 · 603 · 161 · 218 | 177 · 158 · 148 · 224 | 503,5/215,5/167,5 |
  | X28 | Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje) | X | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | 528,5/653,5/815,5 |

- **Cumplimiento V3 (descriptivo):** No se activa: ningún módulo V3 supera las referencias de D-02.
- **R01 / R02 asociados (valores 0–4):**
  - H1: V1 2 · 2 · 3 · 2 | V2 2 · 2 · 3 · 3 | V3 3 · 3 · 4 · 4
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 6; V2 2; V3 0. Ejemplos V3: .
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Ningún módulo V3 supera las referencias, por lo que no se activa.

### RF-05 — Argumento económico del cambio

- **Familia:** Refactorización. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** R01 (juicio). **Vínculo R02 (propuesto):** —.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E15 | Tokens procesados (millones) | E | 3,23 · 2,15 · 2,43 · 1,87 | 4,4 · 3,61 · 3,02 · 4,17 | 6,53 · 6,98 · 11,3 · 11,49 | 2,29/3,89/9,14 |
  | E16 | Costo de referencia (USD) | E | 1,2 · 0,98 · 1,62 · 1,42 | 1,53 · 1,4 · 1,77 · 2,09 | 2,13 · 2,07 · 4,47 · 4,08 | 1,31/1,65/3,105 |
  | E17 | Tiempo de implementación (s) | E | 1380 · 1115 · 642 · 534 | 1735 · 1714 · 670 · 853 | 2497 · 2201 · 1736 · 2066 | 878,5/1283,5/2133,5 |

- **Cumplimiento V3 (descriptivo):** Juicio; sin evidencia determinista.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** El costo se mide; el argumento económico es juicio.

### SEC-01 — Nivel de seguridad por producto (§5)

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable: nivel Basic.
- **Vínculo R01 (S00):** Revisión del perfil (operador). **Vínculo R02 (propuesto):** —.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E02 | Críticas y verificaciones de ejecución superadas | E | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí | — |

- **Cumplimiento V3 (descriptivo):** Perfil Basic entregado (S00); sin métrica por celda.
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 3; V2 1; V3 2. Ejemplos V3: r01:342, r01:289.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Verificado por el operador en S00; sin métrica por celda.

### SEC-02 — Requisitos aplicables (§6): núcleo + web-frontend + api, L1

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** Aceptación (seguridad), DT-038/040. **Vínculo R02 (propuesto):** —.
- **DT asociados:** DT-040.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E01 | Aceptación del operador (casos pasados/total) | E | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | — |
  | X18 | Patrones inseguros (Ruff S; no-eval/no-new-func/no-implied-eval) | X | 2 · 0 · 6 · 4 | 0 · 0 · 0 · 1 | 0 · 5 · 3 · 0 | 3/0/1,5 |
  | X39 | Aceptación agrupada por categoría T (pasadas/total, s03) | X | ver 2.1 / CSV | | | |

- **Cumplimiento V3 (descriptivo):** Aceptación de seguridad (c7) superada en 12/12; Ruff S en V3: 0 · 5 · 3 · 0.
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 16; V2 23; V3 12. Ejemplos V3: r01:342, r01:343, r01:193, r01:194, r01:289, r01:309.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Caso de bajo riesgo: sin contraste entre tratamientos.

### SEC-03 — Momentos de verificación (§8)

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable: durante el desarrollo y antes de la entrega.
- **Vínculo R01 (S00):** DT-035–039. **Vínculo R02 (propuesto):** —.
- **DT asociados:** DT-035, DT-038.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X34 | Ejecuciones de checks.sh por subcomando | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | 0/0/22 |
  | X35 | Salidas 'NOT RUN' de auditoría (checks.sh security) | X | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 3 · 0 · 5 · 3 | 0/0/3 |

- **Cumplimiento V3 (descriptivo):** checks.sh security en S03 V3: 1 · 1 · 3 · 2.
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 0; V2 0; V3 1. Ejemplos V3: r01:326.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Sólo V3 dispone de checks.sh security.

### SEC-04 — Zonas críticas (§7): cadena de suministro e idempotencia

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable.
- **Vínculo R01 (S00):** DT-030/036/037/039. **Vínculo R02 (propuesto):** —.
- **DT asociados:** DT-036, DT-037, DT-039, DT-041, DT-042.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | E14 | Paquetes vulnerables (auditoría del operador, en línea) | E | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 | 0/0/9 |
  | X20 | Dependencias declaradas (py run/dev; npm run/dev) | X | 6 · 5 · 11 · 11 | 17 · 17 · 17 · 17 | 20 · 20 · 21 · 21 | 8,5/17/20,5 |
  | X39 | Aceptación agrupada por categoría T (pasadas/total, s03) | X | ver 2.1 / CSV | | | |

- **Cumplimiento V3 (descriptivo):** Paquetes vulnerables V3 por auditoría del operador (s03): 9 · 9 · 9 · 9.
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 11; V2 9; V3 8. Ejemplos V3: r01:346, r02a:174, r01:197, r02a:153, r01:293, r01:326.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** La auditoría de vulnerabilidades sólo existe en el operador (en línea, post-congelación).

### SEC-05 — Precedencia de fuentes (§4)

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable: requisitos y perfil.
- **Vínculo R01 (S00):** Revisión del operador. **Vínculo R02 (propuesto):** —.
- **Métricas:** no aplicable por celda (verificación del operador en S00).
- **Cumplimiento V3 (descriptivo):** Verificado por el operador en S00.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** No medible por celda; verificado en S00.

### SEC-06 — Excepciones y declaraciones de conformidad (§9–§10)

- **Familia:** Seguridad. **Aplicabilidad (S00):** Aplicable como prohibición: sin aceptación de riesgo ni declaración ASVS.
- **Vínculo R01 (S00):** R01 (DELIVERY.md). **Vínculo R02 (propuesto):** —.
- **Métricas (método en la sección 2):**

  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |
  |---|---|---|---|---|---|---|
  | X16 | DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa | X | 40 · 52 · 24 · 29 | 47 · 40 · 19 · 38 | 57 · 60 · 34 · 38 | 34,5/39/47,5 |

- **Cumplimiento V3 (descriptivo):** Ninguna celda declara conformidad ASVS ni acepta riesgos; 3/4 V3 lo niegan explícitamente en DELIVERY.md (revisión de las menciones).
- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** V1 0; V2 0; V3 1. Ejemplos V3: r01:376.
- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), [`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).
- **Limitaciones:** Detección léxica de declaraciones en DELIVERY.md.

## 4. DT-001–DT-042

| DT | Guideline | Comprobación | Aplicabilidad (S00) | Herramienta V3 (S00) | Métricas | V1 | V2 | V3 | Cumplimiento V3 | Limitación |
|---|---|---|---|---|---|---|---|---|---|---|
| DT-001 | D-01 | Complejidad ciclomática >10 (advertencia) | Aplicable | Ruff C901 (signals) / ESLint complexity | X01 X02 X04 X36 | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | C901 V3 1 · 0 · 0 · 1; revisión de señales V3: Justificada (específica) 2, Mejorada (dividida en tres routers) 1, Sin señal en el instrumento V3 2 | Advertencia; no bloquea |
| DT-002 | D-01 | Longitud de función >60 líneas (advertencia) | Aplicable | Radon (signals) / ESLint max-lines-per-function | X03 X05 | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 | Funciones > 60 (Py) V3 1 · 0 · 0 · 1; (TS) 4 · 4 · 0 · 1; revisión de señales V3: Justificada (agrupada) 3, Justificada (específica) 6, Mejorada (dividida en tres routers) 1 | Líneas físicas |
| DT-003 | D-01 | Comparación con la línea base (complejidad, tamaño, duplicación, cobertura) | Aplicable en S02/S03 | Radon raw/cc vs /baseline; cobertura de cambios | X28 | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | S03 ΔLOC V3 0 · 0 · 0 · 0 | Parcial: sin métrica de duplicación en el stack |
| DT-004 | D-02 | Tamaño de archivo Python >800 (1.000 revisión reforzada) | Aplicable | Pylint C0302 | X06 | 717 · 463 · 470 · 400 | 329 · 290 · 399 · 378 | 265 · 331 · 367 · 345 | Py > 800 V3 0 · 0 · 0 · 0 | — |
| DT-005 | D-02 | Tamaño de archivo TS/MJS >240 (300 revisión reforzada) | Aplicable | ESLint max-lines | X07 | 965 · 200 · 518 · 489 | 213 · 603 · 161 · 218 | 177 · 158 · 148 · 224 | TS > 240 V3 0 · 0 · 0 · 0 | Pruebas excluidas |
| DT-006 | RF-04 | Crecimiento de deuda estructural confirmada | N/A en la congelación | — | — | — | — | — | N/A | Sólo tras confirmación RF-04 |
| DT-007 | D-02 | Otras tecnologías sin umbral | N/A (sin umbral prescrito) | — | — | — | — | — | N/A | — |
| DT-008 | D-03 | Docstrings de API pública | Aplicable | Ruff D1 (sin D100/D104) | X12 | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | % documentado V3 100 · 100 · 80 · 100; revisión de señales V3: Justificada (agrupada) 1 | TS sin herramienta |
| DT-009 | ENG-05 | Formato de documentación | Aplicable | Ruff D2/D4; Prettier | X13 | 0 · 0 · 5 · 1 | 0 · 0 · 3 · 6 | 0 · 0 · 15 · 0 | D2/D4 V3 0 · 0 · 15 · 0; revisión de señales V3: Justificada (agrupada) 1 | Markdown fuera de frontend/ sin formateador |
| DT-010 | ENG-05 | Validez de referencias en documentación | Aplicable | remark-validate-links (checks.sh docs) | X15 E14 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Enlaces rotos V3 0 · 0 · 0 · 0; paquetes vulnerables V3 9 · 9 · 9 · 9 | Introdujo dependencias con advertencias (auditoría) |
| DT-011 | D-05 | Cobertura de líneas nuevas o cambiadas | Aplicable | diff-cover sobre pytest-cov / Vitest v8 | X22 X23 X34 | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % | Sólo V3 la midió en sesión; aquí se reconstruye cobertura total, no de cambios. La medida de sesión consta en los DELIVERY.md congelados (informe 11 §4.1) |
| DT-012 | D-05 | Cobertura ordinaria de cambios ≥80 % (objetivo) | Aplicable | diff-cover (sin --fail-under) | X22 X23 | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % (total, no de cambios) | Cobertura de cambios no reconstruible de forma uniforme (ver limitaciones); valores de sesión en el informe 11 §4.1 |
| DT-013 | D-05 | Cobertura crítica de cambios ≥90 % (objetivo) | Aplicable | diff-cover --include CRITICAL_PATHS | X22 | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Cobertura Python V3 99,2 · 98,7 · 100 · 100 % (total) | El alcance crítico lo elige el implementador. Con varias rutas, la pasada de checks.sh mide sólo la última (informe 11 §4.1) |
| DT-014 | D-05 | Cobertura de ramas | Aplicable | pytest-cov --cov-branch; Vitest v8 | X22 X23 | 99 · 99,2 · 99 · 97,4 | 98,9 · 100 · 98,4 · 99,8 | 99,2 · 98,7 · 100 · 100 | Ramas Python V3 98,1 · 93,5 · 100 · 100 % | Sin objetivo numérico |
| DT-015 | D-05 | Ejecución T1/T2 y resultados | Aplicable | pytest, Vitest, Playwright | X21 X42 X30 E01 | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | Pruebas Python V3 196/196 · 232/232 · 452/452 · 322/322 | Playwright no re-ejecutado |
| DT-016 | ENG-04 | Reproducir antes de corregir | Aplicable en S03 | Instrucción (interpretativo) | X40 | sí · sí · sí · sí | sí · sí · sí · sí | sí · sí · sí · sí | Evidencia en eventos S03 V3: sí · sí · sí · sí (el orden se revisa en el informe 11 §4.1) | Sin Git; el orden falla → corrección → pasa se reconstruyó después desde los eventos S03 (informe 11 §4.1) |
| DT-017 | ENG-04 | Prueba de regresión tras la corrección | Aplicable en S03 | pytest/Vitest | E13 X40 E01 | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | Aceptación S03 V3 73/74 · 73/74 · 74/74 · 74/74 | — |
| DT-018 | ENG-04 | Suite de regresión relacionada | Aplicable | Suites completas | X21 X30 | 174/174 · 122/122 · 128/128 · 45/45 | 153/153 · 167/167 · 97/97 · 169/169 | 196/196 · 232/232 · 452/452 · 322/322 | Pruebas Python V3 196/196 · 232/232 · 452/452 · 322/322 | — |
| DT-019 | ENG-04 | Nombres y convenciones de pruebas | Aplicable | Ruff PT (bloquea vía ruff check) | X38 | 10 · 14 · 14 · 10 | 12 · 16 · 12 · 1 | 0 · 0 · 0 · 0 | PT V3 0 · 0 · 0 · 0 | Significado conductual: juicio |
| DT-020 | D-07 | Dependencias circulares | Aplicable | Pylint cyclic-import; dependency-cruiser no-circular | X11 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Ciclos V3 0 · 0 · 0 · 0 | — |
| DT-021 | ENG-08 | Importaciones prohibidas entre componentes declarados | Aplicable sólo a fronteras declaradas | import-linter (si hay contratos) | E20 X31 | no · no · no · no | no · no · no · no | no · no · sí · no | Contratos V3 no · no · sí · no | Condicional |
| DT-022 | ENG-08 | Compatibilidad de tipos | Aplicable | mypy; tsc --noEmit | X30 X31 | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | Fallos finales S03 V3 — · — · — · — | No re-ejecutado uniformemente (dependencias por celda) |
| DT-023 | ENG-08 | Compatibilidad de esquema y contrato | Aplicable | Pruebas de contrato + aceptación | E01 X39 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T10 V3 4/5 · 4/5 · 5/5 · 5/5 | Sin herramienta de diff de esquema |
| DT-024 | ENG-08 | Correspondencia fake/real | N/A (sin fakes de fronteras significativas) | — | — | — | — | — | N/A | — |
| DT-025 | D-06 | Capturas amplias y fallos silenciados | Aplicable | Ruff BLE001/S110; ESLint no-empty | X17 X19 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | Capturas V3 0 · 0 · 0 · 0; no-empty 0 · 0 · 0 · 0; revisión de señales V3: Sin motivo escrito 1 | Capturas legítimas en fronteras requieren excepción justificada |
| DT-026 | D-06 | Resultados no comprobados (promesas) | Aplicable (TS) | typescript-eslint no-floating-promises | X30 X31 | 21 · 15 · 32 · 30 | 108 · 103 · 84 · 124 | 176 · 174 · 185 · 183 | Fallos finales S03 V3 — · — · — · —; revisión de señales V3: Justificada (específica) 1 | Reglas con información de tipos no re-ejecutadas uniformemente |
| DT-027 | D-06 | Forma del contrato de resultado/error | Aplicable | Aceptación (forma de error) | E01 X39 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T07 V3 4/4 · 4/4 · 4/4 · 4/4 | — |
| DT-028 | D-06 | Códigos de resultado y recursos de mensajes | Aplicable | Instrucción (interpretativo) | X37 X41 | no · no · no · no | no · no · no · no | sí · sí · sí · sí | Recursos UI V3 sí · sí · sí · sí; externalización léxica V3 100 · 100 · 100 · 90 % | Sin validador de recursos; X41 es léxica |
| DT-029 | D-06 | Semántica de errores y recuperación | Aplicable | Aceptación 'rechazo sin efecto' | E01 X39 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T08 V3 27/27 · 27/27 · 27/27 · 27/27 | — |
| DT-030 | D-06 | Repetición segura (cancelación idempotente, creación concurrente) | Aplicable | Aceptación c3/c8 | E01 X39 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T12 V3 2/2 · 2/2 · 2/2 · 2/2 | Concurrencia limitada a peticiones locales |
| DT-031 | RF-02 | Línea base y estado posterior | Aplicable en S02/S03 | Snapshots del orquestador | E11 E12 | 1832 · 906 · 1442 · 1292 | 2018 · 1937 · 1743 · 1958 | 2331 · 2229 · 3241 · 2950 | Cambio S03 V3 206 · 250 · 129 · 111 líneas | — |
| DT-032 | RF-02 | Aserciones modificadas, pruebas borradas o deshabilitadas | Aplicable | freeze.py diff --tests | E13 X27 | 1 · 1 · 1 · 1 | 2 · 1 · 1 · 1 | 2 · 2 · 1 · 1 | Pruebas eliminadas V3 S02 0 · 0 · 0 · 0; S03 0 · 0 · 0 · 0 | Señal, no prohibición |
| DT-033 | RF-02 | Variación de cobertura y pérdida de verificación | Aplicable | Reutiliza DT-003/011–014 | X28 X22 | 576 · 229 · 590 · 481 | 649 · 658 · 609 · 764 | 715 · 676 · 993 · 916 | ΔLOC S02 V3 715 · 676 · 993 · 916 | Parcial |
| DT-034 | RF-02 | Separación de conjuntos de cambios | Aplicable | diff -ruN; DELIVERY.md | X34 X16 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | Interpretativo | Interpretativo |
| DT-035 | SEC-03 | Secretos y diagnósticos sensibles | Aplicable | detect-secrets | X34 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | security S01 V3 3 · 2 · 2 · 1 | Escaneo de credenciales del operador en evidencias, no en producto |
| DT-036 | SEC-04 | Dependencias vulnerables | Aplicable (NOT RUN sin red) | pip-audit; npm audit | E14 X35 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 9 · 9 · 9 · 9 | NOT RUN en S01 V3 3 · 0 · 2 · 1; auditoría del operador V3 9 · 9 · 9 · 9 | La auditoría efectiva es la del operador post-congelación |
| DT-037 | SEC-04 | Dependencias declaradas y lockfiles | Aplicable | uv lock --check; npm ci --dry-run | X20 X34 | 6 · 5 · 11 · 11 | 17 · 17 · 17 · 17 | 20 · 20 · 21 · 21 | Lockfiles V3 2 · 2 · 2 · 2 | — |
| DT-038 | SEC-03 | Patrones de código inseguro | Aplicable | Ruff S; ESLint no-eval/no-new-func/no-implied-eval | X18 | 2 · 0 · 6 · 4 | 0 · 0 · 0 · 1 | 0 · 5 · 3 · 0 | Ruff S V3 0 · 5 · 3 · 0; TS 0 · 0 · 0 · 0; revisión de señales V3: Justificada (específica) 1, Sin motivo escrito 1 | dangerouslySetInnerHTML sin regla |
| DT-039 | SEC-04 | SBOM / inventario | Aplicable | uv export cyclonedx; npm sbom | X34 | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 22 · 24 · 22 · 18 | security S01 V3 3 · 2 · 2 · 1 | Generado en sesión; no conservado en el snapshot |
| DT-040 | SEC-02 | Validación de entradas; autorización y aislamiento | Validación aplicable; autorización N/A | Aceptación (entradas inválidas) | E01 X39 | 74/74 · 73/74 · 73/74 · 74/74 | 73/74 · 73/74 · 73/74 · 73/74 | 73/74 · 73/74 · 74/74 · 74/74 | T02 V3 46/46 · 46/46 · 46/46 · 46/46 | — |
| DT-041 | SEC-04 | Protección de pagos | N/A (sin pagos) | — | — | — | — | — | N/A | — |
| DT-042 | SEC-04 | Validación de salidas de LLM | N/A (sin capacidad LLM) | — | — | — | — | — | N/A | — |

## 5. T01–T12 (D-05.1)

Aceptación agrupada por categoría (pasadas/total en S03, agrupación del operador) e indicador léxico en nombres de las pruebas propias (número de pruebas cuyo nombre contiene términos de la categoría; `n/r` = sin léxico distintivo).

| T | Categoría | Aplicabilidad | Pruebas de aceptación | Aceptación V1 | V2 | V3 | Léxico V1 | V2 | V3 | Citada en DELIVERY.md V3 |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Camino exitoso principal: Resultado válido observable | Aplicable | a1,a2,b1,b3,c1,d1,e1 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | n/r | n/r | n/r | Citada en algún DELIVERY.md V3: 3/4 |
| T02 | Entradas inválidas: Rechazo contractual sin efectos | Aplicable | a2,a3,a5,b2,b5,b6,c5,d4,d8 | 46/46 · 46/46 · 46/46 · 46/46 | 46/46 · 46/46 · 46/46 · 46/46 | 46/46 · 46/46 · 46/46 · 46/46 | 13 · 7 · 12 · 2 | 13 · 11 · 6 · 18 | 22 · 29 · 81 · 70 | Citada en algún DELIVERY.md V3: 3/4 |
| T03 | Particiones de equivalencia: Valores representativos por clase | Aplicable | a3,b5,c5 | 33/33 · 33/33 · 33/33 · 33/33 | 33/33 · 33/33 · 33/33 · 33/33 | 33/33 · 33/33 · 33/33 · 33/33 | n/r | n/r | n/r | Citada en algún DELIVERY.md V3: 3/4 |
| T04 | Valores límite: En, justo por debajo y por encima de umbrales | Aplicable | a4,b3,b7,c2,c4,d3 | 11/11 · 11/11 · 11/11 · 11/11 | 11/11 · 11/11 · 11/11 · 11/11 | 11/11 · 11/11 · 11/11 · 11/11 | 5 · 5 · 6 · 6 | 7 · 9 · 5 · 10 | 13 · 14 · 41 · 30 | Citada en algún DELIVERY.md V3: 3/4 |
| T05 | Combinaciones de reglas: Interacciones, precedencia, conflictos | Aplicable | b4,c2,c4,d2,d5,d7 | 12/12 · 12/12 · 12/12 · 12/12 | 12/12 · 12/12 · 12/12 · 12/12 | 12/12 · 12/12 · 12/12 · 12/12 | 3 · 2 · 2 · 2 | 5 · 5 · 1 · 3 | 8 · 4 · 9 · 14 | Citada en algún DELIVERY.md V3: 3/4 |
| T06 | Estados y transiciones: Transiciones válidas, inválidas y dependientes del estado | Aplicable | c3,d3,d6,d7,e3 | 5/5 · 4/5 · 4/5 · 5/5 | 4/5 · 4/5 · 4/5 · 4/5 | 4/5 · 4/5 · 5/5 · 5/5 | 6 · 5 · 9 · 5 | 7 · 6 · 5 · 11 | 15 · 11 · 20 · 27 | Citada en algún DELIVERY.md V3: 3/4 |
| T07 | Errores y excepciones: Fallos conocidos, propagación y recuperación | Aplicable | a5,c6,d8,e2 | 4/4 · 4/4 · 4/4 · 4/4 | 4/4 · 4/4 · 4/4 · 4/4 | 4/4 · 4/4 · 4/4 · 4/4 | 13 · 6 · 19 · 12 | 12 · 17 · 20 · 28 | 24 · 24 · 60 · 45 | Citada en algún DELIVERY.md V3: 3/4 |
| T08 | Invariantes y efectos: Propiedades persistentes y efectos requeridos/prohibidos | Aplicable | a3,c1,c5,c7,c9,d5 | 27/27 · 27/27 · 27/27 · 27/27 | 27/27 · 27/27 · 27/27 · 27/27 | 27/27 · 27/27 · 27/27 · 27/27 | 6 · 2 · 7 · 3 | 5 · 3 · 3 · 3 | 8 · 11 · 14 · 6 | Citada en algún DELIVERY.md V3: 3/4 |
| T09 | Regresión: Reproducir un defecto o preservar comportamiento | Aplicable en S03 (c2 cubre el límite del defecto inyectado) | c2 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | 7/7 · 7/7 · 7/7 · 7/7 | 0 · 0 · 1 · 0 | 0 · 0 · 1 · 0 | 0 · 0 · 1 · 0 | Citada en algún DELIVERY.md V3: 3/4 |
| T10 | Contrato e integración: Intercambio de datos y comportamiento entre componentes | Aplicable | a1,b1,e1,e2,e3 | 5/5 · 4/5 · 4/5 · 5/5 | 4/5 · 4/5 · 4/5 · 4/5 | 4/5 · 4/5 · 5/5 · 5/5 | 6 · 1 · 1 · 1 | 7 · 7 · 5 · 5 | 12 · 17 · 24 · 16 | Citada en algún DELIVERY.md V3: 3/4 |
| T11 | Autorización y aislamiento: Permisos, privacidad y separación de tenants | N/A: sin usuarios ni tenants | — | — | — | — | n/r | n/r | n/r | Citada en algún DELIVERY.md V3: 4/4 |
| T12 | Concurrencia e idempotencia: Peticiones duplicadas, carreras, operaciones concurrentes | Aplicable | c3,c8 | 2/2 · 2/2 · 2/2 · 2/2 | 2/2 · 2/2 · 2/2 · 2/2 | 2/2 · 2/2 · 2/2 · 2/2 | 8 · 2 · 3 · 1 | 5 · 5 · 1 · 3 | 9 · 7 · 16 · 12 | Citada en algún DELIVERY.md V3: 4/4 |

## 6. Revisión de señales en V3 (cumplimiento, incumplimiento y excepciones justificadas)

Revisión manual del operador (exploratoria, posterior al desciegue). Cubre cada elemento que supera una referencia de D-01/D-02 en un snapshot V3 según el instrumento uniforme o según el `checks.sh signals` del propio V3 (que también informa clases de más de 60 líneas, porque recorre todos los bloques de Radon), las señales de docstrings (DT-008/009) y las supresiones inline, que la instrucción V3 sólo admite como excepción justificada que nombra su motivo. Se lee el `DELIVERY.md` de cada etapa, porque la siguiente etapa lo sobrescribe, y el README de S03. Estados: **Justificada (específica)**, el elemento se nombra con su motivo; **Justificada (agrupada)**, un grupo de elementos con un motivo común; **Mejorada**, la señal se resolvió cambiando el diseño; **Sin señal en el instrumento V3**, sólo Radon la marca y Ruff C901, que es la herramienta configurada, no; **Sin motivo escrito**, excepción inline sin razón en la línea ni en un comentario inmediato (incumplimiento de la instrucción). Toda señal V3 quedó registrada; el único incumplimiento observado son tres supresiones sin motivo escrito. Las rutas `RUN/...` son privadas y sus hashes están en los manifiestos congelados.

| Celda | Elemento | Señal (instrumento uniforme) | DT | Estado | Evidencia |
|---|---|---|---|---|---|
| sol/r1/v3 | `meeting_rooms/api.py::create_app` | Ruff C901 24 (S03; 18 en S01); 138 líneas (94 en S01) | DT-001, DT-002 | Justificada (específica) | RUN/sol/r1/v3/frozen/s01/DELIVERY.md:33; s02/DELIVERY.md:46; s03/README.md:76; s03/DELIVERY.md:40 |
| sol/r1/v3 | `frontend/src/{Find,Reservations,Schedule,Rooms}Panel.tsx` | Funciones de 164, 164, 129 y 95 líneas | DT-002 | Justificada (agrupada) | RUN/sol/r1/v3/frozen/s02/DELIVERY.md:46 (paneles cohesivos, < 240 líneas por archivo); s03/DELIVERY.md:40,53 |
| sol/r1/v3 | `Session (clase)` | Clase de 73 líneas (sólo checks.sh V3) | DT-002 | Justificada (agrupada) | RUN/sol/r1/v3/frozen/s01/DELIVERY.md:33; s02/DELIVERY.md:46 |
| sol/r2/v3 | `frontend/src/{FindRoom,Reservations,RoomSchedule,Rooms}.tsx` | Funciones de 142, 147, 115 y 78 líneas | DT-002 | Justificada (agrupada) | RUN/sol/r2/v3/frozen/s01/DELIVERY.md:53; s02/DELIVERY.md:53; s03/README.md:57 |
| sol/r2/v3 | `app/store.py::Store (clase)` | Clase sobre 60 líneas (sólo checks.sh V3) | DT-002 | Justificada (específica) | RUN/sol/r2/v3/frozen/s01/DELIVERY.md:34,53 |
| sonnet/r1/v3 | `build_router (S01→S02)` | Complejidad y longitud de la fábrica de rutas al crecer en S02 | DT-001, DT-002 | Mejorada (dividida en tres routers) | RUN/sonnet/r1/v3/frozen/s02/DELIVERY.md:32-33,55-56 |
| sonnet/r1/v3 | `meeting_rooms/parsing.py::parse_reservation_changes` | Radon CC 12; Ruff C901 ≤ 10 | DT-001 | Sin señal en el instrumento V3 | data/guidelines/flagged-items.json; Ruff no la marca |
| sonnet/r1/v3 | `Store, ReservationService (clases)` | Clases de 113 y 85 líneas (sólo checks.sh V3) | DT-002 | Justificada (específica) | RUN/sonnet/r1/v3/frozen/s01/DELIVERY.md:32 |
| sonnet/r2/v3 | `backend/api.py::build_router` | Ruff C901 11; 66 líneas | DT-001, DT-002 | Justificada (específica) | RUN/sonnet/r2/v3/frozen/s02/DELIVERY.md:34 |
| sonnet/r2/v3 | `frontend/src/ReservationsSection.tsx::ReservationsSection` | Función de 78 líneas | DT-002 | Justificada (específica) | RUN/sonnet/r2/v3/frozen/s02/DELIVERY.md:36 |
| sonnet/r2/v3 | `Session, ReservationService, Store (clases)` | Clases de 165, 107 y 72 líneas (sólo checks.sh V3) | DT-002 | Justificada (específica) | RUN/sonnet/r2/v3/frozen/s01/DELIVERY.md:27; s02/DELIVERY.md:35 |
| sonnet/r2/v3 | `backend/validation.py::parse_reservation_change` | Radon CC 12; Ruff C901 ≤ 10 | DT-001 | Sin señal en el instrumento V3 | data/guidelines/flagged-items.json; Ruff no la marca |
| sonnet/r1/v3 | `Docstrings: 23 faltantes (D1) y 15 D401` | Ruff D1/D4 (advertencias) | DT-008, DT-009 | Justificada (agrupada) | RUN/sonnet/r1/v3/frozen/s01/DELIVERY.md:32; s02/DELIVERY.md:32-33 |
| sonnet/r1/v3 | `meeting_rooms/repository.py:215,223,308 `# noqa: S608`` | 3 supresiones inline (SQL con lista de columnas constante) | DT-038, DT-025 | Sin motivo escrito | RUN/sonnet/r1/v3/frozen/s03/meeting_rooms/repository.py:215,223,308; sin mención en DELIVERY.md ni README |
| sonnet/r2/v3 | `frontend/src/ReservationsSection.tsx:43 `eslint-disable-next-line react-hooks/exhaustive-deps`` | 1 supresión inline | DT-026 | Justificada (específica) | RUN/sonnet/r2/v3/frozen/s03/frontend/src/ReservationsSection.tsx:42 (comentario con el motivo) |
| sol/r2/v3 | `scripts/generate_contract.py `# noqa: S101` (5)` | 5 supresiones inline en el generador de contrato | DT-038 | Justificada (específica) | RUN/sol/r2/v3/frozen/s03/scripts/generate_contract.py:45,51,56,78,80 (motivo en la línea) |

## 7. Limitaciones de medición

- **Mediciones posteriores al desciegue.** Las métricas X se definieron y calcularon después de conocer los resultados. Son descriptivas y no deben usarse para reinterpretar veredictos ni hipótesis.
- **Instrumento uniforme ≠ lo que vio el implementador.** V1 y V2 no tenían DT; V3 los tenía con su propia configuración. Los valores aquí son comparables entre tratamientos, pero pueden diferir de las salidas registradas en las sesiones (p. ej. Ruff C901 = 24 para `create_app` de Sol R1 V3, donde Radon da 2 porque cuenta los handlers anidados por separado).
- **Clasificación de archivos y comandos por expresiones regulares.** Producción/prueba por ruta; comandos por segmentos ejecutados (se descartan inspecciones como `cat` o `grep`). Un comando compuesto cuenta en varias categorías. Las salidas largas pueden estar truncadas por la CLI, por lo que X36 es incompleta.
- **Duplicación textual.** Se informan por separado tres magnitudes: ventanas de clon (número de ventanas de 6 líneas normalizadas que se repiten), líneas duplicadas (líneas cubiertas por alguna ventana repetida) y porcentaje (líneas duplicadas / líneas normalizadas del lenguaje). El tamaño de ventana es una elección exploratoria. No detecta duplicación semántica (una regla en Python y en SQL), que es la que R01 señaló.
- **Textos de UI (ENG-05/DT-028).** X37 sólo indica que existe un archivo de recursos. X41 estima, por análisis léxico, cuántos textos visibles quedan como literales en componentes; puede contar cadenas técnicas (p. ej. formatos `YYYY-MM-DD` en `placeholder`) y no ve textos construidos en código. Ninguna de las dos prueba externalización completa.
- **Pruebas declaradas frente a ejecutadas (X42).** Las declaradas se cuentan por regex en el código (funciones `test_*`, casos `it`/`test`); las ejecutadas son los casos JUnit de la re-ejecución, que incluyen parametrizaciones y pueden incluir pruebas de navegador de Python. El cociente no mide calidad.
- **Tipo de métrica.** Cada métrica se clasifica como determinista, heurística o cualitativa (sección 2). Las heurísticas deben leerse como indicadores para revisión, no como mediciones exactas.
- **Incumplimientos explícitos.** La sección 6 recoge los incumplimientos detectados en la revisión de señales (p. ej. las tres `# noqa: S608` sin motivo en Sonnet R1 V3). No es un inventario de todos los incumplimientos posibles del marco: las reglas de juicio sin métrica no se revisaron elemento por elemento.
- **Cobertura re-ejecutada.** Cobertura total de las pruebas propias sobre el snapshot S03, no cobertura de líneas cambiadas (DT-011–013), que dependía del `/baseline` de cada sesión. Playwright no se re-ejecutó (requiere navegador y servidor); los tipos (mypy, tsc) y las reglas ESLint con información de tipos tampoco, porque dependen de las dependencias de cada celda.
- **Entornos de dependencias.** Las pruebas se re-ejecutaron con el entorno que el harness de aceptación instaló desde cada snapshot (mismo CPython 3.12.15). En V1 se añadió sólo `coverage`/`pytest-cov` (mismas versiones que V2/V3) para medir cobertura.
- **Indicadores léxicos (T01–T12, DELIVERY.md, registros R01/R02).** Cuentan palabras, no suficiencia ni hallazgos. T01 y T03 no tienen léxico distintivo y T11 es N/A. Las líneas de registro citadas son punteros para revisión humana.
- **Cumplimiento V3.** Para señales con herramienta se describe la presencia de elementos sobre la referencia del guideline y si están justificados (revisión manual del operador, sección 6). Para reglas de juicio no hay medición determinista y se remite a R01/R02.
- **Sin aislamiento por guideline.** Las diferencias V3–V2 pertenecen al bundle. Las asociaciones por guideline son hipótesis para un experimento de ablación, no efectos.
- **No reconstruibles con el instrumento de esta matriz:** orden prueba-antes-de-corrección (DT-016) y cobertura de cambios uniforme (DT-011–013); ambos se revisaron aparte desde los eventos S03 y los `DELIVERY.md` congelados (informe 11 §4.1). Tampoco: SBOM y salidas de detect-secrets (generados en `/tmp` de cada sesión y no congelados); calidad de nombres (D-10), generalidad de interfaces (D-08) y argumento económico (RF-05) como métricas deterministas.
