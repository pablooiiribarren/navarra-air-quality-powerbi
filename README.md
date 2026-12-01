# Air quality in Navarre, 2011–2026 (Power BI)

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

- **Spanish law (RD 102/2011):** no breach of a limit value is observed in the data that can be assessed. Ozone did exceed its **target value** at Funes (three-year periods ending 2013–2014), Olite (2013–2016) and Tudela – Canraso (2013–2015); at no station from the period ending 2017 onwards. Funes and Tudela match the official assessment; Olite is not in it for those years.
- **2025, the last complete year, against EU 2030:** only one limit is exceeded, the annual NO2 limit at Pamplona – Milagrosa (1 of 11 assessable stations). There is no daily or hourly breach, the ozone target value (2023–2025) is not exceeded and no day is above a CO limit.
- **2025 against the WHO guidelines:** the annual guideline is exceeded by 5 of 11 stations for NO2, 3 of 11 for PM10 and both assessable stations for PM2.5, and 8 of the 10 stations measuring ozone have days above 100 µg/m³.
- **Is it improving?** Yes, on a fixed set of stations (at least 90 % of the hours and comparable data in all 15 years). From 2011 to 2025, NO2 falls from 16.4 to 9.6 µg/m³ (5 stations) and ozone days above 120 µg/m³ from 95 to 30 (4 stations). PM10 falls less and unevenly, from 18.2 to 14.6 µg/m³ (4 stations), with no decrease since 2018. No station has a complete PM2.5 series. Weather is not controlled for.

### Annual means

Station-years above the annual threshold, among those that can be assessed (complete years 2011–2025 with at least 90 % of the hours and comparable values).

| Pollutant | Assessable station-years | Excluded: insufficient data / not corrected | RD 102/2011 | EU 2030 | WHO 2021 |
|---|---:|---:|---:|---:|---:|
| NO2 | 141 | 8 / 0 | 0 | 26 | 67 |
| PM10 | 125 | 9 / 15 | 0 | 8 | 50 |
| PM2.5 | 10 | 5 / 3 | 0 | 4 | 10 |
| SO2 | 100 | 9 / 0 | no annual threshold | 0 | no annual threshold |
| Benzene | 11 | 4 / 0 | 0 | 0 | no annual threshold |

"Not corrected" applies to particles only: no published version of the data reproduces the official figure, or there is no official figure to compare with (14 of the 15 PM10 cases) (see [Particles](#particles-one-series-matched-to-the-official-figures)).

### Daily and hourly thresholds

Complete years 2011–2025 unless stated.

- **RD 102/2011, daily limits (PM10, SO2):** no station-year with more exceedances than allowed. There are 296 station-days of PM10 above 50 µg/m³ and none of SO2 above 125 µg/m³.
- **EU 2030, daily limits:** 12 station-years with more exceedances than allowed (NO2 10, PM10 1, PM2.5 1). CO has no day above 4 mg/m³. None observed in 2026 up to 30/09.
- **WHO 2021, daily guidelines:** station-days above the guideline are counted (NO2 6,700; PM10 500; PM2.5 655; SO2 12; CO 0), but compliance is not assessed because no number of allowed exceedances is defined in this model. NO2 adds 232 days in 2026.
- **Hourly limit values (NO2 200, SO2 350 µg/m³):** four hours in the whole series are above them, none of them a breach (see [Hours above an hourly limit value](#hours-above-an-hourly-limit-value)).

An absence of observed exceedances is **not** proof of compliance for station-years with missing data.

### Ozone and carbon monoxide

Indicator: daily maximum of the 8-hour moving means.

| | RD 102/2011 | EU 2030 | WHO 2021 |
|---|---:|---:|---:|
| O3 station × three-year pairs above the target value (2013–2025) | 9 | 20 | no target value |
| O3 pairs without any valid year | 4 | 3 | – |
| O3 station-days above the threshold, 2011–2025 (120 / 120 / 100 µg/m³) | 1,156 | 1,156 | 6,259 |
| The same, 2026 up to 30/09 | 89 | 89 | 439 |
| CO station-days above 10 mg/m³ (8-hour) | 0 | 0 | no 8-hour guideline |

Under EU 2030 the exceeding stations are Arguedas (period ending 2013), Funes (2013–2017), Lesaka (2014–2015), Olite (2013–2016), Sangüesa (2013) and Tudela – Canraso (2013–2019). The highest CO value is 2.2 mg/m³.

With RD 102/2011, the verdict matches the official assessment of the Spanish Ministry in all 104 station × period pairs that both assess (mean identical in 83, within ±1 day in 94). Olite does not appear in the official assessment before 2017.

### NO2 station by station

- Pamplona – Iturrama: annual mean from 26.7 µg/m³ (2011) to 16.5 µg/m³ (2025).
- Pamplona – Rochapea: from 27.1 (2011) to 16.7 (2025).
- Pamplona – Plaza de la Cruz (traffic, closed): from 39.6 (2011) to 28.1 (2019).
- Pamplona – Milagrosa (traffic): from 30.1 (2021) to 27.3 (2025). It is the only station above the EU 2030 annual NO2 limit (20 µg/m³) in 2021–2025.

## Report pages

The screenshots show the default view: RD 102/2011 and NO2.

### 1. Evolution

The short answer, annual mean and threshold for each station, station-years above the threshold or excluded (by reason), and January–September 2025 against the same months of 2026. Excluded years are marked on the lines: grey diamond for insufficient data, orange square for particles that are not corrected.

![Evolution page](docs/img/page1-evolution.png)

### 2. Where

Station ranking for one year, breakdown by station type and area (assessable stations only), the stations left out that year with the reason, observed daily non-compliance, and PM2.5 by station (grey: below 90 % coverage; salmon: not corrected).

![Where page](docs/img/page2-where.png)

### 3. When

Hour of day in official time, weekdays against weekends, season, 2020 (highlighted) against 2019 and 2021, and the hours above an hourly limit value with their UTC and official times.

![When page](docs/img/page3-when.png)

### 4. Ozone and CO

Ozone target value by station and three-year period, days above the 8-hour threshold by station and year, and the annual maximum 8-hour CO.

![Ozone and CO page](docs/img/page4-ozone-co.png)

## Data sources and attribution

| Data | Publisher | Licence or reuse terms |
|---|---|---|
| *Calidad del aire: datos de las estaciones distribuidas por Navarra*, one dataset per year, 2011–2026 (validated hourly data, up to 30/09/2026). [Open Data Navarra](https://datosabiertos.navarra.es) · [2025 example on datos.gob.es](https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025) | Comunidad Foral de Navarra | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| *Red de control de la calidad del aire* ([station shapefile](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip)) | Comunidad Foral de Navarra (IDENA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| PM10 and PM2.5 series reported by Spain: [Air Quality Download Service](https://eeadmz1-downloads-webapp.azurewebsites.net/) (verified series and historical AirBase data) | European Environment Agency (EEA) | [CC BY 4.0, EEA acknowledged as the original source](https://www.eea.europa.eu/en/legal-notice) |
| [Annual air quality assessments](https://www.miteco.gob.es/en/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/evaluacion-y-datos-de-calidad-del-aire/datos/historico_calidad_aire.html), used to choose and check the particle series and to check ozone | Ministerio para la Transición Ecológica y el Reto Demográfico | [Reuse allowed citing the source](https://www.miteco.gob.es/es/atencion-al-ciudadano/aviso-legal.html) |

Part of the PM10 and PM2.5 values come from the European Environment Agency. The data have been transformed by the author of this project; none of these institutions endorses it. Classification of the historical stations Arguedas and Plaza de la Cruz: Spanish Ministry of Agriculture, *Anuario de Estadística 2009*.

**Changes made to the original data:**

- Hour labels moved from the end to the start of the interval.
- Exact duplicate rows removed; keys with conflicting values discarded.
- PM10 and PM2.5: one series per station and year, taken from the Navarre files or from the EEA, with the origin recorded on every value.
- Station and pollutant names harmonised; wide files turned into one row per measurement.
- Daily, 8-hour, annual and compliance aggregations computed by this project.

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
    DimContaminante ||--o{ Umbrales : Contaminante
```

| Table | Rows | Content |
|---|---:|---|
| `FactMedicion` | 8,621,380 | One hourly value per station, date, hour (UTC) and pollutant, with its origin |
| `FactMaximo8h` | 83,255 | Daily maximum 8-hour mean of O3 and CO, with year validity (DAX calculated table) |
| `HorasSobreLimite` | 4 | Hours above an hourly limit value, in UTC and official time (DAX calculated table, unrelated) |
| `DimFecha` | 5,844 | Calendar 2011–2026, season, day type, complete-year flag |
| `DimHora` | 24 | Official hour and time band |
| `DimEstacion` | 14 | Name, municipality, type, area |
| `DimContaminante` | 12 | Name, unit, group (µg/m³ except CO in mg/m³) |
| `Umbrales` | 37 | Thresholds by pollutant, reference, indicator and years of validity |
| `_Medidas` | 0 | Holds the 41 DAX measures (16 of them hidden helpers for the report) |

The data are transformed in Power Query; the two calculated tables are the exceptions. Concentrations are only exposed through measures.

## Key decisions

### Particles: one series, matched to the official figures

The Navarre files hold PM10 (and from 2025, PM10R) that for many years differ from the official figures, which apply a correction factor per station and year. For each station and year the project uses the version (Navarre PM10, Navarre PM10R or the EEA series) that reproduces the official figure: the Ministry's annual mean and, for PM10, its number of days above 50 µg/m³. Where the Ministry publishes a figure it prevails over the EEA; for 2011–2012 without a Ministry figure the reference is the series Spain sent to the EEA (integer mean equal, days within ±1). No correction factor is estimated. The same rule applies to PM2.5.

| Origin (station-years) | PM10 | PM2.5 |
|---|---:|---:|
| Navarre files (PM10 or PM2.5) | 36 | 13 |
| Navarre files, PM10R | 15 | – |
| EEA | 83 | 2 |
| Not corrected (nothing reproduces the figure, or there is none to compare with) | 15 | 3 |
| Not contrasted (2026) | 11 | 2 |

The last two groups are shown but enter no compliance count. In three cases the Ministry and the EEA disagree and the station-year stays not corrected: PM10 Altsasu 2017, PM2.5 Iturrama 2014 and PM2.5 Sangüesa 2012. The choice is recorded in `data/ref/particulas_version.csv`.

### Time

The Navarre government states that station data are shown in [solar time](https://www.navarra.es/es/calidaddelaire/estaciones/ayuda-de-interpretacion), one hour behind official time in winter and two in summer, that is, UTC; the EEA series (UTC+1) match with that offset. Dates, daily means and the weekday/weekend split are in UTC. The hourly profile uses official time. The 8-hour indicators use Central European Time (UTC+1), as RD 102/2011 requires for ozone; CO uses the same base.

### Validity, rounding and counting

- A daily mean needs at least 18 hours of data.
- An annual mean needs at least 90 % of the hours of the calendar year. Station-years below that are *insufficient data*. Each excluded station-year has one reason; "not corrected" takes priority.
- Compliance is assessed per station and calendar year, never on a network average.
- Values are rounded once, just before comparing, to the decimals of the legal value (Decision 2011/850/EU, annex I.A.2). The "% of the threshold" column is not rounded, so a value slightly above 100 % may still comply.
- When several values apply, the order is limit value, then target value, then guideline. Alert and information thresholds are excluded.
- 2026 is partial. It never enters the annual counts. In the daily and hourly measures it does count for pollutants other than particles, because an observed day or breach is real; the report pages show complete years, except the table of hours above a limit value, which covers the whole series.

The official rule does not count hours lost to calibration and maintenance. The data do not allow that distinction, so the 90 % criterion used here is stricter than the official one.

### 8-hour indicators

- An 8-hour mean needs 6 hours and is assigned to the day on which it ends; a daily maximum needs 18 means.
- Ozone year valid under RD 102/2011: at least 5 of the 6 months from April to September, each with 27 valid daily maxima and 90 % of the hours from 8:00 to 20:00. Under EU 2030: 85 % of the hours in the year, in April–September and in October–March.
- The ozone target value averages the exceedance days of the valid years in a three-year period (at least one), starting with the period that ends in 2013 because the data start in 2011. Allowed: 25 days (RD 102/2011), 18 (EU 2030).
- CO: year valid with 90 % of the hours; no exceedance allowed.

### Composition effect

The network changes over time (9 to 11 stations; 11 since 2023), so a network average can move just because stations come and go. Trends are read per station or on a fixed set. For the short answer the fixed set is defined by this project, per pollutant, as the stations assessable in every year 2011–2025: NO2, Funes, Iturrama, Olite, Rochapea and Tudela – Canraso; PM10, Funes, Rochapea, Sangüesa and Tudela – Canraso; O3, Funes, Iturrama, Olite and Tudela – Canraso. The March–June 2019/2020 comparison uses another fixed set of nine stations. The "by type" and "by area" charts average the assessable stations of one year and are not comparable between years.

Plaza de la Cruz was relocated to Felisa Munárriz (Milagrosa), in a place with more traffic; they are kept as two separate series.

### Hours above an hourly limit value

All four are at Pamplona – Plaza de la Cruz. They are validated official data and are kept.

| Pollutant | Value (µg/m³) | Start, UTC | Start, official time |
|---|---:|---|---|
| SO2 | 464 | 05/02/2011 22:00 | 05/02/2011 23:00 |
| NO2 | 221 | 07/04/2017 06:00 | 07/04/2017 08:00 |
| NO2 | 205 | 07/04/2017 20:00 | 07/04/2017 22:00 |
| NO2 | 202 | 22/04/2017 22:00 | 23/04/2017 00:00 |

None is a breach: the hours allowed per year are 18 for NO2 under RD 102/2011 and 3 under EU 2030, and 24 and 3 for SO2. Separately, three hours of ozone at Tudela – Canraso on 11/07/2013 (14:00–17:00 UTC) are above the information threshold (180 µg/m³), which is a public warning rather than a limit; none is above the alert threshold (240).

## Limitations

- **Natural contributions** (such as Saharan dust) are not discounted, although the legislation allows it in official assessments.
- Particle values are matched on aggregates (annual mean and days above 50), which does not guarantee that they are identical hour by hour. Station-years without a reference are not assessed.
- **Daily non-compliance does not require annual coverage.** An exceedance seen with partial data is real, but zero exceedances prove nothing when data are missing.
- No measure assesses hourly non-compliance; the four hours above are compared with the allowed number in the text.
- Station-years with no data at all are not counted as insufficient: it cannot be told whether the station measured that pollutant.
- The precision used for rounding and some readings of the validity rules are this project's interpretation. The official ozone figures may not be computed on Central European Time (not confirmed).
- WHO guidelines are not assessed for compliance; the WHO peak-season ozone guideline, the EU long-term ozone objective and alert and information thresholds are not assessed at all.
- The annual files do not declare their time base; it rests on the government page cited above and the match with the EEA series. The source files lose one hour per station at the March clock change.
- The Navarre portal does not publish January–September 2020 for Plaza de la Cruz; only its PM10 is available, from the EEA.
- PM2.5 coverage is fragmented: four stations over different periods.
- Lesaka has no official classification. The official assignment of stations to air quality zones was not found.
- Weekdays are Monday to Friday; public holidays are not separated. Seasons follow calendar months.
- No meteorology or traffic data, so no causal claims, including about 2020.
- Selecting a data point in a chart does not filter the tables, so that their empty-table messages stay true; slicers do. The bar charts and the monthly line chart stay blank, without a message, when there is no data.
- The report was checked with queries and screenshots; interactive use (clicking slicers and charts) was not tested by hand.

## Open and reproduce

1. Install the script dependencies (versions pinned in `requirements.txt`, tested with Python 3.11 on Windows) and get the data, from the repository root:

   ```bash
   python -m pip install -r requirements.txt
   python script/download_data.py     # Navarre hourly files   -> data/raw/
   python script/download_eea.py      # EEA particle series    -> data/eea/
   python script/download_miteco.py   # Ministry assessments   -> data/miteco/
   python script/elegir_particulas.py # particle version table -> data/ref/particulas_version.csv
   ```

   The download scripts verify TLS certificates against the operating system's certificate store (through `truststore`), which avoids `CERTIFICATE_VERIFY_FAILED` errors on machines where Python's own certificate bundle is not enough. Verification is never disabled. If `pip` itself fails with that error (seen with pip 24.0), run `python -m pip install --use-feature=truststore -r requirements.txt`.

   Each `manifest.csv` records the source URL and SHA-256 of the files used here. A later download may bring revised or newer data and change the figures.

2. The station reference file `data/ref/estaciones.csv` is included. To rebuild it, download and unzip the IDENA shapefile into `data/ref/estaciones/` and run `script/estaciones_shp_a_csv.py` (usage in the file header).
3. Open `powerbi/calidad_aire_navarra.pbip` in Power BI Desktop (built with version 2.160).
4. Set the parameter `RutaRaw` to your local `data\raw\` folder, keeping the trailing backslash (the `ref\` and `eea\` folders are found next to it), and refresh. If Power BI asks for privacy levels, *Organizational* was used here; until the dialog is answered the refresh does not advance. A full refresh took about three minutes on the author's machine. Imported data are not stored in the repository. If you download newer data, also update the `FechaUltimoDato` parameter (30/09/2026 here).

## Check the figures

With the project open in Power BI Desktop, `script/verify.py` recomputes the figures and empty-table messages of the report from direct queries on `FactMedicion` (including the 8-hour indicators, from hourly values) and compares them with the measures, for all slicer combinations. It also recomputes the figures written in the fixed texts of the report. It needs Windows, Python and ADOMD.NET. Run from the repository root in PowerShell, with a working folder outside the repository:

```powershell
python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report $env:TEMP\verif
.\script\q_tsv.ps1 -QueryFile $env:TEMP\verif\queries.txt -OutDir $env:TEMP\verif
python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report $env:TEMP\verif
```

It does not check drawing (colours, markers, layout) or the comparison with the Ministry's ozone assessment.

## Repository layout

| Path | Content |
|---|---|
| `powerbi/` | Power BI project: semantic model (TMDL) and report (PBIR) |
| `script/` | Download, particle selection, profiling, station conversion and report verification scripts |
| `data/` | Download manifests (`raw/`, `eea/`, `miteco/`) and reference tables (`ref/`); downloaded files are not versioned |
| `requirements.txt` | Python dependencies of the scripts |
| `docs/estado_proyecto.md` | Project log with decisions and validations (Spanish) |
| `docs/brief_informe.md` | Original report design brief (Spanish) |
| `docs/img/` | Report screenshots |
