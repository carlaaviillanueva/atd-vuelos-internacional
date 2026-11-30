from flask import Flask
from socket import *
import jsone

app = Flask(__name__)   

SERVIDOR = 'localhost'
PUERTO = 10000

def consultar(origen, destino, fecha, modo):
    peticion = f'BUSCAR;{origen};{destino};{fecha};{modo}'