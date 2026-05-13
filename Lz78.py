import struct


# ---------------------------------------------------------
# 1. LZ78 ENCODE (с ограничением словаря)
# ---------------------------------------------------------

def lz78_encode_limited(data: bytes, max_dict_size: int = 4096) -> bytes:
    """
    Кодирование LZ78 с ограничением словаря.
    Формат токена: (index:uint16, next_byte:uint8)
    """
    dictionary = {b"": 0}
    next_index = 1

    out = bytearray()
    n = len(data)
    i = 0

    while i < n:
        current = b""
        j = i

        # ищем максимальное совпадение
        while j < n and current + bytes([data[j]]) in dictionary:
            current += bytes([data[j]])
            j += 1

        idx = dictionary[current]
        next_byte = data[j] if j < n else 0

        # записываем токен
        out.extend(struct.pack(">HB", idx, next_byte))

        # добавляем в словарь, если есть реальный next_byte
        if j < n:
            new_entry = current + bytes([next_byte])

            # если словарь переполнен → сброс
            if next_index >= max_dict_size:
                dictionary = {b"": 0}
                next_index = 1

            dictionary[new_entry] = next_index
            next_index += 1

        i = j + 1

    return bytes(out)


# ---------------------------------------------------------
# 2. LZ78 DECODE (с ограничением словаря)
# ---------------------------------------------------------

def lz78_decode_limited(encoded: bytes, max_dict_size: int = 4096) -> bytes:
    """
    Декодирование LZ78 с ограничением словаря.
    """
    dictionary = {0: b""}
    next_index = 1

    out = bytearray()
    i = 0
    n = len(encoded)

    while i < n:
        idx, next_byte = struct.unpack(">HB", encoded[i:i+3])
        i += 3

        base = dictionary[idx]

        # если next_byte == 0 → конец строки
        if next_byte == 0:
            entry = base
        else:
            entry = base + bytes([next_byte])

            # если словарь переполнен → сброс
            if next_index >= max_dict_size:
                dictionary = {0: b""}
                next_index = 1

            dictionary[next_index] = entry
            next_index += 1

        out.extend(entry)

    return bytes(out)


# ---------------------------------------------------------
# 3. TEST
# ---------------------------------------------------------

def test_lz78_limited():
    data = b"abracadabra abracadabra abracadabra"
    enc = lz78_encode_limited(data, max_dict_size=32)
    dec = lz78_decode_limited(enc, max_dict_size=32)

    print("src:", data)
    print("enc size:", len(enc))
    print("dec:", dec)
    print("equal:", data == dec)


if __name__ == "__main__":
    test_lz78_limited()
