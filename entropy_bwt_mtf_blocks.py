import math
import matplotlib.pyplot as plt

def entropy(data: bytes) -> float:
    """Энтропия Шеннона в битах на символ."""
    if not data:
        return 0.0
    freq = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1
    n = len(data)
    H = 0.0
    for c in freq.values():
        p = c / n
        H -= p * math.log2(p)
    return H


def bwt_block(data: bytes):
    """Прямое BWT для одного блока (наивно, но для эксперимента хватит)."""
    n = len(data)
    rotations = [data[i:] + data[:i] for i in range(n)]
    rotations.sort()
    last_col = bytes(row[-1] for row in rotations)
    return last_col


def mtf_encode(data: bytes) -> list[int]:
    """MTF для байтов."""
    alphabet = list(range(256))
    out = []
    for b in data:
        idx = alphabet.index(b)
        out.append(idx)
        # move to front
        alphabet.pop(idx)
        alphabet.insert(0, b)
    return out


def entropy_int_sequence(seq: list[int]) -> float:
    """Энтропия для последовательности целых (0..255)."""
    if not seq:
        return 0.0
    freq = {}
    for x in seq:
        freq[x] = freq.get(x, 0) + 1
    n = len(seq)
    H = 0.0
    for c in freq.values():
        p = c / n
        H -= p * math.log2(p)
    return H


# ----------------- эксперимент -----------------

def analyze_file(path: str, block_sizes=None):
    if block_sizes is None:
        block_sizes = [100, 200, 500, 1000, 2000, 5000, 10000]

    with open(path, "rb") as f:
        data = f.read()

    print(f"Файл: {path}, размер: {len(data)} байт")

    H_src = entropy(data)
    print(f"Исходная энтропия: {H_src:.4f} бит/символ\n")

    results = []

    for B in block_sizes:
        mtf_seq = []

        # разбиваем на блоки
        for i in range(0, len(data), B):
            block = data[i:i+B]
            if not block:
                continue
            # BWT
            bwt_block_data = bwt_block(block)
            # MTF
            mtf_block = mtf_encode(bwt_block_data)
            mtf_seq.extend(mtf_block)

        H_bwt_mtf = entropy_int_sequence(mtf_seq)
        results.append((B, H_bwt_mtf))
        print(f"block={B:6d}  H(BWT+MTF)={H_bwt_mtf:.4f}  (исходная={H_src:.4f})")

    # график
    bs = [r[0] for r in results]
    hs = [r[1] for r in results]

    plt.figure(figsize=(8, 5))
    plt.plot(bs, hs, marker="o", label="BWT+MTF энтропия")
    plt.axhline(H_src, color="red", linestyle="--", label="Исходная энтропия")
    plt.xscale("log")
    plt.xlabel("Размер блока")
    plt.ylabel("Энтропия, бит/символ")
    plt.title(f"Энтропия vs размер блока для {path}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return H_src, results


def main():
    # сюда подставляешь свои файлы: enwik7, text.txt, eng_text.txt и т.д.
    for fname in ["text.txt", "eng_text.txt", "enwik7"]:
        try:
            analyze_file(fname)
            print("\n" + "-"*60 + "\n")
        except FileNotFoundError:
            print(f"Файл {fname} не найден, пропускаю")


if __name__ == "__main__":
    main()
