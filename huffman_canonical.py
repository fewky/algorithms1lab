# huffman_canonical.py
"""
Канонические коды Хаффмана.

Вход: словарь {symbol -> length} (длина кода для каждого символа)
Выход: словарь {symbol -> (code, length)} с каноническими кодами.
"""

from typing import Dict, Tuple


def build_canonical_codes(lengths: Dict[int, int]) -> Dict[int, Tuple[int, int]]:
    """
    lengths: {symbol -> code_length}
    Возвращает: {symbol -> (code, length)}
    code — целое число, представляющее двоичный код (без ведущих нулей).
    """
    # 1. сортируем символы по (длина, символ)
    items = sorted(lengths.items(), key=lambda x: (x[1], x[0]))

    codes: Dict[int, Tuple[int, int]] = {}
    code = 0
    prev_len = 0

    for symbol, length in items:
        if length == 0:
            continue  # символ не используется

        # сдвигаем код, если длина увеличилась
        if prev_len != 0:
            code <<= (length - prev_len)
        # записываем код
        codes[symbol] = (code, length)

        code += 1
        prev_len = length

    return codes


# ---------------------------------------------------------
# Пример использования
# ---------------------------------------------------------

def _example():
    # допустим, у нас есть длины кодов для символов (байты 0..255, тут пример)
    lengths = {
        ord('A'): 2,
        ord('B'): 3,
        ord('C'): 3,
        ord('D'): 1,
    }
    codes = build_canonical_codes(lengths)
    for sym, (code, length) in sorted(codes.items()):
        print(chr(sym), length, bin(code)[2:].zfill(length))


if __name__ == "__main__":
    _example()
