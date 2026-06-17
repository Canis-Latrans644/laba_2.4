def rotate_left(value, bits):
    return ((value << bits) | (value >> (8 - bits))) & 0xFF

def encode(plaintext, secret):
    return bytes(
        rotate_left(byte, 2) ^ secret
        for byte in plaintext
    )

def rotate_right(value, bits):
    return ((value >> bits) | (value << (8 - bits))) & 0xFF

def decode(ciphertext, secret):
    return bytes(
        rotate_right(byte ^ secret, 2)
        for byte in ciphertext
    )

with open("resource/input.bin", "rb") as file:
    original_data = file.read()

ciphered_data = encode(original_data, 0x5A)

with open("resource/encrypted.bin", "wb") as file:
    file.write(ciphered_data)