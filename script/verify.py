"""Verifica por dos vías las cifras y los avisos de los visuales del informe.

Uso, desde la raíz del repositorio y con el .pbip abierto en Power BI Desktop
(<trabajo> es una carpeta temporal fuera del repositorio; genera decenas de MB):

  python -I -X utf8 script/verify.py gen   powerbi/calidad_aire_navarra.Report <trabajo>
  .\script\q_tsv.ps1 -QueryFile <trabajo>\queries.txt -OutDir <trabajo>        (en PowerShell)
  python -I -X utf8 script/verify.py check powerbi/calidad_aire_navarra.Report <trabajo>

Vía 1: una consulta con las medidas por visual, generada a partir del PBIR (agrupación, filtros,
interacciones y todas las combinaciones de sus segmentadores).
Vía 2: cálculo en Python sobre consultas directas a FactMedicion, sin ninguna medida.
Los avisos de tabla vacía se comparan con el vaciado que la vía 2 calcula para su tabla.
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


NOEVAL = "el valor objetivo de O3 ni la máxima octohoraria de CO"


def message_text(measure, sel, empty):
    """Texto que debe mostrar el aviso para una combinación de segmentadores (None = sin aviso)."""
    kind = measure[len(MESSAGE):]
    if kind == "incumplimientos diarios":
        norm = sel[NORM]
        if not any(u["Norma"] == norm and u["Indicador"] == "Media diaria" and u["TipoValor"] in APPLICABLE
                   and u["SuperacionesMax"] for u in umbrales):
            return f"Esta norma no fija días permitidos: el incumplimiento diario no se evalúa. Tampoco se evalúan {NOEVAL}."
        return f"Ninguno observado con esta norma. No se evalúan {NOEVAL}, y los años con pocos datos no acreditan cumplimiento." if empty else None
    if not empty:
        return None
    if kind == "datos insuficientes":
        c, y = sel[("DimContaminante", "Contaminante")], int(sel[("DimFecha", "Año")])
        has_data = any(k[0] == c and k[2] == y for k in annual)
        return "Ninguna estación con datos insuficientes ese año." if has_data else "Sin datos de este contaminante ese año."
    return {"mismo periodo": "Sin datos de este contaminante en enero–septiembre de 2025 ni de 2026.",
            "estaciones evaluables": "Ninguna estación evaluable (cobertura ≥ 90 %) para este contaminante y año.",
            "marzo-junio": "Sin datos de este contaminante en marzo–junio de 2019 ni de 2020 en estas estaciones."}[kind]


def check_message(card, report):
    """Compara la tarjeta de aviso con el vaciado que la vía 2 calcula para la tabla que tiene delante."""
    tables = [x for x in report if x["page"] == card["page"] and x["box"] == card["box"] and not x["message"]]
    assert len(tables) == 1, ("tabla del aviso no identificada", card["measures"])
    tab = tables[0]
    assert set(card["slicers"]) == set(tab["slicers"]), ("el aviso y su tabla no siguen los mismos segmentadores", card["measures"])
    keys, rows = expected(tab)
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
                    val = sum(t / n for n, t in b["st"].values()) / len(b["st"]) if cont and b["st"] else None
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
    if any(p == "Fecha" for _, p in v["groups"]):
        # tabla de horas extremas: se contrasta con las filas directas sobre el umbral
        over = [r for r in table("d_over") if r["Contaminante"] == "SO2" and int(r["Fecha"][:4]) <= 2025]
        exp = {(stations[r["Estacion"]]["Nombre"], r["Fecha"], f"{int(r['Hora']):02d}:00"): float(r["Valor"]) for r in over}
        got = {}
        for r in rows:
            row = dict(zip(names, r))
            got.setdefault((row["Nombre"], row["Fecha"], row["HoraTexto"]), set())
            if row["Concentración media"] and float(row["Concentración media"]) > 350:
                got[(row["Nombre"], row["Fecha"], row["HoraTexto"])].add(float(row["Concentración media"]))
        got = {k: s.pop() for k, s in got.items() if s}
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
    keys, exp = expected(v)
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

# cifras escritas en los textos del informe y del README
over = table("d_over")
limit = [(r["Contaminante"], r["Estacion"], r["Fecha"], int(r["Hora"]), float(r["Valor"])) for r in over if r["Contaminante"] != "O3"]
o3 = sorted((r["Estacion"], r["Fecha"], int(r["Hora"])) for r in over if r["Contaminante"] == "O3")
by_measure = table("m_o3")[0]
n_so2, _ = annual[("SO2", "plaza-de-la-cruz", 2011)]
fixed = ["alsasua", "funes", "iturrama", "leitza", "olite", "rotxapea", "sanguesa", "tudela", "tudela-ii"]
fixed_n = {c: {len({s for cc, s, f, _, _ in daily if cc == c and s in fixed and f.year == y and 3 <= f.month <= 6}) for y in (2019, 2020)}
           for c in ("NO2", "O3", "PM10", "PM10R")}
texts = [
    ("única hora sobre un valor límite horario", [("SO2", "plaza-de-la-cruz", "2011-02-05", 22, 464.0)], limit),
    ("valores límite horarios", [("NO2", "200"), ("SO2", "350")],
     sorted({(u["Contaminante"], u["Valor"]) for u in umbrales if u["Indicador"] == "Media horaria" and u["TipoValor"] in APPLICABLE})),
    ("horas de SO2 permitidas al año", {"RD 102/2011": "24", "UE 2030": "3"},
     {u["Norma"]: u["SuperacionesMax"] for u in umbrales if u["Contaminante"] == "SO2" and u["Indicador"] == "Media horaria"}),
    ("horas de O3 sobre el umbral de información (directa)", [("tudela", "2013-07-11", h) for h in (14, 15, 16)], o3),
    ("horas de O3 sobre información y alerta (medida)", (3, 0), (int(by_measure["Informacion"]), int(by_measure["Alerta"]))),
    ("umbrales de alerta e información de O3", [("Umbral de alerta", "240"), ("Umbral de información", "180")],
     sorted((u["TipoValor"], u["Valor"]) for u in umbrales if u["Contaminante"] == "O3" and u["Indicador"] == "Media horaria")),
    ("cobertura de SO2 en Plaza de la Cruz 2011 (%)", 94, round(100 * n_so2 / 8760)),
    ("última fecha con datos", dt.date(2026, 9, 30), max(f for _, _, f, _, _ in daily)),
    ("estaciones del conjunto fijo con datos en marzo-junio", {"NO2": {9}, "O3": {8}, "PM10": {9}, "PM10R": {0}}, fixed_n),
]
text_fail = 0
print("texto | esperado | obtenido | coincide")
for name, exp_, got_ in texts:
    ok = exp_ == got_
    text_fail += not ok
    print(f"{name} | {exp_} | {got_} | {'sí' if ok else 'NO'}")
print(f"Textos: {len(texts) - text_fail} de {len(texts)} coinciden")
sys.exit(1 if total_diff or text_fail or bad_dates else 0)
