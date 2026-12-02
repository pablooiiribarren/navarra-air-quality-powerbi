# Calidad del aire en Navarra, 2011–2026 (Power BI)

[English](README.md) · **Español**

## Requisitos

- **Windows** (probado en Windows 11).
- **Power BI Desktop** (probado con la 2.160.1151.0, versión de Microsoft Store).
- **Python 3.11** (probado con la 3.11.9) y **Git**.
- **Conexión a internet** para obtener los paquetes y descargar los datos.
- **Espacio en disco:** unos 400 MB en total: unos 100 MB de datos descargados, 235 MB de entorno virtual de Python y 35 MB de caché de datos de Power BI.
- **ADOMD.NET**, solo para `script/verify.py` (ver [Comprobar las cifras](#comprobar-las-cifras)).

Las instrucciones paso a paso están en [Abrir y reproducir](#abrir-y-reproducir).

## Acerca del proyecto

Proyecto independiente de Power BI construido sobre los datos abiertos de la red de calidad del aire de Navarra (España). No es una publicación oficial ni cuenta con el respaldo de ningún organismo público. El informe está en español, igual que este README.

## La pregunta

> ¿Cumple el aire de Navarra los límites legales y las recomendaciones de la OMS? ¿Dónde y cuándo no, y está mejorando?

Se comparan tres referencias, de una en una, con un segmentador de selección única:

| Referencia | Qué es |
|---|---|
| RD 102/2011 | Norma española vigente durante todo el periodo |
| UE 2030 | Valores límite y objetivo de la Directiva (UE) 2024/2881, aplicados aquí a años pasados como referencia de comparación |
| OMS 2021 | Guías de calidad del aire de la OMS (no vinculantes) |

## Respuesta corta

- **Norma española (RD 102/2011):** no se observa ningún incumplimiento de un valor límite en los datos que se pueden evaluar. En ozono, los datos del proyecto muestran que el **valor objetivo para la protección de la salud** se superó en Funes (trienios que terminan en 2013–2014), Olite (2013–2016), Tudela – Canraso (2013–2015) y Arguedas (el trienio que termina en 2014, que se apoya en un solo año válido, 2012, en una estación cerrada en 2013), y en ninguna estación desde el trienio que termina en 2017. La evaluación oficial solo permite comprobar 5 de esos 10 pares estación × trienio (Funes y Tudela – Canraso), y coincide; no incluye a Arguedas, ni a Olite antes de 2017, y no recoge ninguna superación después de 2015. El **objetivo a largo plazo para la salud** (ningún día sobre 120 µg/m³ en un año civil, sin fecha fijada) no se alcanza: en 2025, 7 de 10 estaciones tuvieron al menos un día así. El valor objetivo de ozono para la protección de la vegetación **no se evalúa aquí**; el Ministerio lo da por superado en la zona Ribera en 2013 (hoja anual), de 2014 a 2017 y en 2019.
- **2025, el último año completo, frente a la UE 2030 (todavía no exigible):** se superarían dos límites anuales: el de NO2 en Pamplona – Milagrosa (1 de 11 estaciones evaluables) y el de PM2,5 en Pamplona – Iturrama (13 µg/m³, mediciones aleatorias; 1 de 3). En las estaciones con medición continua no se observa ningún incumplimiento diario ni horario; el límite diario de PM2,5 no se evalúa en Pamplona – Iturrama (mediciones aleatorias; 9 de sus 113 muestras están por encima de 25 µg/m³). El valor objetivo de ozono para la salud (2023–2025) no se superaría y ningún día está por encima de un límite de CO.
- **2025 frente a las guías de la OMS (no vinculantes):** la guía anual la superan 5 de 11 estaciones en NO2, 3 de 11 en PM10 y las 3 estaciones evaluables en PM2,5. Tomando el percentil 99 de cada estación, la guía de 24 horas la superan 5 de 11 estaciones en NO2, 2 de 11 en PM10 (entre 1 y 5 según el método de cálculo) y las dos estaciones con medición continua de PM2,5, y ninguna en SO2 ni en CO; la guía de ozono de 8 horas, 7 de 10. La guía de ozono de temporada alta no se evalúa.
- **¿Está mejorando?** En conjuntos fijos de estaciones evaluables, el NO2 baja de 15,4 µg/m³ (media de 2011–2013) a 9,9 (2023–2025), 5 estaciones. El PM10 (4 estaciones) no muestra una mejora clara desde 2013: 15,0 de media en 2013–2015 y 14,5 en 2023–2025, con unas estaciones que bajan y otras que suben. La bajada anterior coincide con un cambio de referencia (AEMA en 2011–2012, Ministerio desde 2013) y no se puede atribuir a una mejora. Días de ozono sobre 120 µg/m³, media de tres años del trienio que termina en 2013 frente al que termina en 2025: Altsasu de 5 a 1, Funes de 31 a 9, Pamplona – Iturrama de 8 a 1, Tudela – Canraso de 43 a 8. Sin embargo, de enero a septiembre de 2026 hubo más días de ozono sobre 120 µg/m³ que en los mismos meses de 2025 (89 frente a 46 días-estación), la cifra más alta para esos meses desde 2015. Ninguno de estos conjuntos fijos incluye una estación de tráfico y ninguna estación tiene 15 años evaluables de PM2,5; en Pamplona – Iturrama, con el mismo método de muestreo, la media pasa de 7,4 µg/m³ (2016) a 13,1 (2025). No se controla el efecto del tiempo meteorológico.
- **¿Cuándo?** En 2011–2025, el NO2 es más alto en días laborables que en fin de semana, y en invierno que en verano, en las 14 estaciones que lo midieron. El ozono sobre 120 µg/m³ se concentra de abril a septiembre (1.102 de 1.156 días-estación), con julio como el mes con más (364).

### Medias anuales

Estaciones-año por encima del umbral anual, entre las que se pueden evaluar en los años completos 2011–2025 (al menos el 90 % de las horas y valores comparables, o mediciones aleatorias de PM2,5).

| Contaminante | Estaciones-año evaluables | Excluidas: datos insuficientes / sin corregir | RD 102/2011 | UE 2030 | OMS 2021 |
|---|---:|---:|---:|---:|---:|
| NO2 | 141 | 8 / 0 | 0 | 26 | 67 |
| PM10 | 125 | 9 / 15 | 0 | 8 | 50 |
| PM2,5 | 23 | 5 / 2 | 0 | 13 | 23 |
| SO2 | 100 | 9 / 0 | sin umbral anual | 0 | sin umbral anual |
| Benceno | 11 | 4 / 0 | 0 | 0 | sin umbral anual |

«Sin corregir» se aplica solo a las partículas: ninguna versión publicada de los datos reproduce la cifra oficial, o no hay cifra oficial con la que comparar (14 de los 15 casos de PM10) (ver [Partículas](#partículas-una-sola-serie-ajustada-a-las-cifras-oficiales)).

### Umbrales diarios y horarios

Años completos 2011–2025 salvo que se indique otra cosa.

- **RD 102/2011, límites diarios (PM10, SO2):** ninguna estación-año con más superaciones de las permitidas. Hay 296 días-estación de PM10 por encima de 50 µg/m³ y ninguno de SO2 por encima de 125 µg/m³.
- **UE 2030, límites diarios:** 12 estaciones-año con más superaciones de las permitidas (NO2 10, PM10 1, PM2,5 1). El CO no tiene ningún día por encima de 4 mg/m³. Ninguna observada en 2026 hasta el 30/09 (las partículas de 2026 no se evalúan). Las estaciones-año con mediciones aleatorias de PM2,5 no se evalúan frente a los límites diarios: en Pamplona – Iturrama en 2025, 9 de 113 muestras están por encima de 25 µg/m³.
- **OMS 2021, guías de corto plazo** (percentil 99 de cada estación-año por encima de la guía; de 24 horas salvo que se indique otra cosa): NO2 74 de 141 estaciones-año, PM10 44 de 125, PM2,5 10 de 10, SO2 2 de 100, CO 0 de 77; ozono de 8 horas, 109 de 119. Las mediciones aleatorias de PM2,5 no se usan para percentiles ni para contar días.
- **Valores límite horarios (NO2 200, SO2 350 µg/m³):** cuatro horas de toda la serie están por encima, y ninguna es un incumplimiento (ver [Horas por encima de un valor límite horario](#horas-por-encima-de-un-valor-límite-horario)).

La ausencia de superaciones observadas **no** prueba el cumplimiento en las estaciones-año a las que les faltan datos.

### Ozono y monóxido de carbono

Indicador: máximo diario de las medias móviles de 8 horas. El ozono se refiere a la protección de la salud humana.

| | RD 102/2011 | UE 2030 | OMS 2021 |
|---|---:|---:|---:|
| Pares estación × trienio de O3 por encima del valor objetivo para la salud (2013–2025) | 10 | 21 | sin valor objetivo |
| Pares de O3 sin ningún año válido | 5 | 5 | – |
| Días-estación de O3 por encima del umbral, 2011–2025 (120 / 120 / 100 µg/m³) | 1.156 | 1.156 | 6.259 |
| Lo mismo, enero–septiembre de 2025 | 46 | 46 | 279 |
| Lo mismo, enero–septiembre de 2026 | 89 | 89 | 439 |
| Estaciones-año de O3 por encima de la guía de 8 horas (percentil 99), 2011–2025 | – | – | 109 de 119 |
| Días-estación de CO por encima de 10 mg/m³ (8 horas), 2011–2025 | 0 | 0 | 0 |

Con la UE 2030, las estaciones que lo superan son Arguedas (2013–2014), Funes (2013–2017), Lesaka (2014–2015), Olite (2013–2016), Sangüesa (2013) y Tudela – Canraso (2013–2019). El valor más alto de CO es 2,2 mg/m³.

**Contraste oficial.** Con el RD 102/2011, el veredicto sobre el valor objetivo para la salud coincide con las evaluaciones anuales del Ministerio español en los 106 pares estación × periodo que ambos evalúan (media idéntica en 85, a ±1 día en 96). De los 10 pares por encima del objetivo, solo se pueden comprobar 5: esas evaluaciones no tienen ninguna fila de Arguedas y no incluyen a Olite antes de 2017, así que las superaciones de esas dos estaciones en los periodos afectados se apoyan únicamente en los datos de este proyecto. El informe del Ministerio de 2024 (p. 213) afirma que las únicas superaciones del objetivo para la salud de 2014–2024 ocurrieron en 2014 y 2015, en la zona Ribera.

### NO2 estación por estación

- Pamplona – Iturrama: media anual de 26,7 µg/m³ (2011) a 16,5 µg/m³ (2025).
- Pamplona – Rochapea: de 27,1 (2011) a 16,7 (2025).
- Pamplona – Plaza de la Cruz (tráfico, cerrada): de 39,6 (2011) a 28,1 (2019).
- Pamplona – Milagrosa (tráfico): de 30,1 (2021) a 27,3 (2025). Es la única estación por encima del límite anual de NO2 de la UE 2030 (20 µg/m³) en 2021–2025.

## Páginas del informe

Las capturas muestran la vista por defecto: RD 102/2011 y NO2.

### 1. Evolución

Una versión de cinco frases de la [respuesta corta](#respuesta-corta) (sus salvedades están en la página 4), media anual y umbral de cada estación, estaciones-año por encima del umbral o excluidas (por motivo), y enero–septiembre de 2025 frente a los mismos meses de 2026. Los años excluidos se marcan en las líneas: rombo gris para datos insuficientes y cuadrado naranja para las partículas sin corregir.

![Página de evolución](docs/img/page1-evolution.png)

### 2. Dónde

Ranking de estaciones para un año, desglose por tipo de estación y área (solo estaciones evaluables), las estaciones que quedan fuera ese año con el motivo, todas las superaciones de corto plazo y anuales de la referencia elegida, y el PM2,5 por estación (azul: mediciones aleatorias; gris: datos insuficientes; salmón: sin corregir).

![Página de dónde](docs/img/page2-where.png)

### 3. Cuándo

Hora del día en hora oficial, laborables frente a fines de semana, temporada, 2020 (resaltado) frente a 2019 y 2021, y las horas por encima de un valor límite horario con su hora UTC y oficial.

![Página de cuándo](docs/img/page3-when.png)

### 4. Ozono y CO

Ozono para la salud por estación (media de tres años en las referencias legales, percentil 99 en la guía de la OMS), días por encima del umbral de 8 horas por estación y año, enero–septiembre de 2025 frente a 2026, el CO máximo anual de 8 horas, y las salvedades y el detalle de la respuesta corta de la página 1.

![Página de ozono y CO](docs/img/page4-ozone-co.png)

## Fuentes de datos y atribución

| Datos | Editor | Licencia o condiciones de reutilización |
|---|---|---|
| *Calidad del aire: datos de las estaciones distribuidas por Navarra*, un conjunto de datos por año, 2011–2026 (datos horarios validados, hasta el 30/09/2026; descargados el 20/11/2026 y el 01/12/2026). [Open Data Navarra](https://datosabiertos.navarra.es) · [ejemplo de 2025 en datos.gob.es](https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025) | Comunidad Foral de Navarra | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| *Red de control de la calidad del aire* ([shapefile de estaciones](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip)) | Comunidad Foral de Navarra (IDENA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Series de PM10 y PM2,5 notificadas por España: [Air Quality Download Service](https://eeadmz1-downloads-webapp.azurewebsites.net/) (series verificadas y datos históricos de AirBase; descargadas el 01/12/2026) | Agencia Europea de Medio Ambiente (AEMA) | [CC BY 4.0, con la AEMA reconocida como fuente original](https://www.eea.europa.eu/en/legal-notice) |
| [Evaluaciones anuales de la calidad del aire](https://www.miteco.gob.es/en/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/evaluacion-y-datos-de-calidad-del-aire/datos/historico_calidad_aire.html), usadas para elegir y comprobar las series de partículas y para comprobar el ozono (descargadas el 01/12/2026) | Ministerio para la Transición Ecológica y el Reto Demográfico | [Reutilización permitida citando la fuente](https://www.miteco.gob.es/es/atencion-al-ciudadano/aviso-legal.html) |

Parte de los valores de PM10 y PM2,5 proceden de la Agencia Europea de Medio Ambiente. Los datos han sido transformados por el autor de este proyecto; ninguna de estas instituciones lo respalda. Clasificación de las estaciones históricas Arguedas y Plaza de la Cruz: Ministerio de Agricultura de España, *Anuario de Estadística 2009*.

**Cambios hechos sobre los datos originales:**

- Etiquetas horarias desplazadas del final al inicio del intervalo.
- Eliminadas las filas duplicadas exactas; descartadas las claves con valores en conflicto.
- PM10 y PM2,5: una serie por estación y año, tomada de los ficheros de Navarra o de la AEMA, con el origen anotado en cada valor. En algunos años de PM2,5 se usan mediciones aleatorias diarias de la AEMA para la media anual.
- Nombres de estaciones y contaminantes armonizados; ficheros en formato ancho convertidos a una fila por medición.
- Agregaciones diarias, de 8 horas, anuales, de percentiles y de cumplimiento calculadas por este proyecto.

**Fuentes de los umbrales:** [RD 102/2011](https://www.boe.es/eli/es/rd/2011/01/28/102) (valores según la tabla de aragonaire.aragon.es); [Directiva (UE) 2024/2881](http://data.europa.eu/eli/dir/2024/2881/oj), con la tabla comparativa del *Air quality status report 2025* de la Agencia Europea de Medio Ambiente; guías mundiales de calidad del aire de la OMS de 2021, tabla 3.26 ([NCBI Bookshelf NBK574591](https://www.ncbi.nlm.nih.gov/books/NBK574591/)).

## Modelo de datos

Un esquema en estrella en modo Import. Todas las relaciones son de varios a uno con filtrado en una sola dirección.

```mermaid
erDiagram
    DimFecha ||--o{ FactMedicion : Fecha
    DimHora ||--o{ FactMedicion : HoraOficial
    DimEstacion ||--o{ FactMedicion : Estacion
    DimContaminante ||--o{ FactMedicion : Contaminante
    DimFecha ||--o{ FactMaximo8h : Fecha
    DimEstacion ||--o{ FactMaximo8h : Estacion
    DimContaminante ||--o{ FactMaximo8h : Contaminante
    DimFecha ||--o{ FactMuestreo : Fecha
    DimEstacion ||--o{ FactMuestreo : Estacion
    DimContaminante ||--o{ FactMuestreo : Contaminante
    DimContaminante ||--o{ Umbrales : Contaminante
```

| Tabla | Filas | Contenido |
|---|---:|---|
| `FactMedicion` | 8.621.380 | Un valor horario por estación, fecha, hora (UTC) y contaminante, con su origen |
| `FactMaximo8h` | 83.255 | Máximo diario de la media de 8 horas de O3 y CO, con la validez del año (tabla calculada DAX) |
| `FactMuestreo` | 1.389 | Mediciones aleatorias diarias de PM2,5 usadas en algunas medias anuales |
| `HorasSobreLimite` | 4 | Horas por encima de un valor límite horario, en UTC y hora oficial (tabla calculada DAX, sin relaciones) |
| `DimFecha` | 5.844 | Calendario 2011–2026, temporada, tipo de día, marca de año completo |
| `DimHora` | 24 | Hora oficial y franja horaria |
| `DimEstacion` | 14 | Nombre, municipio, tipo, área |
| `DimContaminante` | 12 | Nombre, unidad, grupo (µg/m³ salvo el CO en mg/m³) |
| `Umbrales` | 38 | Umbrales por contaminante, referencia, indicador y años de vigencia |
| `_Medidas` | 0 | Contiene las 56 medidas DAX (24 de ellas auxiliares ocultas para el informe) |

Los datos se transforman en Power Query; las dos tablas calculadas son las excepciones. Las concentraciones solo se exponen mediante medidas.

## Decisiones clave

### Partículas: una sola serie, ajustada a las cifras oficiales

Los ficheros de Navarra contienen PM10 (y desde 2025, PM10R) que durante muchos años difieren de las cifras oficiales, que aplican un factor de corrección por estación y año. Para cada estación y año el proyecto usa la versión (PM10 de Navarra, PM10R de Navarra o la serie de la AEMA) que reproduce la cifra oficial: la media anual del Ministerio y, en PM10, su número de días por encima de 50 µg/m³. Cuando el Ministerio publica una cifra, prevalece sobre la AEMA; para 2011–2012 sin cifra del Ministerio, la referencia es la serie que España envió a la AEMA (media entera igual, días con un margen de ±1). No se estima ningún factor de corrección. La misma regla se aplica al PM2,5.

| Origen de la serie horaria (estaciones-año) | PM10 | PM2,5 |
|---|---:|---:|
| Ficheros de Navarra (PM10 o PM2,5) | 36 | 13 |
| Ficheros de Navarra, PM10R | 15 | – |
| AEMA | 83 | 2 |
| Sin corregir (nada reproduce la cifra, o no hay ninguna con la que comparar) | 15 | 3 |
| No contrastado (2026) | 11 | 2 |

Los dos últimos grupos se muestran, pero no entran en ningún recuento de cumplimiento, salvo cuando las mediciones aleatorias sustituyen a la serie horaria (más abajo). En tres casos el Ministerio y la AEMA discrepan y la serie horaria queda sin corregir: PM10 de Altsasu 2017, PM2,5 de Iturrama 2014 y PM2,5 de Sangüesa 2012. La elección queda anotada en `data/ref/particulas_version.csv`.

**Mediciones aleatorias de PM2,5.** En 13 estaciones-año de PM2,5 (Pamplona – Iturrama 2013 y 2016–2025, Altsasu 2022 y Leitza 2022) ninguna serie horaria reproduce la cifra oficial, pero las mediciones aleatorias diarias notificadas a la AEMA sí. Se usan solo para la media anual, como hace el Ministerio, y no para contar días ni para percentiles. El RD 102/2011 (anexo V, apartado I.c) permite las mediciones aleatorias para las partículas si su incertidumbre cumple el 25 %, la cobertura temporal supera la de las mediciones indicativas (14 % para las partículas) y el muestreo se reparte de manera uniforme a lo largo del año. La cobertura aquí es del 15–33 %. Iturrama tiene muestras en los doce meses; Altsasu y Leitza 2022 siguen ocho semanas repartidas de febrero a diciembre. La incertidumbre del 25 % no se puede comprobar con estos datos: se apoya en que la evaluación oficial las usa. La lista está en `data/ref/pm25_muestreo.csv`.

**Pamplona – Milagrosa, PM10, 2020** se mantiene como datos insuficientes (27 % de las horas, media de 14 µg/m³), aunque el Ministerio la usa como medición indicativa. No es un muestreo aleatorio repartido en el año: la estación empezó el 18 de septiembre, así que solo están cubiertos los últimos meses, y el anexo V exige una distribución uniforme. Incluirla no añadiría ninguna superación.

### Hora

El Gobierno de Navarra indica que los datos de las estaciones se muestran en [hora solar](https://www.navarra.es/es/calidaddelaire/estaciones/ayuda-de-interpretacion), una hora menos que la oficial en invierno y dos en verano, es decir, UTC; las series de la AEMA (UTC+1) coinciden con ese desfase. Las fechas, las medias diarias y la división entre laborable y fin de semana están en UTC. El perfil horario usa la hora oficial. Los indicadores de 8 horas usan la Hora de Europa Central (UTC+1), que el RD 102/2011 exige para el ozono; el CO usa la misma base.

Las hojas anuales del Ministerio (2013–2025) indican que todos los estadísticos usan UTC, excepto el AOT40. Este proyecto mantiene la Hora de Europa Central; calcular el ozono en UTC (sin cambiar la validez de los años) daría:

| Cifra de ozono | Hora de Europa Central (usada) | UTC (Ministerio) |
|---|---:|---:|
| Pares de trienio por encima del valor objetivo para la salud, RD 102/2011 | 10 | 10 |
| Lo mismo, UE 2030 | 21 | 19 |
| Días-estación por encima de 120 µg/m³, 2011–2025 | 1.156 | 1.130 |
| Días-estación por encima de 100 µg/m³, 2025 | 279 | 271 |
| Estaciones-año por encima de la guía de 8 horas de la OMS (percentil 99) | 109 | 108 |

### Validez, redondeo y recuento

- Una media diaria necesita al menos 18 horas de datos.
- Una media anual necesita al menos el 90 % de las horas del año civil (ozono: un año válido según el RD 102/2011; mediciones aleatorias de PM2,5: ver arriba). Las estaciones-año por debajo son *datos insuficientes*. Cada estación-año excluida tiene un solo motivo; «sin corregir» tiene prioridad.
- El cumplimiento se evalúa por estación y año civil, nunca sobre una media de la red.
- Los valores se redondean una sola vez, justo antes de comparar, a los decimales del valor legal (Decisión 2011/850/UE, anexo I.A.2). La columna «% del umbral» no se redondea, así que un valor ligeramente por encima del 100 % puede seguir cumpliendo.
- Cuando se aplican varios valores, el orden es valor límite, después valor objetivo y después guía. Se excluyen los umbrales de alerta y de información.
- 2026 es parcial. Nunca entra en los recuentos anuales. En las medidas diarias y horarias sí cuenta para los contaminantes distintos de las partículas, porque un día o un incumplimiento observado es real; el informe muestra años completos, salvo las comparaciones enero–septiembre y la tabla de horas por encima de un valor límite, que cubre toda la serie.

La regla oficial no cuenta las horas perdidas por calibración y mantenimiento. Los datos no permiten hacer esa distinción, así que el criterio del 90 % usado aquí es más estricto que el oficial.

### Guías de corto plazo de la OMS: percentil 99

Las guías de la OMS de 2021 definen los niveles de 24 horas y el de ozono de 8 horas como un percentil 99, «3–4 días de superación al año» (tabla 0.1, nota a). Una estación-año está por encima de la guía cuando el percentil 99 de sus valores diarios, redondeado a los decimales de la guía, la supera. El percentil es el valor de la posición 0,99 × N redondeada, en orden ascendente. Necesita un año válido (ozono: regla del RD 102/2011; resto: 90 % de las horas y valores comparables).

La OMS no fija un método de cálculo, y la elección importa:

| Método | Estaciones-año por encima (de 572) | Veredictos que cambian |
|---|---:|---:|
| Posición 0,99 N redondeada (la usada aquí) | 239 | – |
| Posición 0,99 N redondeada hacia arriba | 247 | 8 |
| Interpolación lineal, inclusiva (Excel, DAX `PERCENTILE.INC`) | 241 | 12 |
| Interpolación lineal, exclusiva (`PERCENTILE.EXC`) | 256 | 17 |
| Más de 3 días por encima de la guía | 247 | 8 |
| Más de 4 días por encima de la guía | 229 | 10 |

En 2025, el número de estaciones por encima es el mismo con los seis métodos para el NO2 y el PM2,5, y varía en PM10 entre 1 y 5 y en ozono entre 7 y 8.

Guías de corto plazo de ediciones anteriores que el documento de 2021 mantiene como válidas (tabla 0.2): NO2 de 1 hora 200 µg/m³, SO2 de 10 minutos 500 µg/m³, CO de 8 horas 10, de 1 hora 35 y de 15 minutos 100 mg/m³. El informe evalúa la de CO de 8 horas frente al máximo diario y menciona la de NO2 de 1 hora para las tres horas por encima de 200 µg/m³.

### Indicadores de 8 horas

- Una media de 8 horas necesita 6 horas y se asigna al día en que termina; un máximo diario necesita 18 medias.
- Año de ozono válido según el RD 102/2011: al menos 5 de los 6 meses de abril a septiembre, cada uno con 27 máximos diarios válidos y el 90 % de las horas de 8:00 a 20:00. Según la UE 2030: el 85 % de las horas en el año, en abril–septiembre y en octubre–marzo.
- El valor objetivo de ozono para la salud promedia los días de superación de los años válidos de un periodo de tres años (al menos uno), tenga o no la estación datos en el último año (el Ministerio también publica esos periodos), empezando por el periodo que termina en 2013 porque los datos empiezan en 2011. Permitidos: 25 días (RD 102/2011), 18 (UE 2030).
- CO: año válido con el 90 % de las horas; no se permite ninguna superación.

### Efecto composición

La red cambia con el tiempo (de 9 a 11 estaciones; 11 en 2020 y desde 2023), así que una media de la red puede moverse solo porque entran y salen estaciones. Las tendencias se leen por estación o con un conjunto fijo. Para la respuesta corta, los conjuntos fijos los define este proyecto, por contaminante:

- NO2 y PM10, estaciones evaluables en todos los años 2011–2025. NO2: Funes, Iturrama, Olite, Rochapea y Tudela – Canraso. PM10: Funes, Rochapea, Sangüesa y Tudela – Canraso.
- Ozono, estaciones con los tres años válidos en los dos periodos 2011–2013 y 2023–2025: Altsasu, Funes, Iturrama y Tudela – Canraso. Exigir los 15 años dejaría solo a Funes.

La comparación marzo–junio de 2019/2020 usa otro conjunto fijo de nueve estaciones. Los gráficos «por tipo» y «por área» promedian las estaciones evaluables de un año y no son comparables entre años.

Plaza de la Cruz se trasladó a Felisa Munárriz (Milagrosa), a un sitio con más tráfico; se mantienen como dos series separadas.

### Horas por encima de un valor límite horario

Las cuatro son de Pamplona – Plaza de la Cruz. Son datos oficiales validados y se mantienen.

| Contaminante | Valor (µg/m³) | Inicio, UTC | Inicio, hora oficial |
|---|---:|---|---|
| SO2 | 464 | 05/02/2011 22:00 | 05/02/2011 23:00 |
| NO2 | 221 | 07/04/2017 06:00 | 07/04/2017 08:00 |
| NO2 | 205 | 07/04/2017 20:00 | 07/04/2017 22:00 |
| NO2 | 202 | 22/04/2017 22:00 | 23/04/2017 00:00 |

Ninguna es un incumplimiento del RD 102/2011 ni de la UE 2030: las horas permitidas al año son 18 para el NO2 con el RD 102/2011 y 3 con la UE 2030, y 24 y 3 para el SO2. Aparte, tres horas de ozono en Tudela – Canraso el 11/07/2013 (14:00–17:00 UTC) están por encima del umbral de información (180 µg/m³), que es un aviso a la población y no un límite; ninguna está por encima del umbral de alerta (240).

## Limitaciones

- **No evaluado:** el valor objetivo y el objetivo a largo plazo de ozono para la vegetación (AOT40), el cumplimiento del objetivo a largo plazo para la salud del RD 102/2011 (solo se cuentan los días por encima de 120 µg/m³), el objetivo a largo plazo de ozono para la salud de la UE, la guía de ozono de temporada alta de la OMS, los niveles críticos de SO2 y NOx para la vegetación, los umbrales de alerta e información, y los metales y el benzo(a)pireno (no están en los datos). Las hojas anuales del Ministerio marcan además el objetivo de vegetación como superado en 2013 en Funes y Tudela; dos filas de 2022 (Funes y Altsasu) figuran como superadas con valores inferiores al objetivo, en contra de la hoja de zonas del mismo fichero, y no se citan.
- **Clasificación de las estaciones.** Las hojas del Ministerio clasifican Funes y Tudela – Canraso como industriales rurales; este proyecto mantiene la clasificación de IDENA (fondo rural). Lesaka no tiene clasificación oficial. La asignación oficial de estaciones a zonas de calidad del aire no se usa.
- Las **aportaciones naturales** (como el polvo sahariano) no se descuentan, aunque la normativa lo permite en las evaluaciones oficiales.
- Los valores de partículas se contrastan sobre agregados (media anual y días por encima de 50), lo que no garantiza que sean idénticos hora a hora. Las estaciones-año sin referencia no se evalúan.
- **El incumplimiento diario no exige cobertura anual.** Una superación vista con datos parciales es real, pero cero superaciones no prueban nada cuando faltan datos.
- Ninguna medida evalúa el incumplimiento horario; las cuatro horas anteriores se comparan con el número permitido en el texto.
- Las estaciones-año sin ningún dato no se cuentan como insuficientes: no se puede saber si la estación medía ese contaminante.
- La precisión usada al redondear, el método del percentil y algunas lecturas de las reglas de validez son interpretación de este proyecto.
- Los ficheros anuales no declaran su base horaria; se apoya en la página del Gobierno citada arriba y en la coincidencia con las series de la AEMA. Los ficheros de origen pierden una hora por estación en el cambio de hora de marzo.
- El portal de Navarra no publica enero–septiembre de 2020 de Plaza de la Cruz; solo está disponible su PM10, de la AEMA.
- La cobertura de PM2,5 está fragmentada: pocas estaciones, en periodos distintos.
- Los días laborables son de lunes a viernes; los festivos no se separan. Las temporadas siguen los meses naturales.
- No hay datos de meteorología ni de tráfico, así que no se hacen afirmaciones causales, tampoco sobre 2020.
- Seleccionar un dato en un gráfico o en una tabla no filtra los demás visuales, para que sus avisos de tabla vacía sigan siendo ciertos; los segmentadores sí filtran. Los gráficos de barras y el de líneas mensual quedan en blanco, sin aviso, cuando no hay datos.
- El informe se comprobó con consultas y capturas; el uso interactivo (hacer clic en segmentadores y gráficos) no se probó a mano.

## Abrir y reproducir

Estos pasos salen de una reproducción desde un clon limpio el 2 de diciembre de 2026; lo que no se probó está señalado. Todos los comandos son para PowerShell.

### 1. Clonar

```powershell
git clone https://github.com/pablooiiribarren/navarra-air-quality-powerbi.git
cd navarra-air-quality-powerbi
```

Ejecuta todos los comandos siguientes desde esta carpeta (la raíz del repositorio).

### 2. Entorno de Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- Si `pip` falla con `CERTIFICATE_VERIFY_FAILED` (visto con pip 24.0), ejecuta `python -m pip install --use-feature=truststore -r requirements.txt`.
- Si PowerShell se niega a ejecutar `Activate.ps1`, ejecuta `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` en esa ventana y vuelve a intentarlo (no probado: el equipo de la prueba ya permitía los scripts).

### 3. Descargar los datos

```powershell
python script/download_data.py     # Ficheros horarios de Navarra -> data/raw/
python script/download_eea.py      # Series de partículas de la AEMA -> data/eea/
python script/download_miteco.py   # Evaluaciones del Ministerio -> data/miteco/
python script/elegir_particulas.py # Tablas de partículas -> data/ref/particulas_version.csv, pm25_muestreo.csv
```

- **El primer comando es lento:** los 160 ficheros de Navarra tardaron 42 minutos en la prueba. Los otros tres tardaron menos de un minuto en total.
- **El portal de Navarra puede fallar con algunos ficheros** (errores 502/503). El script termina entonces con `INCOMPLETE` y código de salida 1. Ejecuta de nuevo el mismo comando: solo descarga lo que falta. Sigue cuando diga `Complete`.
- **Comprueba que has obtenido los mismos datos.** Los scripts reescriben cada `manifest.csv` con tu fecha de descarga, así que compara las huellas SHA-256 con las publicadas:

  ```powershell
  foreach ($d in 'raw', 'eea', 'miteco') {
    $published = git show "HEAD:data/$d/manifest.csv" | ConvertFrom-Csv
    $local = Import-Csv "data/$d/manifest.csv"
    "$d : $($local.Count) files, $(@(Compare-Object $published $local -Property filename, sha256).Count) differences"
  }
  ```

  Resultado esperado: 160, 38 y 15 ficheros con 0 diferencias. Una diferencia significa que el editor revisó o añadió datos, y las cifras pueden cambiar.

Los scripts de descarga verifican los certificados TLS con el almacén de certificados del sistema operativo (mediante `truststore`). La verificación no se desactiva nunca.

El fichero de referencia de estaciones `data/ref/estaciones.csv` está incluido, así que no hace falta nada más. Para reconstruirlo, descarga el [shapefile de IDENA](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip), descomprímelo en `data\ref\estaciones\` y ejecuta:

```powershell
python script/estaciones_shp_a_csv.py data/ref/estaciones/POLUCI_Sym_CalidadAire.shp data/ref/estaciones.csv
```

### 4. Apuntar el modelo a tu copia de los datos

Abre `powerbi\calidad_aire_navarra.pbip` en Power BI Desktop. El modelo se abre vacío, porque los datos importados no se guardan en el repositorio.

El parámetro de Power Query `RutaRaw` contiene la ruta absoluta de la carpeta `data\raw\` y viene con la ubicación del autor (`C:\DATA\datoscalidaddelaire\data\raw\`). Cámbialo:

- En Power BI Desktop: *Home → Transform data* (la **flecha** bajo el botón) *→ Edit parameters*, y pon en `RutaRaw` la ruta completa de la carpeta `data\raw\` de tu clon. Con Desktop en español: *Inicio → flecha de Transformar datos → Editar parámetros*. Aplica los cambios si Desktop lo pide.
- O bien, antes de abrir el proyecto, edita la primera línea de `powerbi/calidad_aire_navarra.SemanticModel/definition/expressions.tmdl` y sustituye solo la ruta entre comillas.

La ruta debe terminar en `raw\` con la barra invertida final, y las carpetas `ref\` y `eea\` se leen de su carpeta superior (`data\`), así que mantén la estructura del repositorio.

### 5. Actualizar todo el modelo

Pulsa **Home → Refresh** (*Inicio → Actualizar*) y espera a que termine (unos 5 minutos en la prueba).

- **Aplicar el nuevo parámetro no es suficiente.** Solo carga las consultas que usan `RutaRaw` y deja `DimFecha`, `DimHora`, `DimContaminante` y `Umbrales` vacías.
- Para comprobar que se ha cargado todo, abre la vista de tabla: `FactMedicion` tiene 8.621.380 filas, `DimFecha` 5.844 y `Umbrales` 38.
- Si Power BI pide niveles de privacidad, elige *Organizational* (De la organización); la actualización no avanza hasta que se responde al diálogo. No apareció en la última prueba.
- No hace falta guardar. Guardar desde Power BI Desktop reescribe muchos ficheros del proyecto, y Git los mostrará como modificados.

Si descargas datos más recientes, actualiza también el parámetro `FechaUltimoDato` (aquí 30/09/2026).

## Comprobar las cifras

`script/verify.py` recalcula las cifras y los avisos de tabla vacía del informe a partir de consultas directas sobre `FactMedicion` y `FactMuestreo` (incluidos los indicadores de 8 horas, desde los valores horarios, y los percentiles) y las compara con las medidas, para todas las combinaciones de los segmentadores. También recalcula las cifras escritas en los textos fijos del informe y en el README en inglés, comprueba que `README.es.md` tiene las mismas secciones y cifras, y contrasta el objetivo de ozono para la salud con las hojas del Ministerio.

Antes de ejecutarlo:

- El proyecto está abierto en Power BI Desktop y **actualizado por completo** (paso 5), y es la única ventana de Power BI Desktop (si no, añade `-Port <port>` al segundo comando).
- El entorno virtual está activo y los datos, descargados.
- **ADOMD.NET** está instalado. `script/q_tsv.ps1` busca `C:\Program Files\Microsoft.NET\ADOMD.NET\160\Microsoft.AnalysisServices.AdomdClient.dll`; si el tuyo está en otro sitio, añade `-AdomdPath <path to the DLL>`. Consulta la página de [bibliotecas cliente](https://learn.microsoft.com/en-us/analysis-services/client-libraries) de Microsoft, que ahora recomienda el paquete NuGet `Microsoft.AnalysisServices.AdomdClient` en lugar del instalador de Windows (la vía de NuGet no se ha probado con este script).

Desde la raíz del repositorio, con una carpeta de trabajo fuera del repositorio:

```powershell
python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report $env:TEMP\verif
.\script\q_tsv.ps1 -QueryFile $env:TEMP\verif\queries.txt -OutDir $env:TEMP\verif
python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report $env:TEMP\verif
```

Tarda menos de un minuto. Con los mismos datos, el último comando termina con `diferencias: 0` y `Textos: 79 de 79 coinciden`. No comprueba el dibujo (colores, marcadores, disposición) ni las afirmaciones tomadas del informe en PDF del Ministerio de 2024.

## Licencia

El código, las definiciones del modelo semántico y del informe de Power BI, y la documentación escrita para este proyecto se publican bajo la [licencia MIT](LICENSE).

La licencia MIT **no** cubre el material de terceros, que conserva sus propias condiciones (ver [Fuentes de datos y atribución](#fuentes-de-datos-y-atribución)):

- los datos, y todo lo derivado de ellos: las tablas de `data/ref/` (metadatos de estaciones de IDENA; selecciones de series de partículas construidas a partir de datos de Navarra, la AEMA y el Ministerio), las cifras citadas en la documentación y en el informe, y las capturas de `docs/img/`. Los datos de Navarra, IDENA y la AEMA son CC BY 4.0; el Ministerio permite la reutilización citando la fuente;
- los textos legales y de las guías citados en la documentación;
- el fichero del tema base que Power BI Desktop incluye en `powerbi/calidad_aire_navarra.Report/StaticResources/SharedResources/`, que pertenece a Microsoft.

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `powerbi/` | Proyecto de Power BI: modelo semántico (TMDL) e informe (PBIR) |
| `script/` | Scripts de descarga, selección de partículas, perfilado, conversión de estaciones y verificación del informe |
| `data/` | Manifiestos de descarga (`raw/`, `eea/`, `miteco/`) y tablas de referencia (`ref/`); los ficheros descargados no se versionan |
| `requirements.txt` | Dependencias de Python de los scripts |
| `LICENSE` | Licencia MIT para el código (los datos conservan sus condiciones) |
| `docs/estado_proyecto.md` | Registro del proyecto con decisiones y validaciones (español) |
| `docs/brief_informe.md` | Brief original de diseño del informe (español) |
| `docs/img/` | Capturas del informe |
