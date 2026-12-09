def count_naive(a: int, b: int, c: int) -> int:
    """Наивный подсчёт: для каждого y делаем y умножений по модулю b"""
    count = 0
    for y in range(b):
        val = 1
        for _ in range(y):
            val = (val * a) % b
        if val == c:
            count += 1
    return count


def count_fastpow(a: int, b: int, c: int) -> int:
    """Подсчёт с помощью быстрого (двоичного) возведения в степень"""
    count = 0
    for y in range(b):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_iter(a: int, b: int, c: int) -> int:
    """Итеративный подсчёт за один проход: r_{y+1} = (r_y * a) % b"""
    count = 0
    r = 1 % b
    for _ in range(b):
        if r == c:
            count += 1
        r = (r * a) % b
    return count


def get_Y(b: int, k: int = 500) -> list:
    """формирует разреженное множество показателей Y(b) без дубликатов"""
    return sorted({(i * (b - 1)) // (k - 1) for i in range(k)})


def count_sp_naive(a: int, b: int, c: int, k: int = 500) -> int:
    """наивный подсчёт на разреженном множестве Y(b)"""
    count = 0
    for y in get_Y(b, k):
        val = 1
        for _ in range(y):
            val = (val * a) % b
        if val == c:
            count += 1
    return count


def count_sp_fastpow(a: int, b: int, c: int, k: int = 500) -> int:
    """быстрое возведение в степень на разреженном множестве Y(b)"""
    count = 0
    for y in get_Y(b, k):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_sp_iter(a: int, b: int, c: int, k: int = 500) -> int:
    """итеративный проход по всему диапазону с проверкой y in Y(b)"""
    Y_set = set(get_Y(b, k))
    count = 0
    r = 1 % b
    for y in range(b):
        if y in Y_set and r == c:
            count += 1
        r = (r * a) % b
    return count
