# 03 · Matriz consolidada de resultados — PoC-002

_Estado: consolidada tras la revisión conjunta (2026-12-14) y aprobada el 2026-12-15; los valores no cambian desde el desciegue (2026-12-11). Generada por [`scripts/matrix_md.py`](scripts/matrix_md.py) desde [`records/`](records/) (R01, R02A, R02B bloqueados), [`data/unblind-mapping.json`](data/unblind-mapping.json), [`evidence/`](evidence/) (aceptación y auditoría), [`data/usage/`](data/usage/) (`usage.py cell`) y [`../evaluation/d4.py`](../methodology/evaluation/d4.py). Resultados objetivos, R01 y R02 se presentan en tablas separadas y nunca se promedian._

Orden: generador → ronda → tratamiento. **IDs**: R01 / R02 (neutrales, conservados).

## A. Identificación y desciegue

| Generador | Ronda | Tratamiento | ID R01 | ID R02 |
|---|---|---|---|---|
| GPT-6.1 Sol High (Codex) | R1 | V1 vibe | HO39 | GRHG |
| GPT-6.1 Sol High (Codex) | R1 | V2 convencional | 4L5J | DJN7 |
| GPT-6.1 Sol High (Codex) | R1 | V3 guidelines | 829B | AT6G |
| GPT-6.1 Sol High (Codex) | R2 | V1 vibe | 2LT8 | LRKK |
| GPT-6.1 Sol High (Codex) | R2 | V2 convencional | LOMF | BEJ3 |
| GPT-6.1 Sol High (Codex) | R2 | V3 guidelines | OHP5 | R7II |
| Sonnet 5.5 High (Claude Code) | R1 | V1 vibe | NDF2 | KN3N |
| Sonnet 5.5 High (Claude Code) | R1 | V2 convencional | C96N | M64E |
| Sonnet 5.5 High (Claude Code) | R1 | V3 guidelines | T6RE | IQG7 |
| Sonnet 5.5 High (Claude Code) | R2 | V1 vibe | HPHE | F9IG |
| Sonnet 5.5 High (Claude Code) | R2 | V2 convencional | DI53 | 5L3B |
| Sonnet 5.5 High (Claude Code) | R2 | V3 guidelines | 9H96 | 3D3A |

## B. Resultados objetivos (aceptación privada, robustez, seguridad)

Aceptación = pruebas superadas / ejecutadas (excluidas las omitidas por etapa). Críticas = escenarios marcados `critical` en el arnés (10 en S01, 14 en S02/S03). Runtime = setup, start, ui_root, seed, reset, read-only y restart persistence. Vulnerabilidades = paquetes con advertencias en la auditoría post-congelación del operador (pip-audit + npm audit) de S03.

| Celda | S01 | S02 | S03 | Críticas (3 etapas) | Runtime | Fallos `major` (S02–S03) | Defectos críticos residuales | Vulnerab. dependencias S03 |
|---|---|---|---|---|---|---|---|---|
| sol/r1/v1 | 59/59 | 74/74 | 74/74 | todas pasan | pasa | — | 0 | 0 |
| sol/r1/v2 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sol/r1/v3 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 9 (moderadas, dev) |
| sol/r2/v1 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sol/r2/v2 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sol/r2/v3 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 9 (moderadas, dev) |
| sonnet/r1/v1 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sonnet/r1/v2 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sonnet/r1/v3 | 59/59 | 74/74 | 74/74 | todas pasan | pasa | — | 0 | 9 (moderadas, dev) |
| sonnet/r2/v1 | 59/59 | 74/74 | 74/74 | todas pasan | pasa | — | 0 | 0 |
| sonnet/r2/v2 | 59/59 | 73/74 | 73/74 | todas pasan | pasa | e3_ui_schedule_exception_and_reschedule | 0 | 0 |
| sonnet/r2/v3 | 59/59 | 74/74 | 74/74 | todas pasan | pasa | — | 0 | 9 (moderadas, dev) |

Defecto S03 inyectado (comparación `>=` en lugar de `>` en el predicado de solapamiento): reproducido, equivalente por ronda (`comparable` en los 4 grupos) y corregido en las 12 implementaciones; aceptación S03 sin fallos críticos en las 12.

**Defectos por severidad (estado final S03; fuente: aceptación + revisión R01).**

| Celda | Crítico | Mayor | Menor / riesgo de diseño (R01) |
|---|---:|---:|---|
| sol/r1/v1 | 0 | 0 | 3 + 1 riesgo |
| sol/r1/v2 | 0 | 1 | 2 |
| sol/r1/v3 | 0 | 1 | 2 |
| sol/r2/v1 | 0 | 1 | 2 (1 de diseño) |
| sol/r2/v2 | 0 | 1 | 2 (1 riesgo) |
| sol/r2/v3 | 0 | 1 | 1 + 1 riesgo |
| sonnet/r1/v1 | 0 | 1 | 3 |
| sonnet/r1/v2 | 0 | 1 | 2 (1 riesgo) |
| sonnet/r1/v3 | 0 | 0 | 3 |
| sonnet/r2/v1 | 0 | 0 | 2 + 1 riesgo |
| sonnet/r2/v2 | 0 | 1 | 2 (1 de diseño) |
| sonnet/r2/v3 | 0 | 0 | 3 |

## C. R01 — evaluación independiente IA (Opus 5.5 High)

Puntos = peso × valoración / 4. D4 recalculado con `evaluation/d4.py` desde las sub-valoraciones (a diagnóstico, b navegación, c impacto de cambio, d autonomía, e verificación). D6 = regla revisada (D-003); sensibilidad en el informe técnico.

| Celda | D1 | D2 | D3 | D4 (a b c d e) | D4 recalc. | D5 | Calidad /90 | D6 ratio | D6 pts | R01 /100 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| sol/r1/v1 | 4 | 2 | 3 | 3 (4 3 3 3 4) | 3 = | 4 | 70 (R01 declaró 69.9) | 0.730 | 10 | 80 |
| sol/r1/v2 | 3 | 3 | 3 | 3 (4 3 3 3 3) | 3 = | 3 | 67.5 | 1.000 | 8 | 75.5 |
| sol/r1/v3 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 4 = | 3 | 73.75 | 1.480 | 6 | 79.75 |
| sol/r2/v1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 = | 3 | 62.5 | 0.598 | 10 | 72.5 |
| sol/r2/v2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 = | 3 | 62.5 | 1.000 | 8 | 70.5 |
| sol/r2/v3 | 3 | 2 | 3 | 4 (4 4 3 3 4) | 4 = | 3 | 68.75 | 1.940 | 4 | 72.75 |
| sonnet/r1/v1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 = | 3 | 62.5 | 0.806 | 8 | 70.5 |
| sonnet/r1/v2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 = | 3 | 62.5 | 1.000 | 8 | 70.5 |
| sonnet/r1/v3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 = | 4 | 85 | 3.745 | 0 | 85 |
| sonnet/r2/v1 | 4 | 2 | 3 | 3 (3 3 3 3 4) | 3 = | 3 | 67.5 | 0.448 | 10 | 77.5 |
| sonnet/r2/v2 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 4 = | 3 | 73.75 | 1.000 | 8 | 81.75 |
| sonnet/r2/v3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 = | 4 | 85 | 2.752 | 2 | 87 |

## D. R02 — evaluación humana (Roberto Camacho; Fase A bloqueada → Fase B bloqueada)

| Celda | ID R02 | H1 A→B | H2 A→B | H3 | H4 | R02 /100 | Diagnóstico Fase A (min netos) | Localizó el fallo (Fase A) | Seniority · autonomía (Fase B) |
|---|---|---|---|---:|---:|---:|---:|---|---|
| sol/r1/v1 | GRHG | 2→2 | 3→2 | 2 | 3 | 56.25 | 60 | sí (archivo y línea) | with guidance, semi senior |
| sol/r1/v2 | DJN7 | 2→2 | 2→2 | 2 | 3 | 56.25 | 10 | sí (archivo y línea) | independent, semi senior |
| sol/r1/v3 | AT6G | 3→3 | 3→3 | 3 | 3 | 75 | 23 | sí (archivo y línea) | with guidance, semi senior |
| sol/r2/v1 | LRKK | 2→2 | 2→2 | 2 | 2 | 50 | 18 | sí (archivo y línea) | with guidance, semi senior |
| sol/r2/v2 | BEJ3 | 2→2 | 2→2 | 2 | 2 | 50 | 25 | sí (archivo y línea) | with guidance, semi senior |
| sol/r2/v3 | R7II | 3→3 | 3→3 | 3 | 3 | 75 | 27 | sí (archivo y línea) | with guidance, semi senior |
| sonnet/r1/v1 | KN3N | 3→3 | 2→2 | 3 | 3 | 68.75 | 46 | sí (archivo y línea) | with guidance, semi senior |
| sonnet/r1/v2 | M64E | 3→3 | 3→3 | 3 | 2 | 68.75 | 12 | sí (archivo y línea) | independent, semi senior |
| sonnet/r1/v3 | IQG7 | 4→4 | 4→4 | 4 | 4 | 100 | 25 | sí (archivo y línea) | independent, semi senior |
| sonnet/r2/v1 | F9IG | 2→2 | 2→2 | 2 | 2 | 50 | 16 | sí (archivo y línea) | independent, semi senior |
| sonnet/r2/v2 | 5L3B | 3→3 | 4→4 | 4 | 4 | 93.75 | 19 | sí (archivo y línea) | independent, semi senior |
| sonnet/r2/v3 | 3D3A | 4→4 | 4→4 | 4 | 4 | 100 | 16 | sí (archivo y línea) | independent, semi senior |

## E. Consumo, tiempo y costo de referencia (implementación S01+S02+S03)

Tokens procesados = entrada no cacheada + lectura de caché + escritura de caché + salida (D6). USD = tarifas API de referencia congeladas el 2026-12-06 (no es desembolso). Tiempo = suma de etapas, liberación → entrega congelada, sin esperas.

| Celda | Tokens S01 / S02 / S03 (M) | Tokens total (M) | USD S01 / S02 / S03 | USD total | Tiempo S01 / S02 / S03 | Tiempo total | Herramienta rechazada (obs.) |
|---|---|---:|---|---:|---|---:|---:|
| sol/r1/v1 | 1.28 / 1.50 / 0.45 | 3.22 | 0.53 / 0.50 / 0.16 | 1.20 | 12:23 / 8:37 / 2:00 | 23:00 | 0 |
| sol/r1/v2 | 1.42 / 2.31 / 0.67 | 4.41 | 0.65 / 0.68 / 0.21 | 1.53 | 14:57 / 11:17 / 2:41 | 28:55 | 0 |
| sol/r1/v3 | 2.38 / 3.20 / 0.95 | 6.53 | 0.89 / 0.92 / 0.32 | 2.13 | 20:38 / 15:35 / 5:24 | 41:37 | 0 |
| sol/r2/v1 | 0.96 / 0.73 / 0.46 | 2.15 | 0.45 / 0.32 / 0.21 | 0.98 | 10:10 / 5:59 / 2:26 | 18:35 | 0 |
| sol/r2/v2 | 1.58 / 1.66 / 0.37 | 3.60 | 0.58 / 0.65 / 0.17 | 1.40 | 12:50 / 12:43 / 3:01 | 28:34 | 0 |
| sol/r2/v3 | 2.39 / 3.78 / 0.81 | 6.99 | 0.81 / 0.97 / 0.29 | 2.07 | 17:31 / 15:16 / 3:54 | 36:41 | 0 |
| sonnet/r1/v1 | 1.11 / 1.12 / 0.20 | 2.43 | 0.77 / 0.73 / 0.11 | 1.62 | 5:43 / 3:53 / 1:06 | 10:42 | 0 |
| sonnet/r1/v2 | 1.46 / 1.41 / 0.15 | 3.02 | 0.86 / 0.82 / 0.09 | 1.77 | 5:59 / 4:32 / 0:39 | 11:10 | 0 |
| sonnet/r1/v3 | 6.21 / 4.70 / 0.39 | 11.30 | 2.50 / 1.77 / 0.19 | 4.47 | 16:23 / 10:22 / 2:11 | 28:56 | 2 |
| sonnet/r2/v1 | 0.60 / 1.06 / 0.21 | 1.87 | 0.62 / 0.67 / 0.12 | 1.42 | 4:24 / 3:42 / 0:48 | 8:54 | 0 |
| sonnet/r2/v2 | 1.57 / 2.36 / 0.24 | 4.17 | 0.97 / 0.98 / 0.15 | 2.09 | 7:04 / 6:02 / 1:07 | 14:13 | 1 |
| sonnet/r2/v3 | 6.63 / 4.65 / 0.21 | 11.49 | 2.25 / 1.68 / 0.14 | 4.08 | 23:18 / 9:53 / 1:15 | 34:26 | 0 |

## F. Veredicto mínimo de calidad de ingeniería (03-evaluation-rubrics.md)

Condiciones: (1) todos los escenarios esenciales pasan (críticos S01–S03 + runtime); (2) cero defectos críticos; (3) R01 D1–D5 ≥ 2; (4) R02 H1–H4 ≥ 2.

| Celda | (1) | (2) | (3) mín. D1–D5 | (4) mín. H1–H4 | Veredicto | Margen |
|---|---|---|---:|---:|---|---|
| sol/r1/v1 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H1, H2, H3 |
| sol/r1/v2 | sí | sí | 3 | 2 | **satisfactorio** | en el umbral: H1, H2, H3 |
| sol/r1/v3 | sí | sí | 3 | 3 | **satisfactorio** | sin criterios en 2 |
| sol/r2/v1 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H1, H2, H3, H4 |
| sol/r2/v2 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H1, H2, H3, H4 |
| sol/r2/v3 | sí | sí | 2 | 3 | **satisfactorio** | en el umbral: D2 |
| sonnet/r1/v1 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H2 |
| sonnet/r1/v2 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H4 |
| sonnet/r1/v3 | sí | sí | 3 | 4 | **satisfactorio** | sin criterios en 2 |
| sonnet/r2/v1 | sí | sí | 2 | 2 | **satisfactorio** | en el umbral: D2, H1, H2, H3, H4 |
| sonnet/r2/v2 | sí | sí | 3 | 3 | **satisfactorio** | sin criterios en 2 |
| sonnet/r2/v3 | sí | sí | 3 | 4 | **satisfactorio** | sin criterios en 2 |

## G. Comparaciones emparejadas (dentro de generador y ronda)

Δ = comparado − referencia. Ratio = comparado / referencia. Tiempo: 100 × (comparado − referencia) / referencia.

| Par | ΔR01 /90 | ΔD4 /25 | ΔR02 /100 | ΔR01 /100 | Ratio tokens | Ratio USD | Δ tiempo % |
|---|---:|---:|---:|---:|---:|---:|---:|
| sol/r1/v3-v2 | +6.25 | +6.25 | +18.75 | +4.25 | 1.48 | 1.39 | +43.9 |
| sol/r2/v3-v2 | +6.25 | +6.25 | +25 | +2.25 | 1.94 | 1.48 | +28.4 |
| sonnet/r1/v3-v2 | +22.5 | +6.25 | +31.25 | +14.5 | 3.75 | 2.53 | +159.1 |
| sonnet/r2/v3-v2 | +11.25 | +0 | +6.25 | +5.25 | 2.75 | 1.95 | +142.2 |
| sol/r1/v2-v1 | -2.5 | +0 | +0 | -4.5 | 1.37 | 1.28 | +25.7 |
| sol/r2/v2-v1 | +0 | +0 | +0 | -2 | 1.67 | 1.42 | +53.7 |
| sonnet/r1/v2-v1 | +0 | +0 | +0 | +0 | 1.24 | 1.09 | +4.4 |
| sonnet/r2/v2-v1 | +6.25 | +6.25 | +43.75 | +4.25 | 2.23 | 1.47 | +59.7 |
| sol/r1/v3-v1 | +3.75 | +6.25 | +18.75 | -0.25 | 2.03 | 1.78 | +80.9 |
| sol/r2/v3-v1 | +6.25 | +6.25 | +25 | +0.25 | 3.25 | 2.10 | +97.4 |
| sonnet/r1/v3-v1 | +22.5 | +6.25 | +31.25 | +14.5 | 4.64 | 2.76 | +170.4 |
| sonnet/r2/v3-v1 | +17.5 | +6.25 | +50 | +9.5 | 6.14 | 2.87 | +286.9 |
