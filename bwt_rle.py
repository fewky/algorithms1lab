# bwt_rle_pipeline.py
import os
import struct

from bwt import bwt_forward_matrix, bwt_inverse_lf
from rle_file import rle_encode, rle_decode, FILES as RLE_FILES


# ---------------------------------------------------------
# 1. BWT+RLE по блокам
# ---------------------------------------------------------

def bwt_rle_compress_file(src_path: str, dst_path: str, block_size: int = 10000):
    """
    Формат сжатого файла:
    [4 байта] block_size
    Далее для каждого блока:
        [4 байта] n          — длина исходного блока
        [4 байта] primary    — индекс исходной строки в BWT
        [4 байта] rle_len    — длина RLE-данных
        [..]      rle_data   — RLE(BWT(block)), Ms=1
    """
    with open(src_path, "rb") as f:
        data = f.read()

    with open(dst_path, "wb") as f:
        f.write(struct.pack(">I", block_size))

        pos = 0
        N = len(data)
        while pos < N:
            block = data[pos:pos + block_size]
            pos += len(block)

            # прямой BWT (матричный, на блок)
            last_col, primary = bwt_forward_matrix(block)

            # RLE из rle_full, работаем по байтам => Ms=1
            rle_block = rle_encode(last_col, Ms=1)

            f.write(struct.pack(">I", len(block)))
            f.write(struct.pack(">I", primary))
            f.write(struct.pack(">I", len(rle_block)))
            f.write(rle_block)


def bwt_rle_decompress_file(src_path: str, out_dir: str):
    """
    Декодирует .bwtrle-файл и сохраняет результат
    в out_dir с ИСХОДНЫМ именем файла (без .bwtrle).
    """
    os.makedirs(out_dir, exist_ok=True)

    base = os.path.basename(src_path)
    orig_name = base.replace(".bwtrle", "")
    dst_path = os.path.join(out_dir, orig_name)

    with open(src_path, "rb") as f:
        block_size = struct.unpack(">I", f.read(4))[0]

        out = bytearray()
        while True:
            header = f.read(4)
            if not header:
                break

            n = struct.unpack(">I", header)[0]
            primary = struct.unpack(">I", f.read(4))[0]
            rle_len = struct.unpack(">I", f.read(4))[0]
            rle_block = f.read(rle_len)

            # RLE-декодирование (Ms=1)
            last_col = rle_decode(rle_block, Ms=1)

            # обратный BWT через LF-перестановку
            block = bwt_inverse_lf(last_col, primary)
            out.extend(block)

    with open(dst_path, "wb") as f:
        f.write(out)

    return dst_path


# ---------------------------------------------------------
# 2. Коэффициент сжатия
# ---------------------------------------------------------

def compression_ratio(src_path: str, dst_path: str) -> float:
    orig = os.path.getsize(src_path)
    comp = os.path.getsize(dst_path)
    if comp == 0:
        return float("inf")
    return orig / comp


# ---------------------------------------------------------
# 3. Обработка всех тестовых файлов
# ---------------------------------------------------------

def ensure_dirs():
    os.makedirs("out_bwt_rle", exist_ok=True)
    os.makedirs("out_bwt_rle_dec", exist_ok=True)


def process_file(path: str, block_size: int = 10000):
    if not os.path.exists(path):
        print(f"Файл {path} не найден, пропускаю")
        return

    ensure_dirs()

    comp = os.path.join("out_bwt_rle", os.path.basename(path) + ".bwtrle")

    print(f"\n=== {path} ===")
    print(f"block_size = {block_size}")

    # сжатие
    bwt_rle_compress_file(path, comp, block_size=block_size)

    # декодирование (с сохранением исходного имени)
    dec_path = bwt_rle_decompress_file(comp, "out_bwt_rle_dec")

    # проверка корректности
    with open(path, "rb") as f1, open(dec_path, "rb") as f2:
        same = f1.read() == f2.read()

    orig = os.path.getsize(path)
    comp_size = os.path.getsize(comp)
    ratio = orig / comp_size if comp_size > 0 else 0

    print(f"orig:   {orig}")
    print(f"comp:   {comp_size}")
    print(f"ratio:  {ratio:.4f}")
    print(f"equal:  {same}")
    print(f"decoded saved as: {dec_path}")


def main():
    # используем тот же список файлов, что и в rle_full.py
    # там у тебя: enwik7, text.txt, eng_text.txt, 1.bin, b_w.raw, gray.raw, color.raw
    for f in RLE_FILES:
        process_file(f, block_size=5000)


if __name__ == "__main__":
    main()
