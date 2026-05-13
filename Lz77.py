import struct

def lz77_encode(data: bytes, window_size: int = 4096) -> bytes:
    out = bytearray()
    n = len(data)
    i = 0

    while i < n:
        start = max(0, i - window_size)
        window = data[start:i]

        match_len = 0
        match_offset = 0

        for l in range(1, min(window_size, n - i) + 1):
            seq = data[i:i + l]
            pos = window.rfind(seq)
            if pos == -1:
                break
            match_len = l
            match_offset = len(window) - pos

        # если совпадение есть
        if match_len > 0:
            # если есть следующий байт — записываем его
            if i + match_len < n:
                next_byte = data[i + match_len]
                out.extend(struct.pack(">HHB", match_offset, match_len, next_byte))
                i += match_len + 1
            else:
                # совпадение до конца — next_byte не нужен
                out.extend(struct.pack(">HHB", match_offset, match_len, 0))
                i += match_len
        else:
            # одиночный байт
            out.extend(struct.pack(">HHB", 0, 0, data[i]))
            i += 1

    return bytes(out)


def lz77_decode(encoded: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(encoded)

    while i < n:
        offset, length, next_byte = struct.unpack(">HHB", encoded[i:i+5])
        i += 5

        if offset == 0 and length == 0:
            out.append(next_byte)
        else:
            start = len(out) - offset
            for _ in range(length):
                out.append(out[start])
                start += 1

            # добавляем next_byte только если он реально был
            if next_byte != 0:
                out.append(next_byte)

    return bytes(out)


def test():
    data = b"abracadabra abracadabra abracadabra"
    enc = lz77_encode(data, 32)
    dec = lz77_decode(enc)

    print("src:", data)
    print("enc size:", len(enc))
    print("dec:", dec)
    print("equal:", data == dec)


if __name__ == "__main__":
    test()
