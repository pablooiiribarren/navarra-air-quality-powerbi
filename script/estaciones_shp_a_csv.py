"""
Convierte el shapefile de la red de estaciones de calidad del aire (IDENA, Gobierno de Navarra)
a un CSV que Power Query pueda leer. Solo lectura: no modifica el shapefile.

Fuente: https://idena.navarra.es/descargas/POLUCI_Sym_CalidadAire.zip (CC BY 4.0)

Uso:
    pip install pyshp
    python estaciones_shp_a_csv.py <fichero.shp> <salida.csv>

Ejemplo (Git Bash, desde C:\\DATA\\datoscalidaddelaire):
    python script/estaciones_shp_a_csv.py data/ref/estaciones/POLUCI_Sym_CalidadAire.shp data/ref/estaciones.csv
"""

import codecs
import csv
import sys
from pathlib import Path

import shapefile  # paquete pyshp


def codificacion_declarada(shp: Path) -> str | None:
    """Lee el fichero .cpg (si existe), que declara la codificación del .dbf."""
    cpg = shp.with_suffix(".cpg")
    if not cpg.exists():
        return None
    nombre = cpg.read_text(encoding="ascii", errors="ignore").strip()
    try:
        codecs.lookup(nombre)
        return nombre
    except LookupError:
        return None


def leer(shp: Path):
    """Intenta la codificación declarada, después UTF-8, Windows-1252 y, por último, Latin-1."""
    candidatas = [c for c in (codificacion_declarada(shp), "utf-8", "cp1252", "latin-1") if c]
    ultimo_error = None
    for cod in candidatas:
        try:
            lector = shapefile.Reader(str(shp), encoding=cod)
            registros = lector.shapeRecords()
            filas = [list(sr.record) for sr in registros]  # fuerza la decodificación
            return lector, registros, filas, cod
        except Exception as e:  # según la versión de pyshp: UnicodeDecodeError o dbfFileException
            print(f"No se pudo leer con {cod}: {type(e).__name__}. Probando la siguiente...")
            ultimo_error = e
    raise ultimo_error


def main() -> None:
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    shp = Path(sys.argv[1])
    salida = Path(sys.argv[2])
    if not shp.exists():
        sys.exit(f"No existe: {shp}")

    lector, registros, filas, cod = leer(shp)
    campos = [f[0] for f in lector.fields[1:]]  # el primer campo es DeletionFlag (interno)

    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(campos + ["X", "Y"])
        for sr, fila in zip(registros, filas):
            puntos = sr.shape.points
            x, y = (puntos[0] if puntos else ("", ""))
            w.writerow(fila + [x, y])

    # Resumen en consola para revisar el contenido
    print(f"Codificación usada: {cod}")
    print(f"Tipo de geometría: {lector.shapeTypeName}")
    print(f"Registros: {len(filas)}")
    print(f"Campos: {', '.join(campos)}")
    prj = shp.with_suffix(".prj")
    if prj.exists():
        print(f"Sistema de coordenadas (.prj): {prj.read_text(errors='ignore')[:120]}...")
    print("\nRegistros:")
    for fila in filas:
        print(" | ".join(str(v) for v in fila))
    print(f"\nCSV escrito en: {salida} (separador ';', UTF-8)")


if __name__ == "__main__":
    main()
