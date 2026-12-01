# servidor.py
# Servidor TCP del proyecto (modelo cliente/servidor, entrega IV).
# Sigue la misma estructura que el servidor de la práctica L8 (sockets II) y el tema UD5:
#   socket(AF_INET, SOCK_STREAM) -> bind -> listen -> bucle con accept / recv / send / close
#
# PROTOCOLO (lo que el cliente tiene que enviar, igual que ENVIAR;destino;mensaje en la L8):
#   BUSCAR;origen;destino;fecha;modo
#     origen, destino: código IATA de 3 letras (VLC, MAD, FCO...)
#     fecha: AAAA-MM-DD, o un guion (-) para no filtrar por día
#     modo:  GUARDADOS (usa los JSON de datos/raw, gratis)
#            DESCARGAR (pide datos nuevos a la API, gasta 13 peticiones)
#   Ejemplo: BUSCAR;VLC;FCO;2026-12-03;GUARDADOS
#
# RESPUESTA: un texto en formato JSON (json.dumps, práctica L4) con:
#   {"ok": true, "origen": ..., "destino": ..., "directos": [...], "conexiones": [...]}
#   o, si algo falla: {"ok": false, "error": "explicación"}
#
# Se puede probar sin el cliente con:  telnet localhost 10000  (como en la L8)

from socket import *
import json
from itinerarios import buscar_itinerarios

PUERTO = 10000   # el mismo puerto que en la práctica L8


def resumir_vuelo(vuelo):
    """Del diccionario enorme que da la API, nos quedamos solo con lo que ve el usuario."""
    return {
        "vuelo": vuelo.get("flight_iata"),
        "compañia": vuelo.get("airline_iata"),
        "origen": vuelo.get("dep_iata"),
        "destino": vuelo.get("arr_iata"),
        "salida": vuelo.get("dep_time"),     # hora local del aeropuerto de salida
        "llegada": vuelo.get("arr_time"),    # hora local del aeropuerto de llegada
    }


def resumir_resultado(resultado):
    """Prepara la respuesta: solo los datos útiles, para que el mensaje sea pequeño."""
    directos = []
    for vuelo in resultado["directos"]:
        directos.append(resumir_vuelo(vuelo))

    conexiones = []
    for conexion in resultado["conexiones"]:
        conexiones.append({
            "primer_vuelo": resumir_vuelo(conexion["vuelo1"]),
            "escala": conexion["aeropuerto_escala"],
            "segundo_vuelo": resumir_vuelo(conexion["vuelo2"]),
            "minutos_escala": conexion["tiempo_escala_minutos"],
            "riesgo": conexion["riesgo"],
        })

    return {
        "ok": True,
        "origen": resultado["origen"],
        "destino": resultado["destino"],
        "fecha": resultado["fecha"],
        "directos": directos,
        "conexiones": conexiones,
    }


def atender_peticion(peticion):
    """
    Recibe el texto de la petición, lo trocea por ';' (split, UD3) y devuelve
    un diccionario con la respuesta. Nunca lanza excepciones: si algo va mal,
    devuelve {"ok": False, "error": ...} para que el servidor no se caiga.
    """
    partes = peticion.split(";")
    # partes = ["BUSCAR", "VLC", "FCO", "2026-12-03", "GUARDADOS"]

    if len(partes) != 5 or partes[0].upper() != "BUSCAR":
        return {"ok": False, "error": "Formato: BUSCAR;origen;destino;fecha;modo"}

    origen = partes[1].strip().upper()
    destino = partes[2].strip().upper()
    fecha = partes[3].strip()
    modo = partes[4].strip().upper()

    if len(origen) != 3 or len(destino) != 3:
        return {"ok": False, "error": "Origen y destino tienen que ser códigos de 3 letras"}

    if fecha == "-":
        fecha = None   # sin filtro de fecha

    if modo == "GUARDADOS":
        descargar = False
    elif modo == "DESCARGAR":
        descargar = True
    else:
        return {"ok": False, "error": "El modo tiene que ser GUARDADOS o DESCARGAR"}

    try:
        resultado = buscar_itinerarios(origen, destino, fecha, descargar)
    except ValueError as e:
        # filtrar_vuelos lanza ValueError si la fecha no tiene el formato AAAA-MM-DD
        return {"ok": False, "error": str(e)}

    return resumir_resultado(resultado)


if __name__ == "__main__":
    # Crear el socket TCP (SOCK_STREAM = TCP, orientado a conexión; UD5)
    socket_servidor = socket(AF_INET, SOCK_STREAM)
    # '' = escuchar en todas las direcciones IP del ordenador (también la de la red de clase)
    socket_servidor.bind(('', PUERTO))
    socket_servidor.listen()
    print(f"Servidor de vuelos escuchando en el puerto {PUERTO}...")

    while True:
        # accept() se queda esperando hasta que un cliente se conecta.
        # Devuelve un socket NUEVO solo para hablar con ese cliente, y su dirección (IP, puerto).
        (socket_conexion, direccion) = socket_servidor.accept()

        try: 

            # Si un cliente envía bytes que no son texto o la conexión falla a mitad,
            # se lanza una excepción. Sin el try, el servidor entero se cae y nadie
            # más puede conectarse. Con el try, el error afecta solo a ese cliente.

            recibido = socket_conexion.recv(4096)   # como mucho 4096 bytes; una petición ocupa muy poco
            recibido = recibido.decode()            # bytes -> texto
            recibido = recibido.rstrip('\r\n')      # quita el salto de línea (necesario con Telnet)
            print(f"Petición de {direccion[0]}: {recibido}")

            respuesta = atender_peticion(recibido)

            # json.dumps convierte el diccionario en texto JSON; encode lo pasa a bytes.
            # ensure_ascii=False mantiene las tildes.
            mensaje = json.dumps(respuesta, ensure_ascii=False).encode()

            # [IA] sendall no aparece en el temario (allí se usa send). Lo propuso Claude (Claude Opus 5.5).
            # send puede enviar solo una parte si el mensaje es largo (muchas conexiones);
            # sendall repite el envío hasta que ha salido el mensaje entero.
            socket_conexion.sendall(mensaje)

        except(UnicodeDecodeError, OSError) as e:

             # UnicodeDecodeError: el cliente ha enviado bytes que no son texto UTF-8,
            # así que decode() no puede convertirlos (lo provocamos con b'\xff\xfe').
            # OSError: errores de red con los sockets, por ejemplo que el cliente
            # se desconecte a mitad y sendall no pueda enviarle la respuesta.
            # En los dos casos avisamos y seguimos: el error solo afecta a este cliente.
            print(f"Error con {direccion[0]}: {type(e).__name__}")


        # Cerramos la conexión con este cliente (pero no el socket del servidor, que sigue escuchando).
        # Al cerrar, el cliente sabe que ya ha recibido toda la respuesta.
        socket_conexion.close()
