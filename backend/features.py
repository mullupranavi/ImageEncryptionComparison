import numpy as np


def extract_features(data):

    data = np.frombuffer(data, dtype=np.uint8)

    features = [
        np.mean(data),
        np.std(data),
        np.min(data),
        np.max(data),
        np.median(data),
        np.percentile(data, 25),
        np.percentile(data, 75)
    ]

    return features