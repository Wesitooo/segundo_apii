import json
import unicodedata
from pathlib import Path

from flask import Flask, Response, request

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "juegos.json"


def cargar_juegos():
    with DATA_FILE.open(encoding="utf-8") as archivo:
        return json.load(archivo)


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(
        caracter for caracter in texto
        if not unicodedata.combining(caracter)
    ).casefold()


def respuesta_json(datos, estado=200):
    contenido = json.dumps(datos, ensure_ascii=False, indent=2)
    return Response(contenido, status=estado, mimetype="application/json")


@app.route("/", methods=["GET"])
def home():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="utf-8">
        <title>API de juegos</title>
    </head>
    <body>
        <h1>API de juegos</h1>
        <h2>Endpoints disponibles</h2>
        <ul>
            <li>
                <strong>Método:</strong> GET<br>
                <strong>Descripción:</strong> Índice de los endpoints disponibles.<br>
                <strong>Ruta:</strong> <code>/</code><br>
                <strong>Ejemplo de uso:</strong> <a href="/">/</a>
            </li>
            <li>
                <strong>Método:</strong> GET<br>
                <strong>Descripción:</strong> Devuelve juegos filtrados por título, género, plataforma o año. Sin parámetros devuelve todos los juegos.<br>
                <strong>Ruta:</strong> <code>/juegos?q=valor&amp;titulo=valor&amp;genero=valor&amp;plataforma=valor&amp;ano=valor&amp;ano_desde=valor&amp;ano_hasta=valor</code><br>
                <strong>Ejemplos de uso:</strong>
                <a href="/juegos">Todos</a>,
                <a href="/juegos?q=RPG">Búsqueda general</a>,
                <a href="/juegos?genero=Accion">Por género</a>,
                <a href="/juegos?plataforma=PC">Por plataforma</a>,
                <a href="/juegos?ano_desde=2020&amp;ano_hasta=2026">Por rango de años</a>
            </li>
            <li>
                <strong>Método:</strong> GET<br>
                <strong>Descripción:</strong> Lista los géneros, plataformas y años disponibles para construir filtros.<br>
                <strong>Ruta:</strong> <code>/juegos/filtros</code><br>
                <strong>Ejemplo de uso:</strong> <a href="/juegos/filtros">/juegos/filtros</a>
            </li>
        </ul>
    </body>
    </html>
    """

@app.route("/juegos", methods=["GET"])
def obtener_juegos():
    juegos = cargar_juegos()
    busqueda = request.args.get("q", "").strip()
    titulo = request.args.get("titulo", "").strip()
    genero = request.args.get("genero", "").strip()
    plataforma = request.args.get("plataforma", "").strip()
    ano = (
        request.args.get("ano")
        or request.args.get("ano_lanzamiento")
        or request.args.get("anio")
        or ""
    ).strip()
    ano_desde = request.args.get("ano_desde", "").strip()
    ano_hasta = request.args.get("ano_hasta", "").strip()

    try:
        ano = int(ano) if ano else None
        ano_desde = int(ano_desde) if ano_desde else None
        ano_hasta = int(ano_hasta) if ano_hasta else None
    except ValueError:
        return respuesta_json(
            {"error": "Los filtros de año deben ser números enteros"},
            400,
        )

    resultado = []
    for juego in juegos:
        valores = " ".join(str(valor) for valor in juego.values())

        if busqueda and normalizar(busqueda) not in normalizar(valores):
            continue
        if titulo and normalizar(titulo) not in normalizar(juego["titulo"]):
            continue
        if genero and normalizar(genero) not in normalizar(juego["genero"]):
            continue
        if plataforma and normalizar(plataforma) not in normalizar(juego["plataforma"]):
            continue

        anio_juego = juego["ano_lanzamiento"]
        if ano is not None and anio_juego != ano:
            continue
        if ano_desde is not None and anio_juego < ano_desde:
            continue
        if ano_hasta is not None and anio_juego > ano_hasta:
            continue

        resultado.append(juego)

    return respuesta_json(resultado)


@app.route("/juegos/filtros", methods=["GET"])
def obtener_filtros():
    juegos = cargar_juegos()
    return respuesta_json(
        {
            "generos": sorted({juego["genero"] for juego in juegos}),
            "plataformas": sorted({juego["plataforma"] for juego in juegos}),
            "anos": sorted({juego["ano_lanzamiento"] for juego in juegos}),
            "parametros": [
                "q",
                "titulo",
                "genero",
                "plataforma",
                "ano",
                "ano_desde",
                "ano_hasta",
            ],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)