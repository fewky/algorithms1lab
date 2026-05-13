def bwt_from_suffix_array(data: bytes, sa: list[int]) -> bytes:
    """
    Преобразование суффиксного массива в последний столбец BWT.

    L[i] = data[sa[i] - 1]  если sa[i] > 0
    L[i] = data[n - 1]      если sa[i] == 0
    """
    n = len(data)
    if n == 0:
        return b""
    if len(sa) != n:
        raise ValueError("Suffix array length must equal data length")

    out = bytearray(n)
    for i, pos in enumerate(sa):
        if pos == 0:
            out[i] = data[n - 1]
        else:
            out[i] = data[pos - 1]
    return bytes(out)


# ---------------------------------------------------------
# Тест (наивный суффиксный массив)
# ---------------------------------------------------------

def build_suffix_array_naive(data: bytes) -> list[int]:
    """Простейшая реализация суффиксного массива для проверки."""
    return sorted(range(len(data)), key=lambda i: data[i:])


def test_bwt_from_sa():
    data = b"banana"
    sa = build_suffix_array_naive(data)

    print("data:", data)
    print("suffix array:", sa)

    last_col = bwt_from_suffix_array(data, sa)
    print("BWT last column:", last_col)


if __name__ == "__main__":
    test_bwt_from_sa()
