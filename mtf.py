# mtf.py
import math
from collections import Counter

# ---------------------------------------------------------
# 1. Энтропия (нужна для эксперимента MTF)
# ---------------------------------------------------------

def entropy(data: bytes, symbol_bytes: int = 1) -> float:
    """
    Энтропия в битах на символ.
    symbol_bytes — длина символа в байтах (1..4).
    """
    if len(data) == 0:
        return 0.0

    if len(data) % symbol_bytes != 0:
        data = data[:len(data) - (len(data) % symbol_bytes)]

    symbols = [
        data[i:i+symbol_bytes]
        for i in range(0, len(data), symbol_bytes)
    ]

    total = len(symbols)
    counts = Counter(symbols)

    H = 0.0
    for c in counts.values():
        p = c / total
        H -= p * math.log2(p)

    return H


# ---------------------------------------------------------
# 2. Прямое MTF
# ---------------------------------------------------------

def mtf_encode(data: bytes) -> bytes:
    """
    Прямое MTF: bytes -> bytes (индексы 0..255).
    """
    alphabet = list(range(256))
    out = bytearray()

    for b in data:
        idx = alphabet.index(b)
        out.append(idx)
        alphabet.pop(idx)
        alphabet.insert(0, b)

    return bytes(out)


# ---------------------------------------------------------
# 3. Обратное MTF
# ---------------------------------------------------------

def mtf_decode(data: bytes) -> bytes:
    """
    Обратное MTF: bytes (индексы) -> bytes (оригинальные байты).
    """
    alphabet = list(range(256))
    out = bytearray()

    for idx in data:
        b = alphabet[idx]
        out.append(b)
        alphabet.pop(idx)
        alphabet.insert(0, b)

    return bytes(out)


# ---------------------------------------------------------
# 4. Как модифицировать MTF для UTF‑8 (объяснение + пример)
# ---------------------------------------------------------

def mtf_encode_utf8(text: str) -> list[int]:
    """
    Пример того, как выглядел бы MTF для UTF‑8:
    - работаем по Unicode-символам, а не по байтам.
    - возвращаем список индексов (не bytes).
    """
    alphabet = []
    out = []

    for ch in text:
        if ch not in alphabet:
            alphabet.append(ch)

        idx = alphabet.index(ch)
        out.append(idx)

        alphabet.pop(idx)
        alphabet.insert(0, ch)

    return out


# ---------------------------------------------------------
# 5. Эксперимент: влияние MTF на энтропию
# ---------------------------------------------------------

def load_english_ascii(path: str) -> bytes:
    """
    Загружает текст, удаляет символы > 127, возвращает ASCII-байты.
    """
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()

    filtered = "".join(ch for ch in text if ord(ch) <= 127)
    return filtered.encode("ascii", errors="ignore")


def experiment_mtf_entropy(path="eng_text.txt"):
    data = load_english_ascii(path)

    H_before = entropy(data, symbol_bytes=1)
    mtf_data = mtf_encode(data)
    H_after = entropy(mtf_data, symbol_bytes=1)

    print("=== MTF entropy experiment ===")
    print(f"Entropy before MTF: {H_before:.4f} bits/byte")
    print(f"Entropy after  MTF: {H_after:.4f} bits/byte")


# ---------------------------------------------------------
# 6. Тест
# ---------------------------------------------------------

if __name__ == "__main__":
    # тест MTF
    s = b"banana"
    enc = mtf_encode(s)
    dec = mtf_decode(enc)
    print("src:", s)
    print("mtf:", enc)
    print("dec:", dec)

    # тест энтропии до/после MTF
    experiment_mtf_entropy("eng_text.txt")
