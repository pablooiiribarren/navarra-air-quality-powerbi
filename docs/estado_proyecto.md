# Estado del proyecto — Power BI · Datos abiertos de Navarra

Última actualización: 2026-11-25 (fin de la sesión 4: medidas base, umbrales e indicadores anuales, horarios y diarios creados y validados; detectado PM10R duplicado en 2011)

**Fase actual: medidas DAX — en pausa por una corrección de datos.** Retomar en la sección 11: **paso 25** (quitar PM10R de 2011 en Power Query, todavía SIN aplicar) → paso 26 (validar) → criterio de validez anual.

## 1. Dataset
**Calidad del aire: datos de las estaciones distribuidas por Navarra** — un dataset por año (2011–2026), un CSV por estación y año, datos validados, licencia **CC BY 4.0** (atribución + indicar cambios + no insinuar respaldo oficial).
- Ejemplo 2025: https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025
- Distribución correcta: "Datos estación X" (CSV sin sufijo, `.../download/x_AAAA.csv`). Las que llevan sufijo ("- CSV", "- JSON"…) son volcados del datastore → no usar.
- Carpeta local: `C:\DATA\datoscalidaddelaire` (`script\`, `data\raw\`, `data\ref\`, `data\profile\`, `powerbi\`). Git Bash: `cd /c/DATA/datoscalidaddelaire`.
- **Descarga completa hecha el 2026-11-20:** 152 ficheros, 0 fallos, checksums del `manifest.csv` verificados. 2026 llega hasta el 30/09/2026.
- **Estaciones (referencia):** dataset "Red de control de la calidad del aire" (Comunidad Foral de Navarra, CC BY 4.0), shapefile https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip → descomprimido en `data\ref\estaciones\` → `script/estaciones_shp_a_csv.py` → `data\ref\estaciones.csv` (`;`, UTF-8). El .dbf está en Windows-1252 (sin .cpg). 11 estaciones activas; campos: FEATURE, CESTACION, CEIONET, ESTACION, ANA* (analizadores), URL, X25830, Y25830 (ETRS89 / UTM 30N), TIPO, AREAS, ZONA (= entorno: AGRICOLA, RESIDENCIAL/COMERCIAL…, **no** la zona de calidad del aire), DIRECCION, FECHAINI, BEGINLIFE.

## 2. Inventario de estaciones (FactMedicion + DimEstacion)
| Estación | Nombre oficial | Tipo / Área | Desde | Hasta | Filas | Fuente clasificación |
|---|---|---|---|---|---|---|
| alsasua | Altsasu (ES1749A) | Fondo / Suburbana | 01/01/2011 | 30/09/2026 | 892.916 | IDENA |
| arguedas | Ctcc-Arguedas | Fondo / Rural | 01/01/2011 | 26/07/2013 | 145.206 | MAPA 2009 |
| felisa-munarriz | Pamplona - Milagrosa (ES2108A) | Tráfico / Urbana | 18/09/2020 | 30/09/2026 | 502.471 | IDENA |
| funes | Funes (ES1662A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 867.141 | IDENA |
| iturrama | Pamplona - Iturrama (ES1472A) | Fondo / Urbana | 01/01/2011 | 30/09/2026 | 1.206.621 | IDENA |
| leitza | Leitza (ES2068A) | Fondo / Suburbana | 01/12/2015 | 30/09/2026 | 637.674 | IDENA (inicio oficial 12/12/2015) |
| lesaka | — | **Sin clasificar** | 01/01/2011 | 16/10/2015 | 287.189 | No encontrada |
| olite | Olite (ES2082A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 631.414 | IDENA (falta 2012) |
| plaza-de-la-cruz | Pamplona - Plaza de la Cruz | Tráfico / Urbana | 01/01/2011 | 31/12/2013 | 186.745 | MAPA 2009 |
| rotxapea | Pamplona - Rochapea (ES1747A) | Fondo / Urbana | 01/01/2011 | 30/09/2026 | 669.545 | IDENA |
| sanguesa | Sangüesa (ES1755A) | Industrial / Suburbana | 01/01/2012 | 30/09/2026 | 807.221 | IDENA |
| tudela | Tudela - Canraso (ES1661A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 849.807 | IDENA |
| tudela-ii | Tudela - Centro (ES2094A) | Fondo / Urbana | 01/01/2019 | 30/09/2026 | 393.057 | IDENA |
| upna | Pamplona - UPNA (ES2168A) | Fondo / Suburbana | 15/05/2023 | 30/09/2026 | 132.917 | IDENA (inicio oficial 16/05/2023 → confirma la resta de 1 h) |
- Las filas por estación son anteriores a quitar PM10R de 2011 (ver la sección 7).
- **Felisa Munárriz = estación de Plaza de la Cruz trasladada** a una zona de más tráfico (Pamplona.es) → no son una serie continua; se mantienen separadas.
- **Funes, Tudela (Canraso) y Arguedas** figuran en el anuario del MAPA como "Ctcc-" (centrales térmicas de ciclo combinado), clasificadas como fondo rural. Tudela, Funes (Iberdrola/EDP) y Sangüesa (Acciona) son estaciones privadas integradas en la red.
- Navarra tiene 4 zonas de calidad del aire (Comarca de Pamplona, Zona Media, Montaña, Ribera), pero **no se ha encontrado la asignación oficial estación → zona** → la página 2 usa Tipo y Área.
- Efecto composición: la red pasa de 8–10 a 11 estaciones → analizar por estación o con un conjunto fijo.

### Contaminantes por estación (años con datos)
- **Columna vertebral:** NO2, NO, NOX, O3, PM10 (hasta 2024) / PM10R (desde 2025).
- **PM10R fuera de 2025–2026 (descubierto el 25/11):**
  - **2011:** columna `PM10R (µg/m³)` en 6 estaciones (Alsasua 8.667, Iturrama 8.664, Lesaka 8.682, Olite 7.814, Plaza de la Cruz 8.411, Rotxapea 8.680 filas = 50.918). Las 6 tienen **también PM10 con las mismas horas** (Rotxapea: 1 hora más en PM10R). Ratio de medias PM10R/PM10: Alsasua 1,20 · Iturrama 0,95 · Lesaka 1,20 · Olite 1,21 · Plaza de la Cruz 0,98 · Rotxapea 1,07 → mismo patrón de factor de corrección que en 2025 → **duplicado de la misma medición**.
  - **2024:** solo UPNA, columna `UPNA PM10R`, 515 filas (~21 días, final de año) → inicio de la serie nueva en UPNA, **no** es duplicado.
  - 2012–2023: sin PM10R.
- SO2 y CO: según la estación (Rotxapea: O3 y SO2 solo hasta 2017; Funes: SO2 hasta 2018).
- **PM2.5 fragmentado:** Iturrama 2011–2015, Sangüesa 2012–2015, Tudela II 2019–2026, Felisa Munárriz 2025–2026.
- Benceno/tolueno/xileno: Iturrama 2011–2020 → Felisa Munárriz 2021–2026. PM1: Sangüesa 2012–2015.
- **Unidades (verificadas con las cabeceras originales):** todas µg/m³ excepto CO (mg/m³).
- Pares estación × año con dato: NO2 152, O3 142.

## 3. Formatos de los CSV (perfilado con `script/profile_raw.py`)
- Separador `;`, decimal `,`, fecha **dd/MM/yyyy** en todos (la cabecera de 2014–2015 dice `yyyy/MM/dd` y es falsa). Horario, etiqueta de **fin de intervalo**. Codificación 1252.
- Familias: **A0** 2011–2013 (sin metadatos, unidades en la cabecera, hora `1:00`); **A** 2014–2015 (cabecera `FECHA(yyyy/MM/dd HH:mm)`, cambio de hora); **B** 2016–2019 (3 filas de metadatos de un solo campo, comillas, prefijo de estación, `(In)`, `OZONO`); **C** 2020–2024 (como B, con `O3`, sin `(In)`); **D** 2025–2026 (sin comillas, `PM10R`, `PM2:5` en 2026).
- Anomalías: cambio de hora (2.ª fila `03:00` vacía); Funes 2012 (duplicados con valores distintos, alguna triplicada, 9 días de enero; 3 filas sin fecha); Arguedas 2012 (6 filas de 2013 al final); filas con fecha vacía; 24 negativos mínimos (se mantienen); cobertura < 75 % en Alsasua 2017, Felisa Munárriz 2020, UPNA 2023 y PM10/PM10R de UPNA 2024; **PM10R publicado en paralelo con PM10 en 2011** (ver la sección 2).
- **Valor extremo aislado:** SO2 = 464 µg/m³ en Plaza de la Cruz, 05/02/2011 22:00–23:00 (única hora de toda la serie sobre un umbral horario). Se mantiene (dato validado oficial); mencionarlo en el README.
- **PM10 vs PM10R:** misma medida con factor distinto por estación (≈0,85–1,20, correlación ≈1,00) → **separados** (unirlos daría saltos de hasta ±20 % en 2025).

## 4. Pregunta de negocio
"¿Cumple el aire de Navarra los límites legales y las recomendaciones de la OMS? ¿Dónde y cuándo no, y está mejorando?"
- Tres referencias: **RD 102/2011** (ley vigente 2011–2026), **UE 2030** (Directiva 2024/2881), **OMS 2021**.
- Página 1 – Evolución (NO2, O3, PM10 hasta 2024 + PM10R desde 2025).
- Página 2 – Dónde: ranking de estaciones, por tipo y área.
- Página 3 – Cuándo: hora, laborable/fin de semana, temporada; 2020.
- PM2.5: solo por estación y periodo disponible.

### Hallazgos hasta ahora (antes de quitar PM10R 2011 y sin el criterio de validez anual)
- **RD 102/2011 (ley vigente): 0 incumplimientos** en media anual de NO2, superaciones horarias (NO2, SO2) y superaciones diarias (PM10, PM10R, SO2). Máximo NO2 anual: 39,55 (Plaza de la Cruz 2011, límite 40). Máximo NO2 horario: 183,8 (límite 200). Máximo de días PM10 > 50 en un par estación × año: 13 (Iturrama 2011; permitidos 35).
- **UE 2030:** NO2 anual > 20 en 22 pares estación × año (Felisa Munárriz todos los años; Iturrama, Rotxapea y Plaza de la Cruz en varios). Incumplimientos diarios (15 pares):
  - NO2 (10): Plaza de la Cruz 2011 (82 días) y 2012 (54); Iturrama 2012 (32), 2011 (26), 2014 (24), 2017 (21), 2013 (19); Felisa Munárriz 2022 (27), 2023 (22); Rotxapea 2011 (26).
  - PM10 (1): Iturrama 2011 (29). PM2.5 (2): Iturrama 2011 (23), 2012 (20).
  - PM10R (2): Olite 2011 (30), Iturrama 2011 (20) → **son el duplicado de 2011; tras el paso 25 deberían desaparecer (PM10R UE 2030 → 0)**.
- **OMS 2021:** NO2 anual > 10 en 70 pares estación × año. Diario: días sobre la guía, sin evaluar incumplimiento (superaciones permitidas no definidas).

## 5. Modelo de datos (COMPLETO)
Relaciones: todas \*:1, filtro cruzado **único**, activas. Integridad validada con DAX (0 filas huérfanas en las 4 dimensiones).
| Tabla | Filas | Columnas | Notas |
|---|---|---|---|
| **FactMedicion** | 8.209.924 (→ 8.159.006 tras el paso 25) | Estacion, Fecha, Hora, Contaminante, ColumnaOriginal, Valor | Claves y ColumnaOriginal ocultas; **Valor oculto y "No resumir"** (solo se usa vía medidas) |
| **DimFecha** | 5.844 | Fecha, Año, Mes, NombreMes, MesCorto, AñoMes, MesAño, DiaSemana, NombreDia, TipoDia, Temporada, TemporadaOrden, AñoCompleto | Power Query, 01/01/2011–31/12/2026, cultura es-ES; **marcada como tabla de fechas**; ordenaciones NombreMes→Mes, MesAño→AñoMes, NombreDia→DiaSemana, Temporada→TemporadaOrden; ocultas Mes, AñoMes, DiaSemana, TemporadaOrden, MesCorto. **`AñoCompleto` es booleano: True 2011–2025, False 2026** |
| **DimHora** | 24 | Hora, HoraTexto, Franja, FranjaOrden | HoraTexto→Hora, Franja→FranjaOrden; ocultas Hora, FranjaOrden. "08:00" = de 08:00 a 09:00 |
| **DimContaminante** | 13 | Contaminante, Nombre, Unidad, Grupo, Orden, ConUmbralSalud | Contaminante y Nombre ordenados por Orden (oculta). ConUmbralSalud calculada desde Umbrales (8 TRUE) |
| **DimEstacion** | 14 | Estacion, Nombre, Municipio, Tipo, Area, CodigoEoI, Activa, Fuente | Activas leídas de `data\ref\estaciones.csv` (mapa código canónico → CEIONET); 3 históricas escritas con fuente; CodigoEoI vacío en las históricas (21 %, esperado) |
| **Umbrales** | 43 | Contaminante, Norma, TipoValor, Indicador, Valor, SuperacionesMax, AñoDesde, AñoHasta, Notas | Relacionada con DimContaminante (\*:1). 37 filas escritas + 6 de PM10R generadas desde PM10. Numéricas en "No resumir" |
| **_Medidas** | 1 | Columna1 (oculta) | Tabla solo para medidas (Introducir datos). Ver la sección 12 |

### Umbrales — estructura (consultada el 25/11)
- Norma: `OMS 2021` (11 filas), `RD 102/2011` (16), `UE 2030` (16).
- TipoValor: `Guía` (OMS), `Valor límite`, `Valor objetivo`, `Umbral de alerta`, `Umbral de información`.
- Indicador: `Media anual`, `Media diaria`, `Media horaria`, `Máx. diario media móvil…` (texto truncado en la captura; comprobar el literal exacto antes de usarlo).
- Años: vacíos en todas las filas salvo PM2.5 del RD (2011–2014 valor objetivo, 2015–2019 y desde 2020 valor límite). **UE 2030 sin AñoDesde** → se aplica a cualquier año (comparación con límites futuros).
- SuperacionesMax verificadas: horario RD NO2 18, SO2 24; UE 2030 NO2 3, SO2 3. Diario RD PM10/PM10R 35, SO2 3; UE 2030 18 en todos. OMS vacías.

### Umbrales — fuentes y supuestos
- RD 102/2011: tabla oficial de valores legislados (aragonaire.aragon.es, "Tablas valores límite contaminantes"). PM2.5: objetivo 25 (2011–2014), límite 25 (2015–2019, fase I), 20 (desde 2020, fase II).
- UE 2030: tabla comparativa de la AEMA (EEA, Air quality status report 2025, "benchmark analysis against the standards in the revised directive").
- OMS 2021: tabla 3.26 de las guías (NCBI Bookshelf NBK574591) + CO 4 mg/m³ 24 h.
- **Supuesto:** PM10R con los mismos umbrales que PM10.
- Fuera a propósito: guía de O3 de "temporada alta" de la OMS; superaciones permitidas en las guías de 24 h de la OMS (no verificadas → vacías → la medida de incumplimiento diario devuelve BLANK para la OMS).
- Indicadores con cálculo especial pendiente: máxima diaria de la media móvil de 8 h (O3, CO); el valor objetivo de O3 se evalúa promediando 3 años.

### Criterios de validez — RD 102/2011, Anexo I, sección J ("Criterios de agregación y cálculo")
Fuente: BOE-A-2011-1645 (https://www.boe.es/eli/es/rd/2011/01/28/102). Consultado el 25/11.
- Valor horario: ≥ 75 % (45 min) → ya aplicado en los datos validados de origen.
- Valor de 8 h: ≥ 75 % (6 h). Máxima diaria de las medias móviles de 8 h: ≥ 75 % de las medias octohorarias (18 por día).
- **Media diaria: ≥ 75 % de las horas = ≥ 18 h.**
- **Media anual: ≥ 90 % de los valores horarios del año** (todos salvo O3; O3: 90 % en verano abr–sep y 75 % en invierno). Las pérdidas por calibración o mantenimiento normal no cuentan → no podemos distinguirlas → nuestro criterio es **más estricto** que el oficial (documentarlo).

## 6. Power Query — reglas (implementadas en `fnLeerCSV`)
1. Leer por líneas (`Lines.FromBinary`, 1252). 2. Cabecera = primera línea cuyo primer campo sin comillas es `FECHA` o empieza por `FECHA(`. 3. Saltar → `Csv.Document` → promover → 1.ª columna = `FechaTexto` → despivotar → quitar vacíos (`""`). 4. Contaminante por sufijo (lista ordenada, una vez por columna con `Mapa`; OZONO→O3, PM2:5→PM2.5; sin coincidencia → "??"). 5. `dd/MM/yyyy H:mm` es-ES → −1 h → Fecha + Hora. 6. Solo el año del fichero. 7. `Table.Distinct` + descartar claves en conflicto. 8. `Number.FromText(..., "es-ES")`; estación vía `AliasEstacion` a nivel de fichero (LeftOuter).
9. **(Pendiente, paso 25)** Último paso de `FactMedicion`: `Quitar PM10R duplicado 2011`.

## 7. Decisiones
- Periodo 2011–2026 (2026 parcial → comparaciones a igualdad de periodo; `AñoCompleto`).
- **Informe en español; README en inglés.**
- PM10R separado de PM10; negativos mínimos se mantienen; Felisa Munárriz y Plaza de la Cruz separadas.
- **PM10R de 2011 se elimina en Power Query (decidido el 25/11, pendiente de aplicar):** es la misma medición que PM10 con el factor de corrección (mismas horas en las 6 estaciones). Mantenerlo duplicaba episodios en los recuentos (los 2 incumplimientos PM10R UE 2030 son de 2011) y dejaba un punto suelto en la serie PM10R. Se hace en Power Query y no en los visuales porque es una regla de validez de datos. **PM10R de UPNA 2024 se mantiene** (inicio de la serie nueva, no duplicado).
- Cultura `"es-ES"` explícita en todas las conversiones; tablas auxiliares con `#table`; `Muestra` solo llama a `fnLeerCSV`.
- **Toda la transformación en Power Query** (también DimFecha y DimHora); rango de DimFecha fijo para no releer los 152 ficheros.
- Validaciones con la vista de consultas DAX (`EVALUATE`), sin crear objetos.
- Las concentraciones solo se muestran mediante medidas (nunca suma implícita de `Valor`).
- Medidas en una tabla dedicada `_Medidas`, organizadas con carpetas para mostrar (`1. Base`, `2. Umbrales`, `3. Cumplimiento`). Medidas auxiliares ocultas.
- **Umbral aplicable:** una medida por indicador (anual, diario, horario). Prioridad de TipoValor: Valor límite > Valor objetivo > Guía; **umbral de alerta e información excluidos** (avisos, no cumplimiento). Norma elegida con segmentador de **selección única** sobre `Umbrales[Norma]` (filtra solo Umbrales, no los hechos). BLANK si hay ambigüedad (varias normas, varios contaminantes o periodo que mezcla límites distintos).
- **Cumplimiento por estación y año natural** (pares estación × año), nunca con la media de la red.
- **Recuentos de cumplimiento: 0 cuando la pregunta tiene sentido, BLANK cuando no** (sin umbral, sin superaciones permitidas, sin datos, varias normas o contaminantes). Patrón `TieneSentido` + `COALESCE(x, 0)`.
- **Validez (decidido el 25/11):** media diaria válida con ≥ 18 h (regla oficial, ya aplicada). Media anual: pares estación × año con cobertura < 90 % → "datos insuficientes": se excluyen de los recuentos de cumplimiento pero se siguen mostrando en la evolución. **2026 siempre aparte** (Ene–Sep; su cobertura con el tope del 30/09 es alta, pero no es una media anual). **← pendiente de implementar** (usar `DimFecha[AñoCompleto] = TRUE()`).
- Se siguen las reglas oficiales de cada periodo (no endurecer la diaria a 90 %: daría menos superaciones de las reales y no sería comparable con los informes oficiales).
- DAX: los nombres de variable no admiten ñ ni tildes (`AnioIni`); las columnas con ñ van entre corchetes sin problema.
- Pendiente antes de publicar: .pbix o .pbip.

## 8. Scripts (en `C:\DATA\datoscalidaddelaire\script\`)
- `download_data.py` — descarga desde la API CKAN, `data/raw/manifest.csv` con sha256.
- `profile_raw.py` — perfilado de solo lectura → `data/profile/`. Resultado (20/11): 152 ficheros; 0 sin mapear; 1 con conflictos (Funes 2012); 1 con filas fuera del año (Arguedas 2012); 24 negativos.
- `estaciones_shp_a_csv.py` — shapefile de estaciones → `data/ref/estaciones.csv` (prueba UTF-8, cp1252, latin-1; pyshp). Ejecutado el 24/11: cp1252, 11 registros.

## 9. Power Query — consultas
| Consulta | Carga | Contenido |
|---|---|---|
| `RutaRaw` | — | Parámetro texto `C:\DATA\datoscalidaddelaire\data\raw\` |
| `FechaUltimoDato` | — | Parámetro fecha 30/09/2026 |
| `Ficheros` | No | 152 filas (Name, Content, CodigoFichero, AnioFichero) |
| `AliasEstacion` | No | 16 filas |
| `CodigosContaminante` | No | 15 filas (Orden, Sufijo, Contaminante) |
| `fnLeerCSV` | — | Función (binario, año) → Fecha, Hora, Contaminante, ColumnaOriginal, Valor |
| `Muestra` | No | Banco de pruebas de `fnLeerCSV` |
| `FactMedicion` | Sí | Ficheros + AliasEstacion + fnLeerCSV (tipo de tabla declarado) → expandida (→ quitar PM10R 2011, pendiente). Carga: 1 min 27 s |
| `DimFecha`, `DimHora`, `DimContaminante`, `DimEstacion`, `Umbrales` | Sí | Ver la sección 5 |

## 10. Validaciones hechas
- `fnLeerCSV`: funes_2012 (366 fechas, 24 horas, 7 contaminantes, 0 % errores); iturrama_2014; felisa-munarriz_2026 (máx. 30/09/2026).
- `FactMedicion`: 0 sin estación, 0 "??", 0 vacíos, **24 negativos (= Python)**, 14 estaciones, 13 contaminantes, filas = claves distintas, rangos por estación coherentes.
- Relaciones: 0 filas de hechos sin fecha, hora, contaminante o estación en su dimensión.
- Consultas DAX de validación: guardar en el repositorio (texto en el historial de las sesiones 3 y 4; reescribir a partir de esta lista si hace falta).
- **Medidas base (25/11), NO2 por estación × año:** coberturas bajas = años de alta/baja (Leitza 2015 8 %, Felisa Munárriz 2020 26 %, Arguedas 2013 56 %, UPNA 2023 62 %, Lesaka 2015 77 %) y Alsasua 2017 68 % (= perfilado); comprobadas a mano con las fechas del inventario. Máximo = 1 (Tudela 2012: 8.769/8.784). 2026: `Horas posibles` = 6.552 (273 días × 24) → el tope del 30/09 funciona. Olite 2012 no aparece (sin filas → BLANK).
- **Umbrales (25/11), año 2021:** anual → OMS NO2 10, PM10/PM10R 15, PM2.5 5; RD NO2 40, PM10/PM10R 40, PM2.5 20, benceno 5; UE 2030 NO2 20, PM10/PM10R 20, PM2.5 10, SO2 20, benceno 3,4. PM2.5 RD por año: 2013 → 25 (objetivo), 2016 → 25, 2021 → 20. Diario → OMS CO 4, NO2 25, PM10/PM10R 45, PM2.5 15, SO2 40; RD PM10/PM10R 50, SO2 125; UE 2030 CO 4, NO2 50, PM10/PM10R 45, PM2.5 25, SO2 50. Horario → RD y UE 2030: NO2 200, SO2 350; O3 sin umbral horario (solo información, excluido a propósito).
- **Anual (25/11), NO2:** 152 pares con dato en las 3 normas; sobre umbral RD 0, UE 2030 22, OMS 70. Detalle UE 2030 con `% del umbral anual` > 1 → 22 filas (= recuento, validación cruzada). O3: 142 pares, recuento BLANK en las 3 normas (sin umbral anual).
- **Horario (25/11):** NO2/SO2 en 2021 → 0 horas (RD = UE, mismo umbral); OMS no aparece. Serie completa RD: 1 hora (SO2 464, Plaza de la Cruz 05/02/2011 22 h) = consulta directa sobre FactMedicion (validación cruzada). Top NO2 horario: 183,8 / 179,8 (Plaza de la Cruz 09/09/2011), 178 / 171 (Felisa Munárriz 24–25/01/2024), 173 (Felisa Munárriz 30/09/2020).
- **Diario (25/11), serie completa, días-estación sobre umbral:** OMS CO 0, NO2 6.130, PM10 597, PM10R 139, PM2.5 919, SO2 12; RD PM10 361, PM10R 66, SO2 0; UE 2030 CO 0, NO2 518, PM10 597, PM10R 139, PM2.5 120, SO2 8. UE = OMS en PM10 y PM10R (mismo umbral 45). Pares que incumplen: RD 0 en todo (top PM10 RD: Iturrama 2011, 13 días); UE 2030 NO2 10, PM10 1, PM10R 2, PM2.5 2, SO2 0, CO 0; OMS BLANK. **Detalle UE 2030: 15 filas = recuento (validación cruzada)**, listado en la sección 4. (Las cifras de PM10R incluyen el duplicado de 2011 → cambiarán tras el paso 25.)

## 11. Siguiente — retomar aquí
1. ✅ Medidas base. 2. ✅ Umbrales y superaciones permitidas. 3. ✅ Indicadores anual, horario y diario.

**Paso 25 · Quitar PM10R de 2011 en `FactMedicion` (SIN aplicar todavía)**
1. Inicio → Transformar datos → consulta `FactMedicion` → seleccionar el **último** paso aplicado.
2. Vista → Barra de fórmulas (si no está visible) → botón **fx** (crea `= #"<paso anterior>"`).
3. Sustituir por (manteniendo el nombre del paso anterior):
```m
= Table.SelectRows(
    #"Nombre del paso anterior",
    each not ( [Contaminante] = "PM10R" and Date.Year([Fecha]) = 2011 )
)
```
4. Cambiar el nombre del paso → `Quitar PM10R duplicado 2011` → Inicio → Cerrar y aplicar (~1,5 min).

**Paso 26 · Validar**
```dax
EVALUATE
ROW ( "Filas FactMedicion", COUNTROWS ( FactMedicion ) )

EVALUATE
SUMMARIZECOLUMNS (
    DimFecha[Año],
    TREATAS ( { "PM10R" }, DimContaminante[Contaminante] ),
    "Filas", [Mediciones]
)
ORDER BY DimFecha[Año]
```
Esperado: **8.159.006** filas (8.209.924 − 50.918); PM10R solo en 2024 (UPNA, 515), 2025 y 2026. Después, volver a ejecutar la consulta de incumplimientos diarios (paso 21): PM10R UE 2030 debería pasar de 2 a 0. Comprobar también que los negativos siguen siendo 24 (si cambia, ver si alguno era de PM10R 2011).

**Después:**
- Aplicar el **criterio de validez anual** a `Estaciones-año sobre umbral anual` (cobertura ≥ 90 % y `DimFecha[AñoCompleto] = TRUE()`); valorar una medida visible tipo "Datos insuficientes" para marcar los pares excluidos.
- Opcional: `Estaciones-año que incumplen (horario)` (hoy sería 0 en todo).
4. Pendientes de diseño: máxima diaria de la media móvil de 8 h (O3, CO) — DAX frente a precálculo en Power Query (regla: ≥ 6 h por media de 8 h y ≥ 18 medias por día); comparaciones con 2026 a igualdad de periodo.
5. Opcional: mapa de estaciones (convertir X25830/Y25830 a latitud/longitud).

## 12. Medidas DAX (tabla `_Medidas`)
### Carpeta `1. Base` (validadas el 25/11)
| Medida | Fórmula (resumen) | Formato | Notas |
|---|---|---|---|
| `Mediciones` | `COUNTROWS(FactMedicion)` | Entero, separador de miles | Con un contaminante = horas con dato |
| `Concentración media` | `IF(HASONEVALUE(DimContaminante[Contaminante]), AVERAGE(FactMedicion[Valor]))` | Decimal, 1 | Media horaria; pondera por número de horas |
| `Concentración media (estaciones)` | `AVERAGEX(VALUES(DimEstacion[Estacion]), [Concentración media])` dentro del mismo `IF` | Decimal, 1 | Mismo peso por estación (transición de contexto); no corrige el efecto composición |
| `Horas posibles` | `UltimaFecha = CALCULATE(MAX(FactMedicion[Fecha]), REMOVEFILTERS())`; `COUNTROWS(FILTER(DimFecha, DimFecha[Fecha] <= UltimaFecha)) * COUNTROWS(DimHora)` | Entero | Auxiliar → **oculta**. `FILTER` y no filtro booleano: DimFecha es tabla de fechas y filtrar `Fecha` en CALCULATE quitaría el filtro de Año. No depende de la estación (devuelve valor también para estaciones sin datos) |
| `Cobertura %` | `IF(HASONEVALUE(contaminante) && HASONEVALUE(estación), DIVIDE([Mediciones], [Horas posibles]))` | Porcentaje, 1 | Solo con una estación y un contaminante. Años de alta/baja cuentan como año completo |

### Carpeta `2. Umbrales` (validadas el 25/11)
| Medida | Indicador | Devuelve | Formato |
|---|---|---|---|
| `Umbral anual` | `"Media anual"` | `Umbrales[Valor]` | Decimal, 1 |
| `Umbral diario` | `"Media diaria"` | `Umbrales[Valor]` | Decimal, 1 |
| `Umbral horario` | `"Media horaria"` | `Umbrales[Valor]` | Decimal, 1 |
| `Superaciones permitidas diarias` | `"Media diaria"` | `Umbrales[SuperacionesMax]` | Entero |
| `Superaciones permitidas horarias` | `"Media horaria"` | `Umbrales[SuperacionesMax]` | Entero |

Lógica común (solo cambian el texto del indicador y la columna devuelta):
1. `AnioIni = MIN(DimFecha[Año])`, `AnioFin = MAX(DimFecha[Año])` — Umbrales no está relacionada con DimFecha → el año se lee del contexto y se aplica a mano.
2. `FILTER(Umbrales, Indicador = … && TipoValor IN {"Valor límite","Valor objetivo","Guía"} && (AñoDesde vacío o <= AnioIni) && (AñoHasta vacío o >= AnioFin))` → una fila vale si cubre el periodo entero.
3. `ADDCOLUMNS(..., "@Prioridad", SWITCH(TipoValor, límite 1, objetivo 2, guía 3))` → `MINX` → nos quedamos con la mejor prioridad.
4. Devuelve `MAXX(Elegidos, <columna>)` solo si `HASONEVALUE(contaminante) && HASONEVALUE(Umbrales[Norma]) && COUNTROWS(Elegidos) = 1`.
- Sin transición de contexto (dentro de los iteradores no se llama a medidas). Cuidado con los literales: DAX ignora mayúsculas pero **no** tildes.
- La lógica está repetida 5 veces; si hay que corregirla, corregirla en todas. (Posible refactorización futura: funciones DAX definidas por el usuario — el modelo muestra "Funciones (0)"; verificar sintaxis antes.)
- El editor marca en rojo `DimFecha[Año]` en `Umbral horario`, pero la medida funciona (aviso falso del corrector; sin triángulo de advertencia).

### Carpeta `3. Cumplimiento` (validadas el 25/11)
| Medida | Qué calcula | Formato | Clave del diseño |
|---|---|---|---|
| `% del umbral anual` | `DIVIDE([Concentración media], [Umbral anual])` con una estación y un año | Porcentaje, 0 | BLANK si no hay una estación y un año |
| `Estaciones-año sobre umbral anual` | Pares estación × año con media > umbral anual | Entero | `FILTER(CROSSJOIN(VALUES(estación), VALUES(año)), …)` + transición de contexto; `NOT ISBLANK` en media **y umbral** (BLANK se compara como 0 → sin esa comprobación el O3 "superaría" en todos los pares); `TieneSentido` + `COALESCE`. **Pendiente: criterio de validez anual** |
| `Horas sobre umbral horario` | Horas con valor > umbral horario | Entero, miles | `SUMX` sobre pares estación × año; por par `CALCULATE(COUNTROWS(FactMedicion), FactMedicion[Valor] > Umbral)` |
| `Días sobre umbral diario` | Días válidos (≥ 18 h) con media diaria > umbral diario | Entero, miles | `SUMX(VALUES(Año))` → umbral una vez por año; `CALCULATETABLE(SUMMARIZE(FactMedicion, Estacion, Fecha))` (sin CALCULATETABLE el contexto de fila del año no filtra y se contaría 16 veces); `FILTER([Mediciones] >= 18 && [Concentración media] > Umbral)` |
| `Estaciones-año que incumplen (diario)` | Pares estación × año con días sobre umbral > superaciones permitidas | Entero | `TieneSentido` exige `SuperacionesMax` no vacía → OMS = BLANK |
