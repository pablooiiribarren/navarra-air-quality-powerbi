# Air quality in Navarre, 2011–2026 (Power BI)

An independent Power BI project built on the open data of the air quality network of Navarre (Spain). It is not an official publication and is not endorsed by any public body. The report is in Spanish; this README is in English.

## The question

> Does the air in Navarre meet the legal limits and the WHO recommendations? Where and when does it not, and is it improving?

Three references are compared, one at a time, with a single-select slicer:

| Reference | What it is |
|---|---|
| RD 102/2011 | Spanish law in force during the whole period |
| UE 2030 | Limits of Directive (EU) 2024/2881, applied here to past years as a benchmark |
| OMS 2021 | WHO air quality guidelines (not binding) |

## Short answer

### Annual means

Number of **station-years above the annual threshold**, out of those that can be evaluated (complete years 2011–2025 with at least 90 % of the hours).

| Pollutant | Evaluable station-years | RD 102/2011 | EU 2030 | WHO 2021 |
|---|---:|---:|---:|---:|
| NO2 | 134 | 0 | 20 | 62 |
| PM10 | 115 | 0 | 12 | 64 |
| PM10R | 11 | 0 | 0 | 3 |
| PM2.5 | 11 | 0 | 4 | 11 |
| SO2 | 94 | no annual threshold | 0 | no annual threshold |
| Benzene | 11 | 0 | 0 | no annual threshold |

### Daily and hourly thresholds

- **RD 102/2011:** no station-year was observed with more daily exceedances than allowed. Only one hour in the whole series is above an hourly threshold (see [SO2](#the-so2-extreme-value)).
- **EU 2030:** 13 station-years with more daily exceedances than allowed: NO2 10, PM10 1, PM2.5 2.
- **WHO 2021:** days above the daily guideline are counted, but compliance is not assessed because the number of allowed exceedances is not defined in this model.

The absence of an observed daily exceedance is **not** proof of compliance for station-years with missing data. Ozone and CO 8-hour indicators are not assessed at all (see [Limitations](#limitations)).

### Is it improving?

Trends are read station by station. For NO2:

- Pamplona – Iturrama: annual mean from 26.7 µg/m³ (2011) to 16.5 µg/m³ (2025).
- Pamplona – Rochapea: from 27.1 µg/m³ (2011) to 16.7 µg/m³ (2025).
- Pamplona – Milagrosa (traffic): from 30.1 µg/m³ (2021) to 27.4 µg/m³ (2025). It is the only station above the EU 2030 annual limit of 20 µg/m³ in 2021–2025.

These are descriptive comparisons between years; weather is not controlled for.

## Report pages

The screenshots show the default view: RD 102/2011 and NO2.

### 1. Evolution

Annual mean and threshold for each station, station-years above the threshold or with insufficient data, and January–September 2025 against the same months of 2026.

![Evolution page](docs/img/page1-evolution.png)

### 2. Where

Station ranking for one year, breakdown by station type and area, observed daily non-compliance, and PM2.5 by station.

![Where page](docs/img/page2-where.png)

### 3. When

Hour of day, weekdays against weekends, season, 2019–2021, and the single hourly exceedance.

![When page](docs/img/page3-when.png)

## Data sources and attribution

| Data | Publisher | Licence |
|---|---|---|
| *Calidad del aire: datos de las estaciones distribuidas por Navarra*, one dataset per year, 2011–2026 (validated hourly data, up to 30/09/2026). [Open Data Navarra](https://datosabiertos.navarra.es) · [2025 example on datos.gob.es](https://datos.gob.es/es/catalogo/a15002917-calidad-del-aire-datos-de-las-estaciones-distribuidas-por-navarra-para-2025) | Comunidad Foral de Navarra | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| *Red de control de la calidad del aire* ([station shapefile](https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip)) | Comunidad Foral de Navarra (IDENA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Classification of the historical stations Arguedas and Plaza de la Cruz: Spanish Ministry of Agriculture, *Anuario de Estadística 2009*.

**Changes made to the original data:**

- Hour labels moved from the end to the start of the interval.
- Exact duplicate rows removed; keys with conflicting values discarded.
- PM10R values of 2011 removed (duplicate of PM10).
- Station and pollutant names harmonised; wide files turned into one row per measurement.
- Daily, annual and compliance aggregations computed by this project.

**Threshold sources:** [RD 102/2011](https://www.boe.es/eli/es/rd/2011/01/28/102) (values as tabulated by aragonaire.aragon.es); Directive (EU) 2024/2881, from the comparison table of the European Environment Agency's *Air quality status report 2025*; WHO global air quality guidelines 2021, table 3.26 ([NCBI Bookshelf NBK574591](https://www.ncbi.nlm.nih.gov/books/NBK574591/)).

## Data model

A star schema in Import mode. All relationships are many-to-one with single-direction filtering.

```mermaid
erDiagram
    DimFecha ||--o{ FactMedicion : Fecha
    DimHora ||--o{ FactMedicion : Hora
    DimEstacion ||--o{ FactMedicion : Estacion
    DimContaminante ||--o{ FactMedicion : Contaminante
    DimContaminante ||--o{ Umbrales : Contaminante
```

| Table | Rows | Content |
|---|---:|---|
| `FactMedicion` | 8,159,006 | One hourly value per station, date, hour and pollutant |
| `DimFecha` | 5,844 | Calendar 2011–2026, season, day type, complete-year flag |
| `DimHora` | 24 | Hour and time band |
| `DimEstacion` | 14 | Name, municipality, type, area |
| `DimContaminante` | 13 | Name, unit, group (µg/m³ except CO in mg/m³) |
| `Umbrales` | 43 | Thresholds by pollutant, reference, indicator and years of validity |
| `_Medidas` | 0 | Holds the 16 DAX measures |

The whole transformation is done in Power Query. Concentrations are only exposed through measures.

## Key decisions

### PM10 and PM10R are separate series

PM10R is the same measurement as PM10 with a station-specific correction factor (about 0.85–1.20, correlation close to 1, according to the project's profiling). Joining them would create artificial steps. PM10 runs until 2024 and PM10R starts in 2025. In 2011 six stations published both for the same hours, so the 50,918 PM10R rows of 2011 are removed. The first weeks of PM10R at Pamplona – UPNA in 2024 are kept.

### Validity criteria

- A daily mean needs at least 18 hours of data.
- An annual mean needs at least 90 % of the hours of the calendar year. Station-years below that are reported as *insufficient data*: left out of the annual counts, but still visible in the evolution charts.
- Compliance is assessed per station and calendar year, never on a network average.
- 2026 is partial and is only compared with the same months of 2025.
- When several values apply, the order is limit value, then target value, then guideline. Alert and information thresholds are excluded.

The official rule does not count hours lost to calibration and maintenance. The data do not allow that distinction, so the 90 % criterion used here is stricter than the official one.

### Composition effect

The network changes over time (from 8–10 to 11 stations), so a network average can move just because stations come and go. Trends are shown per station, and the March–June 2019/2020 comparison uses a fixed set of stations. Plaza de la Cruz was relocated to Felisa Munárriz (Milagrosa) in a place with more traffic; they are kept as two separate series.

### The SO2 extreme value

464 µg/m³ of SO2 at Pamplona – Plaza de la Cruz on 05/02/2011, 22:00–23:00. It is the only hour in the whole series above an hourly threshold of RD 102/2011 or EU 2030 (NO2 200, SO2 350 µg/m³). It is validated official data and is kept. A single hour is not a breach: 24 hours per year are allowed by RD 102/2011 and 3 by EU 2030.

## Limitations

- **Not assessed:** the maximum daily 8-hour mean (O3, CO) and the O3 target value averaged over three years.
- **Daily non-compliance does not require annual coverage.** An exceedance seen with partial data is real, but zero exceedances prove nothing when data are missing.
- No measure assesses hourly non-compliance (hours above the threshold against hours allowed).
- Station-years with no data at all are not counted as insufficient: it cannot be told whether the station measured that pollutant.
- PM10R uses the same thresholds as PM10 (an assumption).
- PM2.5 coverage is fragmented: four stations over different periods.
- Lesaka has no official classification. The official assignment of stations to air quality zones was not found.
- Weekdays are Monday to Friday; public holidays are not separated. Seasons follow calendar months.
- No meteorology or traffic data, so no causal claims, including about 2020.
- The report was checked with queries and screenshots; interactive use (clicking slicers and cross-filtering) was not tested by hand.

## Open and reproduce

1. Get the raw files (Python with `requests`), from the repository root:

   ```bash
   python script/download_data.py
   ```

   `data/raw/manifest.csv` records the source URL and SHA-256 of each file used here. A later download may bring revised or newer data and change the figures.

2. The station reference file `data/ref/estaciones.csv` is included. To rebuild it, download and unzip the IDENA shapefile into `data/ref/estaciones/`, install `pyshp` and run `script/estaciones_shp_a_csv.py` (usage in the file header).
3. Open `powerbi/calidad_aire_navarra.pbip` in Power BI Desktop (built with version 2.160).
4. Set the parameter `RutaRaw` to your local `data\raw\` folder, keeping the trailing backslash, and refresh. Imported data are not stored in the repository. If you download newer data, also update the `FechaUltimoDato` parameter (30/09/2026 here).

## Repository layout

| Path | Content |
|---|---|
| `powerbi/` | Power BI project: semantic model (TMDL) and report (PBIR) |
| `script/` | Download, profiling and station conversion scripts |
| `data/` | Download manifest and station reference (raw files are not versioned) |
| `docs/estado_proyecto.md` | Project log with decisions and validations (Spanish) |
| `docs/brief_informe.md` | Report design brief (Spanish) |
| `docs/img/` | Report screenshots |
