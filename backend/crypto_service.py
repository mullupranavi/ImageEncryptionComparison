import os
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305


def aes_encrypt_decrypt(input_file):

    with open(input_file, "rb") as file:
        data = file.read()

    key = AESGCM.generate_key(bit_length=256)
    aes = AESGCM(key)

    nonce = os.urandom(12)

    start = time.perf_counter()
    encrypted_data = aes.encrypt(nonce, data, None)
    encryption_time = time.perf_counter() - start

    encrypted_file = "aes_encrypted.bin"

    with open(encrypted_file, "wb") as file:
        file.write(nonce + encrypted_data)

    start = time.perf_counter()
    decrypted_data = aes.decrypt(nonce, encrypted_data, None)
    decryption_time = time.perf_counter() - start

    decrypted_file = "aes_decrypted.jpg"

    with open(decrypted_file, "wb") as file:
        file.write(decrypted_data)

    return {
        "encryption_time": encryption_time,
        "decryption_time": decryption_time,
        "encrypted_size": os.path.getsize(encrypted_file),
        "encrypted_file": encrypted_file,
        "decrypted_file": decrypted_file
    }


def chacha_encrypt_decrypt(input_file):

    with open(input_file, "rb") as file:
        data = file.read()

    key = ChaCha20Poly1305.generate_key()
    chacha = ChaCha20Poly1305(key)

    nonce = os.urandom(12)

    start = time.perf_counter()
    encrypted_data = chacha.encrypt(nonce, data, None)
    encryption_time = time.perf_counter() - start

    encrypted_file = "chacha_encrypted.bin"

    with open(encrypted_file, "wb") as file:
        file.write(nonce + encrypted_data)

    start = time.perf_counter()
    decrypted_data = chacha.decrypt(nonce, encrypted_data, None)
    decryption_time = time.perf_counter() - start

    decrypted_file = "chacha_decrypted.jpg"

    with open(decrypted_file, "wb") as file:
        file.write(decrypted_data)

    return {
        "encryption_time": encryption_time,
        "decryption_time": decryption_time,
        "encrypted_size": os.path.getsize(encrypted_file),
        "encrypted_file": encrypted_file,
        "decrypted_file": decrypted_file
    }