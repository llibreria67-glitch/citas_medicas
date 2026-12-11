"""Cliente HTTP compartido por todos los módulos del frontend."""
import requests

BASE_URL = "http://127.0.0.1:5000/api"
TIMEOUT = 5


class ApiError(Exception):
    """Error legible para mostrar al usuario."""


def _request(metodo, ruta, **kwargs):
    try:
        resp = requests.request(metodo, f"{BASE_URL}{ruta}", timeout=TIMEOUT, **kwargs)
    except requests.exceptions.ConnectionError:
        raise ApiError("No se pudo conectar con el servidor.\n"
                       "¿Está corriendo el backend (python app.py)?")
    except requests.exceptions.Timeout:
        raise ApiError("El servidor tardó demasiado en responder.")
    try:
        cuerpo = resp.json()
    except ValueError:
        cuerpo = {}
    if not resp.ok:
        raise ApiError(cuerpo.get("error", f"Error del servidor ({resp.status_code})."))
    return cuerpo


def get(ruta, params=None):
    return _request("GET", ruta, params=params)


def post(ruta, datos):
    return _request("POST", ruta, json=datos)


def put(ruta, datos):
    return _request("PUT", ruta, json=datos)


def delete(ruta):
    return _request("DELETE", ruta)
