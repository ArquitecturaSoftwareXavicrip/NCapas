"""Funciones comunes de la capa de Lógica"""


def limpiar(texto):
    """Quitar espacios sobrantes. Si no llega texto, devuelve None"""
    return texto.strip() if texto is not None else None
