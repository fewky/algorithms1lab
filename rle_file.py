# rle_full.py
import os
import struct

# ---------------------------------------------------------
#  RLE encode/decode
# ---------------------------------------------------------

def _chunks(data: bytes, size: int):
    if len(data) % size != 0:
        raise ValueError("Data length is not multiple of Ms")
    for i in range(0, len(data), size):
        yield data[i:i+size]

def rle_encode(data: bytes, Ms: int = 1) -> bytes:
    symbols = list(_chunks(data, Ms))
    if not symbols:
        return b""

    out = bytearray()
    i = 0
    n = len(symbols)

    while i < n:
        run_sym = symbols[i]
        run_len = 1
        j = i + 1
        while j < n and symbols[j] == run_sym and run_len < 127:
            run_len += 1
            j += 1

        if run_len >= 2:
            out.append(run_len)
            out.extend(run_sym)
            i += run_len
        else:
            lit_start = i
            lit_len = 1
            j = i + 1
            while j < n and lit_len < 127:
                if j + 1 < n and symbols[j] == symbols[j+1]:
                    break
                lit_len += 1
                j += 1

            out.append(0x80 | lit_len)
            for k in range(lit_start, lit_start + lit_len):
                out.extend(symbols[k])
            i += lit_len

    return bytes(out)

def rle_decode(data: bytes, Ms: int = 1) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)

    while i < n:
        ctrl = data[i]
        i += 1
        is_literal = (ctrl & 0x80) != 0
        length = ctrl & 0x7F

        if is_literal:
            need = length * Ms
            out.extend(data[i:i+need])
            i += need
        else:
            sym = data[i:i+Ms]
            i += Ms
            out.extend(sym * length)

    return bytes(out)

# ---------------------------------------------------------
#  Файловые функции (с Ms и Mc в заголовке)
# ---------------------------------------------------------

def rle_compress_file(src_path: str, dst_path: str, Ms: int = 1, Mc: int = 1):
    with open(src_path, "rb") as f:
        data = f.read()

    encoded = rle_encode(data, Ms=Ms)

    with open(dst_path, "wb") as f:
        f.write(struct.pack("B", Ms))          # Ms
        f.write(struct.pack("B", Mc))          # Mc
        f.write(struct.pack(">I", len(data)))  # длина исходных данных
        f.write(encoded)

def rle_decompress_file(src_path: str, dst_path: str):
    with open(src_path, "rb") as f:
        Ms = struct.unpack("B", f.read(1))[0]
        Mc = struct.unpack("B", f.read(1))[0]  # пока не используется
        orig_len = struct.unpack(">I", f.read(4))[0]
        encoded = f.read()

    decoded = rle_decode(encoded, Ms=Ms)

    with open(dst_path, "wb") as f:
        f.write(decoded)

# ---------------------------------------------------------
#  Автоматический прогон всех файлов
# ---------------------------------------------------------

FILES = [
    "enwik7",
    "text.txt",
    "eng_text.txt",
    "1.bin",
    "b_w.raw",
    "gray.raw",
    "color.raw",
]

def choose_ms(filename: str) -> int:
    if filename.endswith(".raw"):
        if filename.startswith("color"):
            return 3
        return 1
    return 1

def ensure_dirs():
    os.makedirs("out_rle", exist_ok=True)
    os.makedirs("out_dec", exist_ok=True)

def process_file(path: str):
    if not os.path.exists(path):
        print(f"Файл {path} не найден, пропускаю")
        return

    Ms = choose_ms(path)
    Mc = 1

    enc = os.path.join("out_rle", path + ".rle")
    dec = os.path.join("out_dec", path + ".dec")

    print(f"\n=== {path} ===")
    print(f"Ms = {Ms}, Mc = {Mc}")

    rle_compress_file(path, enc, Ms=Ms, Mc=Mc)
    rle_decompress_file(enc, dec)

    with open(path, "rb") as f1, open(dec, "rb") as f2:
        same = f1.read() == f2.read()

    orig = os.path.getsize(path)
    comp = os.path.getsize(enc)
    ratio = orig / comp if comp > 0 else 0

    print(f"orig: {orig}")
    print(f"comp: {comp}")
    print(f"ratio: {ratio:.4f}")
    print(f"equal: {same}")

def main():
    ensure_dirs()
    for f in FILES:
        process_file(f)

if __name__ == "__main__":
    main()
