def recommend_algorithm(
    aes_enc,
    aes_dec,
    chacha_enc,
    chacha_dec,
    aes_entropy,
    chacha_entropy
):
    aes_score = 0
    chacha_score = 0

    if aes_enc < chacha_enc:
        aes_score += 1
    else:
        chacha_score += 1

    if aes_dec < chacha_dec:
        aes_score += 1
    else:
        chacha_score += 1

    if aes_entropy > chacha_entropy:
        aes_score += 1
    else:
        chacha_score += 1

    if aes_score > chacha_score:
        recommendation = "AES-GCM"
    elif chacha_score > aes_score:
        recommendation = "ChaCha20-Poly1305"
    else:
        recommendation = "Both are equally suitable"

    return aes_score, chacha_score, recommendation