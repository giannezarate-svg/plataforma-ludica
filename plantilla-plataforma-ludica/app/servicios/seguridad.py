"""Funciones criptográficas para derivar y verificar contraseñas con PBKDF2-SHA256."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000
BYTES_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_hex(BYTES_SAL)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        bytes.fromhex(sal),
        ITERACIONES,
    ).hex()
    return f"{ALGORITMO}${ITERACIONES}${sal}${derivado}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña en tiempo constante contra su hash almacenado."""
    try:
        algoritmo, iter_texto, sal, hash_esperado = hash_guardado.split("$", 3)
        if algoritmo != ALGORITMO:
            return False
        iteraciones = int(iter_texto)
        sal_bytes = bytes.fromhex(sal)
    except ValueError:
        return False

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal_bytes,
        iteraciones,
    ).hex()
    return hmac.compare_digest(hash_calculado, hash_esperado)
