# adquisicion.py
# Descarga los horarios de vuelos de la API de AirLabs.
# Temario: peticiones HTTP con requests, params y raise_for_status (práctica L1, UD2).

import requests


URL = 'https://airlabs.co/api/v9/schedules'

# La clave de la API está en clave.txt, que NO se sube a GitHub (está en .gitignore).
# strip() quita los espacios y saltos de línea del principio y del final.
with open('clave.txt', 'r') as archivo:
    API_KEY = archivo.read().strip()


def obtener_vuelos(aeropuerto, destino=None):
    """
    Pide a la API los vuelos que salen de 'aeropuerto'.
    Si además se pasa 'destino', solo pide los que van de 'aeropuerto' a 'destino'.
    Devuelve una lista de vuelos (cada vuelo es un diccionario) o None si algo falla.

    Cada llamada a esta función es UNA petición a la API, y el plan gratuito
    tiene un número limitado de peticiones al mes.
    """
    # params: requests monta la URL completa con estos datos
    # (queda algo como ...schedules?api_key=XXX&dep_iata=VLC&arr_iata=FCO)
    parametros = {
        'api_key': API_KEY,
        'dep_iata': aeropuerto
    }
    # [Cambio de la entrega IV] Filtro opcional por aeropuerto de llegada.
    # Lo necesitamos porque, sin filtrar, en los aeropuertos grandes la API
    # solo devuelve los vuelos de más o menos una hora y no salen conexiones.
    if destino:
        parametros['arr_iata'] = destino

    try:
        respuesta = requests.get(URL, params=parametros)
        respuesta.raise_for_status()   # lanza una excepción si el servidor responde con error (404, 500...)
        datos = respuesta.json()       # pasa el texto JSON de la respuesta a un diccionario de Python
    except requests.exceptions.RequestException as e:
        print(f"[{aeropuerto}] error de conexión: {type(e).__name__}")
        return None

    # La API puede responder bien a nivel HTTP pero con un error dentro del JSON
    # (clave incorrecta, sin créditos...). Por eso lo comprobamos a mano.
    if 'error' in datos:
        print(f"[{aeropuerto}] error de la API: {datos['error']}")
        return None

    vuelos = datos['response']
    if not vuelos:
        print(f"[{aeropuerto}] la API respondió pero sin vuelos")
        return None

    return vuelos
