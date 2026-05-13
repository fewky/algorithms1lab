# huffman.py
import heapq
from collections import Counter
import struct

# ---------------------------------------------------------
# 1. Узел дерева Хаффмана
# ---------------------------------------------------------

class HuffmanNode:
    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq


# ---------------------------------------------------------
# 2. Построение дерева Хаффмана
# ---------------------------------------------------------

def build_huffman_tree(freqs: dict) -> HuffmanNode:
    heap = []
    for sym, f in freqs.items():
        heapq.heappush(heap, HuffmanNode(f, symbol=sym))

    if len(heap) == 1:
        # если один символ — делаем фиктивный корень
        node = heapq.heappop(heap)
        return HuffmanNode(node.freq, left=node)

    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        parent = HuffmanNode(a.freq + b.freq, left=a, right=b)
        heapq.heappush(heap, parent)

    return heap[0]


# ---------------------------------------------------------
# 3. Построение кодов (символ → битовая строка)
# ---------------------------------------------------------

def build_codes(node: HuffmanNode, prefix="", codes=None):
    if codes is None:
        codes = {}

    if node.symbol is not None:
        codes[node.symbol] = prefix or "0"
    else:
        build_codes(node.left, prefix + "0", codes)
        build_codes(node.right, prefix + "1", codes)

    return codes


# ---------------------------------------------------------
# 4. Кодирование Хаффмана
# ---------------------------------------------------------

def huffman_encode(data: bytes) -> tuple[bytes, dict]:
    """
    Возвращает:
    - закодированные данные (bytes)
    - таблицу кодов (dict)
    """
    if not data:
        return b"", {}

    freqs = Counter(data)
    root = build_huffman_tree(freqs)
    codes = build_codes(root)

    # строим битовую строку
    bitstring = "".join(codes[b] for b in data)

    # добиваем до байта
    padding = (8 - len(bitstring) % 8) % 8
    bitstring += "0" * padding

    out = bytearray()
    out.append(padding)  # первый байт — количество добитых нулей

    for i in range(0, len(bitstring), 8):
        byte = int(bitstring[i:i+8], 2)
        out.append(byte)

    return bytes(out), codes


# ---------------------------------------------------------
# 5. Декодирование Хаффмана
# ---------------------------------------------------------

def huffman_decode(encoded: bytes, codes: dict) -> bytes:
    if not encoded or not codes:
        return b""

    padding = encoded[0]
    data_bytes = encoded[1:]

    bitstring = "".join(f"{b:08b}" for b in data_bytes)
    if padding:
        bitstring = bitstring[:-padding]

    # обратная таблица
    rev = {v: k for k, v in codes.items()}

    out = bytearray()
    cur = ""

    for bit in bitstring:
        cur += bit
        if cur in rev:
            out.append(rev[cur])
            cur = ""

    return bytes(out)


# ---------------------------------------------------------
# 6. Метаданные и запись в файл
# ---------------------------------------------------------

def write_huffman_file(path: str, encoded: bytes, codes: dict):
    """
    Формат файла:
    [4 байта] N — количество символов в таблице
    Далее N записей:
        [1 байт] символ
        [4 байта] длина кода
        [k байт] код в битах, упакованный в байты
    Далее:
        [4 байта] длина закодированных данных
        [..] сами закодированные данные
    """

    with open(path, "wb") as f:
        # 1) таблица кодов
        f.write(struct.pack(">I", len(codes)))

        for sym, bitstr in codes.items():
            f.write(struct.pack("B", sym))
            f.write(struct.pack(">I", len(bitstr)))

            # упаковываем битстроку в байты
            pad = (8 - len(bitstr) % 8) % 8
            bitstr_padded = bitstr + "0" * pad

            code_bytes = bytearray()
            code_bytes.append(pad)

            for i in range(0, len(bitstr_padded), 8):
                code_bytes.append(int(bitstr_padded[i:i+8], 2))

            f.write(struct.pack(">I", len(code_bytes)))
            f.write(code_bytes)

        # 2) записываем длину и сами данные
        f.write(struct.pack(">I", len(encoded)))
        f.write(encoded)


def read_huffman_file(path: str) -> tuple[bytes, dict]:
    with open(path, "rb") as f:
        # читаем таблицу кодов
        N = struct.unpack(">I", f.read(4))[0]
        codes = {}

        for _ in range(N):
            sym = struct.unpack("B", f.read(1))[0]
            bitlen = struct.unpack(">I", f.read(4))[0]

            code_bytes_len = struct.unpack(">I", f.read(4))[0]
            code_bytes = f.read(code_bytes_len)

            pad = code_bytes[0]
            bits = "".join(f"{b:08b}" for b in code_bytes[1:])
            if pad:
                bits = bits[:-pad]

            codes[sym] = bits[:bitlen]

        # читаем закодированные данные
        enc_len = struct.unpack(">I", f.read(4))[0]
        encoded = f.read(enc_len)

    return encoded, codes


# ---------------------------------------------------------
# 7. Тест
# ---------------------------------------------------------

if __name__ == "__main__":
    data = b"banana banana banana"

    encoded, codes = huffman_encode(data)
    decoded = huffman_decode(encoded, codes)

    print("src:", data)
    print("encoded:", encoded)
    print("decoded:", decoded)

    write_huffman_file("banana.huff", encoded, codes)
    enc2, codes2 = read_huffman_file("banana.huff")
    dec2 = huffman_decode(enc2, codes2)

    print("decoded from file:", dec2)
