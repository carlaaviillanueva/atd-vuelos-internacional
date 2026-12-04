# itinerarios.py
# Une las piezas del proyecto: consigue los datos (guardados o descargados),
# los filtra y busca vuelos directos y conexiones con una escala.
# Es la función que usa el servidor (servidor.py) para responder al cliente.

import glob
import json
from adquisicion import obtener_vuelos
from filtrado import filtrar_vuelos, buscar_vuelos_directos, buscar_conexiones

CARPETA = "datos/raw"
AEROPUERTOS = ["VLC", "MAD", "BCN", "LHR", "CDG", "AMS", "FRA", "FCO", "MUC", "ZRH", "IST", "LIS"]


def cargar_datos():
    """
    Lee los JSON que ya tenemos guardados en datos/raw (los que crea main.py)
    y devuelve una sola lista con todos los vuelos.
    No gasta peticiones de la API: sirve para hacer pruebas.
    """
    vuelos = []
    for iata in AEROPUERTOS:
        # [IA] glob no está en el temario de ATD. Lo propuso Claude (Claude Opus 5.5, Anthropic).
        # glob.glob devuelve la lista de archivos cuyo nombre encaja con el patrón;
        # el * significa "cualquier cosa", así que encuentra todos los
        # vuelos_VLC_<fecha>_<hora>.json de ese aeropuerto.
        archivos = glob.glob(f"{CARPETA}/vuelos_{iata}_*.json")
        if not archivos:
            print(f"[{iata}] no hay datos guardados")
            continue
        # El nombre lleva la fecha como 20261124_1047. Al compararlos como texto,
        # el "mayor" es el más reciente, así que max() nos da el último archivo.
        for archivo in archivos:
        # json.load lee el archivo y lo convierte en una lista de diccionarios (práctica L4).
            with open(archivo, "r", encoding="utf-8") as f:
                vuelos.extend(json.load(f))   # extend añade todos los vuelos del archivo a la lista
    return vuelos


def descargar_ruta(origen, destino):
    """
    Descarga de la API solo los vuelos que pueden servir para ir de origen a destino:
      - el vuelo directo origen -> destino                       (1 petición)
      - para cada uno de los otros 6 aeropuertos (la escala):
          origen -> escala  (primer tramo)                       (6 peticiones)
          escala -> destino (segundo tramo)                      (6 peticiones)
    En total, 13 peticiones a la API por cada búsqueda.
    """
    # 'or []': si obtener_vuelos devuelve None (por un error), usamos una lista vacía
    # para que extend no falle.
    vuelos = obtener_vuelos(origen, destino) or []
    for escala in AEROPUERTOS:
        if escala in (origen, destino):
            continue   # la escala no puede ser ni el origen ni el destino
        vuelos.extend(obtener_vuelos(origen, escala) or [])
        vuelos.extend(obtener_vuelos(escala, destino) or [])
    return vuelos


def buscar_itinerarios(origen, destino, fecha=None, descargar=False):
    """
    Busca cómo ir de origen a destino.
      fecha: texto 'AAAA-MM-DD' o None para no filtrar por día.
      descargar=False -> usa los datos guardados (gratis, para probar).
      descargar=True  -> pide datos nuevos a la API (gasta 13 peticiones).
    Devuelve un diccionario con los vuelos directos y las conexiones.
    """
    origen = origen.strip().upper()     # " vlc " -> "VLC"
    destino = destino.strip().upper()

    if descargar:
        datos = descargar_ruta(origen, destino)
    else:
        datos = cargar_datos()

    vuelos = filtrar_vuelos(datos, fecha)   # quita incompletos, codeshares y duplicados
    return {
        "origen": origen,
        "destino": destino,
        "fecha": fecha,
        "directos": buscar_vuelos_directos(vuelos, origen, destino),
        "conexiones": buscar_conexiones(vuelos, origen, destino),
    }
