import os
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305


# ---------- AES-GCM ----------

def encrypt_aes(image_data):

    key = AESGCM.generate_key(bit_length=256)
    aes = AESGCM(key)

    nonce = os.urandom(12)

    start = time.perf_counter()

    encrypted_data = aes.encrypt(
        nonce,
        image_data,
        None
    )

    encryption_time = time.perf_counter() - start

    return nonce + encrypted_data, encryption_time


def decrypt_aes(encrypted_data, key, nonce):

    aes = AESGCM(key)

    start = time.perf_counter()

    decrypted_data = aes.decrypt(
        nonce,
        encrypted_data,
        None
    )

    decryption_time = time.perf_counter() - start

    return decrypted_data, decryption_time


# ---------- CHACHA20-POLY1305 ----------

def encrypt_chacha(image_data):

    key = ChaCha20Poly1305.generate_key()
    chacha = ChaCha20Poly1305(key)

    nonce = os.urandom(12)

    start = time.perf_counter()

    encrypted_data = chacha.encrypt(
        nonce,
        image_data,
        None
    )

    encryption_time = time.perf_counter() - start

    return nonce + encrypted_data, encryption_time


def decrypt_chacha(encrypted_data, key, nonce):

    chacha = ChaCha20Poly1305(key)

    start = time.perf_counter()

    decrypted_data = chacha.decrypt(
        nonce,
        encrypted_data,
        None
    )

    decryption_time = time.perf_counter() - start

    return decrypted_data, decryption_time