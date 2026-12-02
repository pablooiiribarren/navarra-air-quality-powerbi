# Estado del proyecto — Power BI · Datos abiertos de Navarra

Última actualización: 2026-12-01 (segunda ronda tras la revisión independiente: modelo, informe de cuatro páginas, README y verificación; sección 20).

**Estado vigente:** secciones 15–20. Lo anterior se conserva como historial; donde choca, manda la sección más reciente. README en inglés en la raíz; capturas en `docs/img/` (vista por defecto: RD 102/2011, NO2). Las cifras del README y de los textos del informe las comprueba `script/verify.py`.

## 1. Dataset
**Calidad del aire: datos de las estaciones distribuidas por Navarra** — un dataset por año (2011–2026), un CSV por estación y año, datos validados, licencia **CC BY 4.0** (atribución + indicar cambios + no insinuar respaldo oficial).
- Ejemplo 2025: https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025
- Distribución correcta: "Datos estación X" (CSV sin sufijo, `.../download/x_AAAA.csv`). Las que llevan sufijo ("- CSV", "- JSON"…) son volcados del datastore → no usar.
- Carpetas, relativas a la raíz del repositorio: `script\`, `data\raw\`, `data\ref\`, `data\profile\`, `powerbi\`.
- **Descarga completa hecha el 2026-11-20:** 152 ficheros, 0 fallos, checksums del `manifest.csv` verificados. 2026 llega hasta el 30/09/2026. Copia comprimida en `data\raw.zip`.
- Las carpetas `2014\`–`2026\` de la raíz (copia parcial, comprobada el 30/11) **ya no existen** (comprobado el 01/12). Siguen ignoradas por Git.
- **Git:** quedan fuera `data\raw\` (salvo `manifest.csv`), `data\raw.zip`, el shapefile, `data\profile\`, las carpetas de años y los `.pbix`.
- **Estaciones (referencia):** dataset "Red de control de la calidad del aire" (Comunidad Foral de Navarra, CC BY 4.0), shapefile https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip → descomprimido en `data\ref\estaciones\` → `script/estaciones_shp_a_csv.py` → `data\ref\estaciones.csv` (`;`, UTF-8). El .dbf está en Windows-1252 (sin .cpg). 11 estaciones activas; campos: FEATURE, CESTACION, CEIONET, ESTACION, ANA* (analizadores), URL, X25830, Y25830 (ETRS89 / UTM 30N), TIPO, AREAS, ZONA (= entorno: AGRICOLA, RESIDENCIAL/COMERCIAL…, **no** la zona de calidad del aire), DIRECCION, FECHAINI, BEGINLIFE.

## 2. Inventario de estaciones (FactMedicion + DimEstacion)
> **Inventario completado el 01/12** con los 8 ficheros que faltaban (160 CSV, 8.607.945 filas). Red por año: 2011–2012 10 estaciones, 2013 10, 2014 9, 2015 10, 2016–2018 9, 2019–2022 10, 2023–2026 11. Ver la sección 16. Desde la serie única (sección 17) son 11 también en 2020 (PM10 de Plaza de la Cruz de enero a septiembre, de la AEMA) y 2016–2018 siguen en 9.

| Estación | Nombre oficial | Tipo / Área | Desde | Hasta | Filas | Fuente clasificación |
|---|---|---|---|---|---|---|
| alsasua | Altsasu (ES1749A) | Fondo / Suburbana | 01/01/2011 | 30/09/2026 | 884.249 | IDENA |
| arguedas | Arguedas (en el anuario del MAPA: "Ctcc-Arguedas") | Fondo / Rural | 01/01/2011 | 26/07/2013 | 145.206 | MAPA 2009 |
| felisa-munarriz | Pamplona - Milagrosa (ES2108A) | Tráfico / Urbana | 18/09/2020 | 30/09/2026 | 502.471 | IDENA |
| funes | Funes (ES1662A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 867.141 | IDENA |
| iturrama | Pamplona - Iturrama (ES1472A) | Fondo / Urbana | 01/01/2011 | 30/09/2026 | 1.197.957 | IDENA |
| leitza | Leitza (ES2068A) | Fondo / Suburbana | 01/12/2015 | 30/09/2026 | 637.674 | IDENA (inicio oficial 12/12/2015) |
| lesaka | — | **Sin clasificar** | 01/01/2011 | 16/10/2015 | 278.507 | No encontrada |
| olite | Olite (ES2082A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 666.794 | IDENA |
| plaza-de-la-cruz | Pamplona - Plaza de la Cruz | Tráfico / Urbana | 01/01/2011 | 31/12/2019 | 536.851 | MAPA 2009 |
| rotxapea | Pamplona - Rochapea (ES1747A) | Fondo / Urbana | 01/01/2011 | 30/09/2026 | 660.865 | IDENA |
| sanguesa | Sangüesa (ES1755A) | Industrial / Suburbana | 01/01/2011 | 30/09/2026 | 854.449 | IDENA |
| tudela | Tudela - Canraso (ES1661A) | Fondo / Rural | 01/01/2011 | 30/09/2026 | 849.807 | IDENA |
| tudela-ii | Tudela - Centro (ES2094A) | Fondo / Urbana | 01/01/2019 | 30/09/2026 | 393.057 | IDENA |
| upna | Pamplona - UPNA (ES2168A) | Fondo / Suburbana | 15/05/2023 | 30/09/2026 | 132.917 | IDENA (inicio oficial 16/05/2023 → confirma la resta de 1 h) |
- Filas por estación tras quitar el PM10R de 2011 (total 8.607.945 desde el 01/12; antes 8.159.006).
- Plaza de la Cruz: el portal no publica enero–septiembre de 2020 (la AEMA sí tiene datos de ese periodo); Felisa Munárriz empieza el 18/09/2020.
- **Felisa Munárriz = estación de Plaza de la Cruz trasladada** a una zona de más tráfico (Pamplona.es) → no son una serie continua; se mantienen separadas.
- **Funes, Tudela (Canraso) y Arguedas** figuran en el anuario del MAPA como "Ctcc-" (centrales térmicas de ciclo combinado), clasificadas como fondo rural. Tudela, Funes (Iberdrola/EDP) y Sangüesa (Acciona) son estaciones privadas integradas en la red.
- Navarra tiene 4 zonas de calidad del aire (Comarca de Pamplona, Zona Media, Montaña, Ribera), pero **no se ha encontrado la asignación oficial estación → zona** → la página 2 usa Tipo y Área.
- Efecto composición: la red pasa de 9–10 a 11 estaciones → analizar por estación o con un conjunto fijo.

### Contaminantes por estación (años con datos)
- **Columna vertebral:** NO2, NO, NOX, O3, PM10 (hasta 2024) / PM10R (desde 2025).
- **PM10R fuera de 2025–2026 (descubierto el 25/11):**
  - **2011** (eliminado en Power Query el 30/11; sigue en los CSV): columna `PM10R (µg/m³)` en 6 estaciones (Alsasua 8.667, Iturrama 8.664, Lesaka 8.682, Olite 7.814, Plaza de la Cruz 8.411, Rotxapea 8.680 filas = 50.918). Las 6 tienen **también PM10 con las mismas horas** (Rotxapea: 1 hora más en PM10R). Ratio de medias PM10R/PM10: Alsasua 1,20 · Iturrama 0,95 · Lesaka 1,20 · Olite 1,21 · Plaza de la Cruz 0,98 · Rotxapea 1,07 → mismo patrón de factor de corrección que en 2025 → **duplicado de la misma medición**.
  - **2024:** solo UPNA, columna `UPNA PM10R`, 515 filas (~21 días, final de año) → inicio de la serie nueva en UPNA, **no** es duplicado.
  - 2012–2023: sin PM10R.
- SO2 y CO: según la estación (Rotxapea: O3 y SO2 solo hasta 2017; Funes: SO2 hasta 2018).
- **PM2.5 fragmentado:** Iturrama 2011–2015, Sangüesa 2012–2015, Tudela II 2019–2026, Felisa Munárriz 2025–2026.
- Benceno/tolueno/xileno: Iturrama 2011–2020 → Felisa Munárriz 2021–2026. PM1: Sangüesa 2012–2015.
- **Unidades (verificadas con las cabeceras originales):** todas µg/m³ excepto CO (mg/m³).
- Pares estación × año con dato: NO2 152, O3 142.

## 3. Formatos de los CSV (perfilado con `script/profile_raw.py`)
- Separador `;`, decimal `,`, fecha **dd/MM/yyyy** en todos (la cabecera de 2014–2015 dice `yyyy/MM/dd` y es falsa). Horario en **UTC** («horario solar»; no es hora local, ver la sección 14), etiqueta de **fin de intervalo**. Codificación 1252.
- Familias: **A0** 2011–2013 (sin metadatos, unidades en la cabecera, hora `1:00`); **A** 2014–2015 (cabecera `FECHA(yyyy/MM/dd HH:mm)`, cambio de hora); **B** 2016–2019 (3 filas de metadatos de un solo campo, comillas, prefijo de estación, `(In)`, `OZONO`); **C** 2020–2024 (como B, con `O3`, sin `(In)`); **D** 2025–2026 (sin comillas, `PM10R`, `PM2:5` en 2026).
- Anomalías: cambio de hora (2.ª fila `03:00` vacía); Funes 2012 (duplicados con valores distintos, alguna triplicada, 9 días de enero; 3 filas sin fecha); Arguedas 2012 (6 filas de 2013 al final); filas con fecha vacía; 24 negativos mínimos (se mantienen); cobertura < 75 % en Alsasua 2017, Felisa Munárriz 2020, UPNA 2023 y PM10/PM10R de UPNA 2024; **PM10R publicado en paralelo con PM10 en 2011** (ver la sección 2).
- **Valor extremo aislado:** SO2 = 464 µg/m³ en Plaza de la Cruz, 05/02/2011 22:00–23:00 UTC (23:00–00:00 hora oficial) (única hora de toda la serie sobre un **valor límite** horario). Se mantiene (dato validado oficial); mencionarlo en el README.
- **Corrección (01/12):** hasta ahora se decía "única hora sobre un umbral horario" y era falso: hay 3 horas de O3 sobre el umbral de **información** del RD (180 µg/m³) en Tudela - Canraso, 11/07/2013 14:00–17:00 UTC (16:00–19:00 hora oficial) (182,4 / 183,7 / 184,7); ninguna sobre el de alerta (240). Verificado con consulta directa, medida y CSV original. Los umbrales de información y alerta son avisos y no se evalúan.
- **[SUSTITUIDO el 01/12: ver la sección 17]** **PM10 vs PM10R:** misma medida con factor distinto por estación (≈0,85–1,20, correlación ≈1,00) → **separados** (unirlos daría saltos de hasta ±20 % en 2025).

## 4. Pregunta de negocio
"¿Cumple el aire de Navarra los límites legales y las recomendaciones de la OMS? ¿Dónde y cuándo no, y está mejorando?"
- Tres referencias: **RD 102/2011** (ley vigente 2011–2026), **UE 2030** (Directiva 2024/2881), **OMS 2021**.
- Página 1 – Evolución (NO2, O3, PM10 hasta 2024 + PM10R desde 2025).
- Página 2 – Dónde: ranking de estaciones, por tipo y área.
- Página 3 – Cuándo: hora, laborable/fin de semana, temporada; 2020.
- PM2.5: solo por estación y periodo disponible.

### Hallazgos hasta ahora (sin el PM10R de 2011; recuentos anuales con el criterio de validez)
> **[SUSTITUIDO]** Cifras del 30/11, anteriores a la serie única, a los ficheros que faltaban y a la segunda ronda. Las vigentes están en `README.md` y en las secciones 17–20.

- **RD 102/2011 (ley vigente): 0 incumplimientos** en media anual de NO2, superaciones horarias (NO2, SO2) y superaciones diarias (PM10, PM10R, SO2). Máximo NO2 anual: 39,55 (Plaza de la Cruz 2011, límite 40). Máximo NO2 horario: 183,8 (límite 200). Máximo de días PM10 > 50 en un par estación × año: 13 (Iturrama 2011; permitidos 35).
- **UE 2030:** NO2 anual > 20 en **20 pares estación × año evaluables** (Felisa Munárriz 2021–2025; Iturrama 2011–2014 y 2016–2019; Plaza de la Cruz 2011–2013; Rotxapea 2011–2014). Fuera del recuento: Felisa Munárriz 2020 (cobertura 26 %) y 2026 (parcial), ambos también sobre 20. Incumplimientos diarios (13 pares):
  - NO2 (10): Plaza de la Cruz 2011 (82 días) y 2012 (54); Iturrama 2012 (32), 2011 (26), 2014 (24), 2017 (21), 2013 (19); Felisa Munárriz 2022 (27), 2023 (22); Rotxapea 2011 (26).
  - PM10 (1): Iturrama 2011 (29). PM2.5 (2): Iturrama 2011 (23), 2012 (20).
  - PM10R (0). Los 2 que aparecían antes (Olite e Iturrama 2011) eran el duplicado eliminado.
- **OMS 2021:** NO2 anual > 10 en 62 pares estación × año evaluables. Diario: días sobre la guía, sin evaluar incumplimiento (superaciones permitidas no definidas).

## 5. Modelo de datos (COMPLETO)
Relaciones: todas \*:1, filtro cruzado **único**, activas. Integridad validada con DAX (0 filas huérfanas en las 4 dimensiones).
| Tabla | Filas | Columnas | Notas |
|---|---|---|---|
| **FactMedicion** | 8.621.380 | Estacion, Fecha, Hora, Contaminante, ColumnaOriginal, Valor, HoraOficial, Origen, Comparable | Desde el 01/12 (secciones 15 y 17). Claves, ColumnaOriginal, HoraOficial y Comparable ocultas; **Valor oculto y "No resumir"**. `Hora` en UTC; `DimHora` se relaciona con `HoraOficial` |
| **FactMaximo8h** | 83.255 | Estacion, Fecha, Contaminante, Max8h, Medias, Valido, Horas, Horas8a20, AnioValidoRD, AnioValidoUE | Tabla calculada DAX (sección 15); columnas ocultas |
| **DimFecha** | 5.844 | Fecha, Año, Mes, NombreMes, MesCorto, AñoMes, MesAño, DiaSemana, NombreDia, TipoDia, Temporada, TemporadaOrden, AñoCompleto | Power Query, 01/01/2011–31/12/2026, cultura es-ES; **marcada como tabla de fechas**; ordenaciones NombreMes→Mes, MesAño→AñoMes, NombreDia→DiaSemana, Temporada→TemporadaOrden; ocultas Mes, AñoMes, DiaSemana, TemporadaOrden, MesCorto. **`AñoCompleto` es booleano: True 2011–2025, False 2026** |
| **DimHora** | 24 | Hora, HoraTexto, Franja, FranjaOrden | HoraTexto→Hora, Franja→FranjaOrden; ocultas Hora, FranjaOrden. "08:00" = de 08:00 a 09:00 **UTC** (09:00–10:00 hora oficial en invierno, 10:00–11:00 en verano) |
| **DimContaminante** | 12 | Contaminante, Nombre, Unidad, Grupo, Orden, ConUmbralSalud | Sin PM10R desde el 01/12. Contaminante y Nombre ordenados por Orden (oculta). ConUmbralSalud calculada desde Umbrales |
| **DimEstacion** | 14 | Estacion, Nombre, Municipio, Tipo, Area, CodigoEoI, Activa, Fuente | Activas leídas de `data\ref\estaciones.csv` (mapa código canónico → CEIONET); 3 históricas escritas con fuente; CodigoEoI vacío en las históricas (21 %, esperado) |
| **FactMuestreo** | 1.389 | Estacion, Fecha, Contaminante, Valor | Series diarias de PM2.5 de mediciones aleatorias (sección 20); columnas ocultas |
| **Umbrales** | 38 | Contaminante, Norma, TipoValor, Indicador, Valor, SuperacionesMax, AñoDesde, AñoHasta, Notas | Relacionada con DimContaminante (\*:1). Sin filas de PM10R desde el 01/12; CO octohorario con 0 superaciones |
| **HorasSobreLimite** | 4 | Estación, Contaminante, Fecha y hora (UTC), Hora oficial, Orden, Valor | Tabla calculada DAX sin relaciones (sección 18); `Orden` y `Valor` ocultas |
| **_Medidas** | 0 | Columna1 (oculta) | Tabla solo para medidas (Introducir datos). 56 medidas; ver las secciones 12, 18 y 20 |

### Umbrales — estructura (consultada el 25/11)
- Norma: `OMS 2021` (11 filas), `RD 102/2011` (16), `UE 2030` (16).
- TipoValor: `Guía` (OMS), `Valor límite`, `Valor objetivo`, `Umbral de alerta`, `Umbral de información`.
- Indicador: `Media anual`, `Media diaria`, `Media horaria`, `Máx. diario media móvil 8 h` (literal comprobado en el modelo el 30/11).
- Años: vacíos en todas las filas salvo PM2.5 del RD (2011–2014 valor objetivo, 2015–2019 y desde 2020 valor límite). **UE 2030 sin AñoDesde** → se aplica a cualquier año (comparación con límites futuros).
- SuperacionesMax verificadas: horario RD NO2 18, SO2 24; UE 2030 NO2 3, SO2 3. Diario RD PM10/PM10R 35, SO2 3; UE 2030 18 en todos. OMS vacías.

### Umbrales — fuentes y supuestos
- RD 102/2011: tabla oficial de valores legislados (aragonaire.aragon.es, "Tablas valores límite contaminantes"). PM2.5: objetivo 25 (2011–2014), límite 25 (2015–2019, fase I), 20 (desde 2020, fase II).
- UE 2030: tabla comparativa de la AEMA (EEA, Air quality status report 2025, "benchmark analysis against the standards in the revised directive").
- OMS 2021: tabla 3.26 de las guías (NCBI Bookshelf NBK574591) + CO 4 mg/m³ 24 h.
- **[SUSTITUIDO el 01/12: ver la sección 17]** **Supuesto:** PM10R con los mismos umbrales que PM10.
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
9. Último paso de `FactMedicion`: `Quitar PM10R duplicado 2011` (aplicado el 30/11).

## 7. Decisiones
- Periodo 2011–2026 (2026 parcial → comparaciones a igualdad de periodo; `AñoCompleto`).
- **Informe en español; README en inglés.**
- **[SUSTITUIDO el 01/12: ver la sección 17]** PM10R separado de PM10; (siguen vigentes:) negativos mínimos se mantienen; Felisa Munárriz y Plaza de la Cruz separadas.
- **[SUSTITUIDO el 01/12: ver la sección 17]** **PM10R de 2011 se elimina en Power Query (paso 25; decidido el 25/11, aplicado el 30/11):** es la misma medición que PM10 con el factor de corrección (mismas horas en las 6 estaciones). Mantenerlo duplicaba episodios en los recuentos (los 2 incumplimientos PM10R UE 2030 son de 2011) y dejaba un punto suelto en la serie PM10R. Se hace en Power Query y no en los visuales porque es una regla de validez de datos. **PM10R de UPNA 2024 se mantiene** (inicio de la serie nueva, no duplicado).
- Cultura `"es-ES"` explícita en todas las conversiones; tablas auxiliares con `#table`; `Muestra` solo llama a `fnLeerCSV`.
- **Toda la transformación en Power Query** (también DimFecha y DimHora); rango de DimFecha fijo para no releer los 152 ficheros.
- Validaciones con la vista de consultas DAX (`EVALUATE`), sin crear objetos.
- Las concentraciones solo se muestran mediante medidas (nunca suma implícita de `Valor`).
- Medidas en una tabla dedicada `_Medidas`, organizadas con carpetas para mostrar (`1. Base`, `2. Umbrales`, `3. Cumplimiento`). Medidas auxiliares ocultas.
- **Umbral aplicable:** una medida por indicador (anual, diario, horario). Prioridad de TipoValor: Valor límite > Valor objetivo > Guía; **umbral de alerta e información excluidos** (avisos, no cumplimiento). Norma elegida con segmentador de **selección única** sobre `Umbrales[Norma]` (filtra solo Umbrales, no los hechos). BLANK si hay ambigüedad (varias normas, varios contaminantes o periodo que mezcla límites distintos).
- **Cumplimiento por estación y año natural** (pares estación × año), nunca con la media de la red.
- **Recuentos de cumplimiento: 0 cuando la pregunta tiene sentido, BLANK cuando no** (sin umbral, sin superaciones permitidas, sin datos, varias normas o contaminantes). Patrón `TieneSentido` + `COALESCE(x, 0)`.
- **`TieneSentido` solo cuenta umbrales aplicables (30/11):** exige `TipoValor` en `Valor límite`, `Valor objetivo` o `Guía`, igual que las medidas `Umbral …`. Antes, los umbrales de información y alerta de O3 hacían que `Horas sobre umbral horario` devolviera 0 con el RD. Aplicado a las cuatro medidas de recuento.
- **Validez (decidido el 25/11):** media diaria válida con ≥ 18 h (regla oficial, ya aplicada). Media anual: pares estación × año con cobertura < 90 % → "datos insuficientes": se excluyen de los recuentos de cumplimiento pero se siguen mostrando en la evolución. **2026 siempre aparte** (Ene–Sep; su cobertura con el tope del 30/09 es alta, pero no es una media anual). **Implementado el 30/11** en `Estaciones-año sobre umbral anual` y `Estaciones-año con datos insuficientes`.
- **Supuestos de la implementación (30/11):** (a) 2026 no cuenta como "datos insuficientes": es parcial y va aparte; (b) un par sin ningún dato no se cuenta (no se distingue si la estación medía ese contaminante, p. ej. Olite 2012); (c) cobertura y media se evalúan sobre el año natural entero, ignorando filtros de mes, día y hora; (d) si no queda ningún par evaluable, el recuento anual es BLANK y no 0 (un 0 se leería como cumplimiento); (e) el criterio **no** se aplica al incumplimiento diario ni a las horas: una superación observada con datos parciales ya es real, y la lectura de un 0 en esos pares queda como limitación.
- **Cumplimiento diario en el informe (30/11):** no se muestran nunca "pares que cumplen (diario)" calculados como total menos incumplen. Si hace falta mostrar cumplimiento, solo con pares de cobertura ≥ 90 %.
- Se siguen las reglas oficiales de cada periodo (no endurecer la diaria a 90 %: daría menos superaciones de las reales y no sería comparable con los informes oficiales).
- DAX: los nombres de variable no admiten ñ ni tildes (`AnioIni`); las columnas con ñ van entre corchetes sin problema.
- **Formato PBIP** (`powerbi\calidad_aire_navarra.pbip`), versionado en Git. El `calidad_aire_navarra.pbix` de la raíz es del 25/11, no incluye los cambios posteriores y no se versiona.

## 8. Scripts (en `script\`)
- `download_data.py` — descarga desde la API CKAN, `data/raw/manifest.csv` con sha256.
- `profile_raw.py` — perfilado de solo lectura → `data/profile/`. Resultado (20/11): 152 ficheros; 0 sin mapear; 1 con conflictos (Funes 2012); 1 con filas fuera del año (Arguedas 2012); 24 negativos.
- `estaciones_shp_a_csv.py` — shapefile de estaciones → `data/ref/estaciones.csv` (prueba UTF-8, cp1252, latin-1; pyshp). Ejecutado el 24/11: cp1252, 11 registros.
- `download_eea.py`, `download_miteco.py` y `elegir_particulas.py` (01/12) — series de la AEMA, evaluaciones del Ministerio y elección de la versión de partículas (secciones 17 y 20).
- `verify.py` + `q_tsv.ps1` (01/12) — verifican por dos vías las cifras y avisos del informe; uso en la cabecera de cada uno. Solo lectura. Las cifras de los textos fijos se recalculan y se buscan en el informe: si cambian los datos, las comprobaciones fallan hasta actualizar los textos.

## 9. Power Query — consultas
> Recuentos de filas del 24/11 (152 ficheros). Hoy son 160 y hay consultas nuevas: ver las secciones 16, 17 y 20.

| Consulta | Carga | Contenido |
|---|---|---|
| `RutaRaw` | — | Parámetro texto: ruta absoluta de `data\raw\` en cada equipo (ver `README.md`) |
| `FechaUltimoDato` | — | Parámetro fecha 30/09/2026 |
| `Ficheros` | No | 152 filas (Name, Content, CodigoFichero, AnioFichero) |
| `AliasEstacion` | No | 16 filas |
| `CodigosContaminante` | No | 15 filas (Orden, Sufijo, Contaminante) |
| `fnLeerCSV` | — | Función (binario, año) → Fecha, Hora, Contaminante, ColumnaOriginal, Valor |
| `Muestra` | No | Banco de pruebas de `fnLeerCSV` |
| `FactMedicion` | Sí | Ficheros + AliasEstacion + fnLeerCSV (tipo de tabla declarado) → expandida → quitar PM10R 2011. Carga: 1 min 27 s (medida el 24/11, antes del último paso) |
| `DimFecha`, `DimHora`, `DimContaminante`, `DimEstacion`, `Umbrales` | Sí | Ver la sección 5 |

## 10. Validaciones hechas
- `fnLeerCSV`: funes_2012 (366 fechas, 24 horas, 7 contaminantes, 0 % errores); iturrama_2014; felisa-munarriz_2026 (máx. 30/09/2026).
- `FactMedicion`: 0 sin estación, 0 "??", 0 vacíos, **24 negativos (= Python)**, 14 estaciones, 13 contaminantes, filas = claves distintas, rangos por estación coherentes.
- Relaciones: 0 filas de hechos sin fecha, hora, contaminante o estación en su dimensión.
- Consultas DAX de validación: había 17 ficheros en `DAXQueries\`, anteriores a los cambios del 30/11; se borraron el 02/12 antes de publicar.
- Las cifras fechadas el 25/11 incluyen el PM10R de 2011; las vigentes de PM10R son las del 30/11 (al final de esta sección).
- **Medidas base (25/11), NO2 por estación × año:** coberturas bajas = años de alta/baja (Leitza 2015 8 %, Felisa Munárriz 2020 26 %, Arguedas 2013 56 %, UPNA 2023 62 %, Lesaka 2015 77 %) y Alsasua 2017 68 % (= perfilado); comprobadas a mano con las fechas del inventario. Añadido el 30/11: Alsasua 2013 79,0 % (faltaba en esta lista) → 7 pares de NO2 por debajo del 90 % sin contar 2026. Máximo = 1 (Tudela 2012: 8.769/8.784). 2026: `Horas posibles` = 6.552 (273 días × 24) → el tope del 30/09 funciona. Olite 2012 no aparece (sin filas → BLANK).
- **Umbrales (25/11), año 2021:** anual → OMS NO2 10, PM10/PM10R 15, PM2.5 5; RD NO2 40, PM10/PM10R 40, PM2.5 20, benceno 5; UE 2030 NO2 20, PM10/PM10R 20, PM2.5 10, SO2 20, benceno 3,4. PM2.5 RD por año: 2013 → 25 (objetivo), 2016 → 25, 2021 → 20. Diario → OMS CO 4, NO2 25, PM10/PM10R 45, PM2.5 15, SO2 40; RD PM10/PM10R 50, SO2 125; UE 2030 CO 4, NO2 50, PM10/PM10R 45, PM2.5 25, SO2 50. Horario → RD y UE 2030: NO2 200, SO2 350; O3 sin umbral horario (solo información, excluido a propósito).
- **Anual (25/11), NO2:** 152 pares con dato en las 3 normas; sobre umbral RD 0, UE 2030 22, OMS 70. Detalle UE 2030 con `% del umbral anual` > 1 → 22 filas (= recuento, validación cruzada). O3: 142 pares, recuento BLANK en las 3 normas (sin umbral anual).
- **Horario (25/11):** NO2/SO2 en 2021 → 0 horas (RD = UE, mismo umbral); OMS no aparece. Serie completa RD: 1 hora (SO2 464, Plaza de la Cruz 05/02/2011 22 h UTC) = consulta directa sobre FactMedicion (validación cruzada). Top NO2 horario: 183,8 / 179,8 (Plaza de la Cruz 09/09/2011), 178 / 171 (Felisa Munárriz 24–25/01/2024), 173 (Felisa Munárriz 30/09/2020).
- **Diario (25/11), serie completa, días-estación sobre umbral:** OMS CO 0, NO2 6.130, PM10 597, PM10R 139, PM2.5 919, SO2 12; RD PM10 361, PM10R 66, SO2 0; UE 2030 CO 0, NO2 518, PM10 597, PM10R 139, PM2.5 120, SO2 8. UE = OMS en PM10 y PM10R (mismo umbral 45). Pares que incumplen: RD 0 en todo (top PM10 RD: Iturrama 2011, 13 días); UE 2030 NO2 10, PM10 1, PM10R 2, PM2.5 2, SO2 0, CO 0; OMS BLANK. **Detalle UE 2030: 15 filas = recuento (validación cruzada)**, listado en la sección 4. (Las cifras de PM10R incluyen el duplicado de 2011 → cambiarán tras el paso 25.)

### 30/11 — revisión del modelo, paso 25 y correcciones (vía Power BI Modeling MCP y consultas de solo lectura)
**Revisión previa:** tablas, relaciones (5, \*:1, únicas, activas), 8.209.924 filas, las 15 medidas y las cifras anteriores coincidían con este documento, salvo las diferencias ya corregidas aquí.

**1. `TieneSentido` (con los datos sin cambiar).** Comparación antes/después por norma × contaminante y por año: anual, días e incumplimientos, 0 celdas distintas; horas, 17 celdas distintas, todas RD / O3 (total y 2011–2026), de 0 a BLANK. Esperado = obtenido.

**2. Ordenación.** `MesAño` → `AñoMes` (correspondencia 1 a 1, 192 valores); quitada la ordenación errónea `AñoMes` → `Mes`. Comprobado en las propiedades del modelo.

**3. Paso 25 + refresco completo del modelo.** Valores esperados escritos antes; todos coinciden:

| Comprobación | Antes | Esperado = obtenido |
|---|---|---|
| Filas `FactMedicion` (= `Mediciones` = claves distintas) | 8.209.924 | 8.159.006 |
| Años con PM10R | 2011, 2024–2026 | 2024 (UPNA, 515), 2025 (93.693), 2026 (70.208) |
| Negativos | 24 | 24 |
| PM10R UE 2030: pares que incumplen (diario) | 2 | 0 |
| PM10R UE 2030 y OMS: días sobre umbral diario | 139 | 49 |
| PM10R RD: días sobre umbral diario | 66 | 20 |
| PM10R: pares sobre umbral anual (UE / OMS) | 7 / 14 | 1 / 8 |
| Pares que incumplen UE 2030, todos los contaminantes | 15 | 13 |
| `Horas sobre umbral horario`, RD / O3 | 0 | BLANK |

- Segunda vía (consulta sobre `FactMedicion` sin medidas), PM10R: 49 días > 45, 20 días > 50, 0 pares que incumplen en UE y RD; 23 pares con dato; media anual > 20: 1, > 15: 8, > 40: 0. Coincide.
- Integridad: 0 huérfanos en las 4 dimensiones; 14 estaciones; 13 contaminantes; fecha máxima 30/09/2026. Dimensiones sin cambios de filas.
- Solo cambian las cifras de PM10R; el resto de norma × contaminante × año es idéntico.

**Recuentos del 30/11 antes del criterio de validez (serie completa; vacío = BLANK; la columna anual queda sustituida por la tabla siguiente):**
| Norma | Contaminante | Sobre umbral anual | Días sobre umbral diario | Incumplen (diario) | Horas sobre umbral horario |
|---|---|---|---|---|---|
| OMS 2021 | CO | | 0 | | |
| OMS 2021 | NO2 | 70 | 6.130 | | |
| OMS 2021 | PM10 | 73 | 597 | | |
| OMS 2021 | PM10R | 8 | 49 | | |
| OMS 2021 | PM2.5 | 19 | 919 | | |
| OMS 2021 | SO2 | | 12 | | |
| RD 102/2011 | BENCENO | 0 | | | |
| RD 102/2011 | NO2 | 0 | | | 0 |
| RD 102/2011 | PM10 | 0 | 361 | 0 | |
| RD 102/2011 | PM10R | 0 | 20 | 0 | |
| RD 102/2011 | PM2.5 | 0 | | | |
| RD 102/2011 | SO2 | | 0 | 0 | 1 |
| UE 2030 | BENCENO | 0 | | | |
| UE 2030 | CO | | 0 | 0 | |
| UE 2030 | NO2 | 22 | 518 | 10 | 0 |
| UE 2030 | PM10 | 14 | 597 | 1 | |
| UE 2030 | PM10R | 1 | 49 | 0 | |
| UE 2030 | PM2.5 | 8 | 120 | 2 | |
| UE 2030 | SO2 | 0 | 8 | 0 | 1 |

### 30/11 — criterio de validez anual
Cifras esperadas calculadas **antes** de cambiar el modelo, con una consulta directa sobre `FactMedicion` (horas / (días del año × 24); años ≤ 2025). Obtenido por las medidas = esperado en todas las celdas.

| Contaminante | Pares año completo | Insuficientes | Evaluables | Sobre anual RD (antes → después) | UE 2030 | OMS 2021 |
|---|---|---|---|---|---|---|
| NO2 | 141 | 7 | 134 | 0 → 0 | 22 → 20 | 70 → 62 |
| PM10R | 12 | 1 | 11 | 0 → 0 | 1 → 0 | 8 → 3 |
| PM10 | 129 | 14 | 115 | 0 → 0 | 14 → 12 | 73 → 64 |
| PM2.5 | 17 | 6 | 11 | 0 → 0 | 8 → 4 | 19 → 11 |
| SO2 | 102 | 8 | 94 | — | 0 → 0 | — |
| Benceno | 15 | 4 | 11 | 0 → 0 | 0 → 0 | — |

- Insuficientes en el resto: CO 12, NO 7, NOX 7, O3 8, PM1 3, tolueno 4, xileno 4.
- Par a par (NO2 y PM10R, 3 normas, 1.344 combinaciones): 0 diferencias entre medidas y consulta directa.
- Contextos límite: solo 2026 o `AñoCompleto` = FALSE → BLANK; Felisa Munárriz 2020 → anual BLANK, insuficientes 1; filtro de mes u hora → mismo resultado que sin filtro (20 / 7).
- Días, incumplimientos y horas: 0 celdas distintas respecto a antes del cambio.
- Descripciones: 23 casos de BLANK descritos, comprobados con DAX; las cifras no cambian.
- Guardado (Ctrl+S) comparado con el commit anterior y con el modelo abierto: 1 medida nueva, 1 expresión modificada, 16 descripciones; sin propiedades ni otros ficheros del modelo cambiados; disco = modelo en las 16 medidas.

## 11. Siguiente — retomar aquí
1. ✅ Medidas base. 2. ✅ Umbrales y superaciones permitidas. 3. ✅ Indicadores anual, horario y diario. ✅ Pasos 25 y 26. ✅ Criterio de validez anual y descripciones (30/11).

**Pendiente (a 01/12, tras la segunda ronda):**
- Probar a mano los clics en segmentadores y visuales.
- Opcional: `Estaciones-año que incumplen (horario)` (hoy sería 0 en todo); mapa de estaciones.

## 13. Informe (PBIR) — 30/11
> **[SUSTITUIDO]** Informe de tres páginas. El vigente tiene cuatro: secciones 19 y 20. Las trampas de PBIR y las herramientas siguen valiendo.

Brief: `docs/brief_informe.md`. Tres páginas de 1600 px: `1. Evolución` (10 objetos, 5 con datos), `2. Dónde` (12, 7 con datos), `3. Cuándo` (12, 6 con datos). Sin medidas nuevas; el modelo no se tocó en este bloque.

### Decisiones
- Norma: segmentador de selección única sobre `Umbrales[Norma]`, sincronizado; por defecto `RD 102/2011`.
- Contaminante: selección única (NO2, O3, PM10, PM10R). PM2.5 solo en la matriz estación × año de la página 2 (y en la lista de incumplimientos, por estación y año).
- Página 2: todo porcentaje o recuento frente a umbral por estación usa el filtro `Cobertura % ≥ 90 %`; el resto se lista sin porcentaje. Los incumplimientos diarios se muestran solo como lista de casos observados (filtro ≥ 1), sin ceros.
- 2026: solo en la comparación enero–septiembre con 2025 (página 1). Páginas 2 y 3 filtradas por `AñoCompleto`.
- Página 3: perfiles por estación (una a la vez, sin efecto composición); 2020 con un conjunto fijo de 9 estaciones (8 con O3; ninguna con PM10R).
- "Laborable" = lunes a viernes; no se descuentan festivos.

### Trampas de PBIR encontradas (el validador no las detecta; se vieron en las capturas)
- En `tableEx`, si solo las columnas llevan `active`, Desktop descarta las medidas sin avisar → ninguna proyección con `active`.
- Un filtro `Cobertura % < 0,9` deja pasar las estaciones sin datos (BLANK < 0,9) → añadir `> 0`.
- Los gráficos de líneas suavizan por defecto y el eje Año categórico recorta los múltiplos pequeños con barra de desplazamiento → interpolación lineal y eje escalar.

### Herramientas
- `@microsoft/powerbi-report-authoring-cli` 0.5.0, instalada solo en el directorio temporal de la sesión (no estaba en el equipo). JSON construido a partir de los esquemas publicados en `microsoft/json-schemas`; los párrafos de los cuadros de texto y el filtro persistido de los segmentadores no están descritos en el esquema y se comprobaron en las capturas.
- Los ficheros de referencia de la skill no se leyeron (fuera del directorio de trabajo).
- Se añadió `$schema` a `.pbip` y `definition.pbir` (el validador lo exige). Aviso restante: el esquema `report/3.4.0` no está publicado.

### Validaciones
- Cada página: validador (0 errores), recarga, captura y revisión. Las tres, además, con UE 2030 seleccionada.
- Cifras: para los 18 visuales con datos, consulta con medidas generada desde el PBIR (todas las combinaciones de sus segmentadores) frente a un cálculo en Python sobre consultas directas a `FactMedicion`: **23.743 cifras, 0 diferencias**. Con un error inyectado a propósito (cobertura 0,75), detecta 9 diferencias.
- `DimFecha` frente a un calendario propio: 5.844 días, 0 diferencias.
- Cifras escritas en textos: única hora sobre umbral horario (SO2 464, 05/02/2011 22 h), umbrales 200 y 350, superaciones permitidas 24 y 3, cobertura SO2 de Plaza de la Cruz 2011 94 % (8.236 / 8.760), última fecha 30/09/2026.
- No verificado: interacción manual (clic en segmentadores y filtrado cruzado) y el dibujo de las combinaciones distintas de las capturadas.

### 01/12 — correcciones tras la revisión del informe
- **Exclusiones visibles:** aviso de que no se evalúan el valor objetivo de O3 (ni la guía octohoraria de la OMS) ni la máxima octohoraria de CO en el pie de las tres páginas, en los textos y subtítulos que concluyen sobre cumplimiento y en el README.
- **Cobertura < 90 %:** serie de rombos grises en las líneas (página 1) y fondo gris en la matriz PM2.5 (6 celdas por fila de medida: Iturrama 2015; Sangüesa 2012, 2013, 2015; Tudela - Centro 2019, 2021).
- **Tablas vacías:** tarjeta con medida de texto colocada detrás de la tabla (transparente). `showBlankAs` debe ser un espacio: con cadena vacía Desktop escribe "(En blanco)" sobre la tabla.
- **Interacciones:** las selecciones en visuales no filtran las tablas ni sus avisos (así el texto no afirma "ninguno" sobre una selección parcial).
- **2019–2021:** 2020 naranja grueso; 2019 gris oscuro; 2021 gris claro discontinuo.
- **Alturas de página:** 1246, 1312 y 1196 px. Objetos por página: 11, 15 y 13.
- **Validaciones:** validador con 0 errores (aviso conocido del esquema 3.4.0); capturas con RD/NO2, OMS/PM10 y UE 2030/PM10R; `script/verify.py`: 23 visuales, **24.256 comparaciones, 0 diferencias**, 9 de 9 textos; DimFecha 5.844 días, 0 diferencias. Con tres errores introducidos a propósito, detecta 45 y 75 diferencias y 1 texto erróneo.
- **No verificado:** clics en segmentadores y visuales; aspecto de combinaciones no capturadas. Los gráficos de barras y el mensual quedan en blanco sin texto cuando no hay datos.

## 14. Indicadores de 8 horas — norma y prototipo (01/12; **implementados después, sección 15**)

### Fuente
RD 102/2011, texto consolidado del BOE, **BOE-A-2011-1645**, "Última modificación: 25 de enero de 2023". PDF: https://www.boe.es/buscar/pdf/2011/BOE-A-2011-1645-consolidado.pdf, descargado el 01/12 (sha256 `c7bfd16ba9972856b1f180a68e12a9a4ec4880232e5e13b92198a91dfd6d9017`; no se versiona). No consta derogación en el texto. El anexo I fue modificado por el art. 1.6 del RD 34/2023; los pasajes citados aquí figuran también en el PDF original de 2011.

### Citas
- **Anexo I, apartado G (CO).** "Valor límite. Máxima diaria de las medias móviles octohorarias. 10 mg/m3. En vigor desde el 1 de enero de 2005." No fija ninguna superación permitida (los apartados A, B y C sí las fijan). **Art. 2.37**, valor límite: nivel "que debe alcanzarse en un período determinado y no superarse una vez alcanzado". → **Superaciones permitidas de CO = 0** (el texto no escribe "0": es la consecuencia de ambos pasajes).
- **Anexo I, apartado G, y apartado H.I, nota (1) (asignación).** Cada media octohoraria "se atribuirá al día en que termine el período, es decir, el primer período de cálculo para cualquier día dado será el período que comience a las 17:00 de la víspera y termine a la 1:00 de ese día; el último período […] entre las 16:00 y las 24:00 de ese día."
- **Anexo I, apartado H (hora).** "La hora será la Hora de Europa Central (HEC)."
- **Anexo I, apartado H.I, fila 1 (valor objetivo, salud).** "120 µg/m3 que no deberá superarse más de 25 días por cada año civil de promedio en un período de 3 años (2)." Fecha de cumplimiento: 1 de enero de 2010.
- **Anexo I, apartado H.I, nota (2).** "Si las medias de tres o cinco años no pueden determinarse a partir de una serie completa y consecutiva de datos anuales, los datos anuales mínimos necesarios para verificar el cumplimiento de los valores objetivo serán los siguientes: Para el valor objetivo relativo a la protección de la salud humana: datos válidos correspondientes a un año."
- **Anexo I, apartado J (criterios de agregación).**
  - "Valores octohorarios. Al menos 75 % de los valores, es decir, 6 horas."
  - "Máxima diaria de las medias móviles octohorarias. Al menos 75 % […], es decir, 18 medias octohorarias móviles […]."
  - "Número de superaciones y valores máximos mensuales (1). Al menos 90 % de las máximas diarias de las medias móviles octohorarias, es decir, 27 valores diarios disponibles al mes. Al menos 90 % de los valores horarios entre las 8:00 y las 20:00 HEC."
  - "Número de superaciones y valores máximos anuales (1). Al menos cinco de los seis meses del período estival, entendido de abril a septiembre."
  - "(1) Sólo para el ozono."
- **Art. 2.38**, valor objetivo: nivel "que deberá alcanzarse, en la medida de lo posible, en un momento determinado" → redactar "supera el valor objetivo", no "incumple un límite".

### Decisiones del 01/12
Trienios según la nota (2): sin serie completa y consecutiva basta un año válido; promediar los válidos y mostrar cuántos entran. CO: 0 superaciones. OMS: solo días, sin evaluar incumplimiento.

### Interpretaciones aprobadas el 01/12
1. Año válido de O3 (RD) = al menos 5 de los 6 meses de abril a septiembre que cumplan **los dos** criterios mensuales.
2. 27 máximos diarios válidos por mes también en los meses de 31 días (literal del apartado J).
3. En un año válido se cuentan los días de todo el año; la media del trienio se compara con las superaciones permitidas sin redondear.
4. Trienios desde el que termina en 2013 (límite de nuestros datos, no de la norma). Para las estaciones que empiezan más tarde se aplica la nota (2): basta un año válido, y se muestra cuántos entran.
5. O3 en Hora de Europa Central; CO con la hora del fichero. Antes de aplicarlo, comprobar el cambio de hora y leer la Directiva (UE) 2024/2881.

### Base horaria de los CSV (comprobada el 01/12) — **son UTC, no hora local**
- **Fuente oficial:** Gobierno de Navarra, «Cómo interpretar los datos sobre calidad del aire», apartado «Horario solar», https://www.navarra.es/es/calidaddelaire/estaciones/ayuda-de-interpretacion (consultado el 01/12; sha256 del HTML descargado `984e6fd210a242b473c044131ad2b1edee27dd302716d7c54b406170db3666f7`): «Los datos de las estaciones de control de calidad del aire se muestran en horario solar: Una hora menos que la hora oficial en horario de invierno […]. Dos horas menos que la hora oficial en horario de verano […].» → **hora del fichero = UTC; HEC = hora del fichero + 1, todo el año.**
- La frase se refiere a los datos de las estaciones; los metadatos de los conjuntos anuales y los CSV no declaran la base horaria. Que valga para ellos se apoya además en el análisis siguiente.
- **Contraste con los datos:** perfil laborable de NO2 (estaciones urbanas), por año 2011–2026: el pico matinal cae en la hora de inicio 07 en invierno y 06 en verano en **los 16 años** (= 08:00–09:00 de hora oficial en ambas temporadas si es UTC). En hora oficial no habría desfase entre temporadas. En las tres semanas a cada lado del cambio, el perfil se desplaza −1 h en marzo en 13 de 16 años y +1 h en octubre en 13 de 15. El contraste demuestra que la base es fija; el valor del desfase (UTC) se apoya en la fuente oficial.
- **Domingo de octubre** (139 ficheros-día, 2011–2025): 24 filas y 24 etiquetas distintas en todos; **ninguna hora repetida, 0 claves en conflicto, 0 duplicadas**. `FactMedicion` conserva las 24 horas (875–879 filas por hora entre las 00 y las 05).
- **Domingo de marzo** (151 ficheros-día): 123 traen la etiqueta `3:00` dos veces y ninguna `2:00` (120 con la 1.ª fila con datos y la 2.ª vacía; 3 con las dos vacías); 28, de 2011–2013, traen 24 etiquetas (26 con datos en `2:00` y `3:00` vacía; Funes 2012 con datos en ambas; 1 con ambas vacías). 0 claves en conflicto: la fila vacía se elimina como vacío. Falta una hora por estación en cada cambio de marzo y en 2014–2026 esa hora aparece como 02:00 donde por posición sería 01:00. No se corrige.
- **`FactMedicion` en los dos días:** 42.963 claves esperadas desde los CSV = 42.963 en el modelo (0 faltan, 0 sobran).
- **Corrección:** lo registrado antes («los CSV parecen ir en hora local») era erróneo, y la conversión del prototipo (restar 1 h en verano) también.
- **Consecuencias fuera de los indicadores de 8 h:** las horas del modelo (`DimHora`, perfiles de la página 3, la hora del SO2 de 464) y los días de las medias diarias son UTC.

### Impacto de la base UTC fuera de los indicadores de 8 h (evaluado el 01/12, **sin cambiar nada**)
Cálculo en Python desde los CSV en tres bases: UTC (modelo actual), HEC (UTC+1 todo el año) y hora oficial. La variante UTC reproduce las cifras documentadas del modelo (días sobre umbral y 13 pares que incumplen).
- **Veredictos que no cambian en ninguna base:** pares estación × año sobre los días permitidos (13: NO2 10, PM10 1, PM2.5 2, UE 2030) y sobre el umbral anual.
- **Días-estación sobre el umbral diario (UTC → HEC → oficial):** NO2 UE 518 → 515 → 514; NO2 OMS 6.130 → 6.107 → 6.110; PM10 RD 361 → 367 → 374; PM10 UE y OMS 597 → 604 → 609; PM10R RD 20 → 24 → 23; PM10R UE y OMS 49 → 47 → 47; PM2.5 UE 120 → 124 → 124; PM2.5 OMS 919 → 929 → 933; SO2 UE 8 → 7 → 7; SO2 OMS 12 → 13 → 14; SO2 RD y CO sin cambios (0). El neto oculta movimientos: entre UTC y hora oficial cambian de estado, p. ej., 72 días de PM10 UE.
- **Laborable / fin de semana (NO2 por estación):** diferencia máxima con UTC, 0,14 (HEC) y 0,23 µg/m³ (oficial).
- **Perfil horario (Iturrama, NO2 laborable):** el pico pasa de la hora 07 (UTC) a la 08 en HEC y en hora oficial. En UTC, «07:00» son las 08:00 en invierno y las 09:00 en verano.
- **Valor objetivo de O3** (HEC frente a hora del fichero): cambian 3 veredictos (Alsasua UE 2015, Tudela RD 2016, Tudela UE 2020).

**Base horaria de los informes oficiales para las medias diarias: no confirmada.** No se ha encontrado ninguna fuente que lo declare.
- RD 102/2011: solo el apartado H (ozono) fija la HEC. Directiva 2024/2881: hora central europea solo en la definición de la AOT40.
- Decisión 2011/850/UE, anexo I.A.1 (https://publications.europa.eu/resource/celex/32011D0850): las referencias temporales se envían en ISO 8601 indicando la diferencia con UTC, y la marca es el final del período. No fija dónde empieza el día.
- MITECO, documento del visor de calidad del aire, p. 11: «La hora de referencia de los datos es UTC» (visor, datos horarios).
- Según resúmenes de búsqueda **no verificados** (los PDF de Eionet no cargaron): la AEMA publica los horarios en UTC+1, los diarios en la zona declarada por cada país, y la guía IPR recomienda hora local de invierno.
- No se localizó el informe anual oficial de Navarra con su método.

**Propuesta (pendiente de decisión):** hora oficial solo en el perfil horario de la página 3 (es la pregunta de comportamiento y donde la etiqueta engaña); medias diarias y tipo de día como vienen publicados, rotulados como UTC, hasta confirmar la base oficial con el Gobierno de Navarra; O3 en HEC porque la norma lo exige.

### Redondeo antes de comparar (hallazgo del 01/12, pendiente de decisión)
Decisión 2011/850/UE, anexo I.A.2: «El redondeo debe ser el último paso de cualquier cálculo, es decir, justo antes de comparar el resultado con el objetivo medioambiental y solo debe hacerse una vez», con los mismos dígitos que la red y redondeo comercial. Corrige la interpretación 3 («el texto no dice cómo redondear»): el RD no lo dice, esta decisión sí. Los CSV traen O3 con un decimal en 2011–2013 y enteros desde 2014.
- O3, trienios que superan (A sin redondear, aprobado / B redondeando la media / C redondeando además cada máximo diario): RD 10 / 10 / 9 (C quita Tudela 2016); UE 22 / 21 / 20 (B quita Tudela 2020; C también Alsasua 2015).
- Medias anuales ya publicadas: 11 pares dejarían de superar si se redondeara a entero (UE 2030: Iturrama 2013 PM10 20,34 y PM2.5 10,40; 9 de la OMS). RD: ninguno. No se ha cambiado nada.

### Refresco de la tabla de 8 h: atasco del 01/12
El primer refresco quedó 20 minutos sin consumir CPU: Desktop mostraba «Could not find a PackageSession for the given sessionID» y la cancelación por XMLA no surtió efecto. **No es una medida de rendimiento.** Causa probable, no confirmada: el `powerbi-desktop reload` hecho tras el prototipo invalidó la sesión de Power Query. Los cambios se copiaron a los TMDL desde la exportación del modelo abierto (`FactMaximo8h`, 3 relaciones, CO con 0 superaciones en `Umbrales`); **sin refrescar ni validar**.

### Directiva (UE) 2024/2881 — reglas de O3 y CO (norma «UE 2030»)
Fuente: DO L de 20/11/2024, versión en español, ELI http://data.europa.eu/eli/dir/2024/2881/oj, PDF de la Oficina de Publicaciones (sha256 `1570987f0588fdf46ccb4ecb6ba16f739b9b8a062bf40613815f3886b06b74c1`, 70 páginas).
- **Art. 4.31 y 4.32:** valor límite «[…] no superarse una vez alcanzado»; valor objetivo «[…] debe alcanzarse, en la medida de lo posible, en un período determinado».
- **Anexo I, sección 1, cuadro 1 (límites a 1/1/2030):** CO, máxima diaria de las medias octohorarias, 10 mg/m³, sin superaciones permitidas → **0**; CO 1 día, 4 mg/m³, no más de 18 veces por año civil (ya en `Umbrales`). El cuadro 2 (a 11/12/2026) mantiene el octohorario de 10 mg/m³.
- **Anexo I, sección 1, nota (1), y sección 2.B, nota (1):** asignación de cada media octohoraria al día en que concluye (igual que el RD).
- **Anexo I, sección 2.B:** O3, 120 µg/m³, «no podrá superarse más de 18 días por año civil, promediados en un período de tres años»; nota (3): 25 días hasta el 1/1/2030. Nota (2): sin serie completa y consecutiva, para salud bastan «datos válidos para un año».
- **Anexo I, sección 2.C:** objetivo a largo plazo (2050), 100 µg/m³, no más de 3 días. No se evalúa.
- **Anexo V, B:** cobertura mínima de las mediciones fijas, 85 % (SO2, NO2, NOx, CO, O3, PM). Nota (1): en O3, en el año civil **y** en abril–septiembre **y** en octubre–marzo. No hay criterio mensual ni de 5 meses.
- **Anexo V, C:** medias octohorarias, 6 horas; máxima diaria, 18 medias.
- **Anexo V, D:** se evalúa aunque falte cobertura «siempre que los datos disponibles permitan una evaluación concluyente»; en valores objetivo y límites a corto plazo, una fracción de año sin datos suficientes «todavía podrá constituir un incumplimiento».
- **Base horaria:** solo la AOT40 menciona la hora central europea; para el indicador de salud no se fija. Se usa la misma que en el RD.
- **Art. 30 y 31:** transposición a más tardar el 11/12/2026; la Directiva 2008/50/CE queda derogada desde el 12/12/2026.

### Prototipo en Power Query — Iturrama (250.685 horas de O3 y CO)
La variante «HEC» de esta tabla usaba la conversión errónea (ver arriba); los tiempos siguen siendo válidos.
Tablas temporales creadas en el modelo abierto, refrescadas tres veces cada una (refresco de esa tabla) y borradas; **nada guardado**. Código: `docs/prototipo_8h.m`.

| Variante | Tiempo (3 intentos) | Resultado frente a Python desde los CSV |
|---|---|---|
| Solo lectura de la estación | 20,3 · 17,8 · 17,9 s | horas y suma = `FactMedicion` |
| Expansión (cada hora en 8 medias) | 21,7 · 21,6 · 21,2 s | 10.670 días-contaminante, 0 diferencias |
| Serie en memoria (`List.Buffer`) | 24,2 · 23,0 · 23,4 s | 10.670, 0 diferencias |
| Expansión + conversión a HEC | 22,5 · 23,0 · 22,5 s | 10.669, 0 diferencias |

- Máximos redondeados a 6 decimales antes de comparar (hay días exactamente en 120).
- Iturrama, días válidos: O3 5.438 (hora del fichero) / 5.436 (HEC); > 120: 42 / 41; > 100: 325 / 328. CO 4.778 / 4.777; > 10 mg/m³: 0.
- Efecto de la base horaria en O3: máximo distinto en 712 de 5.435 días comunes; cambian de lado 1 día respecto a 120 y 6 respecto a 100.
- **Estimación no medida** para las 14 estaciones: 25–35 s de cálculo si escala linealmente, más volver a leer los 152 CSV (del orden de 1,5–2 min). Memoria no medida.
- Tras borrar las tablas: modelo exportado = disco; Desktop recargado, 8.159.006 filas, árbol sin cambios del modelo.
- **Corrección (01/12):** la comprobación de las horas de O3 > 180 sobre CSV registrada antes solo había leído los ficheros de 2011–2015 (error al localizar la cabecera). Repetida sobre los 152 ficheros (142 con O3, 1.161.540 valores): las mismas 3 horas.

## 15. Indicadores de 8 h implementados, redondeo y hora (01/12, segunda ronda)

### Decisiones
- **Redondeo en todas las comparaciones** (anual, diaria, horaria, máxima octohoraria y media del trienio).
- CO en Hora de Europa Central, como O3.
- Perfil horario en hora oficial; medias diarias y tipo de día en UTC, rotulados (rótulos pendientes: informe).

### Base horaria: confirmada (UTC)
- Gobierno de Navarra (URL en la sección 14), literal: «Horario solar — Los datos de las estaciones de control de calidad del aire se muestran en horario solar: / Una hora menos que la hora oficial en horario de invierno (desde el último domingo de octubre hasta el último de marzo). / Dos horas menos que la hora oficial en horario de verano (desde el último domingo de marzo hasta el último de octubre).»
- AEMA, servicio de descarga (https://eeadmz1-downloads-webapp.azurewebsites.net/), literal: «For hourly and variable (var) data, all start and end dates in the Parquet files are converted to the UTC+1 timezone. On the other hand, daily values are in the timezone reported by the countries (not convertet to UTC+1).»
- Contraste: 24 series verificadas (E1a) de O3 y NO2 de Navarra frente a los CSV: inicio AEMA = inicio CSV (etiqueta − 1 h) **+ 1 h** en todas, 98,9–100 % de horas iguales, mismo desfase en cada año con datos suficientes, 2013–2025. Luego la hora del modelo es UTC.

### Redondeo — Decisión 2011/850/UE, anexo I.A.2 (literal)
«Los datos deben facilitarse con el mismo número de dígitos que en la red de seguimiento. El redondeo debe ser el último paso de cualquier cálculo, es decir, justo antes de comparar el resultado con el objetivo medioambiental y solo debe hacerse una vez. Por defecto, el sistema realizará el redondeo de los datos facilitados, cuando proceda, con arreglo a las normas comerciales de redondeo.»
- **Precisión aplicada (interpretación: el texto no la cifra):** los decimales del valor legislado. Entero para todos los umbrales de concentración y para la media trienal frente a 25 o 18 días; 1 decimal solo para el benceno UE 2030 (3,4). Redondeo comercial; antes se eliminan residuos de coma flotante (`ROUND(ROUND(x, 9), d)`). La máxima octohoraria se redondea al compararla con 120/100/10 y la media del trienio al compararla con los días permitidos (cada magnitud una vez).
- No se redondea: coberturas, validez de años, `% del umbral anual` (solo se muestra).

| Norma | Contaminante | Recuento (serie completa) | Antes | Después |
|---|---|---|---|---|
| RD | PM10 | Días sobre umbral diario | 361 | 346 |
| RD | PM10R | Días | 20 | 18 |
| UE 2030 | NO2 | Días | 518 | 492 |
| UE 2030 | NO2 | Pares que incumplen (diario) | 10 | 9 |
| UE 2030 | PM10 | Días | 597 | 573 |
| UE 2030 | PM10 | Pares sobre umbral anual | 12 | 11 |
| UE 2030 | PM10R | Días | 49 | 44 |
| UE 2030 | PM2.5 | Días | 120 | 114 |
| UE 2030 | PM2.5 | Pares sobre umbral anual | 4 | 3 |
| UE 2030 | SO2 | Días | 8 | 7 |
| OMS | NO2 | Pares sobre umbral anual | 62 | 60 |
| OMS | NO2 | Días | 6.130 | 5.900 |
| OMS | PM10 | Pares sobre umbral anual | 64 | 57 |
| OMS | PM10 | Días | 597 | 573 |
| OMS | PM10R | Días | 49 | 44 |
| OMS | PM2.5 | Días | 919 | 809 |
| OMS | SO2 | Días | 12 | 11 |

Las horas sobre umbral horario no cambian. En O3, frente a no redondear: RD 10 → 9 trienios (sale Tudela 2016); UE 22 → 20 (salen Alsasua 2015 y Tudela 2020).

### Modelo
- `FactMaximo8h` (**tabla calculada DAX**, 78.214 filas, columnas ocultas) desde `FactMedicion`; 3 relaciones. Excepción a «toda la transformación en Power Query», decidida con mediciones.
- Comparativa (mismo resultado, 0 diferencias en ambas): Power Query releyendo los CSV 191,7 y 190,2 s, procesos de Power Query +1,6 GB sobre la base; DAX 9,0 y 8,7 s como consulta y 8,1 s como cálculo de la tabla, motor +0,3 GB. El atasco anterior no era de rendimiento.
- `FactMedicion[HoraOficial]` (Power Query, oculta) y `DimHora` relacionada ahora con ella. `Hora` sigue en UTC. Refresco de `FactMedicion`: 151 s.
- `Umbrales`: CO octohorario RD y UE con `SuperacionesMax` = 0.
- Medidas nuevas (9): `Umbral 8 h`, `Superaciones permitidas 8 h`, `Máximo diario 8 h`, `Días sobre umbral 8 h`, `Años válidos en el trienio (O3)`, `Superaciones O3, media trienal`, `Estaciones-trienio que superan el valor objetivo (O3)`, `Estaciones-trienio sin año válido (O3)`, `Estaciones-año sobre límite 8 h (CO)`. Modificadas (redondeo): las de anual, días y horas.
- Operativa: tras cambiar `Umbrales`, `DimContaminante` queda sin datos hasta refrescarla; no usar `powerbi-desktop reload` antes de refrescar.

### Validaciones (esperado calculado antes en Python)
- `FactMaximo8h`: 78.214 estación-día, 547.498 valores, 0 diferencias (comparador probado con 3 errores introducidos). Casos incluidos: paso de año (días 1 de enero con horas del año anterior: 139 de O3, 82 de CO), huecos, domingos de cambio de hora, medias con 5 y 6 horas (O3: 6.083 y 16.226), días con 17 y 18 medias (O3: 352 y 624).
- Hora oficial: 24 horas, recuento y suma de NO2 iguales a Python (zoneinfo Europe/Madrid).
- Redondeo: antes, Python = modelo en 561 celdas; después, 561 celdas, 0 diferencias.
- Medidas de 8 h: 230 pares estación-trienio y 600 celdas de días, 0 diferencias; contextos límite (sin O3, solo 2026, solo 2012, filtros de mes u hora) correctos.

### Contraste con la evaluación oficial del Ministerio (2013–2025)
Hojas «evaluación calidad aire España AAAA» (https://www.miteco.gob.es/en/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/evaluacion-y-datos-de-calidad-del-aire/datos/historico_calidad_aire.html), hoja `C_F_Reg_eval`, `VOS` / `sup120_3annos`, RD.
- **98 pares estación-trienio comparables: mismo veredicto en los 98.** Media redondeada idéntica en 77, a ±1 en 88.
- Superan oficialmente: Funes 2013 (32; propio 31) y 2014 (28; 28), Tudela - Canraso 2013 (41; 43), 2014 (33; 35) y 2015 (28; 29).
- Propios sin evaluación oficial: Olite 2013–2016 (no figura como punto de evaluación hasta 2017).
- Los años que entran difieren en algunos pares; con los años oficiales, la hora UTC reproduce las cifras mejor que la HEC (97 de 106 exactas redondeando cada máximo, frente a 88): posible que el cálculo oficial no convierta a HEC (no confirmado).
- Informe del Ministerio 2024, p. 213: en 2014–2024 el valor objetivo de salud solo se superó en 2014 y 2015 en la zona Ribera. Coincide, salvo Olite 2016.

### Hallazgos pendientes de decisión
1. **8 ficheros sin descargar** (ver la sección 2). Estimación fuera de `data/raw` (redondeo aplicado, sin recalcular O3): en Plaza de la Cruz 2014–2019 el NO2 anual es 23,6–28,6 → **6 pares más sobre el límite anual UE 2030**, además de incumplimiento diario de NO2 en 2017 y PM10 anual UE en 2017; ninguno sobre límites anuales del RD. Olite 2012 supera la guía anual OMS de NO2 y PM10.
2. **PM10 de 2016–2024 difiere de la evaluación oficial:** el Ministerio aplica factores de corrección por estación (p. ej., Funes 2016: 0,836·PM10 + 2,8057) y los CSV traen PM10 sin corregir; el PM10R de 2025 sí coincide. Afecta a las cifras de PM10 frente a umbrales. El NO2 anual coincide (110 de 115 exactas).

## 16. Ficheros que faltaban y PM10 (01/12, tercera ronda)

### Descarga
- `script/download_data.py` (corregido, con permiso): clasifica **todos** los recursos de cada dataset (fichero de estación o volcado del datastore) y termina con código 1 si alguno no se reconoce, comparte nombre, no está en disco o no figura en el manifiesto, o si un fichero del manifiesto ya no está en el catálogo. Los nombres que no siguen `<estación>_<año>.csv` toman el código del nombre del recurso (`NAME_TO_CODE`).
- Antes: 160 esperados, 8 ausentes. Después: 160 de 160; 152 ficheros anteriores sin cambios (sha256); manifiesto 152 → 160 sin filas modificadas; sha256 del manifiesto = disco. Pruebas del control con un catálogo inventado: correctas.
- En este equipo `requests` no valida el certificado del portal; se ejecutó con `REQUESTS_CA_BUNDLE` apuntando a los certificados de Windows exportados a un temporal. La verificación no se desactivó.

### Validaciones tras recargar (refresco completo 150 s; esperado calculado antes)
- `FactMedicion`: 8.607.945 filas = claves distintas; 1.061 celdas estación × contaminante × año (filas y suma) sin diferencias; 24 negativos; 0 huérfanos.
- Hora oficial: 24 horas, 0 diferencias. `FactMaximo8h`: 83.255 estación-día, 582.785 valores, 0 diferencias.
- Recuentos redondeados: 561 celdas, 0 diferencias. Medidas de 8 h: 242 pares y 636 celdas, 0 diferencias.
- Evaluación oficial de O3: **104 pares comparables, mismo veredicto en 104**; media idéntica en 83, a ±1 en 94. Plaza de la Cruz 2013–2019, ahora comparable, coincide.
- `profile_raw.py`: 160 ficheros, 0 columnas sin mapear, 1 con conflictos (Funes 2012), 24 negativos.
- `verify.py` (actualizado: redondeo y hora oficial): 24.869 comparaciones, **2 diferencias**, ambas en la tabla «Horas de SO2 por encima de 350» (muestra la hora oficial junto a la fecha UTC); 8 de 9 textos: ya es falso «única hora sobre un valor límite horario» (3 horas de NO2 > 200 en Plaza de la Cruz: 07/04/2017 06 h y 20 h, 22/04/2017 22 h UTC; dentro de las permitidas). El informe no se ha tocado.

### Cambios en las cifras
| Norma | Contaminante | Recuento | Antes → después |
|---|---|---|---|
| UE 2030 | NO2 | Pares sobre umbral anual | 20 → 26 |
| UE 2030 | NO2 | Días sobre umbral diario / pares que incumplen | 492 → 582 / 9 → 10 |
| RD y UE | NO2 | Horas sobre umbral horario | 0 → 3 |
| RD | PM10 | Días sobre umbral diario | 346 → 362 |
| UE 2030 | PM10 | Pares sobre umbral anual / días | 11 → 12 / 573 → 599 |
| OMS | NO2 | Pares sobre umbral anual / días | 60 → 67 / 5.900 → 6.932 |
| OMS | PM10 | Pares sobre umbral anual / días | 57 → 64 / 573 → 599 |
| OMS | SO2 | Días | 11 → 12 |

Datos insuficientes: +1 en NO2 y SO2. RD: sigue sin incumplimientos.
- **O3, Olite:** 2012 es año válido (29 días > 120). Trienio 2013: 36 (1 año) → 32 (2); 2014: 40 (2) → 36 (3); 2015 y 2016 sin cambios. Sigue superando 2013–2016. UE: Sangüesa 2013 19 (2) → 23 (3). Superaciones totales sin cambios (RD 9, UE 20).

### PM10 — investigación (**sin cambios en el modelo**)
- **Origen de los factores** (hojas del Ministerio, «Comentarios»): «En aquellos equipos automáticos de medición de partículas (PM10 y PM2,5) se calcula un factor de corrección para que los resultados sean equivalentes al método de referencia (gravimetría).» RD 102/2011, anexo VII.B.1: los resultados «deberán corregirse para producir resultados equivalentes a los que se habrían obtenido con el método de referencia»; B.2: los factores provisionales deben confirmarse o modificarse y las correcciones aplicarse «también retroactivamente».
- **Años publicados:** tablas de factores solo en las hojas de 2014, 2015 y 2016.
- **Contraste hora a hora con la serie enviada a la AEMA** (E1a 2014–2025; AirBase 2011–2012, desfase −1 h): CSV PM10 2011 sin corregir; 2014–2015 idéntico a la oficial (2012: casi idéntico en Plaza de la Cruz, Sangüesa y Tudela, difiere en Iturrama, Rotxapea y Arguedas; 2013 contrastado solo por medias anuales, que coinciden); **2016–2024 sin corregir** (oficial = a·PM10 + b por estación y año); **PM10R 2025 idéntico a la oficial en las 11 estaciones**. Factor publicado y aplicado no siempre coinciden (Funes y Tudela 2016 sí; Iturrama 2016 publica 0,95 y se aplica 0,82).
- **PM10R** = serie corregida: también en 2011 en Alsasua, Iturrama, Plaza de la Cruz y Sangüesa; en Rotxapea 2011 la oficial es 0,83·PM10R. No se ha encontrado documentación del nombre.
- **Paso 25:** la elección fue errónea. En 2011 la serie oficial es PM10R donde existe (factor × PM10 en Funes, Tudela y Arguedas); había que conservar PM10R y descartar el PM10 sin corregir. Lesaka y Olite 2011 sin verificar.
- **Serie única de prueba** (2011 PM10R; 2012–2013 CSV; 2014–2024 ajuste lineal contra la AEMA; 2025–2026 PM10R): reproduce 117 de 118 medias anuales oficiales y 114 de 118 recuentos de días > 50 (modelo actual: 48 y 66). Sin serie para ajustar: Arguedas 2011 (hay otro fichero AEMA), Leitza 2015, Lesaka 2014–2015, Olite 2014–2016, UPNA 2024. Ajustes con r < 0,995: Funes 2023, Olite 2024, Tudela 2024, Tudela - Centro 2023.
- Efecto estimado: RD días > 50, 380 → 345 (0 incumplimientos); UE pares sobre anual 12 → 13; UE pares que incumplen (diario) 1 → 2; UE y OMS días > 45, 643 → 601; OMS pares sobre anual 67 → 59.
- **No investigado:** PM2.5 (la hoja de 2016 lista un factor de PM2.5 para Iturrama); descuento de fuentes naturales; licencia de los datos de la AEMA.

## 17. Serie única de partículas (decidida e **implementada** el 01/12)

### Decisión (sustituye al paso 25 y a la regla de separar PM10 y PM10R)
Por estación y año se usa la versión que coincida con la cifra oficial (PM10 del CSV, PM10R del CSV o AEMA). Si ninguna coincide, el par es «sin corregir» y queda fuera de los recuentos de cumplimiento, como los datos insuficientes. Sin factores estimados. Los hechos llevan el origen de cada valor. Igual en PM2.5. El descuento por fuentes naturales no se implementa.

### Licencias (comprobadas el 01/12)
- **AEMA**, https://www.eea.europa.eu/en/legal-notice: «EEA materials are published under the CC-BY license» (enlaza CC BY 4.0); reutilización libre «provided that the EEA is always acknowledged as the original source of the material and that the original meaning or message of the content is not distorted. Such acknowledgment must be included in each copy of the material.» Advierte de que datos concretos pueden tener otras condiciones; la ficha del servicio de descarga no cargó (tiempo agotado y 504). La política de datos de la AEMA fija por defecto ODC-By «unless indicated otherwise» (también exige atribución).
- **Ministerio** (hojas de evaluación), https://www.miteco.gob.es/es/atencion-al-ciudadano/aviso-legal.html: reutilización sin autorización expresa «siempre que se cite la fuente de los documentos objeto de la reutilización», sin sugerir respaldo y conservando los metadatos de actualización. No nombra licencia.
- **Atribución** (añadida el 01/12 al pie del informe y al README): «PM10 y PM2,5: en parte, Agencia Europea de Medio Ambiente (AEMA), Air Quality Download Service (series verificadas y AirBase), CC BY 4.0. Contraste: Ministerio para la Transición Ecológica y el Reto Demográfico, evaluación de la calidad del aire en España. Datos transformados por el autor; sin respaldo de estas instituciones.»

### Contraste por estación y año (en Python; series en UTC)
- Regla de coincidencia: media anual redondeada a los decimales del dato oficial = oficial y, en PM10, mismo número de días > 50. Si coinciden varias: PM10R del CSV, PM10 del CSV, AEMA.
- **PM10:** 160 pares con datos, 119 con cifra del Ministerio (2013–2025), **118 coinciden exactamente** (PM10 CSV 31, AEMA 76, PM10R 11). Falla Alsasua 2017 (oficial 9,9; AEMA 9,8; cobertura 68 %). Sin cifra: 2011–2012, 2026, Lesaka 2013–2015, Olite 2013–2016, Arguedas 2013, Leitza 2015, UPNA 2024.
- **PM2.5:** 20 pares, 14 con cifra, **12 coinciden** (todos PM2.5 CSV). Fallan Iturrama 2013 (cobertura oficial 27 %) y 2014 (9,5 frente a 9,4). En 2012 el CSV de Iturrama está sin corregir (13,0; AEMA 10,9; cuestionario oficial 11,0).
- Corrección de lo dicho en la sección 16: también hay factores publicados para 2011 y 2012 (cuestionarios del Ministerio, formulario 3). Esos cuestionarios no traen medias anuales de PM10 por estación.

### Decisiones finales (01/12)
- **A2:** en 2011–2012 sin cifra del Ministerio, la referencia es la serie que España envió a la AEMA (media redondeada a entero igual y días > 50 a ±1).
- **Desempate:** si el Ministerio publica cifra, prevalece sobre la AEMA; ninguna versión la reproduce → «Sin corregir». Casos en que Ministerio y AEMA no coinciden (los tres quedan «Sin corregir»): PM10 Alsasua 2017 (9,9 frente a 9,82); PM2.5 Iturrama 2014 (9,4 frente a 9,55); PM2.5 Sangüesa 2012 (12,0, cuestionario, frente a 13,64).
- «Sin corregir» no cuenta en ningún recuento. El año en curso es «No contrastado», categoría aparte; tampoco cuenta.
- Cada par excluido tiene un solo motivo: «Sin corregir» tiene prioridad sobre «datos insuficientes».

### Implementación
- `script/download_eea.py` (38 parquet en `data/eea/`, manifiesto), `script/download_miteco.py` (15 hojas en `data/miteco/`, manifiesto) y `script/elegir_particulas.py` → `data/ref/particulas_version.csv` (180 estación × año con el origen, la fuente, el fichero y las cifras que lo justifican). Dependencias en `requirements.txt`.
- Orden de reproducción: `download_data.py`, `download_eea.py`, `download_miteco.py`, `elegir_particulas.py`, refresco. El refresco falla si algún año de PM10 o PM2.5 de los CSV no está en la tabla de versiones.
- **Privacidad:** al combinar orígenes, Power BI Desktop pide niveles de privacidad (diálogo que bloquea el refresco lanzado por XMLA sin avisar). Elegido «De la organización».
- `FactMedicion`: 8.621.380 filas; columnas nuevas `Origen` (visible) y `Comparable` (oculta); desaparece el paso «Quitar PM10R duplicado 2011». Plaza de la Cruz gana PM10 de enero–septiembre de 2020 (solo en la AEMA) y Sangüesa PM2.5 2011 (solo en la AEMA).
- `DimContaminante` 12 filas; `Umbrales` 37 filas.
- Medidas: modificadas las de anual, insuficientes, días, incumplimientos, horas, `% del umbral anual` y las auxiliares `Media anual (datos insuficientes)`, `Fondo datos insuficientes` (gris: insuficiente; salmón: sin corregir), `Texto vacío - estaciones evaluables` y `Texto vacío - datos insuficientes`. Nuevas: `Estaciones-año sin corregir` y `Media anual (sin corregir)` (oculta). Total: 34.
- Refresco completo: 170 s.

| Origen | PM10 (pares / filas) | PM2.5 (pares / filas) |
|---|---|---|
| CSV | 36 / 303.288 | 13 / 103.347 |
| PM10R | 15 / 127.521 | — |
| AEMA | 83 / 684.451 | 2 / 16.420 |
| Sin corregir | 15 / 103.719 | 3 / 23.800 |
| No contrastado (2026) | 11 / 70.208 | 2 / 12.690 |

| Recuento (RD / UE 2030 / OMS) | PM10 | PM2.5 |
|---|---|---|
| Pares sobre umbral anual | 0 / 8 / 50 | 0 / 4 / 10 |
| Días sobre umbral diario | 296 / 500 / 500 | — / 87 / 655 |
| Pares que incumplen (diario) | 0 / 1 / — | — / 1 / — |
| Excluidos: datos insuficientes | 9 | 5 |
| Excluidos: sin corregir | 15 | 3 |

Frente a la propuesta A2 solo cambian los días de PM2.5 (103 → 87 y 747 → 655), por el desempate de Sangüesa 2012.

### Validaciones (esperado calculado antes con código independiente)
- Selección: 180 pares, script = cálculo independiente, 0 diferencias.
- `FactMedicion`: 1.062 celdas estación × contaminante × año × origen sin diferencias; claves únicas; 24 negativos; 0 huérfanos; sin PM10R; `Origen` distinto de CSV solo en PM.
- Contra las referencias: PM10, 118 pares reproducen la cifra del Ministerio (media y días) y 16 la serie de la AEMA (2011–2012); PM2.5, 15 reproducen la del Ministerio. 0 fallos; ningún «Sin corregir» reproduce la cifra oficial.
- Recuentos: 1.605 celdas, 0 diferencias. Auxiliares: 1.062 pares, 0 diferencias.
- 8 h: 83.255 estación-día, 242 pares y 636 celdas, 0 diferencias; O3 frente al Ministerio, 104 de 104. Hora oficial: 0 diferencias.
- `verify.py` (adaptado a la exclusión): 22.125 comparaciones, **14 diferencias**, todas del informe sin actualizar: 12 avisos «ninguna estación con datos insuficientes» junto a una tabla que aún lista los pares «Sin corregir», y 2 en la tabla de horas de SO2 (hora oficial con fecha UTC). 8 de 9 textos («única hora sobre un valor límite» es falso).

### Limitaciones
- **Descuento por fuentes naturales** (polvo africano y otras): la normativa permite descontarlo en la evaluación; no se implementa.
- Los pares sin cifra de referencia no se evalúan, aunque sus datos se muestren.
- La coincidencia se comprueba sobre cifras agregadas (media y días): no garantiza identidad hora a hora.

### 2026 en los recuentos (decidido el 01/12)
- Recuentos anuales: 2026 fuera para todos los contaminantes (año incompleto).
- Recuentos diarios y horarios (`Días sobre umbral diario`, `Estaciones-año que incumplen (diario)`, `Horas sobre umbral horario`, `Días sobre umbral 8 h`): **2026 sí cuenta** en los contaminantes distintos de las partículas, porque un día o un incumplimiento ya observado es real, igual que con los datos insuficientes.
- Partículas (PM10 y PM2.5): su 2026 es «No contrastado» y no cuenta en nada, porque no hay cifra oficial con la que saber qué versión es comparable.

### Dependencias y certificados (01/12)
- `requirements.txt`: dependencias directas con versión exacta (Python 3.11.9).
- Los tres scripts de descarga llaman a `truststore.inject_into_ssl()` antes de importar `requests`: verifican con el almacén del sistema. Ya no hace falta `REQUESTS_CA_BUNDLE`. No se desactiva la verificación.
- Probado en un entorno virtual limpio, sin variables de certificados: con pip 24.0 la instalación falla por certificado y funciona con `--use-feature=truststore`; las descargas completas a carpetas temporales (11 CSV de 2026, 38 parquet, 15 hojas) son idénticas por sha256; `elegir_particulas.py`, `profile_raw.py`, `estaciones_shp_a_csv.py` y `verify.py gen` funcionan y las tablas de referencia no cambian; certificados caducado, autofirmado, de otro dominio y de raíz no confiable, rechazados.

## 18. Modelo para el informe de cuatro páginas (01/12)

### Decisiones del usuario
1. Ozono y CO en una **cuarta página** propia.
2. Horas extremas con dos columnas: fecha y hora UTC, y hora oficial.
3. «Por tipo» y «Por área» usan la misma medida de «estación evaluable» que el ranking (excluye datos insuficientes y «Sin corregir»).
4. Respuesta principal: la aprobada más una o dos frases sobre la UE 2030 y la OMS en 2025 y sobre la tendencia con un conjunto fijo de estaciones; cifras verificadas por dos vías.
5. Orden: modelo (Ctrl+S y commit), informe y README (validación, recarga, capturas y `verify.py`), commits por bloques. Al final, revisión por un subagente que no haya participado; sus hallazgos se entregan sin filtrar, con respuesta a cada uno.
6. Si una operación pasa más de 10 minutos sin respuesta: parar, explicar qué se hacía y no reintentar a ciegas.

### Cambios en el modelo
- 7 medidas nuevas ocultas, carpeta `3. Cumplimiento` (sección 12). Total: 41.
- Renombrada `Texto vacío - datos insuficientes` → `Texto vacío - estaciones excluidas`.
- Renombrada `Concentración media (estaciones)` → `Concentración media (estaciones evaluables)`, que ahora promedia solo las estaciones evaluables.
- Modificadas: los avisos de estaciones evaluables, excluidas e incumplimientos diarios (ya sin la exclusión de O3 y CO).
- Tabla calculada `HorasSobreLimite`: horas de NO2 y SO2 sobre el valor límite horario leído de `Umbrales`, sin relaciones; fechas como texto (UTC y hora oficial) ordenadas por `Orden`, para no generar tablas de fecha automáticas. Segunda excepción a «toda la transformación en Power Query».

### Supuestos (decididos por Claude)
- **Conjunto fijo para la tendencia:** estaciones evaluables (≥ 90 % de las horas y datos comparables) los 15 años 2011–2025, por contaminante. NO2: Funes, Iturrama, Olite, Rochapea, Tudela - Canraso. PM10: Funes, Rochapea, Sangüesa, Tudela - Canraso. O3: Funes, Iturrama, Olite, Tudela - Canraso. PM2.5: ninguna. SO2: solo Tudela - Canraso.
- **Fondo de «año no válido» con la OMS:** la OMS no fija regla de validez; se usa la del RD 102/2011.

### Validaciones del modelo (esperado escrito antes en Python, desde consultas directas y CSV; repetidas al reconstruir los objetos)
| Comprobación | Esperado = obtenido |
|---|---|
| `Estación evaluable` / `Motivo de exclusión` | 993 / 100 pares, 0 diferencias |
| Media por tipo / por área (solo evaluables) | 353 / 376 celdas, 0 diferencias |
| Avisos de vacío (evaluables y excluidas) | 180 combinaciones, 0 diferencias |
| Matriz de ozono (texto y fondo) | 242 pares, 0 diferencias (superan: RD 9, UE 20) |
| Fondo de año octohorario no válido | 99 celdas, 0 diferencias |
| Horas sobre límite horario | 4 filas, 0 diferencias |
| Casos límite | `Estación evaluable` BLANK en 2026 y sin año; ignora el filtro de mes; aviso de valor objetivo solo con la OMS |
| 41 medidas | todas válidas y con descripción; 16 ocultas; sin tablas de fecha automáticas |

- `verify.py` antes del cambio: 22.125 comparaciones, 14 diferencias (informe sin actualizar), 8 de 9 textos. Después, los visuales que no debían cambiar devuelven lo mismo (diferencias ≤ 1,4·10⁻¹⁴ por coma flotante).

### Cifras de la respuesta principal (medidas = cálculo en Python)
- **2025, media anual sobre el umbral / estaciones evaluables.** UE 2030: NO2 1 de 11 (Milagrosa, 27,3); PM10 0 de 11; PM2.5 0 de 2; SO2 0 de 6; benceno 0 de 1. OMS: NO2 5 de 11; PM10 3 de 11 (Funes, Rochapea, Tudela - Centro); PM2.5 2 de 2.
- **2025, resto.** Sin incumplimientos diarios (UE 2030), horas sobre límites, trienios de O3 que superen ni días de CO. Días de O3 > 100 µg/m³ en 8 de 10 estaciones (279 días).
- **Conjunto fijo, 2011 → 2025.** NO2 16,4 → 9,6 µg/m³; PM10 18,2 → 14,6 (2018: 13,3); días de O3 > 120: 95 → 30; > 100: 393 → 153.
- Contraste con trienios (2011–2013 → 2023–2025): NO2 15,4 → 9,9; PM10 17,4 → 14,5; días de O3 > 120 por estación y año 27,0 → 4,4.
- **2026:** sin incumplimientos diarios ni horas sobre límites; sí hay días (NO2 UE 7, OMS 232; O3 > 120: 89; > 100: 439).

### Texto aprobado como base
> Con la ley vigente (RD 102/2011) no se observa ningún incumplimiento de valores límite en los datos evaluables. El ozono sí superó el valor objetivo en Funes (trienios 2013–2014), Olite (2013–2016) y Tudela - Canraso (2013–2015); desde el que termina en 2017, en ninguna estación. Funes y Tudela coinciden con la evaluación oficial; Olite no figura en ella esos años.

Se añade «esos años»: Olite sí figura en la evaluación oficial desde 2017.

El informe se describe en la sección 19. (`docs/wip/`, una copia intermedia sin versionar, se borró el 01/12.)

## 19. Informe de cuatro páginas (01/12)

Sustituye a la descripción de la sección 13 en páginas, avisos y validaciones.

### Contenido
| Página | Alto | Contenido |
|---|---|---|
| 1. Evolución | 1472 | Respuesta corta (texto fijo); tarjetas sobre umbral / insuficientes / «Sin corregir»; líneas con marcas de ambos motivos; columnas por año; enero–septiembre 2025 frente a 2026; lista de años excluidos con motivo |
| 2. Dónde | 1338 | Ranking, tabla, por tipo y por área solo con estaciones evaluables; lista de excluidos con motivo; incumplimientos diarios; matriz PM2.5 (gris / salmón) |
| 3. Cuándo | 1272 | Perfil en hora oficial; temporada y días en UTC; 2020; días sobre umbral diario; tabla de las 4 horas sobre un límite horario (UTC y hora oficial) y su explicación |
| 4. Ozono y CO | 1220 | Segmentador de norma; trienios que superan y sin año válido; CO; matriz del valor objetivo; días sobre el umbral octohorario; máxima octohoraria de CO; reglas y contraste oficial |

- Segmentador de contaminante: NO2, PM10, O3 (sin PM10R).
- Pie común: Navarra e IDENA (CC BY 4.0), MAPA, AEMA (CC BY 4.0), Ministerio, cambios sobre los datos, UTC y redondeo; sin respaldo oficial.
- Desaparecen los avisos de «no se evalúan el valor objetivo de O3 ni la máxima octohoraria de CO».
- Todas las páginas salvo la 1 filtran `AñoCompleto`; en la página 1 el 2026 solo aparece en la comparación enero–septiembre. Los recuentos diarios y horarios del modelo incluyen 2026 en los contaminantes comparables, pero el informe muestra años completos (salvo la tabla de horas extremas, que cubre toda la serie).
- Los trienios y la tabla de días de la página 4 usan la regla de año válido de la norma elegida.

### Cómo se generó
El PBIR se regenera con el generador de la sesión (fuera del repositorio), que reproducía exactamente el informe anterior; las propiedades nuevas se consultaron en la CLI `@microsoft/powerbi-report-authoring-cli` 0.5.0. Los ficheros de referencia de la skill no se leyeron (fuera del directorio de trabajo).

### Validaciones
- Validador: 0 errores (aviso conocido del esquema `report/3.4.0`).
- `verify.py` (ampliado): **29 visuales, 23.529 comparaciones, 0 diferencias; 19 de 19 comprobaciones de textos y filtros**; `DimFecha`, 5.844 días, 0 diferencias. La segunda vía recalcula los indicadores de 8 h desde los valores horarios de O3 y CO y no usa medidas ni tablas calculadas.
- Con seis errores introducidos a propósito (dos cifras en textos, una celda de la matriz de ozono, una hora oficial, ocho valores horarios de O3 y un filtro del ranking), los detecta todos.
- Evaluación oficial de O3 (hojas de `data/miteco/`, RD): 104 pares comparables, mismo veredicto en 104; media idéntica en 83, a ±1 en 94. Otros 2 pares que el Ministerio publica sin ningún año no se comparan.
- Capturas revisadas: las cuatro páginas con RD/NO2; páginas 1, 2 y 4 con OMS/PM10; páginas 2, 3 y 4 con UE 2030/PM10 (año 2013 en la 2).
- Para capturar, la ventana de Desktop debe estar visible (minimizada, la captura sale en mosaico) y hay que esperar a que se dibujen las matrices (30–40 s).
- **No verificado:** clics en segmentadores y visuales; combinaciones no capturadas.

### README y correcciones (01/12)
- README reescrito: respuesta corta, tablas, ozono y CO, cuatro capturas, fuentes (AEMA y Ministerio), modelo, decisiones, limitaciones y reproducción.
- Cifras del README: 540 comparaciones entre medidas y el cálculo independiente (funciones de la segunda vía de `verify.py`), 0 diferencias; origen de partículas contrastado con `particulas_version.csv`; filas, medidas y red por año consultadas al modelo.
- **Corrección:** 14 de los 15 pares de PM10 «Sin corregir» lo son por **no haber cifra oficial** con la que contrastar (solo Alsasua 2017 y los 3 de PM2.5 tienen cifra que ninguna versión reproduce). El texto de la página 1, el README y la descripción de `Estaciones-año sin corregir` lo recogen.
- Capturas: recorte del lienzo de la captura de Desktop al tamaño de la página.

## 20. Segunda ronda tras la revisión independiente (01/12)

### Decisiones del usuario
1. PM2.5 de Iturrama (y Altsasu y Leitza 2022): la serie diaria vale para la media anual, como en la evaluación oficial; no se marca como datos insuficientes y no se usa para contar días.
2. OMS: las guías de 24 h y la de 8 h del ozono se comparan con el percentil 99 de los valores diarios por estación y año (tabla de la OMS 2021, nota a).
3. Ozono: regla de año válido del RD también en el conjunto fijo y en la página 1; la tendencia se expresa con las medias de trienio por estación.
4. Base horaria: se mantiene la Hora de Europa Central y se documenta que el Ministerio usa UTC y qué cifras cambian.
5. Toda frase sobre el ozono dice «valor objetivo para la salud»; el de vegetación se declara no evaluado citando al Ministerio.
6. El informe muestra los días de ozono de enero–septiembre de 2025 y 2026.
7. El resto de las propuestas sobre los hallazgos, aplicadas. `verify.py` comprueba también las cifras del README y el contraste oficial.

### Fuentes comprobadas
- **RD 102/2011, anexo V, apartado I** (texto consolidado, BOE-A-2011-1645, p. 38–39). Letra c), literal: «Mediciones aleatorias. Como excepción, se podrán aplicar mediciones aleatorias en lugar de mediciones fijas para el benceno, las partículas y el plomo, si se puede demostrar que la incertidumbre, incluida la derivada del muestreo al azar, alcanza el objetivo de calidad del 25 %, y que la cobertura temporal sigue siendo superior a la cobertura temporal mínima de las mediciones indicativas. El muestreo al azar debe distribuirse de manera uniforme a lo largo del año, para evitar resultados sesgados. […] Si se efectúan mediciones aleatorias para evaluar los requisitos del valor límite de las partículas PM10, debería evaluarse el percentil 90,4, que deberá ser inferior o igual a 50 μg/m3, en lugar del número de superaciones». Tabla del apartado I, partículas: medición fija, incertidumbre 25 % y captura mínima 90 %; medición indicativa, incertidumbre 50 %, captura 90 % y cobertura temporal mínima **14 %**, nota (2): «una medición por semana al azar, distribuidas uniformemente a lo largo del año, u ocho semanas distribuidas uniformemente a lo largo del año».
  - Comprobado aquí: cobertura temporal de las 13 estaciones-año entre 15,3 % y 33,1 %; muestras en los 12 meses salvo Altsasu 2022 (8) y Leitza 2022 (10). **La incertidumbre del 25 % no se puede comprobar con estos datos**: se apoya en que la evaluación oficial las usa.
- **OMS, WHO global air quality guidelines, 2021.** Tabla 0.1 (p. xvii), nota a: «99th percentile (i.e. 3–4 exceedance days per year)», para las guías de 24 h y la de 8 h del ozono. Tabla 0.2 (p. xviii): siguen vigentes, sin reevaluar, NO2 1 h 200 µg/m³, SO2 10 min 500 µg/m³ y CO 8 h 10 mg/m³, 1 h 35 y 15 min 100. Leído en una copia del informe (https://www.ghd.pku.edu.cn/docs/2021-09/2f00edbd847d4b3183f17393e43afa86.pdf) y la nota a también en la nota de prensa de la OMS alojada por Swiss TPH; los repositorios de la OMS y del NCBI rechazaron la descarga automática.
- **Ministerio, «Evaluación de la calidad del aire en España 2024», p. 213:** «Todas las superaciones del VOS de O3 que han tenido lugar en el periodo considerado [2014–2024] han ocurrido en 2014 y 2015 en la misma zona, “Ribera de la Comunidad de Navarra” (ES1503). Desde dicho año no se ha superado el VO salud en ninguna zona.» y «Respecto a las superaciones del VOV de O3, éstas también se han registrado únicamente en la zona “Ribera de la Comunidad de Navarra” (ES1503), desde 2014 a 2017 y en 2019.» → el trienio 2016 de Olite no tiene respaldo oficial; el objetivo de vegetación se declara no evaluado.
  - Las hojas anuales marcan además el de vegetación superado en 2013 en Funes y Tudela. En 2022 dos filas figuran como «>VOV» con 14.445 y 8.407, por debajo de 18.000: no se citan.
  - Las hojas clasifican Funes y Tudela - Canraso como industriales rurales (`RI`); el proyecto mantiene la clasificación de IDENA (fondo rural).

### Base horaria: lo que usa el Ministerio
Las 13 evaluaciones 2013–2025, hoja de comentarios: «Todos los cálculos de estadísticos utilizan como hora de referencia UTC (a excepción del AOT40 cuya hora de referencia es CET).» El proyecto mantiene la Hora de Europa Central que fija el RD (anexo I.H). Cifras que cambiarían calculando el ozono en UTC (con la validez de año calculada en HEC):

| Cifra | HEC (proyecto) | UTC |
|---|---|---|
| Trienios sobre el objetivo de salud, RD | 9 | 9 |
| Trienios sobre el objetivo, UE 2030 | 20 | 18 |
| Días-estación > 120, 2011–2025 | 1.156 | 1.130 |
| Días-estación > 100 en 2025 | 279 | 271 |
| Estaciones-año sobre la guía OMS por percentil 99 (ozono) | 109 | 108 |

Corrige la sección 14: la base de los informes oficiales **sí está confirmada** (UTC).

### Modelo
- Tabla `FactMuestreo` (Power Query): 1.389 muestras diarias, 13 estaciones-año de `data/ref/pm25_muestreo.csv` (la genera `elegir_particulas.py`; elige la serie diaria cuando ninguna versión horaria reproduce la cifra del Ministerio, la diaria sí y cubre al menos el 14 % de los días). Relaciones con estación, fecha y contaminante. El refresco falla si una serie no tiene las muestras anotadas. Iturrama 2013 deja de ser «Sin corregir».
- `Umbrales` (38 filas): se añade la guía de CO de 8 h de la OMS; notas de percentil 99 y de «protección de la salud».
- Medidas (54, contando `Texto vacío - superaciones anuales`, creada para el informe): nuevas `Es muestreo`, `Media anual`, `Cobertura anual`, `Tipo de medición`, `Percentil 99 diario`, `Percentil 99 máx. 8 h`, `Percentil 99 de corto plazo`, `Percentil 99 (OMS)`, `Umbral de corto plazo`, `Estación-año sobre la guía OMS (percentil 99)`, `Estaciones-año sobre la guía OMS (percentil 99)`, `Superación de corto plazo (par)`, `Días sobre el umbral de corto plazo`.
- Renombradas: `O3 trienio (texto)` → `Ozono salud (texto)`; `Fondo O3 trienio` → `Fondo ozono salud`; `Estaciones-trienio que superan el valor objetivo (O3)` → `Estaciones-trienio sobre el valor objetivo para la salud (O3)`; `Texto vacío - incumplimientos diarios` → `Texto vacío - superaciones de corto plazo`. Eliminada `Texto vacío - valor objetivo O3`.
- `Estación evaluable`: con muestreo, 1; en ozono, año válido del RD; resto, como antes. Los recuentos anuales, las marcas, los avisos y la media por tipo y área usan `Media anual` y esta medida.

### Supuestos (decididos por Claude)
- **Percentil 99:** valor de la posición 0,99 × N redondeada (el método de cálculo de percentiles de la normativa europea de intercambio de datos; la OMS no fija uno). Se redondea una vez antes de comparar, a los decimales de la guía.
- **Validez para el percentil:** ozono, año válido del RD; resto, ≥ 90 % de las horas y valores comparables; las mediciones aleatorias no entran (no cuentan días).
- **Conjunto fijo del ozono:** estaciones con los tres años válidos (RD) en los trienios 2011–2013 y 2023–2025: Altsasu, Funes, Iturrama y Tudela - Canraso. Exigir los 15 años válidos dejaría solo Funes.
- La guía de CO de 8 h (ediciones anteriores) se compara con la máxima del día, sin percentil.

### Validaciones del modelo (esperado escrito antes, desde datos directos, parquet y hojas del Ministerio)
| Comprobación | Esperado = obtenido |
|---|---|
| Muestras y media por estación-año | 13, 0 diferencias |
| Evaluable, motivo y media anual por par | 1.005, 0 diferencias |
| Recuentos anuales por norma y contaminante | 36, 0 |
| Media por tipo y área | 738, 0 |
| Percentil 99 y veredicto OMS | 636, 0 |
| Estaciones-año sobre la guía (NO2 74/141, PM10 44/125, PM2.5 10/10, SO2 2/100, CO 0/77, O3 109/119) | 6, 0 |
| Tabla de superaciones de corto plazo | 251, 0 |
| Ozono enero–septiembre (46 → 89; OMS 279 → 439) | 60, 0 |
| Tendencia del ozono (Altsasu 5→1, Funes 31→9, Iturrama 8→1, Tudela - Canraso 43→8) | 8, 0 |
| Matriz de ozono (RD y UE sin cambios; OMS por percentil) | 382, 0 |
| Matriz de PM2.5 | 30, 0 |
| `Umbrales` | solo la fila nueva de CO y las notas |
| 53 medidas (54 después) | válidas y con descripción |

### Respuestas y decisiones tras revisar el modelo (01/12)
**Aprobado:** conjunto fijo del ozono; método del percentil 99; reglas de validez.

**Percentil 99: cuántos veredictos cambiarían con otro método** (572 estaciones-año válidas; con el método del proyecto, 239 sobre la guía):

| Método | Sobre la guía | Veredictos que cambian | Por contaminante | En 2025 |
|---|---|---|---|---|
| Posición 0,99 N redondeada (proyecto) | 239 | — | — | NO2 5, PM10 2, PM2.5 2, O3 7 |
| Posición 0,99 N redondeada hacia arriba | 247 | 8 (todos a «supera») | NO2 3, PM10 4, O3 1 | pasa a superar O3 Olite |
| Interpolación lineal inclusiva (`PERCENTILE.INC`) | 241 | 12 (7 suben, 5 bajan) | NO2 2, PM10 9, O3 1 | O3 Olite |
| Interpolación lineal exclusiva (`PERCENTILE.EXC`) | 256 | 17 (todos suben) | NO2 5, PM10 11, O3 1 | O3 Olite; PM10 Milagrosa, Olite, Rochapea |
| Más de 3 días sobre la guía | 247 | 8 (todos suben) | NO2 3, PM10 4, O3 1 | O3 Olite |
| Más de 4 días sobre la guía | 229 | 10 (todos bajan) | PM10 9, SO2 1 | PM10 Tudela - Centro deja de superar |

En 2025, entre los seis métodos: NO2 5 y PM2.5 2 estables; PM10 entre 1 y 5; O3 entre 7 y 8. Recogido en el README.

**Muestreo aleatorio de PM2.5 y percentil (confirmado):** en las 13 estaciones-año, `Estación evaluable` = 1 y la media anual cuenta (9 sobre la UE 2030: Altsasu 2022, Iturrama 2018 y 2020–2025, Leitza 2022); el percentil 99, el indicador OMS y los días sobre umbral (OMS y UE) son BLANK en las 13. Reparto: Iturrama, los 12 meses; Altsasu y Leitza 2022, 56 muestras en ocho semanas repartidas de febrero a diciembre (en Leitza, alguna partida entre dos meses).

**Pamplona - Milagrosa 2020, PM10: se mantiene «Datos insuficientes».** Primera medida el 18/09/2020; horas por mes: septiembre 287, octubre 736, noviembre 616, diciembre 737; cobertura 27,05 % (la misma que da el Ministerio); media 14,19. El Ministerio la usa como medición indicativa (VLA 14, «<VLA»; VLD 0 días, P90,4 = 21). El proyecto no: no es un muestreo repartido en el año, sino una estación que empezó en septiembre, y el anexo V exige distribución uniforme. Incluirla no añadiría ninguna superación (comprobado en `verify.py`).

**Las dos filas «>VOV» de 2022** no son las de PM2.5 de Altsasu y Leitza (esas **sí** están incluidas: 15,05 y 12,64, sobre la UE 2030). Son filas de **ozono, protección de la vegetación** (AOT40, media de 5 años) de **Funes (14.445; zona ES1506, Ribera)** y **Altsasu (8.407; zona ES1507)**, con `SIT` = 4 y etiqueta «>VOV» pese a estar por debajo de 18.000. La hoja de zonas del mismo libro (`G_Cumplimiento`) marca ambas zonas «<VOV», y en toda España las filas `SIT` 4 «>VOV» de ese año son todas ≤ 18.000 (las `SIT` 5, > 18.000): incoherencia de etiquetado; no se citan como superación.

**Olite:** la respuesta principal dice que los datos del proyecto muestran la superación y que la evaluación oficial no incluye a Olite antes de 2017 ni recoge superaciones después de 2015.

### Informe (cambios de la segunda ronda)
- Todas las páginas: ninguna selección en un objeto con datos filtra otro; pie con URL de la licencia, fechas de descarga, regla de serie única matizada y base horaria.
- P1: respuesta principal nueva (texto fijo). P2: media anual y cobertura con muestreo, listas de superaciones de corto plazo y anuales de todos los contaminantes, matriz PM2.5 con azul para mediciones aleatorias. P3: días sobre umbral diario de los cinco contaminantes que lo tienen; textos de marzo–junio y de la guía horaria de NO2. P4: sin filtro de página; ozono para la salud (trienio o percentil 99), comparación enero–septiembre 2025–2026 con total, nota sobre vegetación, contraste oficial y UTC.
- Redacción corregida al verificar: la tendencia del PM10 iba a decir «casi toda la bajada es anterior a 2013»; los datos dan 2,8 de 3,6 µg/m³ entre 2011 y 2013, así que dice «la mayor parte». En 24 h, la frase de PM2.5 dice «las 2 con medición continua» para no confundirlas con las 3 evaluables en la media anual.

### Verificación (`script/verify.py` ampliado)
- Segunda vía nueva: mediciones aleatorias desde `FactMuestreo`, percentil 99, listas de superaciones, matriz de enero–septiembre con sus totales, contraste oficial desde las hojas del Ministerio (necesita `openpyxl`), cifras del README y condición reforzada de la tendencia del PM10.
- Resultado: 31 visuales, **26.666 comparaciones, 0 diferencias**; **51 de 51** comprobaciones de textos (informe y README); contraste oficial 104 pares, mismo veredicto 104, media idéntica 83, a ±1 94; `DimFecha` 0 diferencias.
- Mutaciones: control sin cambios correcto y 11 de 11 alteraciones detectadas (textos del informe, cifras del README, una muestra, un total, una tabla y un filtro).
- Capturas revisadas: las cuatro páginas con RD/NO2; páginas 2 y 4 con OMS. No probado: clics a mano.
- No comprobado automáticamente: las frases tomadas del informe en PDF del Ministerio (vegetación 2014–2017 y 2019; «desde 2015 no se ha superado») y la incertidumbre del 25 % del muestreo.

### Segunda revisión independiente (01/12): hallazgos (**resueltos**: ver «Tercera ronda»)
Revisor sin participación previa, solo la respuesta principal y las frases que concluyen; solo lectura. Reconstruyó las series desde los ficheros (0 diferencias de recuento y suma con el modelo) y no refutó ninguna cifra principal. Hallazgos:

| N.º | Gravedad | Hallazgo | Comprobado después por Claude |
|---|---|---|---|
| 1 | Alta | «No hay incumplimientos diarios» en 2025 no avisa de que el PM2,5 de Iturrama (muestreo) no se evalúa en diario | Sí: 9 de 113 muestras > 25 en 2025; valor de la posición 0,951 N = 31. La extrapolación y la regla del percentil para PM2,5 son inferencia del revisor |
| 2 | Media | La tendencia del PM10 depende del conjunto de estaciones; el escalón 2012–2013 coincide con el cambio de referencia | Sí: con Iturrama 18,6 → 14,3; Funes y Rochapea suben desde 2013–2015; 2011–2012 con referencia AEMA y desde 2013 Ministerio en las cinco estaciones |
| 3 | Media | No se menciona el objetivo a largo plazo de ozono para la salud del RD, que no se alcanza | Recuento sí (7 de 10 estaciones con algún día > 120 en 2025); texto del RD sin releer |
| 4 | Media | No se dice en el informe que la guía OMS de temporada alta no se evalúa | Sí (solo el README); la estimación 68–95 µg/m³ no |
| 5 | Media | La respuesta del informe no dice que la UE 2030 aún no es exigible ni que la OMS no es vinculante | Sí (texto) |
| 6 | Media | Trienios sin datos en el año final no se evalúan y la regla no está escrita (Arguedas 2012–2014 superaría) | Sí: 27 días en 2012, único año válido; 9 → 10 (RD) si se incluye; UE 21 sin recomprobar |
| 7 | Media | Vegetación: la respuesta corta omite 2013 (hoja anual) | Sí (ya recogido en README y sección 20) |
| 8 | Baja | Comparar 2026 solo con 2025 se queda corto | Sí: 89 es el máximo de enero–septiembre desde 2015 (147) |
| 9 | Baja | PM2,5 de Iturrama sin mejora visible (14,1 en 2011; 7,4 en 2016; 13,1 en 2025) | Cifras sí; mezclan serie horaria y muestreo |
| 10 | Baja | Salvedades: PM10 24 h entre 1 y 5; partículas 2026 no evaluadas; del contraste oficial solo 5 de 9 pares en superación; la respuesta no contesta «cuándo» | Sí |

No verificado por el revisor: p. 213 del informe de 2024, incertidumbre del muestreo, hojas `.xls` 2011–2012, textos legales, base horaria publicada, dibujo del informe.

### Tercera ronda: propuestas aplicadas (01/12)

**Decisiones del usuario:** aplicar las propuestas a los diez hallazgos; en el 9, no comparar 2011 con 2025 y sí 2016 → 2025 con el mismo muestreo; Arguedas, opción b) (quitar para todas las estaciones la condición de datos en el año final, porque el Ministerio publica trienios así, listar los añadidos y decir que el de Arguedas se basa en un solo año válido de una estación cerrada); añadir una frase sobre el «cuándo»; borrar `docs/wip/`; la línea de «Excepciones y complementos» de `CLAUDE.md` se queda.

**Modelo** (commit «Evaluate ozone three-year periods without data in the end year»): `Años válidos en el trienio (O3)` exige datos en alguno de los tres años, no en el final; descripción de `Estaciones-trienio sin año válido (O3)`; medidas ocultas nuevas `Muestras aleatorias` y `Muestras sobre umbral diario` (no evalúan el cumplimiento diario; sirven para la cifra «9 de 113»). 56 medidas, 24 ocultas.

**Trienios añadidos** (media redondeada de días > 120 y años válidos que entran):

| Estación | Trienio | RD 102/2011 | UE 2030 |
|---|---|---|---|
| Arguedas | 2014 | 27 (2012): **supera** | 27 (2012): **supera** |
| Arguedas | 2015 | sin año válido | sin año válido |
| Lesaka | 2016 | 15 (2014, 2015) | 16 (2014) |
| Lesaka | 2017 | 14 (2015) | sin año válido |
| Pamplona - Plaza de la Cruz | 2020 | 0 (2018, 2019) | 0 (2018, 2019) |
| Pamplona - Plaza de la Cruz | 2021 | 0 (2019) | 0 (2019) |
| Pamplona - Rochapea | 2018 | 3 (2016, 2017) | 3 (2016, 2017) |
| Pamplona - Rochapea | 2019 | 2 (2017) | 2 (2017) |

Sobre el valor objetivo para la salud: RD 9 → 10, UE 2030 20 → 21. Sin año válido: RD 4 → 5, UE 3 → 5. En UTC: RD 10, UE 19. Contraste oficial: Rochapea 2018 y Plaza de la Cruz 2020 pasan a ser comparables (3 y 0, iguales a lo publicado): 106 pares, mismo veredicto en 106, media idéntica en 85, a ±1 en 96. De los 10 trienios sobre el objetivo solo 5 se pueden contrastar: no hay ninguna fila de Arguedas en las hojas 2013–2025 (las filas sin nombre de 2013–2015 son estimaciones por modelo de la zona Montaña) y Olite figura desde 2017.

**Objetivo a largo plazo para la salud** (RD, anexo I, apartado H.I, fila 3, leído en el texto consolidado descargado): «Máxima diaria de las medias móviles octohorarias en un año civil. 120 µg/m3. No definida.» En 2025 tienen algún día sobre 120 en 7 de 10 estaciones.

**Textos** (informe y README): límite diario de PM2,5 no evaluado en Iturrama (9 de 113 muestras > 25 en 2025; sin extrapolar); PM10 sin mejora clara desde 2013 (15,0 en 2013–2015, 14,5 en 2023–2025) y bajada anterior coincidente con el cambio de referencia (AEMA 2011–2012, Ministerio desde 2013); objetivo a largo plazo; guía de temporada alta no evaluada; UE 2030 todavía no exigible y OMS no vinculante; vegetación también en 2013; 89 es la cifra más alta de enero–septiembre desde 2015; PM2,5 de Iturrama 7,4 (2016) → 13,1 (2025) con el mismo muestreo; PM10 de 24 h entre 1 y 5 según el método; partículas de 2026 no evaluadas; contraste oficial «5 de 10».

**«Cuándo»** (frase nueva; medidas y consulta directa coinciden): 2011–2025, NO2 más alto en laborables que en fin de semana y en invierno que en verano en las 14 estaciones que lo midieron; ozono > 120 de abril a septiembre en 1.102 de 1.156 días-estación, julio el mes con más (364).

**Supuestos (decididos por Claude):** «datos en alguno de los tres años» como condición para que exista un trienio (por eso aparecen los «sin año válido» de estaciones cerradas); «cuándo» resumido en tipo de día, estación del año y mes, por estación en el NO2 (media de toda su serie, incluidos años con datos insuficientes) y en días-estación observados en el ozono.

**Verificación:** esperado del modelo escrito antes (matriz 258 celdas, recuentos, 39 filas de muestras, casos límite: 0 diferencias). `verify.py`: 31 visuales, **26.687 comparaciones, 0 diferencias**; **69 de 69** textos (informe y README), con consultas de medidas para las cifras que no salen en ningún visual; `DimFecha` 0 diferencias; control y 12 de 12 errores introducidos a propósito detectados. Validador PBIR: 0 errores (aviso conocido). Capturas revisadas de las páginas 1, 2 y 4; la página 3 no cambia y conserva la anterior (con la ventana de Desktop minimizada la captura salía en mosaico). No probado: clics a mano. No comprobado automáticamente: la p. 213 del informe de 2024 y la incertidumbre del muestreo.

### Respuesta corta en cinco frases (01/12)
**Decisión del usuario:** condensar la respuesta de la página 1 a cuatro o cinco frases (ley vigente; ozono; 2025 con UE 2030 y OMS, no exigibles ni vinculantes; tendencia; cuándo), pasar las salvedades a la página 4 y al README, y que ninguna frase afirme más que la versión larga.
- Página 1: cinco frases y título que remite a la página 4 (alto 1610). Página 4: cuadro «Salvedades y detalle de la respuesta corta (página 1)» (alto 1780). El README conserva la versión larga con sus salvedades.
- Criterio para no afirmar más: se mantienen en la página 1 las restricciones sin las que una frase ganaría fuerza («en los datos evaluables», «observados en las estaciones con medición continua», «solo permite contrastar», «sin fecha de cumplimiento», conjuntos «evaluables», sin tráfico y sin controlar la meteorología, un solo año válido de Arguedas). Se omiten cifras y hallazgos, no matices.
- `verify.py` comprueba las cinco frases enteras con sus cifras recalculadas, que el cuadro contiene exactamente esas cinco, y las salvedades en la página 4. Resultado: 26.687 comparaciones, 0 diferencias; 75 de 75 textos; 4 de 4 errores introducidos detectados. Validador PBIR: 0 errores. Capturas de las páginas 1 y 4 revisadas; 2 y 3 no cambian.

## 21. Publicación en GitHub (02/12)
**Decisiones del usuario:** repositorio público `pablooiiribarren/navarra-air-quality-powerbi` (creado vacío por el usuario); licencia MIT a nombre de `pablooiiribarren`; rama `main`; autoría de todo el historial reescrita a la dirección `noreply` de GitHub, que queda como `user.email` de este repositorio.
- Dejan de versionarse las carpetas `.pbi/` (ajustes locales del editor) y se borran las 17 consultas DAX antiguas. Ambas cosas siguen en el historial.
- `LICENSE` (MIT) y sección «Licence» del README: los datos, lo derivado de ellos, los textos legales citados y el tema base de Microsoft quedan fuera.
- Rutas absolutas quitadas de este registro. `RutaRaw` conserva su valor; el README explica cómo cambiarlo al clonar.
- La reescritura cambia los identificadores de todos los commits; no cambia contenidos, mensajes ni fechas.

## 22. Prueba de reproducción desde cero (02/12)
Clon público en una carpeta nueva fuera del proyecto, siguiendo solo el README; entorno virtual nuevo.

| Comprobación | Resultado |
|---|---|
| `pip install` | falló por certificado (pip 24.0); la alternativa del README funcionó (con caché de pip del equipo) |
| `download_data.py` | 42 min; 4 de 160 fallaron por errores del portal; llegaron al repetir |
| AEMA, Ministerio, `elegir_particulas.py` | bien, menos de 1 min; tablas de `data/ref` idénticas |
| Ficheros frente a los manifiestos publicados | 160 + 38 + 15 idénticos (sha256 y tamaño) |
| Reconstrucción de `estaciones.csv` | idéntica |
| Primer intento de carga | incompleto: `DimFecha`, `DimHora`, `DimContaminante` y `Umbrales` con 0 filas tras cambiar `RutaRaw` sin pulsar Actualizar |
| Tras Inicio → Actualizar (unos 5 min; sin diálogo de privacidad) | 8.621.380 filas y tablas completas |
| `verify.py` en el clon | 26.687 comparaciones, **0 diferencias**; 74 de 75 textos (fallaba la fecha de descarga del pie, porque se leía el manifiesto reescrito) |

**Correcciones:** README (sección «Requirements», pasos de clonado, entorno, descarga, comprobación de ficheros, menú real de parámetros, actualizar todo, requisitos de `verify.py`); `verify.py` lee las fechas del manifiesto publicado y avisa si el modelo está incompleto; ejemplo de `estaciones_shp_a_csv.py` sin ruta absoluta.
**No probado:** la directiva de ejecución restringida de PowerShell (la del equipo viene fijada), ADOMD.NET desde NuGet, y un equipo sin Power BI Desktop, Python o ADOMD.NET ya instalados.
El clon se guardó una vez desde Power BI Desktop (63 ficheros reescritos); el repositorio original no se tocó durante la prueba.

## 23. README en español (02/12)
`README.es.md` (pregunta, las cinco frases de la página 1 copiadas del informe, enlace al README en inglés y atribución; sin tablas) y enlace «Versión en español» en `README.md`. `verify.py` exige que las frases sean las de la respuesta corta, con sus cifras recalculadas, y que no haya otras cifras: 77 comprobaciones de textos.

## 24. README.es.md como traducción completa (02/12)
**Decisión del usuario:** `README.es.md` pasa de ser un resumen (sección 23, sustituida) a traducción completa y fiel de `README.md`; selector de idioma bajo el título en los dos; `verify.py` comprueba que coinciden; regla nueva en `CLAUDE.md`: todo cambio en un README se aplica en el otro.
- Cifras en formato español. Se mantienen con punto los identificadores (versiones, tablas 0.1, 0.2 y 3.26, `CC BY 4.0`) y no se traducen comandos, nombres de ficheros, medidas ni tablas; los comentarios de los bloques de código sí.
- `README.es.md` ya no reproduce las cinco frases de la página 1: traduce la respuesta corta larga del README inglés.
- `verify.py`: la comparación línea a línea sustituye a las dos comprobaciones anteriores; 79 comprobaciones de textos.

## 12. Medidas DAX (tabla `_Medidas`)
### Carpeta `1. Base` (validadas el 25/11)
| Medida | Fórmula (resumen) | Formato | Notas |
|---|---|---|---|
| `Mediciones` | `COUNTROWS(FactMedicion)` | Entero, separador de miles | Con un contaminante = horas con dato |
| `Concentración media` | `IF(HASONEVALUE(DimContaminante[Contaminante]), AVERAGE(FactMedicion[Valor]))` | Decimal, 1 | Media horaria; pondera por número de horas |
| `Concentración media (estaciones evaluables)` | `AVERAGEX(FILTER(VALUES(DimEstacion[Estacion]), [Estación evaluable] = 1), [Concentración media])` dentro del mismo `IF` | Decimal, 1 | Mismo peso por estación evaluable; un solo año completo; no corrige el efecto composición |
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

### Carpeta `3. Cumplimiento` (validadas el 25/11; `TieneSentido` corregido y revalidado el 30/11)
Todas las medidas tienen descripción en el modelo.

**Auxiliares del informe (01/12), ocultas, en esta carpeta:**
| Medida | Devuelve |
|---|---|
| `Media anual (datos insuficientes)` | Media del año natural solo en pares estación × año completo con cobertura < 90 % (marca en las líneas) |
| `Fondo datos insuficientes` | `"#D9D9D9"` en esos mismos pares y `"#FCE4D6"` en los «Sin corregir» (fondo de la matriz PM2.5) |
| `Texto vacío - mismo periodo` | Aviso si no hay datos en enero–septiembre de 2025 ni 2026 |
| `Texto vacío - estaciones evaluables` | Aviso si ninguna estación del contexto es evaluable |
| `Texto vacío - estaciones excluidas` | "Sin datos…" o "Ninguna estación excluida ese año." |
| `Texto vacío - incumplimientos diarios` | Según la norma: "no fija días permitidos" (OMS) o "Ninguno observado…"; BLANK si hay casos |
| `Texto vacío - marzo-junio` | Aviso si el conjunto fijo no tiene datos en marzo–junio de 2019 ni 2020 |

El conjunto fijo de 9 estaciones está repetido en `Texto vacío - marzo-junio` y en el filtro del visual: si cambia, cambiar ambos.

**Añadidas el 01/12 para el informe de cuatro páginas (ocultas, `3. Cumplimiento`):**
| Medida | Devuelve |
|---|---|
| `Estación evaluable` | 1 / 0 por estación × contaminante × año completo: cobertura ≥ 90 % y valores comparables. Filtra ranking, tablas y medias por tipo y área |
| `Motivo de exclusión` | «Sin corregir» (prioridad) o «Datos insuficientes» |
| `O3 trienio (texto)` | Media trienal redondeada y años válidos, «30 (3)»; «s/d» sin año válido |
| `Fondo O3 trienio` | Rojo claro si supera; gris sin año válido |
| `Fondo año 8 h no válido` | Gris si el año no es válido (regla UE con UE 2030; RD en el resto) |
| `Texto vacío - valor objetivo O3` | Aviso con la OMS, que no fija valor objetivo trienal |
| `Concentración horaria sobre el límite` | Valor de la tabla `HorasSobreLimite` |

`Concentración media (estaciones evaluables)` promedia desde el 01/12 solo las estaciones evaluables y exige un único año completo.

### Validación de las auxiliares (01/12)
Esperado calculado antes con consultas directas sobre `FactMedicion`; obtenido = esperado.
- Líneas y fondo: pares marcados por contaminante NO2 7, O3 8, PM10 14, PM10R 1, PM2.5 6 (y resto igual que el recuento de insuficientes); suma de medias idéntica a la directa en los 13 contaminantes.
- Mismo periodo: aviso solo con PM10. Marzo–junio: solo con PM10R.
- Estaciones evaluables: aviso en PM10 2025 y PM10R 2011–2024; nunca en NO2 ni O3.
- Datos insuficientes ("sin datos" / "ninguna" / sin texto): NO2 0/10/5, O3 0/10/5, PM10 1/4/10, PM10R 13/1/1.
- Incumplimientos: OMS "no fija días permitidos", RD "ninguno observado", UE 2030 sin texto.
- Modelo abierto antes y después (exportación TMDL): solo cambia `_Medidas`, +147 líneas, 0 eliminadas.
- Guardado (Ctrl+S): `_Medidas.tmdl` idéntico al modelo abierto; el resto del modelo sin cambios. El guardado también reescribió el informe con el estado de una revisión manual (segmentadores, filtros, página activa) y quitó `$schema` de `.pbip` y `definition.pbir`; se descartó con `git checkout`.

En las cuatro medidas de recuento con umbral, `TieneSentido` solo considera filas de `Umbrales` con `TipoValor` en `Valor límite`, `Valor objetivo` o `Guía` (en la de incumplimiento, además con `SuperacionesMax`).

| Medida | Qué calcula | Formato | Clave del diseño |
|---|---|---|---|
| `% del umbral anual` | `DIVIDE([Concentración media], [Umbral anual])` con una estación y un año | Porcentaje, 0 | BLANK si no hay una estación y un año |
| `Estaciones-año sobre umbral anual` | Pares estación × año **evaluables** (año completo y cobertura ≥ 90 %) con media > umbral anual | Entero | Años con `KEEPFILTERS(DimFecha[AñoCompleto] = TRUE())`; cobertura y media del par con `ALLEXCEPT(DimFecha, DimFecha[Año])` y `REMOVEFILTERS(DimHora)`; `NOT ISBLANK` en media **y umbral** (BLANK se compara como 0); `TieneSentido` exige algún par evaluable; `COALESCE` |
| `Estaciones-año con datos insuficientes` | Pares estación × año completo con datos y cobertura < 90 % | Entero | Mismos pares y modificadores; no depende de la norma; BLANK sin un contaminante o sin pares con datos |
| `Horas sobre umbral horario` | Horas con valor > umbral horario | Entero, miles | `SUMX` sobre pares estación × año; por par `CALCULATE(COUNTROWS(FactMedicion), FactMedicion[Valor] > Umbral)` |
| `Días sobre umbral diario` | Días válidos (≥ 18 h) con media diaria > umbral diario | Entero, miles | `SUMX(VALUES(Año))` → umbral una vez por año; `CALCULATETABLE(SUMMARIZE(FactMedicion, Estacion, Fecha))` (sin CALCULATETABLE el contexto de fila del año no filtra y se contaría 16 veces); `FILTER([Mediciones] >= 18 && [Concentración media] > Umbral)` |
| `Estaciones-año que incumplen (diario)` | Pares estación × año con días sobre umbral > superaciones permitidas | Entero | `TieneSentido` exige `SuperacionesMax` no vacía → OMS = BLANK |
