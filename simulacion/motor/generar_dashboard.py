"""Genera un panel visual (dashboard HTML) a partir del estado de la partida.

Lee ``simulacion/estado/partida.json`` y escribe ``simulacion/dashboard.html``.
No tiene dependencias externas: solo la librería estándar de Python.
"""

import html
import json
from pathlib import Path

CLAVES_REQUERIDAS = (
    "calendario",
    "economia",
    "tiempo",
    "personal",
    "empresa",
    "historial_eventos",
)

MAX_EVENTOS_HISTORIAL = 5


def generar_dashboard_html(estado: dict) -> str:
    """Construye el HTML del panel a partir del diccionario de estado.

    Lanza ``ValueError`` si falta alguna de las claves de nivel superior
    requeridas por el esquema (ver ``simulacion/estado/README.md``).
    """
    for clave in CLAVES_REQUERIDAS:
        if clave not in estado:
            raise ValueError(f"Falta el campo requerido: {clave}")

    calendario = estado["calendario"]
    economia = estado["economia"]
    tiempo = estado["tiempo"]
    personal = estado["personal"]
    empresa = estado["empresa"]
    historial_eventos = estado["historial_eventos"]

    fecha_simulada = calendario["fecha_simulada"]
    semana_numero = calendario["semana_numero"]

    dinero_disponible = economia["dinero_disponible"]

    master = tiempo["master"]
    master_fecha_fin = master["fecha_fin"]
    if master_fecha_fin <= fecha_simulada:
        master_fecha_html = "Máster finalizado"
    else:
        master_fecha_html = master_fecha_fin

    if empresa is None:
        empresa_html = "Sin empresa todavía"
    elif empresa.get("estado") == "cerrada":
        empresa_html = "Empresa cerrada"
    else:
        empresa_html = f"Estado: {html.escape(str(empresa.get('estado', 'desconocido')))}"

    ultimos_eventos = historial_eventos[-MAX_EVENTOS_HISTORIAL:]
    if ultimos_eventos:
        filas_eventos = "\n".join(
            f"<li>Semana {evento.get('semana')}: {html.escape(str(evento.get('resumen')))}</li>"
            for evento in ultimos_eventos
        )
    else:
        filas_eventos = "<li>Sin eventos todavía</li>"

    trabajo = tiempo["trabajo"]

    html_salida = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Panel de la partida</title>
</head>
<body>
<h1>Panel de la partida</h1>
<section>
<h2>Fecha</h2>
<p>{fecha_simulada}</p>
<p>Semana {semana_numero}</p>
</section>
<section>
<h2>Economía</h2>
<p>Dinero disponible: {dinero_disponible}</p>
<p>Deudas: {economia["deudas"]}</p>
<p>Gastos mensuales: {economia["gastos_mensuales"]}</p>
</section>
<section>
<h2>Tiempo</h2>
<p>Horas libres por semana: {tiempo["horas_libres_semana"]}</p>
<p>Trabajo: {html.escape(str(trabajo["empresa"]))} - {html.escape(str(trabajo["puesto"]))} ({trabajo["horas_semana"]}h, {html.escape(str(trabajo["estado"]))})</p>
<p>Máster: {html.escape(str(master["nombre"]))} - {master_fecha_html}</p>
</section>
<section>
<h2>Personal</h2>
<p>Energía: {personal["energia"]}</p>
<p>Estrés: {personal["estres"]}</p>
</section>
<section>
<h2>Empresa</h2>
<p>{empresa_html}</p>
</section>
<section>
<h2>Últimos eventos</h2>
<ul>
{filas_eventos}
</ul>
</section>
</body>
</html>
"""
    return html_salida


def main() -> None:
    ruta_estado = Path(__file__).parent.parent / "estado" / "partida.json"
    ruta_dashboard = Path(__file__).parent.parent / "dashboard.html"

    estado = json.loads(ruta_estado.read_text(encoding="utf-8"))
    html_salida = generar_dashboard_html(estado)
    ruta_dashboard.write_text(html_salida, encoding="utf-8")


if __name__ == "__main__":
    main()
