"""Verifica por dos vías las cifras y los avisos de los visuales del informe.

Uso, desde la raíz del repositorio y con el .pbip abierto en Power BI Desktop
(<trabajo> es una carpeta temporal fuera del repositorio; genera decenas de MB):

  python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report <trabajo>
  .\script\q_tsv.ps1 -QueryFile <trabajo>\queries.txt -OutDir <trabajo>        (en PowerShell)
  python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report <trabajo>

Vía 1: una consulta con las medidas por visual, generada a partir del PBIR (agrupación, filtros,
interacciones y todas las combinaciones de sus segmentadores).
Vía 2: cálculo en Python sobre consultas directas a FactMedicion y a FactMuestreo (mediciones aleatorias
de PM2.5), sin ninguna medida ni las tablas calculadas (los indicadores de 8 h se recalculan desde los
valores horarios de O3 y CO; el percentil 99, desde las medias diarias).
Los avisos de tabla vacía se comparan con el vaciado que la vía 2 calcula para su tabla.
Las cifras escritas en los textos fijos del informe y en README.md se recalculan y se buscan en esos textos.
README.es.md, traducción de README.md, debe tener línea a línea la misma estructura, las mismas cifras (con formato
español), los mismos nombres, enlaces, imágenes y comandos: así sus cifras quedan comprobadas con las de README.md.
El veredicto del valor objetivo de ozono para la salud se contrasta con las hojas del Ministerio
(data/miteco/evaluacion_*.xlsx).
No comprueba el dibujo (colores, marcadores, disposición): eso se revisa en capturas. Tampoco las frases
tomadas del informe en PDF del Ministerio (objetivo de vegetación, «no superaciones después de 2015»
solo en lo que respecta a las hojas anuales).
Solo lectura; usa la biblioteca estándar y openpyxl. Termina con código 1 si algo no coincide.
"""
import calendar
import csv
import datetime as dt
import io
import itertools
import json
import re
import subprocess
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

MODE, REPORT, WORK = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
WORK.mkdir(parents=True, exist_ok=True)
LAST = dt.date(2026, 9, 30)
APPLICABLE = {"Valor límite": 1, "Valor objetivo": 2, "Guía": 3}
SEASON = {12: "Invierno", 1: "Invierno", 2: "Invierno", 3: "Primavera", 4: "Primavera", 5: "Primavera",
          6: "Verano", 7: "Verano", 8: "Verano", 9: "Otoño", 10: "Otoño", 11: "Otoño"}
MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
NORM = ("Umbrales", "Norma")
MESSAGE = "Texto vacío - "


def key(entity, prop):
    return f"{entity}[{prop}]"


def literal(raw):
    if raw in ("true", "false"):
        return raw == "true"
    if raw.startswith("'"):
        return raw[1:-1].replace("''", "'")
    if raw.endswith("L"):
        return int(raw[:-1])
    return float(raw[:-1])


def dax_lit(v):
    if isinstance(v, bool):
        return "TRUE()" if v else "FALSE()"
    if isinstance(v, str):
        return '"' + v.replace('"', '""') + '"'
    return repr(v)


OPS = {0: "=", 1: ">", 2: ">=", 3: "<", 4: "<="}


# ---------- lectura del PBIR ----------
def read_filters(doc):
    cols, meas = [], []
    for f in doc.get("filterConfig", {}).get("filters", []):
        entity_kind = "Column" if "Column" in f["field"] else "Measure"
        entity = f["field"][entity_kind]["Expression"]["SourceRef"]["Entity"]
        prop = f["field"][entity_kind]["Property"]
        for w in f["filter"]["Where"]:
            c = w["Condition"]
            if "In" in c:
                cols.append((entity, prop, "in", [literal(v[0]["Literal"]["Value"]) for v in c["In"]["Values"]]))
            else:
                cmp_ = c["Comparison"]
                item = (cmp_["ComparisonKind"], literal(cmp_["Right"]["Literal"]["Value"]))
                if entity_kind == "Column":
                    cols.append((entity, prop, "cmp", item))
                else:
                    meas.append((prop, item))
    return cols, meas


def format_measures(node):
    """Medidas referenciadas en el formato (por ejemplo, el color de fondo de una matriz)."""
    if isinstance(node, dict):
        if "Measure" in node:
            return [node["Measure"]["Property"]]
        return [m for child in node.values() for m in format_measures(child)]
    if isinstance(node, list):
        return [m for child in node for m in format_measures(child)]
    return []


def read_report():
    pages = json.loads((REPORT / "definition/pages/pages.json").read_text(encoding="utf-8"))["pageOrder"]
    visuals = []
    for pid in pages:
        pdir = REPORT / "definition/pages" / pid
        page = json.loads((pdir / "page.json").read_text(encoding="utf-8"))
        pcols, _ = read_filters(page)
        docs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(pdir.glob("visuals/*/visual.json"))]
        slicers = []
        for d in docs:
            if d["visual"]["visualType"] == "slicer":
                c = d["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"]
                own, _ = read_filters(d)
                slicers.append((d["name"], c["Expression"]["SourceRef"]["Entity"], c["Property"], own))
        nofilter = {(i["source"], i["target"]) for i in page.get("visualInteractions", []) if i["type"] == "NoFilter"}
        for d in docs:
            v = d["visual"]
            if v["visualType"] in ("slicer", "textbox"):
                continue
            groups, measures = [], []
            for role in v["query"]["queryState"].values():
                for p in role["projections"]:
                    if "Column" in p["field"]:
                        c = p["field"]["Column"]
                        groups.append((c["Expression"]["SourceRef"]["Entity"], c["Property"]))
                    else:
                        measures.append(p["field"]["Measure"]["Property"])
            measures += [m for m in format_measures(v.get("objects", {})) if m not in measures]
            vcols, vmeas = read_filters(d)
            cols = pcols + vcols
            sl = []
            for name, ent, prop, own in slicers:
                if (name, d["name"]) not in nofilter:
                    sl.append((ent, prop))
                    cols = cols + own
            title = v.get("visualContainerObjects", {}).get("title", [{}])[0].get("properties", {}).get("text")
            title = literal(title["expr"]["Literal"]["Value"]) if title else v["visualType"]
            visuals.append({"id": f"v{len(visuals):02d}", "page": page["displayName"], "title": title, "groups": groups,
                            "measures": measures, "cols": cols, "mfilters": vmeas, "slicers": sl,
                            "box": tuple(d["position"][k] for k in ("x", "y", "width", "height")),
                            "message": v["visualType"] == "cardVisual" and measures[0].startswith(MESSAGE),
                            "totals": '"rowSubtotals": {"expr": {"Literal": {"Value": "true"}}}' in json.dumps(v.get("objects", {}))})
    return visuals


# ---------- vía 1: generación de consultas ----------
def dax_query(v):
    keys = []
    for g in v["slicers"] + v["groups"]:
        if g not in keys:
            keys.append(g)
    args = [f"{e}[{p}]" for e, p in keys]
    by_col = defaultdict(list)
    for e, p, kind, val in v["cols"]:
        by_col[(e, p)].append((kind, val))
    for (e, p), conds in by_col.items():
        ref = f"{e}[{p}]"
        parts = []
        for kind, val in conds:
            if kind == "in":
                parts.append(f"{ref} IN {{ {', '.join(dax_lit(x) for x in val)} }}")
            else:
                parts.append(f"{ref} {OPS[val[0]]} {dax_lit(val[1])}")
        args.append(f"FILTER ( ALL ( {ref} ), {' && '.join(parts)} )")
    names = v["measures"] + [m for m, _ in v["mfilters"] if m not in v["measures"]]
    args += [f'"{n}", [{n}]' for n in dict.fromkeys(names)]
    return "EVALUATE\nSUMMARIZECOLUMNS (\n    " + ",\n    ".join(args) + "\n)"


DIRECT = {
    "d_daily": 'EVALUATE ADDCOLUMNS ( SUMMARIZE ( FactMedicion, FactMedicion[Contaminante], FactMedicion[Estacion], FactMedicion[Fecha], FactMedicion[Comparable] ), "N", CALCULATE ( COUNTROWS ( FactMedicion ) ), "S", CALCULATE ( SUM ( FactMedicion[Valor] ) ) )',
    "d_hourly": 'EVALUATE ADDCOLUMNS ( SUMMARIZE ( FactMedicion, FactMedicion[Contaminante], FactMedicion[Estacion], DimFecha[Año], DimFecha[DiaSemana], FactMedicion[HoraOficial] ), "N", CALCULATE ( COUNTROWS ( FactMedicion ) ), "S", CALCULATE ( SUM ( FactMedicion[Valor] ) ) )',
    "d_over": 'EVALUATE FILTER ( FactMedicion, ( FactMedicion[Contaminante] = "SO2" && FactMedicion[Valor] > 350 ) || ( FactMedicion[Contaminante] = "NO2" && FactMedicion[Valor] > 200 ) || ( FactMedicion[Contaminante] = "O3" && FactMedicion[Valor] > 180 ) )',
    "m_o3": 'EVALUATE ROW ( "Informacion", CALCULATE ( [Mediciones], DimContaminante[Contaminante] = "O3", FactMedicion[Valor] > 180 ), "Alerta", CALCULATE ( [Mediciones], DimContaminante[Contaminante] = "O3", FactMedicion[Valor] > 240 ) + 0 )',
    "d_8h": 'EVALUATE SELECTCOLUMNS ( FILTER ( FactMedicion, FactMedicion[Contaminante] IN { "O3", "CO" } ), "C", FactMedicion[Contaminante], "E", FactMedicion[Estacion], "F", FactMedicion[Fecha], "H", FactMedicion[Hora], "V", FactMedicion[Valor] )',
    "d_umbrales": "EVALUATE Umbrales",
    "d_estaciones": "EVALUATE DimEstacion",
    "d_muestreo": 'EVALUATE SELECTCOLUMNS ( FactMuestreo, "C", FactMuestreo[Contaminante], "E", FactMuestreo[Estacion], "F", FactMuestreo[Fecha], "V", FactMuestreo[Valor] )',
    "d_modelo": 'EVALUATE ROW ( "Medidas", COUNTROWS ( INFO.VIEW.MEASURES () ), "Ocultas", COUNTROWS ( FILTER ( INFO.VIEW.MEASURES (), [IsHidden] ) ), "Hechos", COUNTROWS ( FactMedicion ), "Maximos", COUNTROWS ( FactMaximo8h ), "Muestreo", COUNTROWS ( FactMuestreo ) )',
    "m_muestras": 'EVALUATE ROW ( "n", CALCULATE ( [Muestras aleatorias], DimEstacion[Estacion] = "iturrama", DimContaminante[Contaminante] = "PM2.5", DimFecha[Año] = 2025 ), "sobre", CALCULATE ( [Muestras sobre umbral diario], DimEstacion[Estacion] = "iturrama", DimContaminante[Contaminante] = "PM2.5", DimFecha[Año] = 2025, Umbrales[Norma] = "UE 2030" ) )',
    "m_series": 'EVALUATE SUMMARIZECOLUMNS ( DimContaminante[Contaminante], DimEstacion[Estacion], DimFecha[Año], TREATAS ( { "PM10", "PM2.5" }, DimContaminante[Contaminante] ), TREATAS ( { TRUE }, DimFecha[AñoCompleto] ), "Media", [Media anual] )',
    "m_cuando_no2": 'EVALUATE CALCULATETABLE ( ADDCOLUMNS ( VALUES ( DimEstacion[Estacion] ), "lab", CALCULATE ( [Concentración media], DimFecha[TipoDia] = "Laborable" ), "fds", CALCULATE ( [Concentración media], DimFecha[TipoDia] = "Fin de semana" ), "inv", CALCULATE ( [Concentración media], DimFecha[Temporada] = "Invierno" ), "ver", CALCULATE ( [Concentración media], DimFecha[Temporada] = "Verano" ) ), DimContaminante[Contaminante] = "NO2", DimFecha[AñoCompleto] = TRUE () )',
    "m_o3_mes": 'EVALUATE SUMMARIZECOLUMNS ( DimFecha[Año], DimFecha[Mes], TREATAS ( { "O3" }, DimContaminante[Contaminante] ), TREATAS ( { "RD 102/2011" }, Umbrales[Norma] ), "Dias", [Días sobre umbral 8 h] )',
    "m_olp": 'EVALUATE SUMMARIZECOLUMNS ( DimEstacion[Estacion], TREATAS ( { "O3" }, DimContaminante[Contaminante] ), TREATAS ( { "RD 102/2011" }, Umbrales[Norma] ), TREATAS ( { 2025 }, DimFecha[Año] ), "Dias", [Días sobre umbral 8 h] )',
    "m_p99_pm10": 'EVALUATE CALCULATETABLE ( ADDCOLUMNS ( FILTER ( VALUES ( DimEstacion[Estacion] ), [Estación evaluable] = 1 ), "base", [Percentil 99 diario], "arriba", VAR D = CALCULATETABLE ( FILTER ( ADDCOLUMNS ( SUMMARIZE ( FactMedicion, DimFecha[Fecha] ), "@h", [Mediciones], "@m", [Concentración media] ), [@h] >= 18 ) ) VAR N = COUNTROWS ( D ) VAR K = CEILING ( 99 * N / 100, 1 ) RETURN MINX ( TOPN ( N - K + 1, D, [@m], DESC ), [@m] ), "inc", VAR D = CALCULATETABLE ( FILTER ( ADDCOLUMNS ( SUMMARIZE ( FactMedicion, DimFecha[Fecha] ), "@h", [Mediciones], "@m", [Concentración media] ), [@h] >= 18 ) ) RETURN PERCENTILEX.INC ( D, [@m], 0.99 ), "exc", VAR D = CALCULATETABLE ( FILTER ( ADDCOLUMNS ( SUMMARIZE ( FactMedicion, DimFecha[Fecha] ), "@h", [Mediciones], "@m", [Concentración media] ), [@h] >= 18 ) ) RETURN PERCENTILEX.EXC ( D, [@m], 0.99 ), "dias", VAR D = CALCULATETABLE ( FILTER ( ADDCOLUMNS ( SUMMARIZE ( FactMedicion, DimFecha[Fecha] ), "@h", [Mediciones], "@m", [Concentración media] ), [@h] >= 18 ) ) RETURN COUNTROWS ( FILTER ( D, ROUND ( ROUND ( [@m], 9 ), 0 ) > 45 ) ) + 0 ), DimContaminante[Contaminante] = "PM10", DimFecha[Año] = 2025 )',
    "d_fechas": "EVALUATE SELECTCOLUMNS ( DimFecha, \"Fecha\", DimFecha[Fecha], \"Año\", DimFecha[Año], \"Mes\", DimFecha[Mes], \"NombreMes\", DimFecha[NombreMes], \"DiaSemana\", DimFecha[DiaSemana], \"TipoDia\", DimFecha[TipoDia], \"Temporada\", DimFecha[Temporada], \"AñoCompleto\", DimFecha[AñoCompleto] )",
}

if MODE == "gen":
    visuals = read_report()
    blocks = [f"### {n}\n{q}" for n, q in DIRECT.items()] + [f"### {v['id']}\n{dax_query(v)}" for v in visuals]
    blocks += [f"### {v['id']}_total\n{dax_query({**v, 'groups': [g for g in v['groups'] if g[0] != 'DimEstacion']})}"
               for v in visuals if v["totals"]]
    (WORK / "queries.txt").write_text("\n".join(blocks) + "\n", encoding="utf-8")
    print(len(visuals), "visuales con datos")
    sys.exit()


# ---------- vía 2: cálculo independiente ----------
def tsv(name):
    with (WORK / f"{name}.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    return rows[0], rows[1:]


def short(h):
    return h[h.index("[") + 1:-1] if "[" in h else h


def table(name):
    head, rows = tsv(name)
    return [dict(zip([short(h) for h in head], r)) for r in rows]


empty = [n for n in ("d_fechas", "d_umbrales", "d_estaciones", "d_daily", "d_muestreo") if not table(n)]
if empty:
    sys.exit(f"El modelo abierto está incompleto (consultas sin filas: {', '.join(empty)}). "
             "En Power BI Desktop pulsa Inicio → Actualizar (aplicar un parámetro no basta) y repite 'gen' y q_tsv.ps1.")

stations = {r["Estacion"]: r for r in table("d_estaciones")}
umbrales = table("d_umbrales")
failures = []

# calendario propio y contraste con DimFecha
cal = {}
d = dt.date(2011, 1, 1)
while d <= dt.date(2026, 12, 31):
    cal[d] = {"Año": d.year, "Mes": d.month, "NombreMes": MONTHS[d.month - 1], "DiaSemana": d.isoweekday(),
              "TipoDia": "Fin de semana" if d.isoweekday() >= 6 else "Laborable", "Temporada": SEASON[d.month],
              "AñoCompleto": dt.date(d.year, 12, 31) <= LAST}
    d += dt.timedelta(days=1)
bad_dates = 0
for r in table("d_fechas"):
    c = cal[dt.date.fromisoformat(r["Fecha"])]
    got = (int(r["Año"]), int(r["Mes"]), r["NombreMes"], int(r["DiaSemana"]), r["TipoDia"], r["Temporada"], r["AñoCompleto"] == "True")
    bad_dates += got != (c["Año"], c["Mes"], c["NombreMes"], c["DiaSemana"], c["TipoDia"], c["Temporada"], c["AñoCompleto"])
print(f"DimFecha frente a calendario propio: {len(cal)} días, {bad_dates} diferencias")

daily = [(r["Contaminante"], r["Estacion"], dt.date.fromisoformat(r["Fecha"]), int(r["N"]), float(r["S"])) for r in table("d_daily")]
# pares con valores "Sin corregir" o "No contrastado": se muestran, pero no entran en el cumplimiento
excluded = {(r["Contaminante"], r["Estacion"], dt.date.fromisoformat(r["Fecha"]).year)
            for r in table("d_daily") if r["Comparable"] != "True"}
hourly = [(r["Contaminante"], r["Estacion"], int(r["Año"]), int(r["DiaSemana"]), int(r["HoraOficial"]), int(r["N"]), float(r["S"])) for r in table("d_hourly")]
annual = defaultdict(lambda: [0, 0.0])
for c, s, f, n, tot in daily:
    a = annual[(c, s, f.year)]
    a[0] += n
    a[1] += tot


sampled = defaultdict(lambda: [0, 0.0])  # mediciones aleatorias: (contaminante, estación, año) -> [muestras, suma]
for r in table("d_muestreo"):
    a = sampled[(r["C"], r["E"], int(r["F"][:4]))]
    a[0] += 1
    a[1] += float(r["V"])
sampled = dict(sampled)
pairs_with_data = set(annual) | set(sampled)


def year_days(y):
    return 366 if calendar.isleap(y) else 365


def uncorrected(c, s, y):
    return (c, s, y) in excluded and (c, s, y) not in sampled


def mean_of(c, s, y):
    """Media del año: la de las mediciones aleatorias si las hay; si no, la de todas las horas."""
    source = sampled if (c, s, y) in sampled else annual
    if (c, s, y) not in source:
        return None
    n, t = source[(c, s, y)]
    return t / n


def coverage_of(c, s, y):
    """Cobertura anual: días muestreados sobre días del año, u horas con dato sobre horas del año."""
    if (c, s, y) in sampled:
        return sampled[(c, s, y)][0] / year_days(y)
    return annual[(c, s, y)][0] / (year_days(y) * 24) if (c, s, y) in annual else None


def round_half_up(x, places=0):
    return float(Decimal(repr(round(x, 9))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


# máximo diario de las medias móviles de 8 h en Hora de Europa Central (UTC + 1) y validez del año
ORIGIN = dt.date(2011, 1, 1)
series = defaultdict(dict)
for r in table("d_8h"):
    index = (dt.date.fromisoformat(r["F"]) - ORIGIN).days * 24 + int(r["H"]) + 1
    series[(r["C"], r["E"])][index] = float(r["V"])
day8 = defaultdict(dict)  # (contaminante, estación, año) -> {fecha: máximo válido o None}
year8 = {}  # (contaminante, estación, año) -> (válido RD, válido UE)
for (c, s), values in series.items():
    means = defaultdict(list)
    for end in range(min(values), max(values) + 8):
        window = [values[k] for k in range(end - 7, end + 1) if k in values]
        if len(window) >= 6:
            means[end // 24].append(sum(window) / len(window))
    hours = defaultdict(int)
    daytime = defaultdict(int)
    for k in values:
        hours[k // 24] += 1
        daytime[k // 24] += 8 <= k % 24 <= 19
    by_year = defaultdict(list)
    for d in set(means) | set(hours):
        date = ORIGIN + dt.timedelta(days=d)
        m = means.get(d, [])
        day8[(c, s, date.year)][date] = round(max(m), 6) if len(m) >= 18 else None
        by_year[date.year].append((date, len(m) >= 18, hours.get(d, 0), daytime.get(d, 0)))
    for y, rows_ in by_year.items():
        total_hours = (366 if calendar.isleap(y) else 365) * 24
        n = sum(h for _, _, h, _ in rows_)
        summer = sum(h for date, _, h, _ in rows_ if 4 <= date.month <= 9)
        if c == "O3":
            good = 0
            for month in range(4, 10):
                valid_days = sum(v for date, v, _, _ in rows_ if date.month == month)
                light = sum(h for date, _, _, h in rows_ if date.month == month)
                good += valid_days >= 27 and 10 * light >= 9 * calendar.monthrange(y, month)[1] * 12
            rd = good >= 5
            ue = (100 * n >= 85 * total_hours and 100 * summer >= 85 * 183 * 24
                  and 100 * (n - summer) >= 85 * (total_hours - 183 * 24))
        else:
            rd = ue = 10 * n >= 9 * total_hours
        year8[(c, s, y)] = (rd, ue)


def valid8(c, s, y, norm):
    return year8.get((c, s, y), (False, False))[1 if norm == "UE 2030" else 0]


def days_over8(c, s, y, norm):
    """(días sobre el umbral octohorario o None si la norma no lo fija, hay algún día válido)."""
    u = threshold(c, norm, EIGHT, y, y)
    maxima = [m for m in day8.get((c, s, y), {}).values() if m is not None]
    if u is None:
        return None, bool(maxima)
    return sum(round_half_up(m) > u for m in maxima), bool(maxima)


def triad(s, end, norm):
    """(años válidos, media de superaciones, supera) del trienio de O3 que termina en `end`, o None."""
    allowed = threshold("O3", norm, EIGHT, end, end, "SuperacionesMax")
    if allowed is None or end < 2013 or end > 2025 or not any(days_over8("O3", s, y, norm)[1] for y in range(end - 2, end + 1)):
        return None
    used = [y for y in range(end - 2, end + 1) if valid8("O3", s, y, norm)]
    if not used:
        return 0, None, False
    mean = sum(days_over8("O3", s, y, norm)[0] for y in used) / len(used)
    return len(used), mean, round_half_up(mean) > allowed


def threshold(cont, norm, indicator, ymin, ymax, column="Valor"):
    cand = [u for u in umbrales if u["Contaminante"] == cont and u["Norma"] == norm and u["Indicador"] == indicator
            and u["TipoValor"] in APPLICABLE and (not u["AñoDesde"] or int(u["AñoDesde"]) <= ymin)
            and (not u["AñoHasta"] or int(u["AñoHasta"]) >= ymax)]
    if not cand:
        return None
    best = min(APPLICABLE[u["TipoValor"]] for u in cand)
    chosen = [u for u in cand if APPLICABLE[u["TipoValor"]] == best]
    if len(chosen) != 1 or not chosen[0][column]:
        return None
    return float(chosen[0][column])


def above(value, limit):
    """Redondeo único antes de comparar (Decisión 2011/850/UE, anexo I.A.2), comercial y con los decimales
    del valor legislado (0, salvo 1 en el benceno de 3,4)."""
    places = 0 if limit == int(limit) else 1
    return float(Decimal(repr(round(value, 9))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)) > limit


def has_threshold(cont, norm, indicator, need_max=False):
    return any(u["Contaminante"] == cont and u["Norma"] == norm and u["Indicador"] == indicator and u["TipoValor"] in APPLICABLE
               and (not need_max or u["SuperacionesMax"]) for u in umbrales)


def attr(prop, c=None, s=None, f=None, extra=None):
    if prop == "Contaminante":
        return c
    if prop == "Estacion":
        return s
    if prop in ("Nombre", "Tipo", "Area"):
        return stations[s][prop]
    if prop == "Fecha":
        return f
    if extra and prop in extra:
        return extra[prop]
    return cal[f][prop]


def passes(value, kind, ref):
    if kind == "in":
        return value in ref
    op, x = ref
    return {0: value == x, 1: value > x, 2: value >= x, 3: value < x, 4: value <= x}[op]


def parse(x):
    if x == "":
        return None
    try:
        return float(x)
    except ValueError:
        return x


def equal(a, b):
    if a is None or b is None:
        return False
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= 1e-9 * max(1.0, abs(b))


EIGHT = "Máx. diario media móvil 8 h"


def message_text(measure, sel, empty):
    """Texto que debe mostrar el aviso para una combinación de segmentadores (None = sin aviso)."""
    kind = measure[len(MESSAGE):]
    if not empty:
        return None
    if kind == "superaciones de corto plazo":
        if sel[NORM] == "OMS 2021":
            return "Ninguna estación-año válida tiene el percentil 99 sobre la guía."
        return ("Ninguna observada con esta norma. Los años con pocos datos no acreditan cumplimiento y los valores "
                "«Sin corregir» no se cuentan.")
    if kind == "superaciones anuales":
        return "Ninguna estación-año evaluable supera un umbral anual con esta norma."
    if kind == "estaciones excluidas":
        c, y = sel[("DimContaminante", "Contaminante")], int(sel[("DimFecha", "Año")])
        has_data = any(k[0] == c and k[2] == y for k in pairs_with_data)
        return "Ninguna estación excluida ese año." if has_data else "Sin datos de este contaminante ese año."
    return {"mismo periodo": "Sin datos de este contaminante en enero–septiembre de 2025 ni de 2026.",
            "estaciones evaluables": "Ninguna estación evaluable para este contaminante y año.",
            "marzo-junio": "Sin datos de este contaminante en marzo–junio de 2019 ni de 2020 en estas estaciones."}[kind]


def check_message(card, report):
    """Compara la tarjeta de aviso con el vaciado que la vía 2 calcula para la tabla que tiene delante."""
    tables = [x for x in report if x["page"] == card["page"] and x["box"] == card["box"] and not x["message"]]
    assert len(tables) == 1, ("tabla del aviso no identificada", card["measures"])
    tab = tables[0]
    assert set(card["slicers"]) == set(tab["slicers"]), ("el aviso y su tabla no siguen los mismos segmentadores", card["measures"])
    keys, rows = expected_for(tab)
    domain = []
    for e, p in card["slicers"]:
        allowed = [(kd, ref) for _, pp, kd, ref in card["cols"] if pp == p]
        if (e, p) == NORM:
            base = sorted({u["Norma"] for u in umbrales})
        elif p == "Año":
            base = list(range(2011, 2026))
        else:
            base = [x for x in sorted({r[0] for r in daily}) if all(passes(x, kd, ref) for kd, ref in allowed)]
        domain.append([str(x) for x in base])
    head, raw = tsv(card["id"])
    idx = [head.index(f"{e}[{p}]") for e, p in card["slicers"]]
    value = head.index(f"[{card['measures'][0]}]")
    got = {tuple(r[i] for i in idx): r[value] for r in raw if r[value] != ""}
    pos = [keys.index(k) for k in card["slicers"]]
    filled = {tuple(k[i] for i in pos) for k in rows}
    diff = shown = 0
    combos = list(itertools.product(*domain))
    for combo in combos:
        sel = dict(zip(card["slicers"], combo))
        exp = message_text(card["measures"][0], sel, combo not in filled)
        shown += exp is not None
        if got.get(combo) != exp:
            diff += 1
            failures.append((card["measures"][0], combo, got.get(combo), exp))
    diff += len(set(got) - set(combos))
    return shown, len(combos), diff


def official(utc):
    """Hora oficial peninsular: UTC+2 entre el último domingo de marzo y el de octubre (cambio a la 01:00 UTC); si no, UTC+1."""
    def last_sunday(month):
        d = dt.date(utc.year, month, 31)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)
    start = dt.datetime.combine(last_sunday(3), dt.time(1))
    end = dt.datetime.combine(last_sunday(10), dt.time(1))
    return utc + dt.timedelta(hours=2 if start <= utc < end else 1)


EIGHT_MEASURES = {"Ozono salud (texto)", "Fondo ozono salud", "Fondo año 8 h no válido", "Máximo diario 8 h", "Días sobre umbral 8 h",
                  "Estaciones-trienio sobre el valor objetivo para la salud (O3)", "Estaciones-trienio sin año válido (O3)",
                  "Estaciones-año sobre límite 8 h (CO)"}


def expected_8h(v):
    keys = []
    for g in v["slicers"] + v["groups"]:
        if g not in keys:
            keys.append(g)
    assert keys[0] == NORM and set(p for _, p in keys[1:]) <= {"Nombre", "Año"}, keys
    cont = next(ref for _, p, kd, ref in v["cols"] if p == "Contaminante" and kd == "in")
    assert len(cont) == 1
    c = cont[0]
    complete = list(range(2011, 2026))
    out = {}
    for norm in sorted({u["Norma"] for u in umbrales}):
        if len(keys) > 1:
            for s in stations:
                for y in complete:
                    if (c, s, y) not in day8 and not ("Ozono salud (texto)" in v["measures"] and triad(s, y, norm) is not None):
                        continue
                    vals = {}
                    for m in v["measures"]:
                        t = triad(s, y, norm) if c == "O3" else None
                        n, has = days_over8(c, s, y, norm)
                        maxima = [x for x in day8[(c, s, y)].values() if x is not None]
                        if m == "Ozono salud (texto)" and norm == "OMS 2021":
                            value = p99(maxima)
                            vals[m] = None if value is None else float(int(round_half_up(value)))
                        elif m == "Fondo ozono salud" and norm == "OMS 2021":
                            flag = who_flag(c, s, y)
                            vals[m] = None if not maxima else ("#D9D9D9" if flag is None else "#F4B6B6" if flag else None)
                        elif m == "Ozono salud (texto)":
                            vals[m] = None if t is None else ("s/d" if t[0] == 0 else f"{int(round_half_up(t[1]))} ({t[0]})")
                        elif m == "Fondo ozono salud":
                            vals[m] = None if t is None else ("#D9D9D9" if t[0] == 0 else "#F4B6B6" if t[2] else None)
                        elif m == "Días sobre umbral 8 h":
                            vals[m] = n if has else None
                        elif m == "Máximo diario 8 h":
                            vals[m] = max(maxima) if maxima else None
                        elif m == "Fondo año 8 h no válido":
                            vals[m] = None if valid8(c, s, y, norm) else "#D9D9D9"
                        else:
                            raise ValueError("medida sin segunda vía: " + m)
                    if any(x is not None for x in vals.values()):
                        row = {"Nombre": stations[s]["Nombre"], "Año": str(y)}
                        out[(norm,) + tuple(row[p] for _, p in keys[1:])] = vals
            continue
        vals = {}
        for m in v["measures"]:
            val = None
            if m.startswith("Estaciones-trienio"):
                found = [t for s in stations for y in complete if (t := triad(s, y, norm)) is not None]
                if m.endswith("sin año válido (O3)"):
                    val = sum(t[0] == 0 for t in found) if found else None
                elif any(t[0] for t in found):
                    val = sum(t[2] for t in found)
            elif m == "Estaciones-año sobre límite 8 h (CO)":
                allowed = threshold(c, norm, EIGHT, 2011, 2025, "SuperacionesMax")
                pairs = [(s, y) for s in stations for y in complete if days_over8(c, s, y, norm)[1]]
                if allowed is not None:
                    over = sum(days_over8(c, s, y, norm)[0] > allowed for s, y in pairs)
                    if over or any(year8[(c, s, y)][0] for s, y in pairs):
                        val = over
            elif m == "Estaciones-año sobre la guía OMS (percentil 99)":
                flags = [who_flag(c, s, y) for s in stations for y in complete]
                if norm == "OMS 2021" and any(f is not None for f in flags):
                    val = sum(f == 1 for f in flags)
            elif m == "Días sobre umbral 8 h":
                counted = [days_over8(c, s, y, norm) for s in stations for y in complete]
                if threshold(c, norm, EIGHT, 2011, 2025) is not None and any(h for _, h in counted):
                    val = sum(n for n, _ in counted)
            elif m == "Días sobre umbral diario":
                comparable = [(f, n, t) for cc, s, f, n, t in daily if cc == c and f.year <= 2025 and (c, s, f.year) not in excluded]
                if has_threshold(c, norm, "Media diaria") and comparable:
                    val = sum(n >= 18 and above(t / n, threshold(c, norm, "Media diaria", f.year, f.year)) for f, n, t in comparable)
            else:
                raise ValueError("medida sin segunda vía: " + m)
            vals[m] = val
        if any(x is not None for x in vals.values()):
            out[(norm,)] = vals
    return keys, out


def evaluable(c, s, y):
    """1 evaluable, 0 excluido, None sin datos o año incompleto. Con mediciones aleatorias, 1; en ozono,
    año válido según el RD 102/2011; en el resto, al menos el 90 % de las horas y valores comparables."""
    if y > 2025 or (c, s, y) not in pairs_with_data:
        return None
    if (c, s, y) in sampled:
        return 1
    if c == "O3":
        return int(valid8("O3", s, y, "RD 102/2011"))
    return int((c, s, y) not in excluded and coverage_of(c, s, y) >= 0.9)


# medias diarias válidas (al menos 18 h) de los pares comparables
daymeans = defaultdict(list)
for c_, s_, f_, n_, t_ in daily:
    if n_ >= 18 and (c_, s_, f_.year) not in excluded:
        daymeans[(c_, s_, f_.year)].append(t_ / n_)
comparable_pairs = {(c_, s_, f_.year) for c_, s_, f_, _, _ in daily if (c_, s_, f_.year) not in excluded}


def p99(values):
    """Valor de la posición 0,99 N redondeada (rango más próximo), de menor a mayor."""
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max((99 * len(ordered) + 50) // 100, 1) - 1]


def short_values(c, s, y):
    if c == "O3":
        return [m for m in day8.get((c, s, y), {}).values() if m is not None]
    return daymeans.get((c, s, y), [])


def short_limit(c, norm, y):
    return threshold(c, norm, EIGHT if c == "O3" else "Media diaria", y, y)


def who_flag(c, s, y):
    """1 sobre la guía OMS de corto plazo por percentil 99, 0 no, None sin guía o año no válido."""
    guide = short_limit(c, "OMS 2021", y)
    if y > 2025 or guide is None:
        return None
    if c == "O3":
        ok = valid8("O3", s, y, "RD 102/2011")
    else:
        ok = (c, s, y) in annual and (c, s, y) not in excluded and annual[(c, s, y)][0] / (year_days(y) * 24) >= 0.9
    value = p99(short_values(c, s, y))
    return int(above(value, guide)) if ok and value is not None else None


def days_over_daily(c, s, y, norm):
    """Días sobre el umbral diario de un par comparable (None si no hay umbral o no es comparable)."""
    u = threshold(c, norm, "Media diaria", y, y)
    if u is None or (c, s, y) not in comparable_pairs:
        return None
    return sum(above(v, u) for v in daymeans.get((c, s, y), []))


def list_keys(v):
    keys = []
    for g in v["slicers"] + v["groups"]:
        if g not in keys:
            keys.append(g)
    assert keys[0] == NORM and [p for _, p in keys[1:]] == ["Contaminante", "Nombre", "Año"], keys
    return keys


CONTAMINANTS = sorted({k[0] for k in pairs_with_data})


def expected_short(v):
    """Tabla de superaciones de corto plazo: una fila por contaminante, estación y año completo que supera."""
    keys = list_keys(v)
    out = {}
    for norm in sorted({u["Norma"] for u in umbrales}):
        for c in CONTAMINANTS:
            for s in stations:
                for y in range(2011, 2026):
                    allowed = threshold(c, norm, "Media diaria", y, y, "SuperacionesMax")
                    if norm == "OMS 2021":
                        if who_flag(c, s, y) != 1:
                            continue
                        n = days_over8(c, s, y, norm)[0] if c == "O3" else days_over_daily(c, s, y, norm)
                        value = p99(short_values(c, s, y))
                    else:
                        n = days_over_daily(c, s, y, norm) if allowed is not None else None
                        if n is None or n <= allowed:
                            continue
                        value = None
                    out[(norm, c, stations[s]["Nombre"], str(y))] = {
                        "Días sobre el umbral de corto plazo": n, "Superaciones permitidas diarias": allowed,
                        "Percentil 99 (OMS)": value, "Umbral de corto plazo": short_limit(c, norm, y)}
    return keys, out


def expected_annual_list(v):
    """Tabla de superaciones anuales: estaciones-año evaluables sobre el umbral anual, de todos los contaminantes."""
    keys = list_keys(v)
    out = {}
    for norm in sorted({u["Norma"] for u in umbrales}):
        for c, s, y in sorted(pairs_with_data):
            u = threshold(c, norm, "Media anual", y, y)
            if u is not None and evaluable(c, s, y) == 1 and above(mean_of(c, s, y), u):
                out[(norm, c, stations[s]["Nombre"], str(y))] = {
                    "Media anual": mean_of(c, s, y), "Umbral anual": u,
                    "Tipo de medición": "Muestreo aleatorio" if (c, s, y) in sampled else "Continua"}
    return keys, out


def same_period_days(s, y, norm):
    values = [m for d, m in day8.get(("O3", s, y), {}).items() if m is not None and d.month <= 9]
    u = threshold("O3", norm, EIGHT, y, y)
    return sum(round_half_up(m) > u for m in values) if values and u is not None else None


def expected_same_period(v):
    """Días de ozono sobre el umbral en enero–septiembre de 2025 y 2026, por estación."""
    keys = []
    for g in v["slicers"] + v["groups"]:
        if g not in keys:
            keys.append(g)
    assert keys[0] == NORM and [p for _, p in keys[1:]] == ["Nombre", "Año"], keys
    out = {}
    for norm in sorted({u["Norma"] for u in umbrales}):
        for s in stations:
            for y in (2025, 2026):
                n = same_period_days(s, y, norm)
                if n is not None:
                    out[(norm, stations[s]["Nombre"], str(y))] = {"Días sobre umbral 8 h": n}
    return keys, out


def expected_for(v):
    if "Días sobre el umbral de corto plazo" in v["measures"]:
        return expected_short(v)
    if ("DimContaminante", "Contaminante") in v["groups"] and any(m == "Estaciones-año sobre umbral anual" for m, _ in v["mfilters"]):
        return expected_annual_list(v)
    if v["totals"]:
        return expected_same_period(v)
    return expected_8h(v) if EIGHT_MEASURES & set(v["measures"]) else expected(v)


def expected(v):
    keys = []
    for g in v["slicers"] + v["groups"]:
        if g not in keys:
            keys.append(g)
    data_keys = [k for k in keys if k != NORM]
    cols = [x for x in v["cols"] if (x[0], x[1]) != NORM]
    uses_hour = any(e == "DimHora" for e, _ in keys)
    props = [p for _, p in data_keys]
    names = list(dict.fromkeys(v["measures"] + [m for m, _ in v["mfilters"]]))
    buckets = {}

    def bucket(k):
        if k not in buckets:
            buckets[k] = {"n": 0, "s": 0.0, "st": defaultdict(lambda: [0, 0.0]), "days": []}
        return buckets[k]

    if uses_hour:
        for c, s, year, wd, hour, n, tot in hourly:
            extra = {"Año": year, "DiaSemana": wd, "TipoDia": "Fin de semana" if wd >= 6 else "Laborable",
                     "HoraTexto": f"{hour:02d}:00", "AñoCompleto": year <= 2025}
            if "Fecha" in props:
                continue
            if all(passes(attr(p, c, s, None, extra), k, ref) for _, p, k, ref in cols):
                b = bucket(tuple(attr(p, c, s, None, extra) for p in props))
                b["n"] += n
                b["s"] += tot
                b["st"][s][0] += n
                b["st"][s][1] += tot
    else:
        for c, s, f, n, tot in daily:
            if all(passes(attr(p, c, s, f), k, ref) for _, p, k, ref in cols):
                b = bucket(tuple(attr(p, c, s, f) for p in props))
                b["n"] += n
                b["s"] += tot
                b["st"][s][0] += n
                b["st"][s][1] += tot
                b["days"].append((c, s, f, n, tot))

    # las estaciones-año con mediciones aleatorias pueden no tener ninguna hora en FactMedicion
    annual_names = {"Media anual", "Cobertura anual", "Estación evaluable", "Concentración media (estaciones evaluables)",
                    "Estaciones-año sobre umbral anual", "Estaciones-año con datos insuficientes", "Estaciones-año sin corregir"}
    if annual_names & set(names) and not uses_hour:
        for c, s, y in sampled:
            f = dt.date(y, 1, 1)
            if all(passes(attr(p, c, s, f), k, ref) for _, p, k, ref in cols):
                bucket(tuple(attr(p, c, s, f) for p in props))

    # los umbrales no son BLANK en celdas sin datos: el visual también las pide (todas las estaciones y años)
    if "Umbral anual" in v["measures"] and not uses_hour:
        domains = []
        for e, p_ in data_keys:
            allowed = [(kd, ref) for ee, pp, kd, ref in cols if pp == p_]
            base = {"Contaminante": sorted({r[0] for r in daily}), "Año": list(range(2011, 2027))}.get(p_)                 or sorted({st[p_] for st in stations.values()})
            domains.append([x for x in base if all(passes(x, kd, ref) for kd, ref in allowed)])
        for combo in itertools.product(*domains):
            bucket(tuple(combo))

    def dates_for(k):
        sel = dict(zip(props, k))
        flt = [(p_, kd, ref) for e, p_, kd, ref in cols if e == "DimFecha"] +               [(p_, "in", [sel[p_]]) for e, p_ in data_keys if e == "DimFecha"]
        return [d_ for d_ in cal if all(passes(attr(p_, f=d_), kd, ref) for p_, kd, ref in flt)]

    norms = sorted({u["Norma"] for u in umbrales}) if NORM in keys else [None]
    out = {}
    date_cache = {}
    for k, b in buckets.items():
        sel = dict(zip(props, k))
        dsig = tuple((p, sel[p]) for e, p in data_keys if e == "DimFecha")
        if dsig not in date_cache:
            date_cache[dsig] = dates_for(k)
        dates = date_cache[dsig]
        years = sorted({cal[d_]["Año"] for d_ in dates})
        if not years:
            continue
        st_filters = [(p, kd, ref) for e, p, kd, ref in cols if e == "DimEstacion"] + \
                     [(p, "in", [sel[p]]) for e, p in data_keys if e == "DimEstacion"]
        sts = [s for s in stations if all(passes(attr(p, s=s), kd, ref) for p, kd, ref in st_filters)]
        if "Contaminante" in sel:
            cont = sel["Contaminante"]
        else:
            allowed = [ref for e, p, kd, ref in cols if p == "Contaminante" and kd == "in"]
            cont = allowed[0][0] if allowed and len(allowed[0]) == 1 else None
        single_station = sts[0] if len(sts) == 1 else None
        possible = sum(1 for d_ in dates if d_ <= LAST) * (1 if uses_hour else 24)
        complete = [y for y in years if y <= 2025]
        for norm in norms:
            vals = {}
            for m in names:
                val = None
                if m == "Concentración media":
                    val = b["s"] / b["n"] if cont and b["n"] else None
                elif m == "Concentración media (estaciones evaluables)":
                    if cont and len(years) == 1:
                        means = [mean_of(cont, s_, years[0]) for s_ in sts if evaluable(cont, s_, years[0]) == 1]
                        val = sum(means) / len(means) if means else None
                elif m in ("Estación evaluable", "Motivo de exclusión", "Media anual (sin corregir)", "Media anual",
                           "Cobertura anual", "Tipo de medición", "% del umbral anual", "Media anual (datos insuficientes)",
                           "Fondo datos insuficientes"):
                    if cont and single_station and len(years) == 1:
                        pair = (cont, single_station, years[0])
                        state = evaluable(*pair)
                        mean = mean_of(*pair)
                        marked = years[0] <= 2025 and pair in annual and uncorrected(*pair)
                        low = state == 0 and not marked
                        if m == "Estación evaluable":
                            val = state
                        elif m == "Motivo de exclusión":
                            val = None if state != 0 else "Sin corregir" if marked else "Datos insuficientes"
                        elif m == "Media anual (sin corregir)":
                            val = mean if marked else None
                        elif m == "Media anual":
                            val = mean
                        elif m == "Cobertura anual":
                            val = coverage_of(*pair)
                        elif m == "Tipo de medición":
                            val = None if mean is None else "Muestreo aleatorio" if pair in sampled else "Continua"
                        elif m == "% del umbral anual":
                            u = threshold(cont, norm, "Media anual", years[0], years[0])
                            val = mean / u if u and mean is not None and not uncorrected(*pair) else None
                        elif m == "Media anual (datos insuficientes)":
                            val = mean if low else None
                        else:
                            val = "#FCE4D6" if marked else "#D9D9D9" if low else "#DDEBF7" if pair in sampled else None
                elif m == "Estaciones-año sin corregir":
                    pairs = [(s, y) for s in sts for y in complete if (cont, s, y) in pairs_with_data]
                    val = sum(uncorrected(cont, s, y) for s, y in pairs) if cont and pairs else None
                elif m == "Cobertura %":
                    val = b["n"] / possible if cont and single_station and possible and b["n"] else None
                elif m == "Umbral anual":
                    val = threshold(cont, norm, "Media anual", years[0], years[-1]) if cont else None
                elif m == "Superaciones permitidas diarias":
                    val = threshold(cont, norm, "Media diaria", years[0], years[-1], "SuperacionesMax") if cont else None
                elif m in ("Estaciones-año sobre umbral anual", "Estaciones-año con datos insuficientes"):
                    pairs = [(s, y) for s in sts for y in complete if (cont, s, y) in pairs_with_data]
                    if m.endswith("insuficientes"):
                        val = (sum(evaluable(cont, s, y) == 0 and not uncorrected(cont, s, y) for s, y in pairs)
                               if cont and pairs else None)
                    else:
                        ok = [(s, y) for s, y in pairs if evaluable(cont, s, y) == 1]
                        if cont and norm and has_threshold(cont, norm, "Media anual") and ok:
                            val = sum((u := threshold(cont, norm, "Media anual", y, y)) is not None
                                      and above(mean_of(cont, s, y), u) for s, y in ok)
                elif m in ("Días sobre umbral diario", "Estaciones-año que incumplen (diario)"):
                    over = defaultdict(int)
                    if uses_hour:
                        raise ValueError("medida diaria con eje horario")
                    comparable = [x for x in b["days"] if (x[0], x[1], x[2].year) not in excluded]
                    for c, s, f, n, t in comparable:
                        u = threshold(c, norm, "Media diaria", f.year, f.year)
                        if u is not None and n >= 18 and above(t / n, u):
                            over[(s, f.year)] += 1
                    if m.startswith("Días"):
                        val = sum(over.values()) if cont and norm and comparable and has_threshold(cont, norm, "Media diaria") else None
                    else:
                        if cont and norm and comparable and has_threshold(cont, norm, "Media diaria", need_max=True):
                            val = sum(1 for (s, y), n in over.items()
                                      if (lim := threshold(cont, norm, "Media diaria", y, y, "SuperacionesMax")) is not None and n > lim)
                else:
                    raise ValueError("medida sin segunda vía: " + m)
                vals[m] = val
            keep = all(passes(vals[m] or 0, "cmp", ref) for m, ref in v["mfilters"])
            if not keep or all(vals[m] is None for m in v["measures"]):
                continue
            row_key = []
            for e, p in keys:
                row_key.append(norm if (e, p) == NORM else str(sel[p]))
            out[tuple(row_key)] = vals
    return keys, out


total_cells = total_diff = 0
summary = []
report = read_report()
for v in report:
    head, rows = tsv(v["id"])
    names = [short(h) for h in head]
    if any(e == "HorasSobreLimite" for e, _ in v["groups"]):
        # tabla de horas extremas: se contrasta con las filas directas sobre cada valor límite horario
        limits = {u["Contaminante"]: float(u["Valor"]) for u in umbrales
                  if u["Indicador"] == "Media horaria" and u["TipoValor"] == "Valor límite"}
        exp = {}
        for r in table("d_over"):
            if r["Contaminante"] in limits and above(float(r["Valor"]), limits[r["Contaminante"]]):
                utc = dt.datetime.fromisoformat(r["Fecha"][:10]) + dt.timedelta(hours=int(r["Hora"]))
                exp[(stations[r["Estacion"]]["Nombre"], r["Contaminante"], f"{utc:%d/%m/%Y %H:%M}",
                     f"{official(utc):%d/%m/%Y %H:%M}")] = float(r["Valor"])
        got = {}
        for r in rows:
            row = dict(zip(names, r))
            k = (row["Estación"], row["Contaminante"], row["Fecha y hora (UTC)"], row["Hora oficial"])
            got[k] = float(row["Concentración horaria sobre el límite"])
        cells, diff = len(exp), len(set(exp.items()) ^ set(got.items()))
        summary.append((v["page"], v["title"], len(got), cells, diff))
        total_cells += cells
        total_diff += diff
        continue
    if v["message"]:
        shown, cells, diff = check_message(v, report)
        summary.append((v["page"], v["measures"][0], shown, cells, diff))
        total_cells += cells
        total_diff += diff
        continue
    keys, exp = expected_for(v)
    index = {}
    for i, h in enumerate(head):
        index[h if not h.startswith("[") else short(h)] = i
    got = {}
    for r in rows:
        k = tuple(r[index[f"{e}[{p}]"]] for e, p in keys)
        vals = {m: parse(r[index[m]]) for m in dict.fromkeys(v["measures"] + [m for m, _ in v["mfilters"]])}
        if all(passes(vals[m] or 0, "cmp", ref) for m, ref in v["mfilters"]) and any(vals[m] is not None for m in v["measures"]):
            got[k] = vals
    cells = diff = 0
    for k in set(exp) | set(got):
        for m in v["measures"]:
            a = got.get(k, {}).get(m)
            b = exp.get(k, {}).get(m)
            if a is None and b is None and k in got and k in exp:
                continue
            cells += 1
            same = equal(a, b)
            if not same:
                diff += 1
                if len(failures) < 25:
                    failures.append((v["title"], k, m, a, b))
    if v["totals"]:
        t_head, t_rows = tsv(v["id"] + "_total")
        shown = {(r[t_head.index("Umbrales[Norma]")], r[t_head.index("DimFecha[Año]")]):
                 parse(r[t_head.index("[Días sobre umbral 8 h]")]) for r in t_rows}
        sums = defaultdict(int)
        for k, vals in exp.items():
            sums[(k[0], k[-1])] += vals["Días sobre umbral 8 h"]
        for k in set(shown) | set(sums):
            cells += 1
            if not equal(shown.get(k), sums.get(k)):
                diff += 1
                failures.append((v["title"], k, "total", shown.get(k), sums.get(k)))
    summary.append((v["page"], v["title"], len(got), cells, diff))
    total_cells += cells
    total_diff += diff
    (WORK / f"{v['id']}.expected.json").write_text(json.dumps({"title": v["title"], "keys": keys, "rows": [[list(k), vals] for k, vals in sorted(exp.items())]}, ensure_ascii=False), encoding="utf-8")

print("página | visual (o aviso) | filas (o avisos mostrados) | comparaciones | diferencias")
for s in summary:
    print(" | ".join(str(x) for x in s))
print(f"TOTAL comparaciones: {total_cells}; diferencias: {total_diff}")
for f in failures:
    print("DIF", f)

# cifras escritas en los textos fijos del informe y en README.md
def page_text():
    out = {}
    pages = json.loads((REPORT / "definition/pages/pages.json").read_text(encoding="utf-8"))["pageOrder"]
    for pid in pages:
        folder = REPORT / "definition/pages" / pid
        name = json.loads((folder / "page.json").read_text(encoding="utf-8"))["displayName"][0]
        chunks = []
        for f in sorted(folder.glob("visuals/*/visual.json")):
            d = json.loads(f.read_text(encoding="utf-8"))["visual"]
            for item in d.get("objects", {}).get("general", []):
                for par in item.get("properties", {}).get("paragraphs", []):
                    chunks.append("".join(run["value"] for run in par["textRuns"]))
            for part in ("title", "subTitle"):
                for item in d.get("visualContainerObjects", {}).get(part, []):
                    text = item.get("properties", {}).get("text")
                    if text:
                        chunks.append(literal(text["expr"]["Literal"]["Value"]))
        out[name] = "\n".join(chunks)
    return out


def thousands_es(n):
    return f"{n:,}".replace(",", ".")


def es(x, places=1):
    return f"{round_half_up(x, places):.{places}f}".replace(".", ",")


def en(x, places=1):
    return f"{round_half_up(x, places):.{places}f}"


written = page_text()
written["R"] = Path("README.md").read_text(encoding="utf-8")
checks = []


def claim(page, name, condition, *fragments):
    missing = [f for f in fragments if f not in written[page]]
    label = "README" if page == "R" else f"p{page}"
    checks.append((f"{label} {name}", bool(condition) and not missing, missing if missing else ([] if condition else ["condición no cumplida"])))


name_of = {s: r["Nombre"] for s, r in stations.items()}
YEARS = range(2011, 2026)
rd, ue, oms = "RD 102/2011", "UE 2030", "OMS 2021"


def readme_name(s):
    return name_of[s].replace(" - ", " – ")


def annual_over(c, norm, y):
    ev = [s for s in stations if evaluable(c, s, y) == 1]
    u = threshold(c, norm, "Media anual", y, y)
    return [s for s in ev if u is not None and above(mean_of(c, s, y), u)], ev


def daily_over(c, norm, y):
    return {s: n for s in stations if (n := days_over_daily(c, s, y, norm)) is not None}


def daily_breaches(norm, y):
    found = []
    for c in CONTAMINANTS:
        allowed = threshold(c, norm, "Media diaria", y, y, "SuperacionesMax")
        if allowed is not None:
            found += [(c, s, y) for s, n in daily_over(c, norm, y).items() if n > allowed]
    return found


over = table("d_over")
hourly_limits = {u["Contaminante"]: float(u["Valor"]) for u in umbrales
                 if u["Indicador"] == "Media horaria" and u["TipoValor"] == "Valor límite"}
extreme = [(r["Contaminante"], r["Estacion"], r["Fecha"][:10], int(r["Hora"]), float(r["Valor"])) for r in over
           if r["Contaminante"] in hourly_limits and above(float(r["Valor"]), hourly_limits[r["Contaminante"]])]
hours_per_year = defaultdict(int)
for c, s, f, _, _ in extreme:
    hours_per_year[(c, s, int(f[:4]))] += 1


def hourly_breaches(norm):
    return [k for k, n in hours_per_year.items() if n > threshold(k[0], norm, "Media horaria", k[2], k[2], "SuperacionesMax")]


# ---------- contraste oficial del valor objetivo de ozono para la salud ----------
EOI = {"ES1749A": "alsasua", "ES1662A": "funes", "ES1755A": "sanguesa", "ES1661A": "tudela", "ES1472A": "iturrama",
       "ES1740A": "plaza-de-la-cruz", "ES1747A": "rotxapea", "ES2068A": "leitza", "ES2082A": "olite", "ES2094A": "tudela-ii",
       "ES2108A": "felisa-munarriz", "ES2168A": "upna"}
BY_NAME = {"LEITZA": "leitza", "ALSASUA": "alsasua", "SANGUESA": "sanguesa", "CTCC-FUNES": "funes", "CTCC-TUDELA": "tudela",
           "ROTXAPEA": "rotxapea", "PLAZA DE LA CRUZ": "plaza-de-la-cruz", "ITURRAMA": "iturrama", "OLITE": "olite"}


def official_o3():
    """(estación, año final del trienio) -> media oficial; sin años en el comentario, la hoja no evaluó el par."""
    import openpyxl
    found, names, vegetation = {}, set(), []
    books = sorted(Path("data/miteco").glob("evaluacion_*.xlsx"))
    for f in books:
        year = int(f.stem.split("_")[1])
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        it = wb[next(n for n in wb.sheetnames if n.startswith("C_F"))].iter_rows(values_only=True)
        head_ = [str(h).strip() for h in next(it)]
        for r in it:
            x = dict(zip(head_, r))
            if "NAVARRA" not in str(x.get("CCAA", "")).upper():
                continue
            names.add(str(x.get("ESTACION") or "").strip().upper())
            if year == 2013 and str(x.get("MAGNITUD")) == "O3" and str(x.get("VALOR_LEGISLADO")) == "VOV" and str(x.get("SITUACION")).strip() == ">VOV":
                vegetation.append((EOI.get(str(x.get("EOI_STATION_CODE") or x.get("COD_EUROPEO") or "").strip())
                                   or BY_NAME.get(str(x.get("ESTACION") or "").strip().upper()),
                                   float(str(x.get("VALOR")).replace(",", ".")), str(x.get("CODIGO_ZONA"))))
            if tuple(str(x.get(k) or "").strip() for k in ("MAGNITUD", "VALOR_LEGISLADO", "ESTADISTICO")) != ("O3", "VOS", "sup120_3annos"):
                continue
            station = EOI.get(str(x.get("EOI_STATION_CODE") or x.get("COD_EUROPEO") or "").strip()) or BY_NAME.get(str(x.get("ESTACION") or "").strip().upper())
            try:
                value = float(str(x.get("VALOR")).replace(",", "."))
            except ValueError:
                continue
            comment = str(x.get("COMENTARIOS") or "")
            used = comment[comment.find("(") + 1:comment.find(")")] if "(" in comment else ""
            if station and used.strip():
                found[(station, year)] = value
    return found, len(books), names, vegetation


ministry, books, ministry_names, vegetation_2013 = official_o3()
mine_o3 = {(s, y): int(round_half_up(t[1])) for s in stations for y in range(2013, 2026) if (t := triad(s, y, rd)) and t[0]}
both = sorted(set(ministry) & set(mine_o3))
same = sum((ministry[k] > 25) == (mine_o3[k] > 25) for k in both)
exact = sum(ministry[k] == mine_o3[k] for k in both)
within = sum(abs(ministry[k] - mine_o3[k]) <= 1 for k in both)
official_over = sorted(k for k in ministry if ministry[k] > 25)
rd_o3 = defaultdict(list)
for s in stations:
    for y in range(2013, 2026):
        if (t := triad(s, y, rd)) and t[2]:
            rd_o3[s].append(y)
print(f"contraste oficial O3: {books} libros, {len(both)} pares, mismo veredicto {same}, media idéntica {exact}, a ±1 {within}; superan oficialmente {official_over}")

# ---------- página 1: respuesta corta ----------
rd_annual = [x for c in CONTAMINANTS for y in YEARS for x in annual_over(c, rd, y)[0]]
rd_daily = [b for y in range(2011, 2027) for b in daily_breaches(rd, y)]
rd_co = [(s, y) for s in stations for y in range(2011, 2027) if (days_over8("CO", s, y, rd)[0] or 0) > 0]
claim("1", "RD sin incumplimientos de valores límite", not (rd_annual or rd_daily or hourly_breaches(rd) or rd_co),
      "no se observa ningún incumplimiento de valores límite en los datos evaluables")
spans = {s: (min(v), max(v), len(v) == max(v) - min(v) + 1) for s, v in rd_o3.items()}
arguedas_used = [y for y in (2012, 2013, 2014) if valid8("O3", "arguedas", y, rd)]
spans_ok = (spans == {"arguedas": (2014, 2014, True), "funes": (2013, 2014, True), "olite": (2013, 2016, True), "tudela": (2013, 2015, True)}
            and arguedas_used == [2012] and max(f for _, s, f, _, _ in daily if s == "arguedas").year == 2013)
claim("1", "ozono sobre el valor objetivo para la salud (RD)", spans_ok)
olite_years = sorted(y for s, y in ministry if s == "olite")
mine_over = sorted((s, y) for s, v in rd_o3.items() for y in v)
checked = [k for k in mine_over if k in ministry]
official_ok = (books == 13 and both and same == len(both) and {s for s, _ in checked} == {"funes", "tudela"} and checked == official_over
               and max(y for _, y in official_over) <= 2015 and min(olite_years) == 2017 and not any("ARGUEDAS" in n for n in ministry_names))
claim("1", "contraste oficial de los trienios sobre el objetivo", official_ok)
o3_2025 = {s: n for s in stations if (n := days_over8("O3", s, 2025, rd))[1]}
olp = (sum(n > 0 for n, _ in o3_2025.values()), len(o3_2025))
claim("1", "objetivo a largo plazo para la salud en 2025", threshold("O3", rd, EIGHT, 2025, 2025) == 120)
by_measure_olp = {r["Estacion"]: int(r["Dias"]) for r in table("m_olp")}
claim("1", "objetivo a largo plazo: medida = segunda vía", by_measure_olp == {s: n for s, (n, _) in o3_2025.items()})
claim("4", "vegetación 2013 según la hoja anual",
      sorted(s for s, _, _ in vegetation_2013) == ["funes", "tudela"] and all(v > 18000 and z == "ES1503" for _, v, z in vegetation_2013),
      "en la zona Ribera en 2013, según la hoja anual")

ue_annual = {c: annual_over(c, ue, 2025) for c in CONTAMINANTS}
only = sorted((c, s) for c, (o, _) in ue_annual.items() for s in o)
ev_no2, ev_pm25 = len(ue_annual["NO2"][1]), len(ue_annual["PM2.5"][1])
pm25_iturrama = mean_of("PM2.5", "iturrama", 2025)
two = only == [("NO2", "felisa-munarriz"), ("PM2.5", "iturrama")] and ("PM2.5", "iturrama", 2025) in sampled
claim("4", "2025 UE: dos límites anuales superados", two,
      f"UE 2030 en 2025: NO2 en {name_of['felisa-munarriz']} (1 de {ev_no2} estaciones evaluables) y PM2,5 en "
      f"{name_of['iturrama']} ({es(pm25_iturrama, 0)} µg/m³, mediciones aleatorias; 1 de {ev_pm25})")
ue_o3_2025 = [s for s in stations if (t := triad(s, 2025, ue)) and t[2]]
co_2025 = sum(days_over8("CO", s, 2025, ue)[0] or 0 for s in stations) + sum(daily_over("CO", ue, 2025).values())
none_2025 = not (daily_breaches(ue, 2025) or [k for k in hours_per_year if k[2] == 2025] or ue_o3_2025 or co_2025)
claim("4", "2025 UE: sin incumplimientos diarios, horarios, de O3 para la salud ni de CO", none_2025,
      "Tampoco se superaría el valor objetivo de ozono para la salud (trienio 2023–2025) y ningún día de CO está sobre sus límites")
sample_values = [float(r["V"]) for r in table("d_muestreo") if r["E"] == "iturrama" and r["F"][:4] == "2025"]
daily_limit = threshold("PM2.5", ue, "Media diaria", 2025, 2025)
n_samples, n_over = len(sample_values), sum(above(v, daily_limit) for v in sample_values)
got = table("m_muestras")[0]
claim("1", "muestras de Iturrama sobre el límite diario: medida = segunda vía",
      (int(got["n"]), int(got["sobre"])) == (n_samples, n_over) and ("PM2.5", "iturrama", 2025) not in annual)
claim("4", "límite diario de PM2,5 no evaluado en Iturrama", daily_limit == 25,
      f"El límite diario de PM2,5 no se evalúa en {name_of['iturrama']} ({n_over} de sus {n_samples} muestras superan 25 µg/m³)")

who_year = {c: annual_over(c, oms, 2025) for c in ("NO2", "PM10", "PM2.5")}
w = {c: (len(o), len(e)) for c, (o, e) in who_year.items()}
claim("1", "2025 OMS anual", w["PM2.5"][0] == w["PM2.5"][1])
q = {}
for c in ("NO2", "PM10", "PM2.5", "SO2", "CO", "O3"):
    flags = [f for s in stations if (f := who_flag(c, s, 2025)) is not None]
    q[c] = (sum(flags), len(flags))
# sensibilidad del veredicto OMS al método del percentil
def rank_up(v):
    return v[-(-99 * len(v) // 100) - 1]


def inclusive(v):
    h = (len(v) - 1) * 0.99
    lo = int(h)
    return v[lo] + (h - lo) * (v[min(lo + 1, len(v) - 1)] - v[lo])


def exclusive(v):
    h = (len(v) + 1) * 0.99 - 1
    lo = int(h)
    return v[-1] if lo >= len(v) - 1 else v[lo] + (h - lo) * (v[lo + 1] - v[lo])


base = {(c, s, y): f for c in ("NO2", "PM10", "PM2.5", "SO2", "CO", "O3") for s in stations for y in YEARS if (f := who_flag(c, s, y)) is not None}
methods = [("Position 0.99 N rounded up", lambda v, g: above(rank_up(v), g)),
           ("Linear interpolation, inclusive (Excel, DAX `PERCENTILE.INC`)", lambda v, g: above(inclusive(v), g)),
           ("Linear interpolation, exclusive (`PERCENTILE.EXC`)", lambda v, g: above(exclusive(v), g)),
           ("More than 3 days above the guideline", lambda v, g: sum(above(x, g) for x in v) > 3),
           ("More than 4 days above the guideline", lambda v, g: sum(above(x, g) for x in v) > 4)]
lines = [f"| Position 0.99 N rounded (used here) | {sum(base.values())} | – |"]
ranges = {c: [q[c][0]] for c in ("NO2", "PM10", "PM2.5", "O3")}
for label, method in methods:
    flags = {k: int(method(sorted(short_values(*k)), short_limit(k[0], oms, k[2]))) for k in base}
    lines.append(f"| {label} | {sum(flags.values())} | {sum(flags[k] != base[k] for k in base)} |")
    for c in ranges:
        ranges[c].append(sum(v for k, v in flags.items() if k[0] == c and k[2] == 2025))
spread = {c: (min(v), max(v)) for c, v in ranges.items()}
print("percentil, 2025 (mínimo y máximo entre métodos):", spread, "| válidas:", len(base))
pm10_rows = table("m_p99_pm10")
counts_by_measure = [sum(above(float(r[k]), 45) for r in pm10_rows) for k in ("base", "arriba", "inc", "exc")]
counts_by_measure += [sum(int(r["dias"]) > k for r in pm10_rows) for k in (3, 4)]
claim("1", "rango del PM10 según el método: medidas = segunda vía",
      (min(counts_by_measure), max(counts_by_measure)) == spread["PM10"] and counts_by_measure == [c for c in ranges["PM10"]])
claim("4", "2025 OMS percentil 99", q["PM2.5"][0] == q["PM2.5"][1] and q["SO2"][0] == 0 == q["CO"][0] and q["SO2"][1] and q["CO"][1],
      f"la guía de 24 horas la superan {q['NO2'][0]} de {q['NO2'][1]} estaciones en NO2, {q['PM10'][0]} de {q['PM10'][1]} en PM10 (entre {spread['PM10'][0]} y {spread['PM10'][1]} según el método de cálculo) y las "
      f"{q['PM2.5'][0]} con medición continua en PM2,5, y ninguna en SO2 ni CO; la de 8 horas de ozono, {q['O3'][0]} de {q['O3'][1]}",
      "La guía de ozono de temporada alta no se evalúa")

fixed_sets = {c: sorted(s for s in stations if all(evaluable(c, s, y) == 1 for y in YEARS)) for c in ("NO2", "PM10", "PM2.5")}


def set_mean(c, y):
    return sum(mean_of(c, s, y) for s in fixed_sets[c]) / len(fixed_sets[c])


def triennium(c, first):
    return sum(set_mean(c, y) for y in range(first, first + 3)) / 3


fixed_series = {c: {y: set_mean(c, y) for y in YEARS} for c in ("NO2", "PM10")}
for c, values in fixed_series.items():
    print(f"conjunto fijo {c} {fixed_sets[c]}: " + ", ".join(f"{y} {v:.2f}" for y, v in values.items()))
claim("1", "tendencia NO2", fixed_sets["NO2"] == ["funes", "iturrama", "olite", "rotxapea", "tudela"] and triennium("NO2", 2023) < triennium("NO2", 2011))
pm = fixed_series["PM10"]
early, late_pm = triennium("PM10", 2013), triennium("PM10", 2023)
change = {s: sum(mean_of("PM10", s, y) for y in (2023, 2024, 2025)) / 3 - sum(mean_of("PM10", s, y) for y in (2013, 2014, 2015)) / 3
          for s in fixed_sets["PM10"]}
with Path("data/ref/particulas_version.csv").open(encoding="utf-8-sig", newline="") as f:
    reference = {(r["Estacion"], int(r["Anio"])): r["Referencia"] for r in csv.DictReader(f, delimiter=";") if r["Contaminante"] == "PM10"}
reference_change = all(reference[(s, y)] == "AEMA" for s in fixed_sets["PM10"] for y in (2011, 2012)) and all(
    reference[(s, 2013)] == "Ministerio" for s in fixed_sets["PM10"])
pm10_ok = (fixed_sets["PM10"] == ["funes", "rotxapea", "sanguesa", "tudela"] and reference_change and abs(late_pm - early) < 1
           and min(change.values()) < 0 < max(change.values()) and (pm[2011] + pm[2012]) / 2 > early)
claim("4", "tendencia PM10 desde 2013 y cambio de referencia", pm10_ok,
      f"PM10: {es(early)} µg/m³ de media en 2013–2015 y {es(late_pm)} en 2023–2025, con unas estaciones que bajan y otras que suben",
      "la bajada anterior coincide con un cambio de referencia (AEMA en 2011–2012, Ministerio desde 2013) y no se puede atribuir a una mejora")
series_by_measure = {(r["Contaminante"], r["Estacion"], int(r["Año"])): float(r["Media"]) for r in table("m_series") if r["Media"] != ""}
wanted_series = [("PM10", s, y) for s in fixed_sets["PM10"] for y in (2013, 2014, 2015, 2023, 2024, 2025)] + [
    ("PM2.5", "iturrama", 2016), ("PM2.5", "iturrama", 2025)]
claim("1", "medias de PM10 y PM2,5 citadas: medida = segunda vía",
      all(equal(series_by_measure.get(k), mean_of(*k)) for k in wanted_series))
claim("4", "PM2,5 de Iturrama con el mismo muestreo", all(("PM2.5", "iturrama", y) in sampled for y in (2016, 2025)),
      f"PM2,5 en {name_of['iturrama']}, con el mismo método de muestreo: de {es(mean_of('PM2.5', 'iturrama', 2016))} µg/m³ (2016) a {es(mean_of('PM2.5', 'iturrama', 2025))} (2025)")
o3_set = sorted((s for s in stations if all((t := triad(s, y, rd)) and t[0] == 3 for y in (2013, 2025))), key=lambda s: name_of[s])
o3_pairs = {s: (round_half_up(triad(s, 2013, rd)[1]), round_half_up(triad(s, 2025, rd)[1])) for s in o3_set}
parts = [f"{name_of[s]} (de {o3_pairs[s][0]:.0f} a {o3_pairs[s][1]:.0f})" for s in o3_set]
claim("4", "tendencia O3 por medias de trienio",
      o3_set == ["alsasua", "funes", "iturrama", "tudela"] and all(b < a for a, b in o3_pairs.values()),
      f"conjuntos fijos definidos por el proyecto (NO2, {len(fixed_sets['NO2'])} estaciones; PM10, {len(fixed_sets['PM10'])}; ozono, {len(o3_set)})",
      ", ".join(parts[:-1]) + " y " + parts[-1])
period = {y: {s: n for s in stations if (n := same_period_days(s, y, rd)) is not None} for y in (2025, 2026)}
t25, t26 = sum(period[2025].values()), sum(period[2026].values())
claim("1", "enero–septiembre: más días de ozono en 2026", set(period[2025]) == set(period[2026]) and t26 > t25)
jan_sep = {y: sum(n for s in stations if (n := same_period_days(s, y, rd)) is not None) for y in range(2011, 2027)}
claim("4", "enero–septiembre de 2026: la cifra más alta desde 2015", all(jan_sep[y] < t26 for y in range(2016, 2026)) and jan_sep[2015] >= t26,
      f"los {t26} días-estación de enero–septiembre de 2026 son la cifra más alta para ese periodo desde 2015")
by_month = {(int(r["Año"]), int(r["Mes"])): int(r["Dias"]) for r in table("m_o3_mes") if r["Dias"] != ""}
claim("1", "días de ozono de enero–septiembre: medida = segunda vía",
      all(sum(n for (y, m), n in by_month.items() if y == year and m <= 9) == jan_sep[year] for year in jan_sep))

# ---------- cuándo ----------
split = defaultdict(lambda: [0, 0.0])
for c, s, f, n, t in daily:
    if c == "NO2" and f.year <= 2025:
        for key_ in (cal[f]["TipoDia"], cal[f]["Temporada"]):
            split[(s, key_)][0] += n
            split[(s, key_)][1] += t
no2_stations = sorted({s for s, _ in split})
group = {k: t / n for k, (n, t) in split.items()}
higher = (all(group[(s, "Laborable")] > group[(s, "Fin de semana")] for s in no2_stations)
          and all(group[(s, "Invierno")] > group[(s, "Verano")] for s in no2_stations))
by_measure_no2 = {r["Estacion"]: r for r in table("m_cuando_no2") if r["lab"] != ""}
claim("1", "cuándo, NO2: medida = segunda vía",
      sorted(by_measure_no2) == no2_stations and all(equal(float(by_measure_no2[s][k]), group[(s, g)]) for s in no2_stations
          for k, g in (("lab", "Laborable"), ("fds", "Fin de semana"), ("inv", "Invierno"), ("ver", "Verano"))))
claim("4", "cuándo, NO2 por estación", higher,
      "La comparación del NO2 usa toda la serie de cada estación, incluidos años con datos insuficientes")
months = {m: sum(round_half_up(x) > 120 for (c, s, y), d in day8.items() if c == "O3" and y <= 2025
                 for date, x in d.items() if x is not None and date.month == m) for m in range(1, 13)}
season_total, all_total = sum(months[m] for m in range(4, 10)), sum(months.values())
claim("1", "cuándo, ozono: medida = segunda vía",
      all(sum(n for (y, m), n in by_month.items() if y <= 2025 and m == month) == months[month] for month in months))
claim("4", "cuándo, ozono", season_total > 0.9 * all_total and max(months, key=months.get) == 7,
      f"julio es el mes con más días-estación de ozono sobre 120 µg/m³ ({months[7]})")
used = set(o3_set) | set(fixed_sets["NO2"]) | set(fixed_sets["PM10"])
claim("1", "conjuntos fijos sin estaciones de tráfico y sin PM2,5", not any(stations[s]["Tipo"] == "Tráfico" for s in used) and not fixed_sets["PM2.5"])

# ---------- las cinco frases de la respuesta corta, enteras y con sus cifras recalculadas ----------
over_ue = [name_of[s] for c, s in only]
short_term = all(q[c][0] > 0 for c in ("NO2", "PM2.5")) and spread["PM10"][0] > 0 and spread["O3"][0] > 0
sentences = [
    ("ley vigente", not (rd_annual or rd_daily or hourly_breaches(rd) or rd_co),
     "Con la ley vigente (RD 102/2011) no se observa ningún incumplimiento de valores límite en los datos evaluables."),
    ("ozono", spans_ok and official_ok,
     "En ozono, nuestros datos muestran que se superó el valor objetivo para la salud en Funes, Olite, Tudela - Canraso y Arguedas "
     f"(esta con un solo año válido, {arguedas_used[0]}, y cerrada en 2013), en trienios que terminan entre {min(y for _, y in mine_over)} y "
     f"{max(y for _, y in mine_over)} y en ninguno de los que terminan desde {max(y for _, y in mine_over) + 1}; la evaluación oficial solo "
     f"permite contrastar Funes y Tudela - Canraso, donde coincide, y no recoge superaciones después de {max(y for _, y in official_over)}; "
     "el objetivo a largo plazo para la salud (sin fecha de cumplimiento) no se alcanza: en 2025, "
     f"{olp[0]} de {olp[1]} estaciones tuvieron algún día sobre 120 µg/m³."),
    ("2025", two and not daily_breaches(ue, 2025) and not [k for k in hours_per_year if k[2] == 2025] and short_term and w["PM2.5"][0] == w["PM2.5"][1],
     f"En 2025, con la UE 2030 (todavía no exigible) se superarían dos límites anuales, NO2 en {over_ue[0]} y PM2,5 en {over_ue[1]} "
     "(mediciones aleatorias), sin incumplimientos diarios ni horarios observados en las estaciones con medición continua; las guías de la "
     f"OMS (no vinculantes) se superan en la media anual en {w['NO2'][0]} de {w['NO2'][1]} estaciones en NO2, {w['PM10'][0]} de {w['PM10'][1]} "
     f"en PM10 y las {w['PM2.5'][0]} evaluables en PM2,5, y hay guías de corto plazo superadas en NO2, PM10, PM2,5 y ozono."),
    ("tendencia", pm10_ok and not any(stations[s]["Tipo"] == "Tráfico" for s in used) and not fixed_sets["PM2.5"]
     and all(b < a for a, b in o3_pairs.values()) and t26 > t25 and len(o3_set) == 4,
     "¿Mejora? En conjuntos fijos de estaciones evaluables (ninguna de tráfico; sin controlar el tiempo meteorológico), bajan el NO2, de "
     f"{es(triennium('NO2', 2011))} µg/m³ de media en 2011–2013 a {es(triennium('NO2', 2023))} en 2023–2025, y, en las cuatro de ozono, "
     "los días sobre 120 µg/m³ en media del trienio, del que termina en 2013 al de 2025 (aunque, sumando todas las estaciones, "
     f"enero–septiembre de 2026 tuvo más que el mismo periodo de 2025: {t26} frente a {t25} días-estación); el PM10 no muestra una mejora "
     "clara desde 2013 y ninguna estación tiene los 15 años de PM2,5 evaluables."),
    ("cuándo", higher and season_total > 0.9 * all_total,
     "¿Cuándo? En 2011–2025, el NO2 es más alto en días laborables que en fin de semana, y en invierno que en verano, en las "
     f"{len(no2_stations)} estaciones que lo midieron, y el ozono sobre 120 µg/m³ se concentra de abril a septiembre "
     f"({thousands_es(season_total)} de {thousands_es(all_total)} días-estación).")]
for label, condition, sentence in sentences:
    claim("1", f"respuesta corta: {label}", condition, sentence)


def answer_paragraphs():
    for f in REPORT.glob("definition/pages/*/visuals/*/visual.json"):
        d = json.loads(f.read_text(encoding="utf-8"))["visual"]
        for item in d.get("objects", {}).get("general", []):
            paragraphs = ["".join(r["value"] for r in p["textRuns"]) for p in item.get("properties", {}).get("paragraphs", [])]
            if paragraphs and paragraphs[0].startswith("Respuesta corta"):
                return paragraphs
    return []


found_answer = answer_paragraphs()
claim("1", "la respuesta corta es exactamente esas cinco frases y remite a la página 4",
      found_answer[1:] == [s for _, _, s in sentences] and "página 4" in found_answer[0])

# ---------- README.es.md: traducción de README.md, comparada línea a línea ----------
# Cada línea debe ser del mismo tipo y llevar las mismas cifras, nombres entre comillas invertidas, enlaces,
# imágenes y comandos. Como las cifras de README.md se comprueban arriba, quedan comprobadas también las de la versión.
KEPT_WITH_DOT = {"3.11", "24.0", "4.0", "3.26", "0.1", "0.2"}  # identificadores que no llevan coma decimal


def slug(heading):
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def parse_readme(path):
    rows, anchors, fenced = [], {}, False
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        text = line.strip()
        if text.startswith("```"):
            rows.append(("valla", text))
            fenced = not fenced
        elif fenced:
            rows.append(("código", re.sub(r"\s+#\s.*$", "", line.rstrip())))  # los comentarios sí se traducen
        else:
            heading = re.match(r"(#+) (.*)", text)
            if heading:
                anchors[slug(heading.group(2))] = len(anchors)
                kind = f"título {len(heading.group(1))}"
            elif text.startswith("|"):
                kind = f"fila de {text.count('|') - 1} celdas"
            elif text.startswith("- "):
                kind = f"viñeta {len(line) - len(line.lstrip())}"
            elif text.startswith("> "):
                kind = "cita"
            else:
                kind = "párrafo" if text else "vacía"
            rows.append((kind, line))
    return rows, anchors


def line_figures(line, spanish):
    """Cifras de una línea en forma canónica (punto decimal, sin miles) y las mal formateadas en español."""
    clean = re.sub(r"`[^`]*`", " ", line)
    clean = re.sub(r"\]\([^)]*\)", "]", clean)
    values, wrong = [], []
    for token in re.findall(r"\d+(?:[.,]\d+)*", clean):
        if spanish:
            if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", token):
                token = token.replace(".", "").replace(",", ".")
            elif re.fullmatch(r"\d+,\d+", token):
                token = token.replace(",", ".")
            elif re.fullmatch(r"\d+\.\d+", token) and token not in KEPT_WITH_DOT:
                wrong.append(token)
        elif re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", token):
            token = token.replace(",", "")
        values.append(token)
    return sorted(values), wrong


def line_names(line, anchors):
    links = []
    for target in re.findall(r"\]\(([^)]*)\)", line):
        links.append(("sección", anchors.get(target[1:])) if target.startswith("#") else ("enlace", target))
    return sorted(re.findall(r"`([^`]+)`", line)), links


english, english_anchors = parse_readme("README.md")
translated, translated_anchors = parse_readme("README.es.md")
SELECTOR = {"README.md": "**English** · [Español](README.es.md)", "README.es.md": "[English](README.md) · **Español**"}
found_selector = {"README.md": english[2][1], "README.es.md": translated[2][1]}
checks.append(("README: selector de idioma bajo el título en las dos versiones", found_selector == SELECTOR,
               [] if found_selector == SELECTOR else [found_selector]))

kinds = [(n + 1, a[0], b[0]) for n, (a, b) in enumerate(zip(english, translated)) if a[0] != b[0]]
if len(english) != len(translated):
    kinds.append(("líneas", len(english), len(translated)))
checks.append(("README.es.md: mismas secciones, tablas y bloques, línea a línea", not kinds, kinds[:3]))

bad_figures, bad_names = [], []
for n, ((kind, a), (_, b)) in enumerate(zip(english, translated), start=1):
    if n == 3:
        continue  # el selector, comprobado aparte
    if kind in ("código", "valla"):
        if a != b:
            bad_names.append((n, "comando distinto", b[:70]))
        continue
    expected_figures, _ = line_figures(a, False)
    got_figures, wrong = line_figures(b, True)
    if expected_figures != got_figures or wrong:
        bad_figures.append((n, expected_figures, got_figures, wrong))
    (code_a, links_a), (code_b, links_b) = line_names(a, english_anchors), line_names(b, translated_anchors)
    if code_a != code_b or links_a != links_b or any(target is None for _, target in links_b):
        bad_names.append((n, code_a, code_b, links_b))
checks.append(("README.es.md: mismas cifras que README.md, con formato español", not bad_figures, bad_figures[:4]))
checks.append(("README.es.md: mismos nombres, enlaces, imágenes y comandos", not bad_names, bad_names[:4]))


def manifest_dates(folder):
    """Fechas del manifiesto publicado (el del último commit): los scripts de descarga reescriben el del disco
    con la fecha de quien descarga. Sin Git, se lee el del disco."""
    path = f"data/{folder}/manifest.csv"
    published = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True)
    text = published.stdout.decode("utf-8-sig") if published.returncode == 0 else Path(path).read_text(encoding="utf-8-sig")
    return sorted({r["downloaded_at_utc"][:10] for r in csv.DictReader(io.StringIO(text))})


claim("1", "fechas de descarga en el pie",
      (manifest_dates("raw"), manifest_dates("eea"), manifest_dates("miteco")) == (["2026-11-20", "2026-12-01"], ["2026-12-01"], ["2026-12-01"]),
      "descargados el 20/11 y el 01/12/2026", "(descargado el 01/12/2026)", "(descargadas el 01/12/2026)")
claim("1", "última fecha con datos", max(f for _, _, f, _, _ in daily) == dt.date(2026, 9, 30), "hasta el 30/09")

# ---------- páginas 2 a 4 ----------
claim("2", "sin incumplimientos diarios en 2026", not (daily_breaches(rd, 2026) or daily_breaches(ue, 2026)), "en 2026 no se observa ninguno; las partículas de 2026 no se evalúan")
by_pollutant = defaultdict(list)
for row in extreme:
    by_pollutant[row[0]].append(row)
claim("3", "cuatro horas sobre un límite horario, todas en Plaza de la Cruz",
      len(extreme) == 4 and {r[1] for r in extreme} == {"plaza-de-la-cruz"} and len(by_pollutant["NO2"]) == 3
      and all(r[2].startswith("2017-04") for r in by_pollutant["NO2"])
      and [(r[2], r[4]) for r in by_pollutant["SO2"]] == [("2011-02-05", 464.0)],
      "hay 4 horas sobre un valor límite horario", "464 µg/m³ del 05/02/2011")
allowed = {(c, n): int(threshold(c, n, "Media horaria", 2025, 2025, "SuperacionesMax")) for c in ("NO2", "SO2") for n in (rd, ue)}
claim("3", "horas permitidas y ninguna supone incumplimiento", not (hourly_breaches(rd) or hourly_breaches(ue)),
      f"para el NO2, {allowed[('NO2', rd)]} horas (RD 102/2011) o {allowed[('NO2', ue)]} (UE 2030); para el SO2, "
      f"{allowed[('SO2', rd)]} o {allowed[('SO2', ue)]}")
claim("3", "guía horaria de NO2 de la OMS",
      threshold("NO2", oms, "Media horaria", 2025, 2025) in (200.0, None) and sum(above(r[4], 200) for r in by_pollutant["NO2"]) == 3,
      "(200 µg/m³), de ediciones anteriores, sigue vigente y esas 3 horas la superan")
o3 = sorted((r["Estacion"], r["Fecha"][:10], int(r["Hora"])) for r in over if r["Contaminante"] == "O3")
by_measure = table("m_o3")[0]
claim("3", "tres horas de O3 sobre el umbral de información y ninguna de alerta",
      o3 == [("tudela", "2013-07-11", h) for h in (14, 15, 16)]
      and (int(by_measure["Informacion"]), int(by_measure["Alerta"])) == (3, 0),
      "3 horas de ozono en Tudela - Canraso (11/07/2013, 14:00–17:00 UTC)", "(180 µg/m³)", "(240)")
fixed = ["alsasua", "funes", "iturrama", "leitza", "olite", "rotxapea", "sanguesa", "tudela", "tudela-ii"]
spring = {c: {y: {s for cc, s, f, _, _ in daily if cc == c and f.year == y and 3 <= f.month <= 6} for y in (2019, 2020)} for c in ("NO2", "O3", "PM10")}
claim("3", "conjunto fijo de marzo a junio",
      {c: {len(v[y] & set(fixed)) for y in v} for c, v in spring.items()} == {"NO2": {9}, "O3": {8}, "PM10": {9}}
      and all("plaza-de-la-cruz" in spring["PM10"][y] for y in (2019, 2020)) and "plaza-de-la-cruz" not in spring["NO2"][2020],
      "Nueve estaciones con NO2 en ambos años (con O3 son ocho", "En PM10 también tiene datos Plaza de la Cruz")
claim("4", "superaciones permitidas del valor objetivo para la salud",
      (threshold("O3", rd, EIGHT, 2025, 2025, "SuperacionesMax"), threshold("O3", ue, EIGHT, 2025, 2025, "SuperacionesMax")) == (25, 18),
      "se permiten 25 (RD 102/2011) o 18 (UE 2030")
claim("4", "contraste oficial", official_ok,
      f"el veredicto coincide con la evaluación oficial en los {len(both)} pares comparables (2013–2025)",
      f"de los {len(mine_over)} trienios sobre el objetivo solo {len(checked)} se pueden contrastar: Arguedas no figura en ella y Olite no figura hasta 2017")
claim("4", "trienios sin datos en el año final", spans_ok, "supera el trienio 2014 con un solo año válido, 2012")
claim("4", "vegetación 2013", sorted(s for s, _, _ in vegetation_2013) == ["funes", "tudela"], "en la zona Ribera en 2013, según la hoja anual")
claim("4", "guía de CO de 8 h", all(threshold("CO", n, EIGHT, 2025, 2025) == 10 for n in (rd, ue, oms)), "de CO de 8 h (10 mg/m³)")

# ---------- lo que cambiaría calculando el ozono en UTC (la validez del año, en HEC) ----------
utc_day = defaultdict(dict)
for (c, s), values in series.items():
    if c != "O3":
        continue
    shifted = {k - 1: v for k, v in values.items()}
    means = defaultdict(list)
    for end in range(min(shifted), max(shifted) + 8):
        window = [shifted[k] for k in range(end - 7, end + 1) if k in shifted]
        if len(window) >= 6:
            means[end // 24].append(sum(window) / len(window))
    for d, m in means.items():
        if len(m) >= 18:
            date = ORIGIN + dt.timedelta(days=d)
            utc_day[(s, date.year)][date] = round(max(m), 6)


def utc_days(s, y, limit):
    return sum(round_half_up(m) > limit for m in utc_day.get((s, y), {}).values())


def utc_triads(norm, maximum):
    total = 0
    for s in stations:
        for end in range(2013, 2026):
            valid = [y for y in range(end - 2, end + 1) if valid8("O3", s, y, norm)]
            if valid:
                total += round_half_up(sum(utc_days(s, y, 120) for y in valid) / len(valid)) > maximum
    return total


triads_cet = {n: sum(len([y for y in range(2013, 2026) if (t := triad(s, y, n)) and t[2]]) for s in stations) for n in (rd, ue)}
utc_rows = [
    ("Three-year pairs above the health target value, RD 102/2011", triads_cet[rd], utc_triads(rd, 25)),
    ("The same, EU 2030", triads_cet[ue], utc_triads(ue, 18)),
    ("Station-days above 120 µg/m³, 2011–2025", sum(days_over8("O3", s, y, rd)[0] for s in stations for y in YEARS),
     sum(utc_days(s, y, 120) for s in stations for y in YEARS)),
    ("Station-days above 100 µg/m³, 2025", sum(days_over8("O3", s, 2025, oms)[0] for s in stations), sum(utc_days(s, 2025, 100) for s in stations)),
    ("Station-years above the WHO 8-hour guideline (99th percentile)", sum(who_flag("O3", s, y) == 1 for s in stations for y in YEARS),
     sum(valid8("O3", s, y, rd) and (v := p99(list(utc_day.get((s, y), {}).values()))) is not None and above(v, 100) for s in stations for y in YEARS))]
claim("4", "UTC frente a Hora de Europa Central", True, f"así la UE 2030 daría {utc_rows[1][2]} trienios en lugar de {utc_rows[1][1]}")

# ---------- README ----------
claim("R", "respuesta corta, RD y ozono", spans_ok and official_ok,
      "Funes (three-year periods ending 2013–2014), Olite (2013–2016), Tudela – Canraso (2013–2015) and Arguedas (the period ending 2014, resting on a single valid year, 2012, at a station closed in 2013)",
      "at no station from the period ending 2017 onwards",
      f"allows only {len(checked)} of those {len(mine_over)} station × period pairs to be checked", "does not include Arguedas, or Olite before 2017",
      "records no exceedance after 2015", f"in 2025, {olp[0]} of {olp[1]} stations had at least one such day",
      "in 2013 (annual spreadsheet), from 2014 to 2017 and in 2019")
claim("R", "2025 UE", two and none_2025,
      f"NO2 at {readme_name('felisa-munarriz')} (1 of {ev_no2} assessable stations) and PM2.5 at {readme_name('iturrama')} "
      f"({en(pm25_iturrama, 0)} µg/m³, random measurements; 1 of {ev_pm25})", "(not yet enforceable)",
      f"{n_over} of its {n_samples} samples are above 25 µg/m³")
claim("R", "2025 OMS", w["PM2.5"][0] == w["PM2.5"][1] and q["PM2.5"][0] == q["PM2.5"][1] and q["SO2"][0] == 0 == q["CO"][0],
      f"{w['NO2'][0]} of {w['NO2'][1]} stations for NO2, {w['PM10'][0]} of {w['PM10'][1]} for PM10 and all {w['PM2.5'][0]} assessable stations for PM2.5",
      f"{q['NO2'][0]} of {q['NO2'][1]} stations for NO2, {q['PM10'][0]} of {q['PM10'][1]} for PM10 (between {spread['PM10'][0]} and {spread['PM10'][1]} depending on the calculation method) and both stations with continuous PM2.5 measurements",
      "(not binding)", "The peak-season ozone guideline is not assessed",
      f"the 8-hour ozone guideline by {q['O3'][0]} of {q['O3'][1]}")
o3_en = ", ".join(f"{readme_name(s)} from {o3_pairs[s][0]:.0f} to {o3_pairs[s][1]:.0f}" for s in o3_set)
claim("R", "tendencia", pm10_ok,
      f"NO2 falls from {en(triennium('NO2', 2011))} µg/m³ (mean of 2011–2013) to {en(triennium('NO2', 2023))} (2023–2025)",
      f"shows no clear improvement since 2013: {en(early)} on average in 2013–2015 and {en(late_pm)} in 2023–2025",
      "coincides with a change of reference (EEA in 2011–2012, Ministry from 2013)", o3_en, f"({t26} against {t25} station-days)",
      "the highest figure for those months since 2015",
      f"the mean goes from {en(mean_of('PM2.5', 'iturrama', 2016))} µg/m³ (2016) to {en(mean_of('PM2.5', 'iturrama', 2025))} (2025)")
claim("R", "cuándo", higher and season_total > 0.9 * all_total,
      f"at all {len(no2_stations)} stations that measured it", f"from April to September ({season_total:,} of {all_total:,} station-days), with July as the highest month ({months[7]})")

LABEL = {"NO2": "NO2", "PM10": "PM10", "PM2.5": "PM2.5", "SO2": "SO2", "BENCENO": "Benzene"}
rows_ = []
for c, label in LABEL.items():
    pairs = sorted((s, y) for cc, s, y in pairs_with_data if cc == c and y <= 2025)
    ev = [(s, y) for s, y in pairs if evaluable(c, s, y) == 1]
    insuf = sum(evaluable(c, s, y) == 0 and not uncorrected(c, s, y) for s, y in pairs)
    unc = sum(uncorrected(c, s, y) for s, y in pairs)
    cells = [sum(s in annual_over(c, n, y)[0] for s, y in ev) if has_threshold(c, n, "Media anual") else "no annual threshold" for n in (rd, ue, oms)]
    rows_.append(f"| {label} | {len(ev)} | {insuf} / {unc} | " + " | ".join(str(x) for x in cells) + " |")
claim("R", "tabla de medias anuales", True, *rows_)

pm10_days = sum(n for y in YEARS for n in daily_over("PM10", rd, y).values())
so2_days = sum(n for y in YEARS for n in daily_over("SO2", rd, y).values())
ue_breaches = [b for y in YEARS for b in daily_breaches(ue, y)]
per = {c: sum(b[0] == c for b in ue_breaches) for c in ("NO2", "PM10", "PM2.5")}
co_daily = sum(n for y in YEARS for n in daily_over("CO", ue, y).values())
claim("R", "límites diarios", not rd_daily and so2_days == 0 and co_daily == 0 and sum(per.values()) == len(ue_breaches),
      f"{pm10_days} station-days of PM10 above 50 µg/m³ and none of SO2 above 125 µg/m³",
      f"{len(ue_breaches)} station-years with more exceedances than allowed (NO2 {per['NO2']}, PM10 {per['PM10']}, PM2.5 {per['PM2.5']})")
every = {}
for c in ("NO2", "PM10", "PM2.5", "SO2", "CO", "O3"):
    flags = [f for s in stations for y in YEARS if (f := who_flag(c, s, y)) is not None]
    every[c] = (sum(flags), len(flags))
claim("R", "guías de corto plazo de la OMS", True,
      f"NO2 {every['NO2'][0]} of {every['NO2'][1]} station-years, PM10 {every['PM10'][0]} of {every['PM10'][1]}, PM2.5 {every['PM2.5'][0]} of {every['PM2.5'][1]}, "
      f"SO2 {every['SO2'][0]} of {every['SO2'][1]}, CO {every['CO'][0]} of {every['CO'][1]}; 8-hour ozone, {every['O3'][0]} of {every['O3'][1]}")


def thousands(n):
    return f"{n:,}"


def o3_row(label, values):
    return f"| {label} | " + " | ".join(thousands(x) if isinstance(x, int) else x for x in values) + " |"


none_valid = {n: sum(t[0] == 0 for s in stations for y in range(2013, 2026) if (t := triad(s, y, n))) for n in (rd, ue)}
days_all = [sum(days_over8("O3", s, y, n)[0] for s in stations for y in YEARS) for n in (rd, ue, oms)]
by_year = {y: [sum(m for s in stations if (m := same_period_days(s, y, n)) is not None) for n in (rd, ue, oms)] for y in (2025, 2026)}
co8 = [sum(days_over8("CO", s, y, n)[0] or 0 for s in stations for y in YEARS) for n in (rd, ue, oms)]
claim("R", "tabla de ozono y CO", True,
      o3_row("O3 station × three-year pairs above the health target value (2013–2025)", [triads_cet[rd], triads_cet[ue], "no target value"]),
      o3_row("O3 pairs without any valid year", [none_valid[rd], none_valid[ue], "–"]),
      o3_row("O3 station-days above the threshold, 2011–2025 (120 / 120 / 100 µg/m³)", days_all),
      o3_row("The same, January–September 2025", by_year[2025]), o3_row("The same, January–September 2026", by_year[2026]),
      o3_row("O3 station-years above the 8-hour guideline (99th percentile), 2011–2025", ["–", "–", f"{every['O3'][0]} of {every['O3'][1]}"]),
      o3_row("CO station-days above 10 mg/m³ (8-hour), 2011–2025", co8))
claim("R", "contraste oficial de ozono", official_ok,
      f"in all {len(both)} station × period pairs that both assess (mean identical in {exact}, within ±1 day in {within})",
      f"Of the {len(mine_over)} pairs above the target, only {len(checked)} can be checked")
claim("R", "límites diarios con muestreo", True, "(particles of 2026 are not assessed)",
      f"{n_over} of {n_samples} samples are above 25 µg/m³")
claim("R", "tabla UTC", True, *[f"| {a} | {thousands(int(b))} | {thousands(int(c_))} |" for a, b, c_ in utc_rows])


claim("R", "sensibilidad del percentil", spread["NO2"][0] == spread["NO2"][1] and spread["PM2.5"][0] == spread["PM2.5"][1],
      f"Station-years above (of {len(base)})", *lines,
      f"PM10 between {spread['PM10'][0]} and {spread['PM10'][1]} and ozone between {spread['O3'][0]} and {spread['O3'][1]}")

stations_no2 = [("iturrama", 2011, 2025), ("rotxapea", 2011, 2025), ("plaza-de-la-cruz", 2011, 2019), ("felisa-munarriz", 2021, 2025)]
claim("R", "NO2 por estación", all(evaluable("NO2", s, y) == 1 for s, a, b in stations_no2 for y in (a, b)),
      *[en(mean_of("NO2", s, y)) for s, a, b in stations_no2 for y in (a, b)])
model = table("d_modelo")[0]
counts_ok = int(model["Hechos"]) == sum(n for *_, n, _t in daily) and int(model["Muestreo"]) == sum(v[0] for v in sampled.values())
claim("R", "tamaño del modelo", counts_ok,
      f"| `FactMedicion` | {int(model['Hechos']):,} |", f"| `FactMaximo8h` | {int(model['Maximos']):,} |",
      f"| `FactMuestreo` | {int(model['Muestreo']):,} |", f"| `Umbrales` | {len(umbrales)} |",
      f"Holds the {model['Medidas']} DAX measures ({model['Ocultas']} of them hidden")
claim("R", "muestreo aleatorio", True, f"In {len(sampled)} station-years of PM2.5")

network = {y: len({s for _, s, f, _, _ in daily if f.year == y}) for y in range(2011, 2027)}
claim("R", "tamaño de la red", (min(network.values()), max(network.values())) == (9, 11)
      and sorted(y for y, n in network.items() if n == 11) == [2020, 2023, 2024, 2025, 2026], "(9 to 11 stations; 11 in 2020 and since 2023)")
spans_ue = []
for s in sorted(stations, key=lambda x: name_of[x]):
    ends = [y for y in range(2013, 2026) if (t := triad(s, y, ue)) and t[2]]
    if ends:
        assert len(ends) == ends[-1] - ends[0] + 1, (s, ends)
        span = f"{ends[0]}–{ends[-1]}" if len(ends) > 1 else ("period ending " + str(ends[0]) if not spans_ue else str(ends[0]))
        spans_ue.append(f"{readme_name(s)} ({span})")
claim("R", "estaciones sobre el objetivo UE 2030", True, ", ".join(spans_ue[:-1]) + " and " + spans_ue[-1])
highest_co = max(m for (c, s, y), d in day8.items() if c == "CO" and y <= 2025 for m in d.values() if m is not None)
claim("R", "máximo de CO", True, f"The highest CO value is {en(highest_co)} mg/m³")
no2_recent = {s for y in range(2021, 2026) for s in annual_over("NO2", ue, y)[0]}
claim("R", "solo Milagrosa sobre el NO2 anual UE 2030 en 2021–2025", no2_recent == {"felisa-munarriz"},
      "the only station above the EU 2030 annual NO2 limit (20 µg/m³) in 2021–2025")
hour_rows = []
for c, s, f, h, value in sorted(extreme, key=lambda r: (r[0] != "SO2", r[2], r[3])):
    utc = dt.datetime.fromisoformat(f) + dt.timedelta(hours=h)
    hour_rows.append(f"| {c} | {value:.0f} | {utc:%d/%m/%Y %H:%M} | {official(utc):%d/%m/%Y %H:%M} |")
claim("R", "tabla de horas sobre un límite horario", True, *hour_rows)
with Path("data/ref/particulas_version.csv").open(encoding="utf-8-sig", newline="") as f:
    versions = list(csv.DictReader(f, delimiter=";"))


def origin_count(c, *origins):
    return sum(r["Contaminante"] == c and r["Origen"] in origins for r in versions)


origin_rows = [("Navarre files (PM10 or PM2.5)", origin_count("PM10", "CSV"), origin_count("PM2.5", "CSV")),
               ("Navarre files, PM10R", origin_count("PM10", "PM10R"), "–"),
               ("EEA", origin_count("PM10", "AEMA"), origin_count("PM2.5", "AEMA")),
               ("Not corrected (nothing reproduces the figure, or there is none to compare with)",
                origin_count("PM10", "Sin corregir"), origin_count("PM2.5", "Sin corregir")),
               ("Not contrasted (2026)", origin_count("PM10", "No contrastado"), origin_count("PM2.5", "No contrastado"))]
claim("R", "tabla de origen de las partículas", True, *[f"| {a} | {b} | {c} |" for a, b, c in origin_rows])
unc_pm10 = [r for r in versions if r["Contaminante"] == "PM10" and r["Origen"] == "Sin corregir"]
claim("R", "PM10 sin corregir sin cifra oficial", True,
      f"({sum(not r['MinisterioMedia'] and not r['Referencia'] for r in unc_pm10)} of the {len(unc_pm10)} PM10 cases)")
dates = defaultdict(list)
for r in table("d_muestreo"):
    dates[(r["E"], int(r["F"][:4]))].append(dt.date.fromisoformat(r["F"][:10]))
shares = [len(v) / year_days(k[1]) for k, v in dates.items()]
eight_weeks = all({d.month for d in dates[(s, 2022)]} >= {2, 5, 8, 11, 12} and min(dates[(s, 2022)]).month == 2
                  and max(dates[(s, 2022)]).month == 12 and len(dates[(s, 2022)]) == 56 for s in ("alsasua", "leitza"))
claim("R", "cobertura y reparto del muestreo",
      eight_weeks and all(len({d.month for d in v}) == 12 for (s, y), v in dates.items() if s == "iturrama")
      and sorted(y for s, y in dates if s == "iturrama") == [2013, *range(2016, 2026)],
      f"Coverage here is {min(shares) * 100:.0f}–{max(shares) * 100:.0f} %")
late = ("PM10", "felisa-munarriz", 2020)
late_n, late_t = annual[late]
late_days = [t / n for c, s, f, n, t in daily if (c, s, f.year) == late and n >= 18]
adds = [n for n in (rd, ue, oms) if above(late_t / late_n, threshold("PM10", n, "Media anual", 2020, 2020))]
adds += [n for n in (rd, ue) if sum(above(v, threshold("PM10", n, "Media diaria", 2020, 2020)) for v in late_days)
         > threshold("PM10", n, "Media diaria", 2020, 2020, "SuperacionesMax")]
adds += ["P99"] if above(p99(late_days), short_limit("PM10", oms, 2020)) else []
first_day = min(f for c, s, f, _, _ in daily if (c, s, f.year) == late)
claim("R", "Milagrosa 2020", first_day == dt.date(2020, 9, 18) and evaluable(*late) == 0 and not adds,
      f"({late_n / (year_days(2020) * 24) * 100:.0f} % of the hours, mean {late_t / late_n:.0f} µg/m³)", "the station started on 18 September")

# ---------- filtros que las dos vías leen del PBIR: aquí se fijan ----------
wanted = {"Media anual por estación (µg/m³)": 1, "Estaciones evaluables ese año": 1,
          "Fuera de la evaluación ese año": 0, "Años fuera del recuento y su motivo": 0}
found = {v["title"]: [item for m, item in v["mfilters"] if m == "Estación evaluable"] for v in report if v["title"] in wanted}
checks.append(("filtro de estación evaluable en ranking, tabla y listas de excluidos",
               found == {t: [(0, x)] for t, x in wanted.items()}, [] if found == {t: [(0, x)] for t, x in wanted.items()} else [found]))
by_group = [v["measures"] for v in report if v["title"] in ("Por tipo de estación (µg/m³)", "Por área (µg/m³)")]
checks.append(("por tipo y por área usan la media de estaciones evaluables",
               by_group == [["Concentración media (estaciones evaluables)"]] * 2, []))
wanted_lists = {"Superaciones de corto plazo, todos los años completos": [("Superación de corto plazo (par)", (2, 1))],
                "Superaciones de la media anual, todos los años completos": [("Estaciones-año sobre umbral anual", (2, 1))]}
found = {v["title"]: v["mfilters"] for v in report if v["title"] in wanted_lists}
checks.append(("filtro de las listas de superaciones", found == wanted_lists, [] if found == wanted_lists else [found]))
period_filters = [sorted((e, p, k, tuple(r) if isinstance(r, (list, tuple)) else r) for e, p, k, r in v["cols"] if e == "DimFecha")
                  for v in report if v["totals"]]
wanted_period = [[("DimFecha", "Año", "in", (2025, 2026)), ("DimFecha", "Mes", "cmp", (4, 9))]]
checks.append(("matriz de ozono limitada a enero–septiembre de 2025 y 2026, con totales", period_filters == wanted_period,
               [] if period_filters == wanted_period else [period_filters]))

print("texto | coincide | fragmentos no encontrados")
text_fail = 0
for name, ok, missing in checks:
    text_fail += not ok
    print(f"{name} | {'sí' if ok else 'NO'} | {missing if missing else ''}")
print(f"Textos: {len(checks) - text_fail} de {len(checks)} coinciden")
sys.exit(1 if total_diff or text_fail or bad_dates else 0)
