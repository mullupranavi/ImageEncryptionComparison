import os
import csv

from encryption import encrypt_aes, encrypt_chacha
from feature_extraction import extract_features


IMAGE_FOLDER = "images"

OUTPUT_FILE = "dataset.csv"

RUNS_PER_IMAGE = 20


def create_dataset():

    rows = []

    image_files = [
        file for file in os.listdir(IMAGE_FOLDER)
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png")
        )
    ]

    print("Images found:", len(image_files))

    for image_name in image_files:

        image_path = os.path.join(
            IMAGE_FOLDER,
            image_name
        )

        with open(image_path, "rb") as file:
            image_data = file.read()

        print("\nProcessing:", image_name)

        # ---------------- AES ----------------

        for run in range(RUNS_PER_IMAGE):

            encrypted_data, encryption_time = encrypt_aes(
                image_data
            )

            features = extract_features(
                encrypted_data
            )

            rows.append(
                features + [encryption_time, 0]
            )

        # ---------------- CHACHA ----------------

        for run in range(RUNS_PER_IMAGE):

            encrypted_data, encryption_time = encrypt_chacha(
                image_data
            )

            features = extract_features(
                encrypted_data
            )

            rows.append(
                features + [encryption_time, 1]
            )

    header = [
        "mean",
        "std",
        "min",
        "max",
        "median",
        "percentile25",
        "percentile75",
        "encryption_time",
        "algorithm"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(header)

        writer.writerows(rows)

    print("\n================================")
    print("Dataset created successfully!")
    print("Total samples:", len(rows))
    print("Saved as:", OUTPUT_FILE)
    print("================================")


if __name__ == "__main__":
    create_dataset()