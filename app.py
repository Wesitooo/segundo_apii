import json
from pathlib import Path

from flask import Flask, jsonify

app = Flask(__name__)
DATA_FILE = Path(__file__).resolve().parent / "data" / "juegos.json"

@app.route("/", methods=["GET"])
@app.route("/juegos", methods=["GET"])
def obtener_juegos():
    with DATA_FILE.open(encoding="utf-8") as archivo:
        return jsonify(json.load(archivo))


if __name__ == "__main__":
    app.run(debug=True, port=5000)