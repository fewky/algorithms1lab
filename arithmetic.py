# arithmetic.py
from collections import Counter

# ---------------------------------------------------------
# 1. Построение вероятностной модели
# ---------------------------------------------------------

def build_prob_model(data: bytes) -> dict:
    """
    Возвращает словарь: символ -> вероятность.
    """
    freqs = Counter(data)
    total = sum(freqs.values())
    return {sym: f / total for sym, f in freqs.items()}


# ---------------------------------------------------------
# 2. Арифметическое кодирование (double)
# ---------------------------------------------------------

def arithmetic_encode(data: bytes, probs: dict) -> float:
    """
    Возвращает одно число double — середину финального интервала.
    """
    # строим кумулятивное распределение
    symbols = sorted(probs.keys())
    cum = {}
    acc = 0.0
    for s in symbols:
        cum[s] = acc
        acc += probs[s]

    low = 0.0
    high = 1.0

    for b in data:
        p = probs[b]
        c = cum[b]

        span = high - low
        high = low + span * (c + p)
        low = low + span * c

    # возвращаем любое число внутри интервала
    return (low + high) / 2.0


# ---------------------------------------------------------
# 3. Эксперимент: когда low == high в double
# ---------------------------------------------------------

def experiment_precision(data: bytes):
    """
    Печатает, на каком шаге интервал становится слишком маленьким
    и low == high из-за ограниченной точности double.
    """
    probs = build_prob_model(data)

    symbols = sorted(probs.keys())
    cum = {}
    acc = 0.0
    for s in symbols:
        cum[s] = acc
        acc += probs[s]

    low = 0.0
    high = 1.0

    for i, b in enumerate(data, start=1):
        p = probs[b]
        c = cum[b]

        span = high - low
        high = low + span * (c + p)
        low = low + span * c

        if low == high:
            print(f"!!! loss of precision at step {i}")
            return

    print("No precision loss for this data length.")


# ---------------------------------------------------------
# 4. Тест
# ---------------------------------------------------------

if __name__ == "__main__":
    data = b"banana banana banana"

    probs = build_prob_model(data)
    code = arithmetic_encode(data, probs)

    print("Arithmetic code (double):", code)

    experiment_precision(data * 1000)  # удлиняем строку для проверки
