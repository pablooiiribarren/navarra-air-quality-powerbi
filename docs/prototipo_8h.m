// PROTOTIPO (01/12) - no forma parte del modelo.
// Maximo diario de las medias moviles de 8 h de O3 y CO, para una estacion.
// RD 102/2011, anexo I, apartados G, H y J. Variante probada con tabla temporal y borrada despues.
// El paso EnHEC convierte hora local (supuesto) a Hora de Europa Central; para usar la hora del
// fichero, quitarlo y poner ConVentanas sobre Base. Ver docs/estado_proyecto.md, seccion 14.
let
    EstacionPrototipo = "iturrama",
    Codigos = Table.SelectRows(AliasEstacion, each [Estacion] = EstacionPrototipo)[CodigoFichero],
    Seleccion = Table.SelectRows(Ficheros, each List.Contains(Codigos, [CodigoFichero])),
    Leidas = Table.AddColumn(Seleccion, "Datos", each fnLeerCSV([Content], [AnioFichero])),
    Horas = Table.Combine(Leidas[Datos]),
    Gases = Table.SelectRows(Horas, each [Contaminante] = "O3" or [Contaminante] = "CO"),
    // H = horas transcurridas desde el 01/01/2011 00:00 (inicio del intervalo)
    ConIndice = Table.AddColumn(Gases, "H",
        each Duration.Days([Fecha] - #date(2011, 1, 1)) * 24 + [Hora], Int64.Type),
    Base = Table.SelectColumns(ConIndice, {"Contaminante", "H", "Valor"}),
    // Supuesto: el fichero va en hora local; en horario de verano se resta 1 h para obtener HEC
    UltimoDomingo = (anio as number, mes as number) as date => Date.StartOfWeek(#date(anio, mes, 31), Day.Sunday),
    Cambio = (anio as number, mes as number) as number =>
        Duration.Days(UltimoDomingo(anio, mes) - #date(2011, 1, 1)) * 24 + 2,
    EnHEC = Table.TransformColumns(Base, {{"H", (h) =>
        let
            Anio = Date.Year(Date.AddDays(#date(2011, 1, 1), Number.IntegerDivide(h + 1, 24))),
            Fin = h + 1
        in
            if Fin > Cambio(Anio, 3) and Fin <= Cambio(Anio, 10) then h - 1 else h, Int64.Type}}),
    // cada hora participa en las 8 medias que terminan en ella o en las 7 siguientes
    ConVentanas = Table.AddColumn(EnHEC, "Fin", each {[H] .. [H] + 7}),
    Expandida = Table.ExpandListColumn(ConVentanas, "Fin"),
    Medias8h = Table.Group(Expandida, {"Contaminante", "Fin"},
        {{"N", each Table.RowCount(_), Int64.Type}, {"Media", each List.Average([Valor]), type number}}),
    Validas = Table.SelectRows(Medias8h, each [N] >= 6),
    ConDia = Table.AddColumn(Validas, "Dia", each Number.IntegerDivide([Fin], 24), Int64.Type),
    Diario = Table.Group(ConDia, {"Contaminante", "Dia"},
        {{"Max8h", each Number.Round(List.Max([Media]), 6), type number}, {"Medias", each Table.RowCount(_), Int64.Type}}),
    ConFecha = Table.AddColumn(Diario, "Fecha", each Date.AddDays(#date(2011, 1, 1), [Dia]), type date),
    ConValidez = Table.AddColumn(ConFecha, "Valido", each [Medias] >= 18, type logical),
    Salida = Table.SelectColumns(ConValidez, {"Contaminante", "Fecha", "Max8h", "Medias", "Valido"})
in
    Salida
