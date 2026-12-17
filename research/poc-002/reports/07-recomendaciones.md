# 07 · Recomendaciones para la siguiente iteración — PoC-002

Estas recomendaciones recogen las decisiones de la revisión conjunta y las oportunidades de investigación que quedaron abiertas.

**Estado tras la revisión conjunta.**
- La consolidación aprobada dio lugar a GGE v1.0.
- Las recomendaciones de las secciones A, B y C se conservan como **líneas abiertas** para evaluaciones futuras propias o contribuciones de la comunidad. No tienen prioridad comprometida ni un roadmap de nuevas PoC, y no autorizan ejecuciones.
- Las optimizaciones de consumo (A.1, A.2) son líneas de experimentación futura.
- Las recomendaciones que ya pasaron a GGE v1.0 se indican en cada punto.
- La sección D registra las decisiones tomadas.

## A. Sobre los guidelines (en experimentación, no canónicos)

1. **Ablación del bundle V3.** Comparar cuatro variantes:
   - (a) sólo la tarjeta de instrucciones;
   - (b) la tarjeta más el tooling DT;
   - (c) la tarjeta más los canónicos bajo demanda;
   - (d) el bundle completo.

   Objetivo: localizar qué produce la ganancia en D4 y R02 y qué produce el consumo.
2. **Perfil proporcional "ligero" para casos de baja complejidad.** Tres cambios:
   - pruebas T1 dirigidas durante el trabajo;
   - batería completa, cobertura y `checks.sh` una sola vez antes de la entrega;
   - T01–T12 sólo para las reglas cambiadas.

   Objetivo a verificar con la regla congelada del protocolo: acercar el ratio D6 a la banda de 1,10–1,50, la que exige justificación costo-beneficio.
3. **Propietario único de cada regla central.** Que sea explícito, declarado en el README y verificado con una prueba o señal. En este caso coincide con los mejores resultados (V3 de Sonnet), pero es una asociación con n = 4 que conviene aislar en la ablación (rec. 1).
4. **DT-010:** sustituir `remark-cli`/`remark-validate-links` o fijar versiones sin advertencias. **DT-036:** auditar el template en S00 con red y bloquear el congelamiento del bundle si hay advertencias. *Incorporado a v1.0 (correcciones 4 y 5), y extendido a los scripts, la configuración y las dependencias del setup por la corrección 8.*
5. **Pruebas de contrato de UI por nombre accesible exacto** en D-05/T-set. El fallo e3 es el único defecto funcional recurrente; en 5 de sus 8 celdas, incluidas las dos V3 de Sol, se debe a un nombre accesible que incumple el requisito. **En el diseño del caso** (no en los guidelines), fijar en los requisitos el texto de las opciones y la disponibilidad de los formularios, y comunicar la tolerancia del arnés: las otras 3 celdas fallaron por aspectos no especificados.
6. **Señales DT-001/002 y supresiones inline:** las cuatro V3 justificaron todas sus señales, pero en el `DELIVERY.md` de S01 o S02, que la etapa siguiente sobrescribe. Conviene un registro acumulado de señales aceptadas y un motivo verificable en cada supresión: Sonnet R1 V3 dejó tres `# noqa: S608` sin motivo ([08 §6](08-matriz-metricas-guidelines.md#6-revisión-de-señales-en-v3-cumplimiento-incumplimiento-y-excepciones-justificadas)).
7. **Criterio operativo de "mantenible por un junior"**, compartido por los guidelines y las rúbricas: por ejemplo, un recorrido de cambio guiado en el README y un límite al uso de SQL embebido con reglas de negocio.
8. **Suites de prueba proporcionadas.** Las seis valoraciones "with guidance" de R02 atribuyen la necesidad de apoyo a las pruebas. Conviene experimentar con suites más pequeñas, organizadas por regla, frente al volumen actual de V3 (casos ejecutados ×1,3–×4,7 los de V2).

## B. Sobre el diseño experimental

9. **Más potencia:** al menos 3 rondas por celda o un segundo caso de complejidad media, para estimar la variabilidad entre ejecuciones. Hoy la de V1 y V2 es del orden del efecto.
10. **Evaluación humana independiente:** al menos un segundo evaluador ajeno a la autoría de los guidelines, con medición del acuerdo entre evaluadores. El autor puede seguir como evaluador adicional, informado por separado.
11. **Autonomía demostrada:** medir la mantenibilidad autónoma con tareas reales (diagnóstico, corrección y una evolución pequeña) ejecutadas y cronometradas por desarrolladores junior, separada de la estimación de seniority de los evaluadores.
12. **Defectos S03 variados y equivalentes en dificultad,** con orden contrabalanceado, para que el tiempo de diagnóstico sea interpretable. Cronometrar también la Fase B.
13. **R01:**
    - calibrar la severidad con ejemplos antes de evaluar;
    - permitir la ejecución de pruebas en un sandbox de sólo lectura;
    - mantener la interpretación intra-generador.
14. **D6:** mantener la regla de tokens para comparar con PoC-001 e informar desde el diseño, como sensibilidad, el ratio en USD y el ratio por etapa.
15. **Congelar las salidas de los DT** que se quieran evaluar (cobertura de cambios, SBOM, detect-secrets) en cada etapa, para poder medir su cumplimiento después.
16. **Cerrar antes de la ejecución todas las reglas analíticas de comparabilidad** (p. ej. herramientas rechazadas). Parametrizar sólo las de planificación, con rangos pre-aprobados.

## C. Sobre la operación y el costo

17. Ejecutar la orquestación con una cuenta o herramienta distinta de la del generador evaluado, o presupuestarla aparte.
18. Pre-aprobar el cambio de generador cuando una ventana de cuota esté llena, manteniendo el orden dentro de cada generador.
19. Validar automáticamente la completitud de los registros humanos (campos obligatorios) antes de pedir la verificación al operador.
20. Fijar y hashear los binarios de los generadores y de R01, desactivar la auto-actualización y registrar versión y hash en cada intento.
21. Registrar la presencia del operador y las suspensiones del host en el plan: 8 h 29 min de las esperas de la implementación no se debieron a cuota ni a autenticación.

## D. Decisiones que se proponen para la revisión conjunta

| Decisión | Opciones |
|---|---|
| Lectura de la regla de decisión | Aceptar el resultado par a par (revisión dirigida predominante) o pedir análisis adicional |
| D6 de Sonnet | Informar como principal la regla revisada, con la original como sensibilidad, o viceversa |
| Peso de R02 | Aceptar con reserva de descegado o condicionar a un segundo evaluador |
| Siguiente paso | Ablación en el mismo caso, ampliación de rondas, o un nuevo caso (sujeto a una decisión posterior) |
| Archivo | Copiar al repositorio, en inglés y tras aprobar la versión en español, el informe, la matriz, los scripts de análisis y las huellas |

**Decisiones aprobadas**
- **Regla de decisión:** se conservan los veredictos experimentales par a par y se añaden pronunciamientos técnicos en el [informe 04](04-hipotesis-y-veredictos.md).
- **D6 de Sonnet:** la regla revisada es la principal y la original, la sensibilidad.
- **Peso de R02:** se acepta con sus limitaciones, sin un segundo evaluador para cerrar la PoC. La recomendación 10 queda como línea abierta.
- **Cierre.** PoC-002 está concluida. La ablación y un nuevo caso quedan como opciones de investigación.
- **Archivo:** aprobar el español definitivo y después traducir fielmente al inglés, conservando la versión española . Hecho el 2026-12-15: español aprobado y traducción en `en/`.

**Reformulado o retirado en esta revisión:**
- La rec. 3 ya no afirma que el propietario único sea "el factor más asociado"; queda como asociación por aislar.
- La rec. 5 se limita a las celdas con incumplimiento real y añade la corrección de especificación del caso.
- La meta "llevar D6 hacia ≤ 1,50" se expresa con la banda del protocolo, sin introducir un umbral nuevo.
- Nuevas: 8, 11, 15 y 21.
- Ninguna recomendación anterior se retiró por completo: todas conservan sustento con las nuevas métricas.
