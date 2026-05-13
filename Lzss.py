# lzss.py
"""
Реализация алгоритма LZSS.
Адаптация LZ77: добавляется флаг (literal/link).
"""

import struct


# ---------------------------------------------------------
# 1. LZSS ENCODE
# ---------------------------------------------------------

def lzss_encode(data: bytes, window_size: int = 4096, min_match: int = 3) -> bytes:
    """
    Кодирование LZSS.
    Формат:
        0x00 <byte>                 — литерал
        0x01 <offset:uint16> <length:uint16> — ссылка
    """
    out = bytearray()
    n = len(data)
    i = 0

    while i < n:
        start = max(0, i - window_size)
        window = data[start:i]

        match_len = 0
        match_offset = 0

        # ищем совпадение
        for l in range(1, min(window_size, n - i) + 1):
            seq = data[i:i + l]
            pos = window.rfind(seq)
            if pos == -1:
                break
            match_len = l
            match_offset = len(window) - pos

        # если совпадение достаточно длинное → ссылка
        if match_len >= min_match:
            out.append(0x01)  # флаг: ссылка
            out.extend(struct.pack(">HH", match_offset, match_len))
            i += match_len
        else:
            # иначе литерал
            out.append(0x00)
            out.append(data[i])
            i += 1

    return bytes(out)


# ---------------------------------------------------------
# 2. LZSS DECODE
# ---------------------------------------------------------

def lzss_decode(encoded: bytes) -> bytes:
    """
    Декодирование LZSS.
    """
    out = bytearray()
    i = 0
    n = len(encoded)

    while i < n:
        flag = encoded[i]
        i += 1

        if flag == 0x00:
            # литерал
            out.append(encoded[i])
            i += 1
        else:
            # ссылка
            offset, length = struct.unpack(">HH", encoded[i:i+4])
            i += 4

            start = len(out) - offset
            for _ in range(length):
                out.append(out[start])
                start += 1

    return bytes(out)


# ---------------------------------------------------------
# 3. ТЕСТ
# ---------------------------------------------------------

def test_lzss():
    data = b"abracadabra abracadabra abracadabra"
    enc = lzss_encode(data, window_size=32)
    dec = lzss_decode(enc)

    print("src:", data)
    print("enc size:", len(enc))
    print("dec:", dec)
    print("equal:", data == dec)


if __name__ == "__main__":
    test_lzss()
