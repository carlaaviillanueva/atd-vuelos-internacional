from flask import Flask, render_template, request
from socket import *
import json

app = Flask(__name__)   

SERVIDOR = 'localhost'
PUERTO = 10000

def consultar(origen, destino, fecha, modo):
    peticion = f'BUSCAR;{origen};{destino};{fecha};{modo}'

    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.connect((SERVIDOR, PUERTO))
    socket_cliente.send(peticion.encode())

    respuesta = b''

    while True:
        trozo = socket_cliente.recv(4096)
        if not trozo:
            break
        respuesta += trozo

    socket_cliente.close()
    return json.loads(respuesta.decode())

@app.route('/', methods=['GET', 'POST'])
def inicio():
    if request.method == 'POST':
        origen = request.form['origen']
        destino = request.form['destino']
        fecha = request.form['fecha']

        resultado = consultar(origen, destino, fecha, 'GUARDADOS') #HAY QUE CAMBIAR EL 'GUARDADOS' AHORA ESTA PUESTO PARA NO GASTAR LLAMADAS A LA API

        if resultado['ok'] and not resultado['directos'] and not resultado['conexiones']:
            resultado = consultar(origen, destino, fecha, 'DESCARGAR')

        return render_template('index.html', resultado=resultado)

    return render_template('index.html', resultado=None)

if __name__ == "__main__":
    app.run(debug=True)