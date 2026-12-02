# Air quality in Navarre, 2011–2026 (Power BI)

**English** · [Español](README.es.md)

## Requirements

- **Windows** (tested on Windows 11).
- **Power BI Desktop** (tested with 2.160.1151.0, Microsoft Store version).
- **Python 3.11** (tested with 3.11.9) and **Git**.
- **Internet connection** to get the packages and download the data.
- **Disk space:** about 400 MB in total: some 100 MB of downloaded data, 235 MB of Python virtual environment and 35 MB of Power BI data cache.
- **ADOMD.NET**, only for `script/verify.py` (see [Check the figures](#check-the-figures)).

Step-by-step instructions are in [Open and reproduce](#open-and-reproduce).

## About

An independent Power BI project built on the open data of the air quality network of Navarre (Spain). It is not an official publication and is not endorsed by any public body. The report is in Spanish; this README is in English.

## The question

> Does the air in Navarre meet the legal limits and the WHO recommendations? Where and when does it not, and is it improving?

Three references are compared, one at a time, with a single-select slicer:

| Reference | What it is |
|---|---|
| RD 102/2011 | Spanish law in force during the whole period |
| UE 2030 | Limits and target values of Directive (EU) 2024/2881, applied here to past years as a benchmark |
| OMS 2021 | WHO air quality guidelines (not binding) |

## Short answer

- **Spanish law (RD 102/2011):** no breach of a limit value is observed in the data that can be assessed. In ozone, the project's data show the **target value for the protection of health** exceeded at Funes (three-year periods ending 2013–2014), Olite (2013–2016), Tudela – Canraso (2013–2015) and Arguedas (the period ending 2014, resting on a single valid year, 2012, at a station closed in 2013), and at no station from the period ending 2017 onwards. The official assessment allows only 5 of those 10 station × period pairs to be checked (Funes and Tudela – Canraso), and agrees; it does not include Arguedas, or Olite before 2017, and records no exceedance after 2015. The **long-term objective for health** (no day above 120 µg/m³ in a calendar year, no date set) is not met: in 2025, 7 of 10 stations had at least one such day. The ozone target value for the protection of vegetation is **not assessed here**; the Ministry reports it as exceeded in the Ribera zone in 2013 (annual spreadsheet), from 2014 to 2017 and in 2019.
- **2025, the last complete year, against EU 2030 (not yet enforceable):** two annual limits would be exceeded: NO2 at Pamplona – Milagrosa (1 of 11 assessable stations) and PM2.5 at Pamplona – Iturrama (13 µg/m³, random measurements; 1 of 3). At the stations with continuous measurements no daily or hourly non-compliance is observed; the daily PM2.5 limit is not assessed at Pamplona – Iturrama (random measurements; 9 of its 113 samples are above 25 µg/m³). The ozone target value for health (2023–2025) would not be exceeded and no day is above a CO limit.
- **2025 against the WHO guidelines (not binding):** the annual guideline is exceeded by 5 of 11 stations for NO2, 3 of 11 for PM10 and all 3 assessable stations for PM2.5. Taking the 99th percentile of each station, the 24-hour guideline is exceeded by 5 of 11 stations for NO2, 2 of 11 for PM10 (between 1 and 5 depending on the calculation method) and both stations with continuous PM2.5 measurements, and by none for SO2 or CO; the 8-hour ozone guideline by 7 of 10. The peak-season ozone guideline is not assessed.
- **Is it improving?** On fixed sets of assessable stations, NO2 falls from 15.4 µg/m³ (mean of 2011–2013) to 9.9 (2023–2025), 5 stations. PM10 (4 stations) shows no clear improvement since 2013: 15.0 on average in 2013–2015 and 14.5 in 2023–2025, with some stations going down and others up. The earlier fall coincides with a change of reference (EEA in 2011–2012, Ministry from 2013) and cannot be attributed to an improvement. Ozone days above 120 µg/m³, three-year average of the period ending 2013 against the one ending 2025: Altsasu from 5 to 1, Funes from 31 to 9, Pamplona – Iturrama from 8 to 1, Tudela – Canraso from 43 to 8. However, January–September 2026 had more ozone days above 120 µg/m³ than the same months of 2025 (89 against 46 station-days), the highest figure for those months since 2015. None of these fixed sets includes a traffic station and no station has 15 assessable years of PM2.5; at Pamplona – Iturrama, with the same sampling method, the mean goes from 7.4 µg/m³ (2016) to 13.1 (2025). The effect of the weather is not controlled for.
- **When?** In 2011–2025, NO2 is higher on weekdays than at weekends, and in winter than in summer, at all 14 stations that measured it. Ozone above 120 µg/m³ is concentrated from April to September (1,102 of 1,156 station-days), with July as the highest month (364).

### Annual means

Station-years above the annual threshold, among those that can be assessed in the complete years 2011–2025 (at least 90 % of the hours and comparable values, or random PM2.5 measurements).

| Pollutant | Assessable station-years | Excluded: insufficient data / not corrected | RD 102/2011 | EU 2030 | WHO 2021 |
|---|---:|---:|---:|---:|---:|
| NO2 | 141 | 8 / 0 | 0 | 26 | 67 |
| PM10 | 125 | 9 / 15 | 0 | 8 | 50 |
| PM2.5 | 23 | 5 / 2 | 0 | 13 | 23 |
| SO2 | 100 | 9 / 0 | no annual threshold | 0 | no annual threshold |
| Benzene | 11 | 4 / 0 | 0 | 0 | no annual threshold |

"Not corrected" applies to particles only: no published version of the data reproduces the official figure, or there is no official figure to compare with (14 of the 15 PM10 cases) (see [Particles](#particles-one-series-matched-to-the-official-figures)).

### Daily and hourly thresholds

Complete years 2011–2025 unless stated.

- **RD 102/2011, daily limits (PM10, SO2):** no station-year with more exceedances than allowed. There are 296 station-days of PM10 above 50 µg/m³ and none of SO2 above 125 µg/m³.
- **EU 2030, daily limits:** 12 station-years with more exceedances than allowed (NO2 10, PM10 1, PM2.5 1). CO has no day above 4 mg/m³. None observed in 2026 up to 30/09 (particles of 2026 are not assessed). Station-years with random PM2.5 measurements are not assessed against daily limits: at Pamplona – Iturrama in 2025, 9 of 113 samples are above 25 µg/m³.
- **WHO 2021, short-term guidelines** (99th percentile of each station-year above the guideline; 24-hour unless stated): NO2 74 of 141 station-years, PM10 44 of 125, PM2.5 10 of 10, SO2 2 of 100, CO 0 of 77; 8-hour ozone, 109 of 119. Random PM2.5 measurements are not used for percentiles or day counts.
- **Hourly limit values (NO2 200, SO2 350 µg/m³):** four hours in the whole series are above them, none of them a breach (see [Hours above an hourly limit value](#hours-above-an-hourly-limit-value)).

An absence of observed exceedances is **not** proof of compliance for station-years with missing data.

### Ozone and carbon monoxide

Indicator: daily maximum of the 8-hour moving means. Ozone refers to the protection of human health.

| | RD 102/2011 | EU 2030 | WHO 2021 |
|---|---:|---:|---:|
| O3 station × three-year pairs above the health target value (2013–2025) | 10 | 21 | no target value |
| O3 pairs without any valid year | 5 | 5 | – |
| O3 station-days above the threshold, 2011–2025 (120 / 120 / 100 µg/m³) | 1,156 | 1,156 | 6,259 |
| The same, January–September 2025 | 46 | 46 | 279 |
| The same, January–September 2026 | 89 | 89 | 439 |
| O3 station-years above the 8-hour guideline (99th percentile), 2011–2025 | – | – | 109 of 119 |
| CO station-days above 10 mg/m³ (8-hour), 2011–2025 | 0 | 0 | 0 |

Under EU 2030 the exceeding stations are Arguedas (2013–2014), Funes (2013–2017), Lesaka (2014–2015), Olite (2013–2016), Sangüesa (2013) and Tudela – Canraso (2013–2019). The highest CO value is 2.2 mg/m³.

**Official contrast.** With RD 102/2011, the verdict on the health target value matches the annual assessments of the Spanish Ministry in all 106 station × period pairs that both assess (mean identical in 85, within ±1 day in 96). Of the 10 pairs above the target, only 5 can be checked: those assessments have no row for Arguedas and do not include Olite before 2017, so the exceedances of those two stations in the periods concerned rest on this project's data only. The Ministry's 2024 report (p. 213) states that the only health target exceedances of 2014–2024 happened in 2014 and 2015, in the Ribera zone.

### NO2 station by station

- Pamplona – Iturrama: annual mean from 26.7 µg/m³ (2011) to 16.5 µg/m³ (2025).
- Pamplona – Rochapea: from 27.1 (2011) to 16.7 (2025).
- Pamplona – Plaza de la Cruz (traffic, closed): from 39.6 (2011) to 28.1 (2019).
- Pamplona – Milagrosa (traffic): from 30.1 (2021) to 27.3 (2025). It is the only station above the EU 2030 annual NO2 limit (20 µg/m³) in 2021–2025.

## Report pages

The screenshots show the default view: RD 102/2011 and NO2.

### 1. Evolution

A five-sentence version of the [short answer](#short-answer) (its caveats are on page 4), annual mean and threshold for each station, station-years above the threshold or excluded (by reason), and January–September 2025 against the same months of 2026. Excluded years are marked on the lines: grey diamond for insufficient data, orange square for particles that are not corrected.

![Evolution page](docs/img/page1-evolution.png)

### 2. Where

Station ranking for one year, breakdown by station type and area (assessable stations only), the stations left out that year with the reason, all short-term and annual exceedances of the chosen reference, and PM2.5 by station (blue: random measurements; grey: insufficient data; salmon: not corrected).

![Where page](docs/img/page2-where.png)

### 3. When

Hour of day in official time, weekdays against weekends, season, 2020 (highlighted) against 2019 and 2021, and the hours above an hourly limit value with their UTC and official times.

![When page](docs/img/page3-when.png)

### 4. Ozone and CO

Ozone for health by station (three-year average for the legal references, 99th percentile for the WHO guideline), days above the 8-hour threshold by station and year, January–September 2025 against 2026, the annual maximum 8-hour CO, and the caveats and detail behind the short answer of page 1.

![Ozone and CO page](docs/img/page4-ozone-co.png)

## Data sources and attribution

| Data | Publisher | Licence or reuse terms |
|---|---|---|
| *Calidad del aire: datos de las estaciones distribuidas por Navarra*, one dataset per year, 2011–2026 (validated hourly data, up to 30/09/2026; downloaded on 20/11/2026 and 01/12/2026). [Open Data Navarra](https://datosabiertos.navarra.es) · [2025 example on datos.gob.es](https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025) | Comunidad Foral de Navarra | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| *Red de control de la calidad del aire* ([station shapefile](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip)) | Comunidad Foral de Navarra (IDENA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| PM10 and PM2.5 series reported by Spain: [Air Quality Download Service](https://eeadmz1-downloads-webapp.azurewebsites.net/) (verified series and historical AirBase data; downloaded on 01/12/2026) | European Environment Agency (EEA) | [CC BY 4.0, EEA acknowledged as the original source](https://www.eea.europa.eu/en/legal-notice) |
| [Annual air quality assessments](https://www.miteco.gob.es/en/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/evaluacion-y-datos-de-calidad-del-aire/datos/historico_calidad_aire.html), used to choose and check the particle series and to check ozone (downloaded on 01/12/2026) | Ministerio para la Transición Ecológica y el Reto Demográfico | [Reuse allowed citing the source](https://www.miteco.gob.es/es/atencion-al-ciudadano/aviso-legal.html) |

Part of the PM10 and PM2.5 values come from the European Environment Agency. The data have been transformed by the author of this project; none of these institutions endorses it. Classification of the historical stations Arguedas and Plaza de la Cruz: Spanish Ministry of Agriculture, *Anuario de Estadística 2009*.

**Changes made to the original data:**

- Hour labels moved from the end to the start of the interval.
- Exact duplicate rows removed; keys with conflicting values discarded.
- PM10 and PM2.5: one series per station and year, taken from the Navarre files or from the EEA, with the origin recorded on every value. For some PM2.5 years, daily random measurements from the EEA are used for the annual mean.
- Station and pollutant names harmonised; wide files turned into one row per measurement.
- Daily, 8-hour, annual, percentile and compliance aggregations computed by this project.

**Threshold sources:** [RD 102/2011](https://www.boe.es/eli/es/rd/2011/01/28/102) (values as tabulated by aragonaire.aragon.es); [Directive (EU) 2024/2881](http://data.europa.eu/eli/dir/2024/2881/oj), with the comparison table of the European Environment Agency's *Air quality status report 2025*; WHO global air quality guidelines 2021, table 3.26 ([NCBI Bookshelf NBK574591](https://www.ncbi.nlm.nih.gov/books/NBK574591/)).

## Data model

A star schema in Import mode. All relationships are many-to-one with single-direction filtering.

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

| Table | Rows | Content |
|---|---:|---|
| `FactMedicion` | 8,621,380 | One hourly value per station, date, hour (UTC) and pollutant, with its origin |
| `FactMaximo8h` | 83,255 | Daily maximum 8-hour mean of O3 and CO, with year validity (DAX calculated table) |
| `FactMuestreo` | 1,389 | Daily random PM2.5 measurements used for some annual means |
| `HorasSobreLimite` | 4 | Hours above an hourly limit value, in UTC and official time (DAX calculated table, unrelated) |
| `DimFecha` | 5,844 | Calendar 2011–2026, season, day type, complete-year flag |
| `DimHora` | 24 | Official hour and time band |
| `DimEstacion` | 14 | Name, municipality, type, area |
| `DimContaminante` | 12 | Name, unit, group (µg/m³ except CO in mg/m³) |
| `Umbrales` | 38 | Thresholds by pollutant, reference, indicator and years of validity |
| `_Medidas` | 0 | Holds the 56 DAX measures (24 of them hidden helpers for the report) |

The data are transformed in Power Query; the two calculated tables are the exceptions. Concentrations are only exposed through measures.

## Key decisions

### Particles: one series, matched to the official figures

The Navarre files hold PM10 (and from 2025, PM10R) that for many years differ from the official figures, which apply a correction factor per station and year. For each station and year the project uses the version (Navarre PM10, Navarre PM10R or the EEA series) that reproduces the official figure: the Ministry's annual mean and, for PM10, its number of days above 50 µg/m³. Where the Ministry publishes a figure it prevails over the EEA; for 2011–2012 without a Ministry figure the reference is the series Spain sent to the EEA (integer mean equal, days within ±1). No correction factor is estimated. The same rule applies to PM2.5.

| Origin of the hourly series (station-years) | PM10 | PM2.5 |
|---|---:|---:|
| Navarre files (PM10 or PM2.5) | 36 | 13 |
| Navarre files, PM10R | 15 | – |
| EEA | 83 | 2 |
| Not corrected (nothing reproduces the figure, or there is none to compare with) | 15 | 3 |
| Not contrasted (2026) | 11 | 2 |

The last two groups are shown but enter no compliance count, except where random measurements replace the hourly series (below). In three cases the Ministry and the EEA disagree and the hourly series stays not corrected: PM10 Altsasu 2017, PM2.5 Iturrama 2014 and PM2.5 Sangüesa 2012. The choice is recorded in `data/ref/particulas_version.csv`.

**Random PM2.5 measurements.** In 13 station-years of PM2.5 (Pamplona – Iturrama 2013 and 2016–2025, Altsasu 2022 and Leitza 2022) no hourly series reproduces the official figure, but the daily random measurements reported to the EEA do. They are used for the annual mean only, as the Ministry does, and not for day counts or percentiles. RD 102/2011 (annex V, section I.c) allows random measurements for particles if their uncertainty meets 25 %, the time coverage is above that of indicative measurements (14 % for particles) and the sampling is spread evenly over the year. Coverage here is 15–33 %. Iturrama has samples in all twelve months; Altsasu and Leitza 2022 follow eight weeks spread from February to December. The 25 % uncertainty cannot be checked with these data: it relies on the official assessment using them. The list is in `data/ref/pm25_muestreo.csv`.

**Pamplona – Milagrosa, PM10, 2020** stays as insufficient data (27 % of the hours, mean 14 µg/m³), although the Ministry uses it as an indicative measurement. It is not random sampling spread over the year: the station started on 18 September, so only the last months are covered, and annex V requires an even distribution. Including it would not add any exceedance.

### Time

The Navarre government states that station data are shown in [solar time](https://www.navarra.es/es/calidaddelaire/estaciones/ayuda-de-interpretacion), one hour behind official time in winter and two in summer, that is, UTC; the EEA series (UTC+1) match with that offset. Dates, daily means and the weekday/weekend split are in UTC. The hourly profile uses official time. The 8-hour indicators use Central European Time (UTC+1), which RD 102/2011 requires for ozone; CO uses the same base.

The Ministry's annual spreadsheets (2013–2025) state that all statistics use UTC, except AOT40. This project keeps Central European Time; computing ozone in UTC (with year validity unchanged) would give:

| Ozone figure | Central European Time (used) | UTC (Ministry) |
|---|---:|---:|
| Three-year pairs above the health target value, RD 102/2011 | 10 | 10 |
| The same, EU 2030 | 21 | 19 |
| Station-days above 120 µg/m³, 2011–2025 | 1,156 | 1,130 |
| Station-days above 100 µg/m³, 2025 | 279 | 271 |
| Station-years above the WHO 8-hour guideline (99th percentile) | 109 | 108 |

### Validity, rounding and counting

- A daily mean needs at least 18 hours of data.
- An annual mean needs at least 90 % of the hours of the calendar year (ozone: a year valid under RD 102/2011; random PM2.5 measurements: see above). Station-years below that are *insufficient data*. Each excluded station-year has one reason; "not corrected" takes priority.
- Compliance is assessed per station and calendar year, never on a network average.
- Values are rounded once, just before comparing, to the decimals of the legal value (Decision 2011/850/EU, annex I.A.2). The "% of the threshold" column is not rounded, so a value slightly above 100 % may still comply.
- When several values apply, the order is limit value, then target value, then guideline. Alert and information thresholds are excluded.
- 2026 is partial. It never enters the annual counts. In the daily and hourly measures it does count for pollutants other than particles, because an observed day or breach is real; the report shows complete years, except the January–September comparisons and the table of hours above a limit value, which covers the whole series.

The official rule does not count hours lost to calibration and maintenance. The data do not allow that distinction, so the 90 % criterion used here is stricter than the official one.

### WHO short-term guidelines: 99th percentile

The WHO 2021 guidelines define the 24-hour levels and the 8-hour ozone level as a 99th percentile, "3–4 exceedance days per year" (table 0.1, note a). A station-year is above the guideline when the 99th percentile of its daily values, rounded to the decimals of the guideline, is above it. The percentile is the value in position 0.99 × N rounded, in ascending order. It needs a valid year (ozone: RD 102/2011 rule; others: 90 % of the hours and comparable values).

The WHO does not fix a calculation method, and the choice matters:

| Method | Station-years above (of 572) | Verdicts that change |
|---|---:|---:|
| Position 0.99 N rounded (used here) | 239 | – |
| Position 0.99 N rounded up | 247 | 8 |
| Linear interpolation, inclusive (Excel, DAX `PERCENTILE.INC`) | 241 | 12 |
| Linear interpolation, exclusive (`PERCENTILE.EXC`) | 256 | 17 |
| More than 3 days above the guideline | 247 | 8 |
| More than 4 days above the guideline | 229 | 10 |

For 2025, the number of stations above is the same with all six methods for NO2 and PM2.5, and moves for PM10 between 1 and 5 and ozone between 7 and 8.

Short-term guidelines of earlier editions that the 2021 document keeps as valid (table 0.2): NO2 1-hour 200 µg/m³, SO2 10-minute 500 µg/m³, CO 8-hour 10, 1-hour 35 and 15-minute 100 mg/m³. The report evaluates the CO 8-hour one against the daily maximum and mentions the NO2 1-hour one for the three hours above 200 µg/m³.

### 8-hour indicators

- An 8-hour mean needs 6 hours and is assigned to the day on which it ends; a daily maximum needs 18 means.
- Ozone year valid under RD 102/2011: at least 5 of the 6 months from April to September, each with 27 valid daily maxima and 90 % of the hours from 8:00 to 20:00. Under EU 2030: 85 % of the hours in the year, in April–September and in October–March.
- The ozone target value for health averages the exceedance days of the valid years in a three-year period (at least one), whether or not the station has data in the final year (the Ministry publishes such periods too), starting with the period that ends in 2013 because the data start in 2011. Allowed: 25 days (RD 102/2011), 18 (EU 2030).
- CO: year valid with 90 % of the hours; no exceedance allowed.

### Composition effect

The network changes over time (9 to 11 stations; 11 in 2020 and since 2023), so a network average can move just because stations come and go. Trends are read per station or on a fixed set. For the short answer the fixed sets are defined by this project, per pollutant:

- NO2 and PM10, stations assessable in every year 2011–2025. NO2: Funes, Iturrama, Olite, Rochapea and Tudela – Canraso. PM10: Funes, Rochapea, Sangüesa and Tudela – Canraso.
- Ozone, stations with the three years valid in both the 2011–2013 and 2023–2025 periods: Altsasu, Funes, Iturrama and Tudela – Canraso. Requiring all 15 years would leave only Funes.

The March–June 2019/2020 comparison uses another fixed set of nine stations. The "by type" and "by area" charts average the assessable stations of one year and are not comparable between years.

Plaza de la Cruz was relocated to Felisa Munárriz (Milagrosa), in a place with more traffic; they are kept as two separate series.

### Hours above an hourly limit value

All four are at Pamplona – Plaza de la Cruz. They are validated official data and are kept.

| Pollutant | Value (µg/m³) | Start, UTC | Start, official time |
|---|---:|---|---|
| SO2 | 464 | 05/02/2011 22:00 | 05/02/2011 23:00 |
| NO2 | 221 | 07/04/2017 06:00 | 07/04/2017 08:00 |
| NO2 | 205 | 07/04/2017 20:00 | 07/04/2017 22:00 |
| NO2 | 202 | 22/04/2017 22:00 | 23/04/2017 00:00 |

None is a breach of RD 102/2011 or EU 2030: the hours allowed per year are 18 for NO2 under RD 102/2011 and 3 under EU 2030, and 24 and 3 for SO2. Separately, three hours of ozone at Tudela – Canraso on 11/07/2013 (14:00–17:00 UTC) are above the information threshold (180 µg/m³), which is a public warning rather than a limit; none is above the alert threshold (240).

## Limitations

- **Not assessed:** the ozone target value and long-term objective for vegetation (AOT40), compliance with the RD 102/2011 long-term objective for health (only the days above 120 µg/m³ are counted), the EU long-term ozone objective for health, the WHO peak-season ozone guideline, critical levels of SO2 and NOx for vegetation, alert and information thresholds, and metals and benzo(a)pyrene (not in the data). The Ministry's annual sheets also mark the vegetation target as exceeded in 2013 at Funes and Tudela; two rows of 2022 (Funes and Altsasu) are labelled as exceeded with values below the target, against the zone sheet of the same file, and are not cited.
- **Station classification.** The Ministry's sheets classify Funes and Tudela – Canraso as rural industrial; this project keeps the IDENA classification (rural background). Lesaka has no official classification. The official assignment of stations to air quality zones is not used.
- **Natural contributions** (such as Saharan dust) are not discounted, although the legislation allows it in official assessments.
- Particle values are matched on aggregates (annual mean and days above 50), which does not guarantee that they are identical hour by hour. Station-years without a reference are not assessed.
- **Daily non-compliance does not require annual coverage.** An exceedance seen with partial data is real, but zero exceedances prove nothing when data are missing.
- No measure assesses hourly non-compliance; the four hours above are compared with the allowed number in the text.
- Station-years with no data at all are not counted as insufficient: it cannot be told whether the station measured that pollutant.
- The precision used for rounding, the percentile method and some readings of the validity rules are this project's interpretation.
- The annual files do not declare their time base; it rests on the government page cited above and the match with the EEA series. The source files lose one hour per station at the March clock change.
- The Navarre portal does not publish January–September 2020 for Plaza de la Cruz; only its PM10 is available, from the EEA.
- PM2.5 coverage is fragmented: few stations, over different periods.
- Weekdays are Monday to Friday; public holidays are not separated. Seasons follow calendar months.
- No meteorology or traffic data, so no causal claims, including about 2020.
- Selecting a data point in a chart or table does not filter other visuals, so that their empty-table messages stay true; slicers do. The bar charts and the monthly line chart stay blank, without a message, when there is no data.
- The report was checked with queries and screenshots; interactive use (clicking slicers and charts) was not tested by hand.

## Open and reproduce

These steps come from a reproduction from a fresh clone on 2 December 2026; what was not tried is marked as such. All commands are for PowerShell.

### 1. Clone

```powershell
git clone https://github.com/pablooiiribarren/navarra-air-quality-powerbi.git
cd navarra-air-quality-powerbi
```

Run every command below from this folder (the repository root).

### 2. Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- If `pip` fails with `CERTIFICATE_VERIFY_FAILED` (seen with pip 24.0), run `python -m pip install --use-feature=truststore -r requirements.txt`.
- If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` in that window and try again (not tested: the test machine already allowed scripts).

### 3. Download the data

```powershell
python script/download_data.py     # Navarre hourly files   -> data/raw/
python script/download_eea.py      # EEA particle series    -> data/eea/
python script/download_miteco.py   # Ministry assessments   -> data/miteco/
python script/elegir_particulas.py # particle tables        -> data/ref/particulas_version.csv, pm25_muestreo.csv
```

- **The first command is slow:** the 160 Navarre files took 42 minutes in the test. The other three took under a minute together.
- **The Navarre portal may fail for some files** (502/503 errors). The script then ends with `INCOMPLETE` and exit code 1. Run the same command again: it only downloads what is missing. Go on when it says `Complete`.
- **Check that you got the same data.** The scripts rewrite each `manifest.csv` with your download date, so compare the SHA-256 values with the published ones:

  ```powershell
  foreach ($d in 'raw', 'eea', 'miteco') {
    $published = git show "HEAD:data/$d/manifest.csv" | ConvertFrom-Csv
    $local = Import-Csv "data/$d/manifest.csv"
    "$d : $($local.Count) files, $(@(Compare-Object $published $local -Property filename, sha256).Count) differences"
  }
  ```

  Expected: 160, 38 and 15 files with 0 differences. A difference means the publisher revised or added data, and the figures may change.

The download scripts verify TLS certificates against the operating system's certificate store (through `truststore`). Verification is never disabled.

The station reference file `data/ref/estaciones.csv` is included, so nothing else is needed. To rebuild it, download the [IDENA shapefile](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip), unzip it into `data\ref\estaciones\` and run:

```powershell
python script/estaciones_shp_a_csv.py data/ref/estaciones/POLUCI_Sym_CalidadAire.shp data/ref/estaciones.csv
```

### 4. Point the model to your copy of the data

Open `powerbi\calidad_aire_navarra.pbip` in Power BI Desktop. The model opens empty, because imported data are not stored in the repository.

The Power Query parameter `RutaRaw` holds the absolute path of the `data\raw\` folder and ships with the author's location (`C:\DATA\datoscalidaddelaire\data\raw\`). Change it:

- In Power BI Desktop: *Home → Transform data* (the **arrow** under the button) *→ Edit parameters*, and put the full path of the `data\raw\` folder of your clone in `RutaRaw`. With Desktop in Spanish: *Inicio → flecha de Transformar datos → Editar parámetros*. Apply the changes if Desktop asks.
- Or, before opening the project, edit the first line of `powerbi/calidad_aire_navarra.SemanticModel/definition/expressions.tmdl` and replace only the path between the quotes.

The path must end in `raw\` with the trailing backslash, and the `ref\` and `eea\` folders are read from its parent (`data\`), so keep the repository layout.

### 5. Refresh the whole model

Press **Home → Refresh** (*Inicio → Actualizar*) and wait until it finishes (about 5 minutes in the test).

- **Applying the new parameter is not enough.** It only loads the queries that use `RutaRaw` and leaves `DimFecha`, `DimHora`, `DimContaminante` and `Umbrales` empty.
- To check that everything loaded, open the table view: `FactMedicion` has 8,621,380 rows, `DimFecha` 5,844 and `Umbrales` 38.
- If Power BI asks for privacy levels, choose *Organizational*; the refresh does not advance until the dialog is answered. It did not appear in the last test.
- You do not need to save. Saving from Power BI Desktop rewrites many project files, and Git will show them as changed.

If you download newer data, also update the `FechaUltimoDato` parameter (30/09/2026 here).

## Check the figures

`script/verify.py` recomputes the figures and empty-table messages of the report from direct queries on `FactMedicion` and `FactMuestreo` (including the 8-hour indicators, from hourly values, and the percentiles) and compares them with the measures, for all slicer combinations. It also recomputes the figures written in the fixed texts of the report and in this README, checks that `README.es.md` has the same sections and figures, and contrasts the ozone health target with the Ministry's spreadsheets.

Before running it:

- The project is open in Power BI Desktop and **fully refreshed** (step 5), and it is the only Power BI Desktop window (otherwise add `-Port <port>` to the second command).
- The virtual environment is active and the data are downloaded.
- **ADOMD.NET** is installed. `script/q_tsv.ps1` looks for `C:\Program Files\Microsoft.NET\ADOMD.NET\160\Microsoft.AnalysisServices.AdomdClient.dll`; if yours is elsewhere, add `-AdomdPath <path to the DLL>`. See Microsoft's [client libraries](https://learn.microsoft.com/en-us/analysis-services/client-libraries) page, which now recommends the NuGet package `Microsoft.AnalysisServices.AdomdClient` over the Windows installer (the NuGet route has not been tested with this script).

From the repository root, with a working folder outside the repository:

```powershell
python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report $env:TEMP\verif
.\script\q_tsv.ps1 -QueryFile $env:TEMP\verif\queries.txt -OutDir $env:TEMP\verif
python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report $env:TEMP\verif
```

It takes under a minute. With the same data, the last command ends with `diferencias: 0` and `Textos: 79 de 79 coinciden`. It does not check drawing (colours, markers, layout) or the statements quoted from the Ministry's 2024 PDF report.

## Licence

The code, the Power BI semantic model and report definitions, and the documentation written for this project are released under the [MIT licence](LICENSE).

The MIT licence does **not** cover third-party material, which keeps its own terms (see [Data sources and attribution](#data-sources-and-attribution)):

- the data, and everything derived from them: the tables in `data/ref/` (station metadata from IDENA; particle series selections built from Navarre, EEA and Ministry data), the figures quoted in the documentation and the report, and the screenshots in `docs/img/`. Navarre, IDENA and EEA data are CC BY 4.0; the Ministry allows reuse citing the source;
- the legal and guideline texts quoted in the documentation;
- the base theme file shipped by Power BI Desktop under `powerbi/calidad_aire_navarra.Report/StaticResources/SharedResources/`, which belongs to Microsoft.

## Repository layout

| Path | Content |
|---|---|
| `powerbi/` | Power BI project: semantic model (TMDL) and report (PBIR) |
| `script/` | Download, particle selection, profiling, station conversion and report verification scripts |
| `data/` | Download manifests (`raw/`, `eea/`, `miteco/`) and reference tables (`ref/`); downloaded files are not versioned |
| `requirements.txt` | Python dependencies of the scripts |
| `LICENSE` | MIT licence for the code (data keep their own terms) |
| `docs/estado_proyecto.md` | Project log with decisions and validations (Spanish) |
| `docs/brief_informe.md` | Original report design brief (Spanish) |
| `docs/img/` | Report screenshots |
