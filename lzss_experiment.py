# lzss_experiment.py


import time
import matplotlib.pyplot as plt
from Lzss import lzss_encode   


def compression_ratio(original_size, compressed_size):
    return original_size / compressed_size if compressed_size > 0 else 0


def analyze_lzss(path: str, window_sizes=None):
    if window_sizes is None:
        window_sizes = [64, 128, 256, 512, 1024, 2048, 4096, 8192]

    with open(path, "rb") as f:
        data = f.read()

    print(f"Файл: {path}, размер: {len(data)} байт\n")

    ratios = []
    times = []

    for w in window_sizes:
        t0 = time.time()
        encoded = lzss_encode(data, window_size=w, min_match=3)
        t1 = time.time()

        ratio = compression_ratio(len(data), len(encoded))
        elapsed = t1 - t0

        ratios.append(ratio)
        times.append(elapsed)

        print(f"window={w:5d}  ratio={ratio:.4f}  time={elapsed:.4f} сек")

    # график коэффициента сжатия
    plt.figure(figsize=(8, 5))
    plt.plot(window_sizes, ratios, marker="o")
    plt.xscale("log")
    plt.xlabel("Размер буфера (window_size)")
    plt.ylabel("Коэффициент сжатия")
    plt.title(f"LZSS: коэффициент сжатия vs размер буфера\n{path}")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # график времени
    plt.figure(figsize=(8, 5))
    plt.plot(window_sizes, times, marker="o", color="orange")
    plt.xscale("log")
    plt.xlabel("Размер буфера (window_size)")
    plt.ylabel("Время кодирования (сек)")
    plt.title(f"LZSS: время работы vs размер буфера\n{path}")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return list(zip(window_sizes, ratios, times))


def main():
    # подставь свои файлы
    for fname in ["text.txt", "eng_text.txt", "enwik7"]:
        try:
            print("\n============================================\n")
            analyze_lzss(fname)
        except FileNotFoundError:
            print(f"Файл {fname} не найден, пропускаю")


if __name__ == "__main__":
    main()
