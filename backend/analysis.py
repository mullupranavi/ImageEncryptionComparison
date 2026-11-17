
import numpy as np
from PIL import Image


def calculate_entropy(filename):

    with open(filename, "rb") as file:
        data = np.frombuffer(file.read(), dtype=np.uint8)

    frequencies = np.bincount(data, minlength=256)
    probabilities = frequencies / len(data)
    probabilities = probabilities[probabilities > 0]

    entropy = -np.sum(
        probabilities * np.log2(probabilities)
    )

    return entropy


def calculate_encrypted_correlation(filename):

    with open(filename, "rb") as file:
        data = np.frombuffer(file.read(), dtype=np.uint8)

    data = data[12:]

    size = int(np.sqrt(len(data)))
    data = data[:size * size]

    encrypted_pixels = data.reshape(size, size)

    horizontal = np.corrcoef(
        encrypted_pixels[:, :-1].flatten(),
        encrypted_pixels[:, 1:].flatten()
    )[0, 1]

    vertical = np.corrcoef(
        encrypted_pixels[:-1, :].flatten(),
        encrypted_pixels[1:, :].flatten()
    )[0, 1]

    diagonal = np.corrcoef(
        encrypted_pixels[:-1, :-1].flatten(),
        encrypted_pixels[1:, 1:].flatten()
    )[0, 1]

    return horizontal, vertical, diagonal


def create_encrypted_visualization(encrypted_file, output_file):

    with open(encrypted_file, "rb") as file:
        data = np.frombuffer(file.read(), dtype=np.uint8)

    data = data[12:]

    size = int(np.sqrt(len(data)))
    data = data[:size * size]

    encrypted_pixels = data.reshape(size, size)

    image = Image.fromarray(encrypted_pixels)
    image.save(output_file)

    return output_file
