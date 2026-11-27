# cliente.py
# Cliente TCP del proyecto (modelo cliente/servidor, entrega IV). Es la interfaz de usuario:
# pide los datos por teclado, se los manda al servidor y enseña la respuesta.
# Sigue la estructura del cliente TCP del tema UD5 y de la práctica L8:
#   socket(AF_INET, SOCK_STREAM) -> connect -> send -> recv -> close

from socket import *
import json

# Dirección del servidor. 'localhost' = el servidor está en este mismo ordenador.
# Para probarlo entre varios portátiles, poned aquí la IP del que ejecuta servidor.py
# (en Windows se ve con el comando ipconfig).
SERVIDOR = 'localhost'
PUERTO = 10000


def recibir_todo(sock):
    """
    [IA] Esta función la propuso Claude (Claude Opus 5.5). En el temario se hace un solo recv.
    Una respuesta con muchas conexiones puede ocupar más de 4096 bytes y llegar en
    varios trozos, así que vamos llamando a recv hasta que devuelve b'' (vacío).
    recv devuelve vacío cuando el servidor ha cerrado la conexión (el cierre de TCP de UD5),
    y eso significa que ya no queda nada por recibir.
    """
    datos = b''   # b'' = bytes vacíos
    while True:
        trozo = sock.recv(4096)
        if not trozo:
            break
        datos = datos + trozo
    return datos


def consultar(origen, destino, fecha, modo):
    """Se conecta al servidor, envía la petición y devuelve la respuesta como diccionario."""
    peticion = f"BUSCAR;{origen};{destino};{fecha};{modo}"

    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.connect((SERVIDOR, PUERTO))   # establece la conexión TCP con el servidor
    socket_cliente.send(peticion.encode())       # texto -> bytes y lo enviamos
    respuesta = recibir_todo(socket_cliente)
    socket_cliente.close()

    # json.loads: texto JSON -> diccionario de Python (práctica L4)
    return json.loads(respuesta.decode())


def mostrar(respuesta):
    """Enseña la respuesta del servidor de forma legible."""
    if not respuesta["ok"]:
        print("Error del servidor:", respuesta["error"])
        return

    print(f"\nVuelos de {respuesta['origen']} a {respuesta['destino']}")

    print("\nDirectos:")
    if not respuesta["directos"]:
        print("  No hay vuelos directos.")
    for v in respuesta["directos"]:
        print(f"  {v['vuelo']}: sale {v['salida']}, llega {v['llegada']}")

    print("\nCon una escala:")
    if not respuesta["conexiones"]:
        print("  No hay conexiones.")
    for c in respuesta["conexiones"]:
        v1 = c["primer_vuelo"]
        v2 = c["segundo_vuelo"]
        print(f"  {v1['vuelo']} (sale {v1['salida']}) -> {c['escala']} -> "
              f"{v2['vuelo']} (sale {v2['salida']}, llega {v2['llegada']})")
        print(f"      escala de {c['minutos_escala']} min, riesgo de perder el 2º vuelo: {c['riesgo']}")


if __name__ == "__main__":
    print("Monitor Inteligente de Vuelos")
    print("Aeropuertos: VLC, MAD, BCN, LHR, CDG, AMS, FRA, FCO")

    while True:
        origen = input("\nOrigen (o 'salir'): ").strip().upper()
        if origen == "SALIR":
            break
        destino = input("Destino: ").strip().upper()
        fecha = input("Fecha AAAA-MM-DD (Intro = cualquier día): ").strip()
        if fecha == "":
            fecha = "-"   # en el protocolo, '-' significa sin fecha
        nuevos = input("¿Descargar datos nuevos de la API? Gasta 13 peticiones (s/n): ").strip().lower()
        if nuevos == "s":
            modo = "DESCARGAR"
        else:
            modo = "GUARDADOS"

        try:
            mostrar(consultar(origen, destino, fecha, modo))
        except ConnectionRefusedError:
            # Pasa si el servidor no está en marcha o la IP/puerto no son correctos
            print("No se puede conectar con el servidor. ¿Está ejecutándose servidor.py?")
