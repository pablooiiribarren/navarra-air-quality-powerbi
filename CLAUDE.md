# Proyecto: Calidad del aire de Navarra — Power BI (PBIP)

## Contexto
- Pregunta de negocio: "¿Cumple el aire de Navarra los límites legales y las recomendaciones de la OMS? ¿Dónde y cuándo no, y está mejorando?"
- Referencias: RD 102/2011 (ley vigente 2011–2026), UE 2030 (Directiva 2024/2881), OMS 2021.
- Estado completo del proyecto (modelo, consultas, medidas, validaciones, decisiones): `docs/estado_proyecto.md`. **Léelo entero antes de cualquier cambio.**
- Rutas: datos brutos `data/raw/` (152 CSV), referencia `data/ref/`, scripts `script/`, proyecto Power BI `powerbi/`.
- Informe en español. README en inglés.
- Datos con licencia CC BY 4.0: atribución en el informe y en el README, indicar cambios, no insinuar respaldo oficial.

## Forma de trabajar
1. Antes de cambiar el modelo o el informe: `git commit` del estado actual.
2. Modelo: cambios mediante el Power BI Modeling MCP (o editando TMDL). Informe: cambios en PBIR con la skill de informes y su CLI. No escribir JSON de PBIR de memoria.
3. Después de cada cambio, validar:
   - Modelo: consultas DAX `EVALUATE` con el resultado esperado escrito antes de ejecutarlas.
   - Informe: validar PBIR → recargar Power BI Desktop (`powerbi-desktop reload`) → captura → revisar la imagen.
4. Toda cifra que vaya a aparecer en el informe se calcula por dos vías (medida y consulta directa sobre `FactMedicion`) y tiene que coincidir.
5. Si falta información (un umbral, una definición), no inventarla: tomar el supuesto más conservador, documentarlo y listarlo en el resumen final.
6. Registrar decisiones y resultados de validación en `docs/estado_proyecto.md`.
7. No borrar ni modificar `data/raw/` ni los scripts de descarga.
8. Al terminar una tarea: resumen con lo hecho, supuestos, validaciones (esperado frente a obtenido) y lo que no se pudo verificar.

## Definiciones que no se pueden romper
- Cumplimiento por **estación × año natural**, nunca con la media de la red.
- Tendencias por estación o con un conjunto fijo de estaciones: la red pasa de 8–10 a 11 estaciones (efecto composición).
- PM10 y PM10R son series separadas; nunca unirlas. El PM10R de 2011 es un duplicado de PM10 y se elimina en Power Query. El PM10R de UPNA 2024 se mantiene.
- Felisa Munárriz y Plaza de la Cruz son series separadas (traslado de estación).
- 2026 es parcial (hasta el 30/09/2026): siempre aparte; comparaciones a igualdad de periodo; usar `DimFecha[AñoCompleto]`.
- Validez: media diaria con ≥ 18 h de datos. Media anual con ≥ 90 % de las horas; los pares por debajo son "datos insuficientes": fuera de los recuentos de cumplimiento, pero visibles en la evolución.
- Umbral aplicable: Valor límite > Valor objetivo > Guía. Umbrales de alerta e información excluidos. Norma elegida con un segmentador de selección única sobre `Umbrales[Norma]`.
- Recuentos de cumplimiento: 0 cuando la pregunta tiene sentido, BLANK cuando no (patrón `TieneSentido` + `COALESCE`).
- Concentraciones solo mediante medidas. `FactMedicion[Valor]` oculta y en "No resumir".
- Unidades: µg/m³, excepto CO (mg/m³).
- DAX: nombres de variable sin ñ ni tildes; los literales de texto sí distinguen tildes.
- Indicadores con cálculo especial: máxima diaria de la media móvil de 8 h (O3, CO; ≥ 6 h por media y ≥ 18 medias por día) y valor objetivo de O3 promediado a 3 años. Si se implementan, documentar el diseño y validarlo.

## Medidas
- Tabla `_Medidas`, carpetas `1. Base`, `2. Umbrales`, `3. Cumplimiento`.
- Cada medida nueva con descripción, formato y carpeta. Las auxiliares, ocultas.

## Informe (3 páginas)
1. Evolución: NO2, O3, PM10 (hasta 2024) y PM10R (desde 2025).
2. Dónde: ranking de estaciones, por tipo y área.
3. Cuándo: hora, laborable/fin de semana, temporada; 2020.
- PM2.5: solo por estación y periodo disponible.
- El valor extremo de SO2 (464 µg/m³, Plaza de la Cruz, 05/02/2011 22:00) se mantiene y se explica.
