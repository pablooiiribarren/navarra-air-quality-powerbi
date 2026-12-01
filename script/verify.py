"""Verifica por dos vías las cifras y los avisos de los visuales del informe.

Uso, desde la raíz del repositorio y con el .pbip abierto en Power BI Desktop
(<trabajo> es una carpeta temporal fuera del repositorio; genera decenas de MB):

  python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report <trabajo>
  .\script\q_tsv.ps1 -QueryFile <trabajo>\queries.txt -OutDir <trabajo>        (en PowerShell)
  python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report <trabajo>

Vía 1: una consulta con las medidas por visual, generada a partir del PBIR (agrupación, filtros,
interacciones y todas las combinaciones de sus segmentadores).
Vía 2: cálculo en Python sobre consultas directas a FactMedicion, sin ninguna medida ni las tablas
calculadas (los indicadores de 8 h se recalculan desde los valores horarios de O3 y CO).
Los avisos de tabla vacía se comparan con el vaciado que la vía 2 calcula para su tabla.
Las cifras escritas en los textos fijos del informe se recalculan y se buscan en esos textos.
La coincidencia con la evaluación oficial del Ministerio no se comprueba aquí.
No comprueba el dibujo (colores, marcadores, disposición): eso se revisa en capturas.
Solo lectura; usa únicamente la biblioteca estándar. Termina con código 1 si algo no coincide.
"""
import calendar
import csv
import datetime as dt
import itertools
import json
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
                            "message": v["visualType"] == "cardVisual" and measures[0].startswith(MESSAGE)})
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
    "d_fechas": "EVALUATE SELECTCOLUMNS ( DimFecha, \"Fecha\", DimFecha[Fecha], \"Año\", DimFecha[Año], \"Mes\", DimFecha[Mes], \"NombreMes\", DimFecha[NombreMes], \"DiaSemana\", DimFecha[DiaSemana], \"TipoDia\", DimFecha[TipoDia], \"Temporada\", DimFecha[Temporada], \"AñoCompleto\", DimFecha[AñoCompleto] )",
}

if MODE == "gen":
    visuals = read_report()
    blocks = [f"### {n}\n{q}" for n, q in DIRECT.items()] + [f"### {v['id']}\n{dax_query(v)}" for v in visuals]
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
    if allowed is None or end < 2013 or end > 2025 or not days_over8("O3", s, end, norm)[1]:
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
    if kind == "incumplimientos diarios":
        norm = sel[NORM]
        if not has_threshold_any(norm):
            return "Esta norma no fija días permitidos: el incumplimiento diario no se evalúa."
        return ("Ninguno observado con esta norma. Los años con pocos datos no acreditan cumplimiento y los valores "
                "«Sin corregir» no se cuentan.") if empty else None
    if kind == "valor objetivo O3":
        norm = sel[NORM]
        fixes = any(u["Contaminante"] == "O3" and u["Norma"] == norm and u["Indicador"] == EIGHT and u["SuperacionesMax"] for u in umbrales)
        assert fixes != empty, ("la matriz del valor objetivo no se vacía cuando toca", norm)
        return None if fixes else "La OMS no fija un valor objetivo trienal para el ozono: ver los días sobre 100 µg/m³ en la tabla de días por año."
    if not empty:
        return None
    if kind == "estaciones excluidas":
        c, y = sel[("DimContaminante", "Contaminante")], int(sel[("DimFecha", "Año")])
        has_data = any(k[0] == c and k[2] == y for k in annual)
        return "Ninguna estación excluida ese año." if has_data else "Sin datos de este contaminante ese año."
    return {"mismo periodo": "Sin datos de este contaminante en enero–septiembre de 2025 ni de 2026.",
            "estaciones evaluables": "Ninguna estación evaluable (cobertura ≥ 90 % y datos comparables) para este contaminante y año.",
            "marzo-junio": "Sin datos de este contaminante en marzo–junio de 2019 ni de 2020 en estas estaciones."}[kind]


def has_threshold_any(norm):
    return any(u["Norma"] == norm and u["Indicador"] == "Media diaria" and u["TipoValor"] in APPLICABLE and u["SuperacionesMax"]
               for u in umbrales)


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
                    if (c, s, y) not in day8:
                        continue
                    vals = {}
                    for m in v["measures"]:
                        t = triad(s, y, norm) if c == "O3" else None
                        n, has = days_over8(c, s, y, norm)
                        maxima = [x for x in day8[(c, s, y)].values() if x is not None]
                        if m == "Ozono salud (texto)":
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
    """1 evaluable, 0 excluido, None sin datos o año incompleto."""
    if y > 2025 or (c, s, y) not in annual:
        return None
    n = annual[(c, s, y)][0]
    return int((c, s, y) not in excluded and n / ((366 if calendar.isleap(y) else 365) * 24) >= 0.9)


def expected_for(v):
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
                        means = [t / n for s_, (n, t) in b["st"].items() if evaluable(cont, s_, years[0]) == 1]
                        val = sum(means) / len(means) if means else None
                elif m == "Estación evaluable":
                    val = evaluable(cont, single_station, years[0]) if cont and single_station and len(years) == 1 else None
                elif m == "Motivo de exclusión":
                    if cont and single_station and len(years) == 1 and evaluable(cont, single_station, years[0]) == 0:
                        val = "Sin corregir" if (cont, single_station, years[0]) in excluded else "Datos insuficientes"
                elif m == "Media anual (sin corregir)":
                    if cont and single_station and len(years) == 1 and years[0] <= 2025 and (cont, single_station, years[0]) in excluded:
                        n, t = annual[(cont, single_station, years[0])]
                        val = t / n
                elif m == "Estaciones-año sin corregir":
                    pairs = [(s, y) for s in sts for y in complete if (cont, s, y) in annual]
                    val = sum((cont, s, y) in excluded for s, y in pairs) if cont and pairs else None
                elif m == "Cobertura %":
                    val = b["n"] / possible if cont and single_station and possible and b["n"] else None
                elif m == "Umbral anual":
                    val = threshold(cont, norm, "Media anual", years[0], years[-1]) if cont else None
                elif m == "Superaciones permitidas diarias":
                    val = threshold(cont, norm, "Media diaria", years[0], years[-1], "SuperacionesMax") if cont else None
                elif m == "% del umbral anual":
                    if cont and single_station and len(years) == 1 and (cont, single_station, years[0]) not in excluded:
                        u = threshold(cont, norm, "Media anual", years[0], years[0])
                        val = (b["s"] / b["n"]) / u if u and b["n"] else None
                elif m in ("Estaciones-año sobre umbral anual", "Estaciones-año con datos insuficientes"):
                    pairs = []
                    for s in sts:
                        for y in complete:
                            if (cont, s, y) in annual:
                                n, t = annual[(cont, s, y)]
                                days_year = 366 if calendar.isleap(y) else 365
                                if (cont, s, y) in excluded:
                                    pairs.append((y, None, t / n))
                                else:
                                    pairs.append((y, n / (days_year * 24), t / n))
                    if m.endswith("insuficientes"):
                        val = sum(1 for _, cov, _m in pairs if cov is not None and cov < 0.9) if cont and pairs else None
                    else:
                        ok = [(y, mean) for y, cov, mean in pairs if cov is not None and cov >= 0.9]
                        if cont and norm and has_threshold(cont, norm, "Media anual") and ok:
                            val = 0
                            for y, mean in ok:
                                u = threshold(cont, norm, "Media anual", y, y)
                                val += u is not None and above(mean, u)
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
                elif m in ("Media anual (datos insuficientes)", "Fondo datos insuficientes"):
                    if cont and single_station and len(years) == 1 and years[0] <= 2025 and (cont, single_station, years[0]) in annual:
                        n, t = annual[(cont, single_station, years[0])]
                        low = n / ((366 if calendar.isleap(years[0]) else 365) * 24) < 0.9
                        if (cont, single_station, years[0]) in excluded:
                            val = "#FCE4D6" if m.startswith("Fondo") else None
                        elif low:
                            val = "#D9D9D9" if m.startswith("Fondo") else t / n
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

# cifras escritas en los textos fijos del informe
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


def es(x, places=1):
    return f"{round_half_up(x, places):.{places}f}".replace(".", ",")


written = page_text()
checks = []


def claim(page, name, condition, *fragments):
    missing = [f for f in fragments if f not in written[page]]
    checks.append((f"p{page} {name}", condition and not missing, missing))


name_of = {s: r["Nombre"] for s, r in stations.items()}
YEARS = range(2011, 2026)


def annual_over(c, norm, y):
    ev = [s for s in stations if evaluable(c, s, y) == 1]
    u = threshold(c, norm, "Media anual", y, y)
    return [s for s in ev if u is not None and above(annual[(c, s, y)][1] / annual[(c, s, y)][0], u)], ev


def daily_over(c, norm, y):
    u = threshold(c, norm, "Media diaria", y, y)
    per = defaultdict(int)
    for cc, s, f, n, t in daily:
        if cc == c and f.year == y and (c, s, y) not in excluded and u is not None:
            per[s] += n >= 18 and above(t / n, u)
    return per


def daily_breaches(norm, y):
    found = []
    for c in sorted({u["Contaminante"] for u in umbrales}):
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


# respuesta corta, primer párrafo (RD 102/2011)
rd = "RD 102/2011"
rd_annual = [x for c in ("NO2", "PM10", "PM2.5", "BENCENO") for y in YEARS for x in annual_over(c, rd, y)[0]]
rd_daily = [b for y in range(2011, 2027) for b in daily_breaches(rd, y)]
rd_co = [(s, y) for s in stations for y in range(2011, 2027) if (days_over8("CO", s, y, rd)[0] or 0) > 0]
claim("1", "RD sin incumplimientos de valores límite", not (rd_annual or rd_daily or hourly_breaches(rd) or rd_co),
      "no se observa ningún incumplimiento de valores límite")
rd_o3 = defaultdict(list)
for s in stations:
    for y in range(2013, 2026):
        t = triad(s, y, rd)
        if t and t[2]:
            rd_o3[name_of[s]].append(y)
spans = {k: (min(v), max(v), len(v) == max(v) - min(v) + 1) for k, v in rd_o3.items()}
claim("1", "ozono sobre el valor objetivo (RD)",
      spans == {"Funes": (2013, 2014, True), "Olite": (2013, 2016, True), "Tudela - Canraso": (2013, 2015, True)},
      "Funes (trienios 2013–2014), Olite (2013–2016) y Tudela - Canraso (2013–2015)", "desde el que termina en 2017, en ninguna estación")

# 2025
ue, oms = "UE 2030", "OMS 2021"
ue_annual = {c: annual_over(c, ue, 2025) for c in ("NO2", "PM10", "PM2.5", "SO2", "BENCENO")}
no2_over, no2_ev = ue_annual["NO2"]
only_one = [(c, s) for c, (o, _) in ue_annual.items() for s in o]
claim("1", "2025 UE: un solo límite superado", only_one == [("NO2", "felisa-munarriz")],
      f"el anual de NO2 en {name_of['felisa-munarriz']} (1 de {len(no2_ev)} estaciones evaluables)")
ue_o3_2025 = [s for s in stations if (t := triad(s, 2025, ue)) and t[2]]
co_2025 = sum(days_over8("CO", s, 2025, ue)[0] or 0 for s in stations) + sum(daily_over("CO", ue, 2025).values())
hours_2025 = [k for k in hours_per_year if k[2] == 2025]
claim("1", "2025 UE: sin incumplimientos diarios, horarios, de O3 ni de CO",
      not (daily_breaches(ue, 2025) or hours_2025 or ue_o3_2025 or co_2025),
      "sin incumplimientos diarios ni horarios, sin superar el valor objetivo de ozono (trienio 2023–2025) y sin días de CO sobre sus límites")
oms_annual = {c: annual_over(c, oms, 2025) for c in ("NO2", "PM10", "PM2.5")}
o3_days = {s: days_over8("O3", s, 2025, oms) for s in stations}
o3_measuring = [s for s, (_, has) in o3_days.items() if has]
claim("1", "2025 OMS", True,
      f"{len(oms_annual['NO2'][0])} de {len(oms_annual['NO2'][1])} estaciones en NO2, "
      f"{len(oms_annual['PM10'][0])} de {len(oms_annual['PM10'][1])} en PM10 y las {len(oms_annual['PM2.5'][0])} evaluables en PM2,5",
      f"{sum(o3_days[s][0] > 0 for s in o3_measuring)} de las {len(o3_measuring)} que miden ozono tienen días sobre 100 µg/m³")
claim("1", "2025 OMS: superan todas las evaluables de PM2,5", len(oms_annual["PM2.5"][0]) == len(oms_annual["PM2.5"][1]))

# tendencia con el conjunto fijo
fixed_sets = {c: [s for s in stations if all(evaluable(c, s, y) == 1 for y in YEARS)] for c in ("NO2", "PM10", "PM2.5", "O3")}


def set_mean(c, y):
    return sum(annual[(c, s, y)][1] / annual[(c, s, y)][0] for s in fixed_sets[c]) / len(fixed_sets[c])


o3_sum = {y: sum(days_over8("O3", s, y, rd)[0] for s in fixed_sets["O3"]) for y in (2011, 2025)}
claim("1", "tendencia NO2 y O3", set_mean("NO2", 2025) < set_mean("NO2", 2011) and o3_sum[2025] < o3_sum[2011],
      f"el NO2 baja de {es(set_mean('NO2', 2011))} a {es(set_mean('NO2', 2025))} µg/m³ ({len(fixed_sets['NO2'])} estaciones)",
      f"los días de ozono sobre 120 µg/m³, de {o3_sum[2011]} a {o3_sum[2025]} ({len(fixed_sets['O3'])})")
claim("1", "tendencia PM10", set_mean("PM10", 2025) < set_mean("PM10", 2011) and set_mean("PM10", 2025) >= set_mean("PM10", 2018),
      f"de {es(set_mean('PM10', 2011))} a {es(set_mean('PM10', 2025))} µg/m³ ({len(fixed_sets['PM10'])}), sin descenso desde 2018")
claim("1", "PM2,5 sin conjunto fijo", not fixed_sets["PM2.5"], "Ninguna estación tiene la serie completa de PM2,5")

# horas extremas y avisos de la página 3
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
o3 = sorted((r["Estacion"], r["Fecha"][:10], int(r["Hora"])) for r in over if r["Contaminante"] == "O3")
by_measure = table("m_o3")[0]
claim("3", "tres horas de O3 sobre el umbral de información y ninguna de alerta",
      o3 == [("tudela", "2013-07-11", h) for h in (14, 15, 16)]
      and (int(by_measure["Informacion"]), int(by_measure["Alerta"])) == (3, 0),
      "3 horas de ozono en Tudela - Canraso (11/07/2013, 14:00–17:00 UTC)", "(180 µg/m³)", "(240)")
fixed = ["alsasua", "funes", "iturrama", "leitza", "olite", "rotxapea", "sanguesa", "tudela", "tudela-ii"]
fixed_n = {c: {len({s for cc, s, f, _, _ in daily if cc == c and s in fixed and f.year == y and 3 <= f.month <= 6}) for y in (2019, 2020)}
           for c in ("NO2", "O3", "PM10")}
claim("3", "conjunto fijo de marzo a junio", fixed_n == {"NO2": {9}, "O3": {8}, "PM10": {9}}, "Nueve estaciones activas en ambos años (con O3 son ocho")
claim("2", "sin incumplimientos diarios en 2026", not (daily_breaches(rd, 2026) or daily_breaches(ue, 2026)), "en 2026 no se observa ninguno")
claim("4", "superaciones permitidas del valor objetivo",
      (threshold("O3", rd, EIGHT, 2025, 2025, "SuperacionesMax"), threshold("O3", ue, EIGHT, 2025, 2025, "SuperacionesMax")) == (25, 18),
      "se permiten 25 (RD 102/2011) o 18 (UE 2030")
claim("4", "CO sin superaciones permitidas",
      all(threshold("CO", n, EIGHT, 2025, 2025, "SuperacionesMax") == 0 for n in (rd, ue)), "ninguna superación permitida")
claim("1", "última fecha con datos", max(f for _, _, f, _, _ in daily) == dt.date(2026, 9, 30), "hasta el 30/09")

# el filtro de evaluabilidad de cada visual (las dos vías leen los filtros del PBIR: aquí se fijan)
wanted = {"Media anual por estación (µg/m³)": 1, "Estaciones evaluables ese año": 1,
          "Fuera de la evaluación ese año": 0, "Años fuera del recuento y su motivo": 0}
found = {v["title"]: [item for m, item in v["mfilters"] if m == "Estación evaluable"] for v in report if v["title"] in wanted}
checks.append(("filtro de estación evaluable en ranking, tabla y listas de excluidos",
               found == {t: [(0, x)] for t, x in wanted.items()}, [] if found == {t: [(0, x)] for t, x in wanted.items()} else [found]))
by_group = [v["measures"] for v in report if v["title"] in ("Por tipo de estación (µg/m³)", "Por área (µg/m³)")]
checks.append(("por tipo y por área usan la media de estaciones evaluables",
               by_group == [["Concentración media (estaciones evaluables)"]] * 2, []))

print("texto | coincide | fragmentos no encontrados")
text_fail = 0
for name, ok, missing in checks:
    text_fail += not ok
    print(f"{name} | {'sí' if ok else 'NO'} | {missing if missing else ''}")
print(f"Textos: {len(checks) - text_fail} de {len(checks)} coinciden")
sys.exit(1 if total_diff or text_fail or bad_dates else 0)
