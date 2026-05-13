# bwt.py

# ---------------------------------------------------------
# 1. Прямой BWT с прямым построением матрицы
# ---------------------------------------------------------

def bwt_forward_matrix(data: bytes) -> tuple[bytes, int]:
    """
    Прямой BWT через явную матрицу.
    Вход: байтовая строка.
    Выход: (последний столбец, индекс исходной строки).
    """
    n = len(data)
    if n == 0:
        return b"", 0

    # строим все циклические сдвиги
    rotations = [data[i:] + data[:i] for i in range(n)]
    # сортируем
    rotations.sort()

    # последний столбец
    last_col = bytes(row[-1] for row in rotations)
    # индекс исходной строки
    primary_index = rotations.index(data)

    return last_col, primary_index


# ---------------------------------------------------------
# 2. Обратный BWT с прямым построением матрицы
# ---------------------------------------------------------

def bwt_inverse_matrix(last_col: bytes, primary_index: int) -> bytes:
    """
    Обратный BWT через явную матрицу.
    Вход: последний столбец и индекс исходной строки.
    Выход: исходная байтовая строка.
    """
    n = len(last_col)
    if n == 0:
        return b""

    table = [b""] * n

    for _ in range(n):
        # добавляем слева последний столбец и сортируем строки
        table = sorted(bytes([last_col[i]]) + table[i] for i in range(n))

    return table[primary_index]


# ---------------------------------------------------------
# 3. Обратный BWT через LF-перестановку (с сортировкой подсчётом)
# ---------------------------------------------------------

def bwt_inverse_lf(last_col: bytes, primary_index: int) -> bytes:
    """
    Обратный BWT с использованием LF-перестановки и сортировки подсчётом.
    Вход: последний столбец и индекс исходной строки.
    Выход: исходная байтовая строка.
    """
    n = len(last_col)
    if n == 0:
        return b""

    L = list(last_col)

    # считаем частоты символов
    counts = [0] * 256
    for c in L:
        counts[c] += 1

    # C[c] = количество символов < c (кумулятивные суммы)
    C = [0] * 256
    total = 0
    for c in range(256):
        C[c] = total
        total += counts[c]

    # номер вхождения каждого символа в L
    occ = [0] * n
    seen = [0] * 256
    for i, c in enumerate(L):
        occ[i] = seen[c]
        seen[c] += 1

    # LF[i] = позиция в F (первом столбце)
    LF = [0] * n
    for i, c in enumerate(L):
        LF[i] = C[c] + occ[i]

    # восстанавливаем строку
    res = [0] * n
    idx = primary_index
    for k in range(n - 1, -1, -1):
        c = L[idx]
        res[k] = c
        idx = LF[idx]

    return bytes(res)


# ---------------------------------------------------------
# 4. Тест на строке 0x62 0x61 0x6e 0x61 0x6e 0x61
# ---------------------------------------------------------

def test_bwt_banana():
    data = bytes([0x62, 0x61, 0x6e, 0x61, 0x6e, 0x61])  # "banana"
    last_col, primary = bwt_forward_matrix(data)
    rec1 = bwt_inverse_matrix(last_col, primary)
    rec2 = bwt_inverse_lf(last_col, primary)

    print("src:     ", data)
    print("last_col:", last_col)
    print("primary: ", primary)
    print("inv_mat: ", rec1)
    print("inv_lf:  ", rec2)


if __name__ == "__main__":
    test_bwt_banana()
