import os
from PIL import Image

# === твои модули ===
from huffman import huffman_encode, huffman_decode
from rle_file import rle_encode, rle_decode
from bwt import bwt_forward_matrix, bwt_inverse_lf
from mtf import mtf_encode, mtf_decode
from Lzss import lzss_encode, lzss_decode
from Lzw import lzw_encode, lzw_decode


# === параметры ===
BWT_BLOCK = 4096
LZSS_WINDOW = 2048
LZSS_MIN_MATCH = 3
LZW_DICT = 4096


# === BWT по блокам (совместимый!) ===
def bwt_block_encode(data: bytes):
    out = bytearray()
    meta = []
    for i in range(0, len(data), BWT_BLOCK):
        block = data[i:i+BWT_BLOCK]
        last_col, primary = bwt_forward_matrix(block)
        out.extend(last_col)
        meta.append((primary, len(block)))
    return bytes(out), meta


def bwt_block_decode(data: bytes, meta):
    out = bytearray()
    pos = 0
    for primary, length in meta:
        last_col = data[pos:pos+length]
        pos += length
        block = bwt_inverse_lf(last_col, primary)
        out.extend(block)
    return bytes(out)


# === КОМПРЕССОРЫ ===

def compress_ha(data):
    enc, codes = huffman_encode(data)
    return enc, codes

def decompress_ha(enc, meta):
    return huffman_decode(enc, meta)


def compress_rle(data):
    return rle_encode(data, Ms=1)

def decompress_rle(enc, meta=None):
    return rle_decode(enc, Ms=1)


def compress_bwt_rle(data):
    bwt_data, meta = bwt_block_encode(data)
    rle_data = rle_encode(bwt_data, Ms=1)
    return rle_data, meta

def decompress_bwt_rle(enc, meta):
    bwt_data = rle_decode(enc, Ms=1)
    return bwt_block_decode(bwt_data, meta)


def compress_bwt_mtf_ha(data):
    bwt_data, meta = bwt_block_encode(data)
    mtf_bytes = mtf_encode(bwt_data)
    enc, codes = huffman_encode(mtf_bytes)
    return enc, (meta, codes)

def decompress_bwt_mtf_ha(enc, meta):
    bwt_meta, codes = meta
    mtf_bytes = huffman_decode(enc, codes)
    bwt_data = mtf_decode(mtf_bytes)
    return bwt_block_decode(bwt_data, bwt_meta)


def compress_bwt_mtf_rle_ha(data):
    bwt_data, meta = bwt_block_encode(data)
    mtf_bytes = mtf_encode(bwt_data)
    rle_data = rle_encode(mtf_bytes, Ms=1)
    enc, codes = huffman_encode(rle_data)
    return enc, (meta, codes)

def decompress_bwt_mtf_rle_ha(enc, meta):
    bwt_meta, codes = meta
    rle_data = huffman_decode(enc, codes)
    mtf_bytes = rle_decode(rle_data, Ms=1)
    bwt_data = mtf_decode(mtf_bytes)
    return bwt_block_decode(bwt_data, bwt_meta)


def compress_lzss(data):
    return lzss_encode(data, window_size=LZSS_WINDOW, min_match=LZSS_MIN_MATCH)

def decompress_lzss(enc, meta=None):
    return lzss_decode(enc)


def compress_lzss_ha(data):
    lz = lzss_encode(data, window_size=LZSS_WINDOW, min_match=LZSS_MIN_MATCH)
    enc, codes = huffman_encode(lz)
    return enc, codes

def decompress_lzss_ha(enc, meta):
    lz = huffman_decode(enc, meta)
    return lzss_decode(lz)


def compress_lzw(data):
    return lzw_encode(data, max_dict_size=LZW_DICT)

def decompress_lzw(enc, meta=None):
    return lzw_decode(enc, max_dict_size=LZW_DICT)


def compress_lzw_ha(data):
    lzw_data = lzw_encode(data, max_dict_size=LZW_DICT)
    enc, codes = huffman_encode(lzw_data)
    return enc, codes

def decompress_lzw_ha(enc, meta):
    lzw_data = huffman_decode(enc, meta)
    return lzw_decode(lzw_data, max_dict_size=LZW_DICT)


COMPRESSORS = {
    "HA": (compress_ha, decompress_ha),
    "RLE": (compress_rle, decompress_rle),
    "BWT_RLE": (compress_bwt_rle, decompress_bwt_rle),
    "BWT_MTF_HA": (compress_bwt_mtf_ha, decompress_bwt_mtf_ha),
    "BWT_MTF_RLE_HA": (compress_bwt_mtf_rle_ha, decompress_bwt_mtf_rle_ha),
    "LZSS": (compress_lzss, decompress_lzss),
    "LZSS_HA": (compress_lzss_ha, decompress_lzss_ha),
    "LZW": (compress_lzw, decompress_lzw),
    "LZW_HA": (compress_lzw_ha, decompress_lzw_ha),
}


# === загрузка/сохранение ===

def load_file(path):
    if path.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
        img = Image.open(path).convert("RGB")
        return img.tobytes(), img.size, True
    else:
        with open(path, "rb") as f:
            return f.read(), None, False


def save_restored(data, size, path, is_image):
    try:
        if is_image:
            img = Image.frombytes("RGB", size, data)
            img.save(path, format="PNG")
        else:
            with open(path, "wb") as f:
                f.write(data)
        print("      ✓ сохранено:", path)
    except Exception as e:
        print("      ⚠ ошибка сохранения:", e)


# === основной цикл ===

def main():
    files = ["1.bin", "b_w.jpg", "color.jpeg", "enwik7", "gray.jpg", "text.txt"]

    os.makedirs("results", exist_ok=True)

    for fname in files:
        if not os.path.exists(fname):
            print(f"Файл {fname} не найден")
            continue

        print(f"\n=== Файл: {fname} ===")
        data, size, is_image = load_file(fname)

        for cname, (enc, dec) in COMPRESSORS.items():
            print(f" → {cname}")

            out_dir = os.path.join("results", cname)
            os.makedirs(out_dir, exist_ok=True)

            base = os.path.splitext(fname)[0]
            comp_path = os.path.join(out_dir, f"{base}_compressed.bin")
            decomp_path = os.path.join(out_dir, f"{base}_restored" + (".png" if is_image else ".bin"))

            # compress
            res = enc(data)
            if isinstance(res, tuple):
                compressed, meta = res
            else:
                compressed, meta = res, None

            with open(comp_path, "wb") as f:
                f.write(compressed)

            # decompress
            restored = dec(compressed, meta) if meta else dec(compressed)

            save_restored(restored, size, decomp_path, is_image)

            ok = (restored == data)
            ratio = len(data) / len(compressed) if len(compressed) else 0

            print(f"    декомпрессия: {'OK' if ok else 'ERROR'} | ratio={ratio:.4f}")


if __name__ == "__main__":
    main()
