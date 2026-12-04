from flask import Flask, render_template, request
from socket import *
import json

#[AYUDA DE IA]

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

#[FIN DE AYUDA DE IA]

@app.route('/', methods=['GET', 'POST'])
def inicio():
    if request.method == 'POST':
        origen = request.form['origen']
        destino = request.form['destino']
        fecha = request.form['fecha']

        resultado = consultar(origen, destino, fecha, 'GUARDADOS') #HAY QUE CAMBIAR EL 'GUARDADOS' AHORA ESTA PUESTO PARA NO GASTAR LLAMADAS A LA API

        if resultado['ok'] and not resultado['directos'] and not resultado['conexiones']:
            resultado = consultar(origen, destino, fecha, 'DESCARGAR')

        codigo1 = request.form.get('codigo1', '').strip().upper()
        codigo2 = request.form.get('codigo2', '').strip().upper()

        if resultado['ok'] and codigo1 != '':
            directos = []
            for vuelo in resultado['directos']:
                if vuelo['vuelo'] == codigo1:
                    directos.append(vuelo)
            resultado['directos'] = directos

            conexiones = []
            for conexion in resultado['conexiones']:
                if conexion['primer_vuelo']['vuelo'] == codigo1:
                    conexiones.append(conexion)
            resultado['conexiones'] = conexiones

        if resultado['ok'] and codigo2 != '':
            resultado['directos'] = []

            conexiones = []
            for conexion in resultado['conexiones']:
                if conexion['segundo_vuelo']['vuelo'] == codigo2:
                    conexiones.append(conexion)
            resultado['conexiones'] = conexiones

        return render_template('index.html', resultado=resultado)

    return render_template('index.html', resultado=None)

if __name__ == "__main__":
    app.run(debug=True)