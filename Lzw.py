import struct


# ---------------------------------------------------------
# 1. LZW ENCODE
# ---------------------------------------------------------

def lzw_encode(data: bytes, max_dict_size: int = 4096) -> bytes:
    """
    Кодирование LZW.
    Выход: последовательность кодов (uint16).
    """
    # начальный словарь: все одиночные байты
    dictionary = {bytes([i]): i for i in range(256)}
    next_code = 256

    out_codes = []
    n = len(data)
    if n == 0:
        return b""

    w = bytes([data[0]])
    for i in range(1, n):
        c = bytes([data[i]])
        wc = w + c
        if wc in dictionary:
            w = wc
        else:
            out_codes.append(dictionary[w])
            if next_code < max_dict_size:
                dictionary[wc] = next_code
                next_code += 1
            else:
                # сброс словаря
                dictionary = {bytes([i]): i for i in range(256)}
                next_code = 256
            w = c

    # последний код
    out_codes.append(dictionary[w])

    # упаковываем коды в байты (uint16 big-endian)
    out = bytearray()
    for code in out_codes:
        out.extend(struct.pack(">H", code))
    return bytes(out)


# ---------------------------------------------------------
# 2. LZW DECODE
# ---------------------------------------------------------

def lzw_decode(encoded: bytes, max_dict_size: int = 4096) -> bytes:
    """
    Декодирование LZW.
    Вход: байтовая строка с кодами (uint16).
    """
    if not encoded:
        return b""

    # начальный словарь: все одиночные байты
    dictionary = {i: bytes([i]) for i in range(256)}
    next_code = 256

    # читаем первый код
    i = 0
    n = len(encoded)
    code, = struct.unpack(">H", encoded[i:i+2])
    i += 2

    w = dictionary[code]
    out = bytearray(w)

    while i < n:
        code, = struct.unpack(">H", encoded[i:i+2])
        i += 2

        if code in dictionary:
            entry = dictionary[code]
        else:
            # спец-случай: код ещё не в словаре
            entry = w + w[:1]

        out.extend(entry)

        # добавляем новую строку в словарь
        if next_code < max_dict_size:
            dictionary[next_code] = w + entry[:1]
            next_code += 1
        else:
            # сброс словаря
            dictionary = {i: bytes([i]) for i in range(256)}
            next_code = 256

        w = entry

    return bytes(out)


# ---------------------------------------------------------
# 3. TEST
# ---------------------------------------------------------

def test_lzw():
    data = b"abracadabra abracadabra abracadabra"
    enc = lzw_encode(data, max_dict_size=4096)
    dec = lzw_decode(enc, max_dict_size=4096)

    print("src:", data)
    print("enc size:", len(enc))
    print("dec:", dec)
    print("equal:", data == dec)


if __name__ == "__main__":
    test_lzw()
