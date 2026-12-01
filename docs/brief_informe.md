# Brief de diseño del informe (30/11)

**Pregunta:** ¿cumple el aire de Navarra los límites legales y las recomendaciones de la OMS? ¿Dónde y cuándo no, y está mejorando?
**Lector:** persona no especialista. **Tono:** sobrio; color solo para distinguir series (concentración en azul, umbral en rojo discontinuo).
**Formato:** 3 páginas de 1600 px de ancho, ajuste a página.

## Reglas comunes
- Segmentador de **norma** de selección única sobre `Umbrales[Norma]`, sincronizado entre páginas. Por defecto, `RD 102/2011` (ley vigente).
- Cumplimiento por estación × año natural. Nunca se muestra "pares que cumplen" calculado como total menos incumplimientos.
- Cualquier cifra frente a un umbral anual usa solo pares con cobertura ≥ 90 %. Los demás se listan aparte, sin porcentaje del umbral.
- El incumplimiento diario se muestra solo como **lista de incumplimientos observados**: no hay ceros que puedan leerse como cumplimiento.
- Tendencias por estación o con un conjunto fijo de estaciones. 2026 solo aparece comparado con 2025 en enero–septiembre.
- Solo medidas del modelo (las auxiliares del informe, ocultas, se añadieron el 01/12).
- Pie en las tres páginas: atribución CC BY 4.0, cambios realizados, ausencia de respaldo oficial y aviso de que no se evalúan el valor objetivo de O3 ni la máxima octohoraria de CO.
- Todo texto que concluya sobre cumplimiento lleva ese mismo aviso.
- Cobertura < 90 %: rombo gris en las líneas de la página 1 y fondo gris en la matriz de PM2.5.
- Una tabla que puede quedar vacía muestra un texto que dice por qué (sin datos, no se evalúa o ninguno observado).
- Las selecciones en gráficos y tablas no filtran las tablas; los segmentadores sí.
- En la comparación 2019–2021, 2020 destacado en naranja; 2019 gris oscuro y 2021 gris claro discontinuo.

## 1. Evolución — ¿está mejorando?
| Zona | Visual | Contenido |
|---|---|---|
| Cabecera | Segmentadores | Norma; contaminante (NO2, O3, PM10, PM10R; por defecto NO2) |
| Arriba | Tarjeta | Pares sobre umbral anual y pares con datos insuficientes |
| Principal | Líneas, múltiplos por estación | Media anual y umbral anual, 2011–2025 |
| Derecha | Columnas por año | Pares sobre umbral y con datos insuficientes |
| Derecha | Matriz | 2025 frente a 2026, enero–septiembre, con cobertura |
| Derecha | Tabla | Pares con datos insuficientes (estación, año, cobertura) |

## 2. Dónde — ¿en qué estaciones?
| Zona | Visual | Contenido |
|---|---|---|
| Cabecera | Segmentadores | Norma; contaminante; año completo (por defecto 2025) |
| Arriba | Barras ordenadas | Media anual por estación (cobertura ≥ 90 %) |
| Arriba | Tabla | Tipo, área, media, umbral, % del umbral, días sobre umbral diario (cobertura ≥ 90 %) |
| Centro | Barras | Media de estaciones por tipo y por área |
| Centro | Tabla | Estaciones con datos insuficientes ese año |
| Abajo | Tabla | Incumplimientos diarios observados (todos los años completos) |
| Abajo | Matriz | PM2.5 por estación y año completo, con cobertura (único lugar con PM2.5 aparte de la lista de incumplimientos) |

## 3. Cuándo — ¿en qué momentos?
| Zona | Visual | Contenido |
|---|---|---|
| Cabecera | Segmentadores | Norma; contaminante; estación (por defecto Iturrama, serie larga) |
| Arriba | Líneas | Perfil horario, laborable frente a fin de semana (años completos) |
| Arriba | Columnas | Media por temporada y tipo de día |
| Centro | Líneas | Media mensual 2019, 2020 y 2021 en la estación elegida |
| Centro | Matriz | Marzo–junio de 2019 y 2020 en 9 estaciones con ambos años (conjunto fijo) |
| Abajo | Matriz | Días sobre umbral diario por contaminante y temporada |
| Abajo | Tabla y texto | Única hora sobre un valor límite horario: SO2, Plaza de la Cruz, 05/02/2011; mención de las 3 horas de O3 sobre el umbral de información |

## Fuera de alcance
Indicadores de media móvil de 8 h (O3, CO) y valor objetivo de O3 a 3 años: no implementados; se indica en el informe.
