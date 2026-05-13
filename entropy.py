import math
from collections import Counter
import matplotlib.pyplot as plt

def entropy(data: bytes, symbol_bytes: int = 1) -> float:
    """
    Вычисляет энтропию сообщения в битах на символ.
    symbol_bytes — длина символа в байтах (1–4).
    """
    if symbol_bytes <= 0:
        raise ValueError("symbol_bytes must be > 0")

    # обрезаем хвост, если длина не кратна symbol_bytes
    if len(data) % symbol_bytes != 0:
        data = data[:len(data) - (len(data) % symbol_bytes)]

    # разбиваем на символы
    symbols = [
        data[i:i+symbol_bytes]
        for i in range(0, len(data), symbol_bytes)
    ]

    total = len(symbols)
    if total == 0:
        return 0.0

    counts = Counter(symbols)

    H = 0.0
    for c in counts.values():
        p = c / total
        H -= p * math.log2(p)

    return H


def load_english_ascii(path: str) -> bytes:
    """
    Загружает текст, удаляет все символы с кодом > 127,
    возвращает ASCII-байты.
    """
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()

    filtered = "".join(ch for ch in text if ord(ch) <= 127)
    return filtered.encode("ascii", errors="ignore")


def experiment_entropy(path: str = "eng_text.txt"):
    data = load_english_ascii(path)

    xs = [1, 2, 3, 4]
    ys = []

    for L in xs:
        H = entropy(data, symbol_bytes=L)
        ys.append(H)
        print(f"symbol_bytes={L}, entropy={H:.4f} bits/symbol")

    plt.figure()
    plt.plot(xs, ys, marker="o")
    plt.xlabel("Длина символа (байт)")
    plt.ylabel("Энтропия (бит/символ)")
    plt.title("Энтропия английского текста при разной длине символа")
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    experiment_entropy("eng_text.txt")
