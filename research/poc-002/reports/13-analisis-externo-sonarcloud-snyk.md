# 13 · Análisis externo con SonarQube Cloud y Snyk (informe independiente)

El estudio usó los snapshots finales S03 de R2, uno por generador y tratamiento. La comparación descriptiva de seis implementaciones complementa las pruebas de aceptación funcional, la evaluación independiente por IA y la evaluación humana de un solo caso.

## 1. Procedimiento y trazabilidad

| Elemento | Evidencia registrada |
|---|---|
| Protocolo registrado | [Plan](https://github.com/robertocamacho/poc-002-gge-implementations/blob/1c12a5c4a119f27e77a7568ef7ec3a1e95f63df1/ANALYSIS-PLAN.md), fijado antes del análisis externo |
| Código y workflows efectivos | [Commit del análisis](https://github.com/robertocamacho/poc-002-gge-implementations/tree/e9164e4afa7acefde3120688c9756c429bd76ff1), contrastado con los hashes de los archivos congelados |
| SonarQube Cloud | [Ejecución histórica del workflow](https://github.com/robertocamacho/poc-002-gge-implementations/actions/runs/48915282697), 2026-12-12 01:49–01:55 UTC |
| Snyk | [Ejecución histórica del workflow](https://github.com/robertocamacho/poc-002-gge-implementations/actions/runs/48916019024), 2026-12-12 02:02 UTC |
| Versiones y fechas por celda | [Metadatos de herramientas](data/external/tools.json) |

SonarQube Cloud usó el perfil y el gate Sonar way por defecto, con exclusiones y clasificaciones de pruebas idénticas. Se ejecutó sonarqube-scan-action v8.5.1 con SonarScanner CLI 8.5.0.16571, sin importar cobertura. Snyk CLI 1.1309.1 usó Open Source para las dependencias bloqueadas de npm y Python, incluidas las de desarrollo, y Code con su configuración por defecto. El runner registrado fue Ubuntu 24.04.

## 2. Desviaciones y observaciones

Las [desviaciones registradas](https://github.com/robertocamacho/poc-002-gge-implementations/blob/1fef01509ecfc721132d55323463ba713cc55cc3/DEVIATIONS.md) describen una corrección en la búsqueda del lockfile y el refuerzo de workflows antes de escanear, la preparación manual de los proyectos en SonarQube Cloud, las métricas no disponibles de SonarQube y la ausencia de archivos de Snyk Code cuando su CLI registró cero hallazgos. El primer análisis de SonarQube Cloud carecía de período de código nuevo para evaluar el gate. Los comandos de Snyk devolvieron resultados a la CLI sin crear un informe de proyecto alojado. Se conservaron el código congelado, la selección y las reglas de decisión.

## 3. Evidencia pública y límites de acceso

| Generador | V1 SonarQube Cloud | V2 SonarQube Cloud | V3 SonarQube Cloud |
|---|---|---|---|
| GPT-6.1 Sol | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sol-v1) | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sol-v2) | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sol-v3) |
| Claude Sonnet 5.5 | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sonnet-v1) | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sonnet-v2) | [Proyecto](https://sonarcloud.io/project/overview?id=poc002_sonnet-v3) |

Los proyectos alojados en SonarQube Cloud muestran las métricas disponibles del proveedor. Su estado puede cambiar. La fecha del estudio y el enlace al workflow identifican la ejecución histórica. El workflow público de Snyk documenta la ejecución. El acceso a los artefactos históricos depende del proveedor y de GitHub.

Este repositorio distribuye los insumos de dependencias y los estados de salida del wrapper del estudio. Los JSON, SARIF, CSV de exportación y hallazgos detallados de los proveedores se conservan privadamente. Las [huellas de las exportaciones](data/external/export-manifest.json) y las [huellas de artefactos Snyk](data/external/raw-manifest.json) documentan su procedencia. Un clon público permite verificar la identidad del código y los insumos conservados. El recálculo independiente de E1 y E2 históricos a partir de las salidas de los proveedores requiere la evidencia conservada.

## 4. Expectativas prerregistradas

El plan respalda una expectativa si se cumple la dirección indicada en ambos generadores, la respalda parcialmente si se cumple en uno y no la respalda en los demás casos. Cada celda contiene una implementación.

| Expectativa | Regla de decisión | Interpretación aprobada |
|---|---|---|
| E1 · Snyk Open Source | Para cada generador, V3 tiene más paquetes npm de desarrollo vulnerables distintos, contados por paquete y versión, que V1 y V2 | Respaldada en ambos generadores. Las herramientas de documentación de V3 explican la exposición adicional de dependencias. |
| E2 · SonarQube Cloud | Para cada generador, V3 tiene a lo sumo tantos hallazgos de mantenibilidad por 1.000 líneas como V2 | Respaldada en ambos generadores, con magnitud mínima. |

## 5. Observaciones exploratorias

- La revisión atribuyó parte de la exposición de V3 al script de setup compartido y a las dependencias introducidas por el setup. La auditoría independiente de dependencias de PoC-002 posterior al congelamiento observó la misma dirección para las herramientas de documentación mediante su propia fuente de avisos y método de conteo.
- En la revisión, una vez considerados los hallazgos del script de setup compartido, los demás hallazgos de V3 fueron comparables a los de los otros tratamientos. Parte de la exposición de dependencias de Python procedía del stack compartido por V2 y V3. La clasificación de las dependencias depende de cómo cada proyecto declara sus herramientas de pruebas.
- La menor complejidad cognitiva por función coexistió con mayor volumen de código. La complejidad cognitiva total no disminuyó en ambos generadores. La duplicación de bloques textuales y la densidad de comentarios capturan aspectos limitados de la mantenibilidad.
- La revisión identificó hallazgos que requirieron juicio de ingeniería, incluidos falsos positivos sobre el acceso por nombre de columna en filas de SQLite. No estableció un efecto funcional de las observaciones sobre el marcado de los botones.

## 6. Interpretaciones

### 6.1 Conclusiones de la revisión conjunta

La evidencia externa complementa el experimento y se aplica a este caso. La menor complejidad por función y la pequeña diferencia de E2 aportan evidencia limitada sobre la mantenibilidad global. Las herramientas, la configuración, los scripts y las dependencias con que se operacionaliza GGE forman parte del tratamiento y de sus riesgos observados. Su auditoría antes de congelar el setup se incorporó como corrección 8 de GGE v1.0. La evidencia de herramientas complementa el juicio de ingeniería, también al evaluar duplicación semántica y posibles falsos positivos.

## 7. Cierre y límites

La comparación cubre un caso, dos generadores y una implementación final por tratamiento y generador en R2. Las reglas por defecto miden propiedades estáticas y de dependencias. PoC-002 evaluó la corrección funcional por separado. Al registrar el plan externo, el autor conocía los resultados del estudio original. La configuración y las reglas de decisión se fijaron antes de los escaneos. Las interpretaciones reflejan las versiones y fechas de los análisis. El análisis externo está cerrado. Los veredictos de PoC-002, D6 y las clases de lineamientos se conservan tal como fueron aprobados.
