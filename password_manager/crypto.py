"""Utilitários de criptografia e geração de senhas."""

from __future__ import annotations

import base64
import os
import secrets
import string
from typing import Optional

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet


class CryptoManager:
    """Gerencia derivação de chaves e operações Fernet."""

    def __init__(self, master_password: str, salt: bytes, iterations: int = 200_000) -> None:
        self.salt = salt
        self.iterations = iterations
        self.key = self.derive_key(master_password, salt, iterations)
        self.fernet = Fernet(self.key)

    @staticmethod
    def derive_key(master_password: str, salt: bytes, iterations: int = 200_000) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=iterations,
        )
        return base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))

    @staticmethod
    def generate_salt(n_bytes: int = 16) -> bytes:
        return os.urandom(n_bytes)

    def encrypt(self, plaintext: str) -> bytes:
        return self.fernet.encrypt(plaintext.encode("utf-8"))

    def decrypt(self, token: bytes) -> str:
        return self.fernet.decrypt(token).decode("utf-8")


def generate_secure_password(length: int = 16) -> str:
    """Gera senhas com letras, números e especiais; garante diversidade mínima."""
    if length < 8:
        length = 8

    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    digits = string.digits
    specials = "!@#$%^&*()-_=+[]{}<>?/"
    all_chars = lower + upper + digits + specials

    password_chars = [
        secrets.choice(lower),
        secrets.choice(upper),
        secrets.choice(digits),
        secrets.choice(specials),
    ]
    password_chars += [secrets.choice(all_chars) for _ in range(length - 4)]

    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)