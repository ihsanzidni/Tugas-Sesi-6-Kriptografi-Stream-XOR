"""
stream_xor.py
=============
Implementasi kriptografi simetris *Stream XOR* (stream cipher sederhana).

Cara kerja:
1. Dari kunci rahasia (key) + nonce acak, dibangkitkan KEYSTREAM
   sepanjang plaintext. Keystream dibuat per blok 32 byte:
        blok_i = SHA-256( key || nonce || counter_i )
2. Enkripsi  : ciphertext = plaintext XOR keystream
3. Dekripsi  : plaintext  = ciphertext XOR keystream
   (operasi XOR bersifat simetris, jadi fungsi enkripsi == dekripsi)

Nonce (8 byte) dibuat acak untuk SETIAP data yang dienkripsi, supaya
plaintext yang sama menghasilkan ciphertext yang berbeda dan keystream
tidak pernah dipakai ulang (pemakaian ulang keystream = celah fatal pada
stream cipher / "two-time pad").

Format simpan di database: Base64( nonce(8 byte) || ciphertext )

CATATAN: ini untuk keperluan belajar. Untuk produksi gunakan cipher
standar ber-autentikasi seperti AES-GCM atau ChaCha20-Poly1305.
"""

import base64
import hashlib
import os

NONCE_SIZE = 8       # byte
BLOCK_SIZE = 32      # panjang output SHA-256 (byte)


def _keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    """Bangkitkan keystream sepanjang `length` byte."""
    stream = bytearray()
    counter = 0
    while len(stream) < length:
        block = hashlib.sha256(
            key + nonce + counter.to_bytes(8, "big")
        ).digest()
        stream.extend(block)
        counter += 1
    return bytes(stream[:length])


def _xor(data: bytes, stream: bytes) -> bytes:
    """XOR dua deretan byte dengan panjang sama."""
    return bytes(d ^ s for d, s in zip(data, stream))


def encrypt(plaintext: str, key: str) -> str:
    """Enkripsi teks -> string Base64 (nonce + ciphertext)."""
    if plaintext is None:
        return None
    data = plaintext.encode("utf-8")
    nonce = os.urandom(NONCE_SIZE)
    ks = _keystream(key.encode("utf-8"), nonce, len(data))
    cipher = _xor(data, ks)
    return base64.b64encode(nonce + cipher).decode("ascii")


def decrypt(token: str, key: str) -> str:
    """Dekripsi string Base64 (nonce + ciphertext) -> teks asli."""
    if token is None:
        return None
    raw = base64.b64decode(token)
    nonce, cipher = raw[:NONCE_SIZE], raw[NONCE_SIZE:]
    ks = _keystream(key.encode("utf-8"), nonce, len(cipher))
    return _xor(cipher, ks).decode("utf-8")


if __name__ == "__main__":
    # Uji cepat
    k = "kunci-rahasia-123"
    teks = "Jl. Merdeka No. 10, Jakarta"
    c1, c2 = encrypt(teks, k), encrypt(teks, k)
    print("Plaintext :", teks)
    print("Cipher #1 :", c1)
    print("Cipher #2 :", c2, "(beda karena nonce acak)")
    print("Dekripsi  :", decrypt(c1, k))
    assert decrypt(c1, k) == decrypt(c2, k) == teks
    print("OK")
