import time
import matplotlib.pyplot as plt
from Lzw import lzw_encode   


def compression_ratio(original_size, compressed_size):
    return original_size / compressed_size if compressed_size > 0 else 0


def analyze_lzw(path: str, dict_sizes=None):
    if dict_sizes is None:
        dict_sizes = [256, 512, 1024, 2048, 4096, 8192, 16384]

    with open(path, "rb") as f:
        data = f.read()

    print(f"Файл: {path}, размер: {len(data)} байт\n")

    ratios = []
    times = []

    for d in dict_sizes:
        t0 = time.time()
        encoded = lzw_encode(data, max_dict_size=d)
        t1 = time.time()

        ratio = compression_ratio(len(data), len(encoded))
        elapsed = t1 - t0

        ratios.append(ratio)
        times.append(elapsed)

        print(f"dict={d:6d}  ratio={ratio:.4f}  time={elapsed:.4f} сек")

    # график коэффициента сжатия
    plt.figure(figsize=(8, 5))
    plt.plot(dict_sizes, ratios, marker="o")
    plt.xscale("log")
    plt.xlabel("Максимальный размер словаря")
    plt.ylabel("Коэффициент сжатия")
    plt.title(f"LZW: коэффициент сжатия vs размер словаря\n{path}")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # график времени
    plt.figure(figsize=(8, 5))
    plt.plot(dict_sizes, times, marker="o", color="orange")
    plt.xscale("log")
    plt.xlabel("Максимальный размер словаря")
    plt.ylabel("Время кодирования (сек)")
    plt.title(f"LZW: время работы vs размер словаря\n{path}")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return list(zip(dict_sizes, ratios, times))


def main():
    # подставь свои файлы
    for fname in ["text.txt", "eng_text.txt", "enwik7"]:
        try:
            print("\n============================================\n")
            analyze_lzw(fname)
        except FileNotFoundError:
            print(f"Файл {fname} не найден, пропускаю")


if __name__ == "__main__":
    main()
