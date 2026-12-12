from flask import Flask, jsonify

# Creación de la aplicación Flask
app = Flask(__name__)

@app.route('/', methods=['GET'])
def inicio():
    return jsonify({
        "mensaje": "API de jugadores",
        "ruta": "/jugadores"
    })

# Definición de la ruta (/jugadores) con un método GET
@app.route('/jugadores', methods=['GET'])
def obtener_jugadores():
    # Creamos una lista con los datos de varios usuarios
    jugadores = [
        {
            "nombre": "Juan Pérez",
            "apellido": "García",
            "edad": 28, 
            "torneos_ganados":7
        },
    ]

    # Devolvemos la lista de jugadores y omitimos el código de estado (200 por defecto)
    return jsonify(jugadores)


if __name__ == '__main__':
    app.run(debug=True, port=5000)