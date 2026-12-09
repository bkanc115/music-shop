"""Хеширование паролей (scrypt с солью). В Блоке 3 сюда добавится JWT-авторизация."""

import hashlib
import hmac
import secrets

_SCRYPT_N = 16384
_SCRYPT_R = 8
_SCRYPT_P = 1


def hash_password(password: str) -> str:
    """Возвращает строку формата scrypt$<salt_hex>$<hash_hex>."""
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
    )
    return f"scrypt${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Безопасно проверяет пароль против сохранённого хеша."""
    try:
        algo, salt_hex, expected_hex = stored_hash.split("$")
    except ValueError:
        return False
    if algo != "scrypt":
        return False

    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=bytes.fromhex(salt_hex),
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
    )
    return hmac.compare_digest(derived.hex(), expected_hex)
